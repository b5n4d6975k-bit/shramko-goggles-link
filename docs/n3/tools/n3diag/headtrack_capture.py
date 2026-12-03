"""Passive head-tracking capture (B004 §6). Sends NOTHING to the goggles.

The goggles only push data on MI_04 while a host reads it, so this tool relies on DJI Assistant 2
running normally (started by the owner, not elevated) and records, passively with USBPcap, what
flows while the owner keeps the goggles still and then moves them in a fixed sequence. Phase
boundaries are written as UTC epoch times so the offline analysis can split the capture.

Run by the owner from an elevated PowerShell (D-020), from docs/n3/tools:
    python -X utf8 -m n3diag.headtrack_capture
Analyse afterwards (offline, by the lead):
    python -X utf8 -m n3diag.headtrack_capture --analyse <run dir>
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from n3diag import hostcheck  # noqa: E402

# (seconds, Norwegian instruction shown to the owner, phase id)
PHASES = [
    (30, 'FASE 1 - STILLE: legg brillene helt stille på bordet. Ikke rør dem.', 'still_1'),
    (30, 'FASE 2 - DREI SIDEVEIS: hold brillene og drei dem rolig fra venstre til høyre og tilbake, hele tiden.',
     'yaw'),
    (30, 'FASE 3 - VIPP OPP/NED: vipp brillene rolig opp og ned, hele tiden.', 'pitch'),
    (30, 'FASE 4 - STILLE: legg brillene helt stille på bordet igjen. Ikke rør dem.', 'still_2'),
]


def _now():
    return dt.datetime.now(dt.timezone.utc).timestamp()


def capture(outroot):
    from n3diag.usbcapture import Capture, find_n3_address
    procs = hostcheck.blocking_processes()
    if not any(p.lower().startswith('djiservice') for p in procs):
        print('DJI Assistant kjører ikke. Start DJI Assistant 2 fra Start-menyen, vent til brillene vises, og prøv igjen.')
        return 2
    if any(p.lower().startswith('shramkogoggleslink') for p in procs):
        print('Lukk Shramko Goggles Link først.')
        return 2
    dev = hostcheck.dji_device()
    if hostcheck.norm_name(dev['bus_name']) != 'goggles_n3':
        print('Fant ikke DJI Goggles N3 på USB.')
        return 2
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    outdir = os.path.join(outroot, f'{stamp}-headtrack')
    os.makedirs(outdir, exist_ok=True)
    pcap = os.path.join(outdir, 'headtrack.pcap')
    timeline = []
    with hostcheck.Lock('n3diag.headtrack'):
        with Capture(pcap, find_n3_address()):
            print('\nOpptaket er i gang. Følg instruksjonene. Totalt ca. 2 minutter.\n', flush=True)
            for secs, text, pid in PHASES:
                print('=' * 72 + f'\n{text}\n' + '=' * 72, flush=True)
                start = _now()
                for left in range(secs, 0, -5):
                    print(f'   ... {left} sekunder igjen', flush=True)
                    time.sleep(min(5, left))
                timeline.append({'phase': pid, 'start_epoch': start, 'end_epoch': _now()})
            print('\nFERDIG. Du kan legge brillene ned og lukke DJI Assistant.', flush=True)
    with open(os.path.join(outdir, 'timeline.json'), 'w', encoding='utf-8') as fh:
        json.dump({'phases': timeline}, fh, indent=1)
    print('report dir:', outdir)
    return 0


def analyse(rundir):
    """Per phase: DUML frame kinds and rates on MI_04, distinct payloads of each kind, other traffic."""
    import subprocess
    sys.path.insert(0, hostcheck.TOOLS)
    from n3diag.transport import FrameStream, parse
    tl = json.load(open(os.path.join(rundir, 'timeline.json'), encoding='utf-8'))['phases']
    pcap = os.path.join(rundir, 'headtrack.pcap')
    out = subprocess.run([os.environ.get('TSHARK', r'C:\Program Files\Wireshark\tshark.exe'), '-r', pcap,
                          '-Y', 'usb.transfer_type==0x03 && usb.capdata', '-T', 'fields', '-E', 'separator=,',
                          '-e', 'frame.time_epoch', '-e', 'usb.endpoint_address', '-e', 'usb.irp_info.direction',
                          '-e', 'usb.capdata'], capture_output=True, text=True, timeout=120).stdout
    streams = {0x04: FrameStream(), 0x85: FrameStream()}
    frames = []
    other = collections.Counter()
    for line in out.splitlines():
        parts = line.split(',')
        if len(parts) < 4:
            continue
        t, ep, irp, data = float(parts[0]), int(parts[1], 16), parts[2], parts[3]
        if ep not in streams:
            other[f'0x{ep:02X}'] += 1
            continue
        if (ep & 0x80) != (0x80 if irp in ('1', '0x01') else 0):
            continue
        for fr in streams[ep].feed(bytes.fromhex(data.replace(':', ''))):
            p = parse(fr)
            frames.append((t, 'IN' if ep & 0x80 else 'OUT', f"{p['cmd_set']:02x}/{p['cmd_id']:02x}",
                           p['src'], p['payload']))
    phases = []
    for ph in tl:
        sel = [f for f in frames if ph['start_epoch'] <= f[0] < ph['end_epoch']]
        dur = ph['end_epoch'] - ph['start_epoch']
        kinds = collections.Counter((d, k) for _, d, k, _, _ in sel)
        distinct = collections.defaultdict(set)
        for _, d, k, _, pl in sel:
            distinct[(d, k)].add(pl.hex())
        phases.append({'phase': ph['phase'], 'seconds': round(dur, 1),
                       'kinds': {f'{d} {k}': {'count': n, 'per_s': round(n / dur, 2),
                                             'distinct_payloads': len(distinct[(d, k)])}
                                 for (d, k), n in sorted(kinds.items())}})
    still, moving = set(), set()
    for ph in tl:
        bucket = still if ph['phase'].startswith('still') else moving
        for t, d, k, _src, pl in frames:
            if ph['start_epoch'] <= t < ph['end_epoch']:
                bucket.add((d, k, pl.hex()))
    only_moving = sorted({(d, k) for d, k, h in moving - still})
    result = {'phases': phases, 'non_mi04_bulk_frames': dict(other),
              'payload_kinds_seen_only_while_moving': [f'{d} {k}' for d, k in only_moving],
              'stream_dropped_bytes': {f'0x{k:02X}': s.dropped for k, s in streams.items()}}
    with open(os.path.join(rundir, 'analysis.json'), 'w', encoding='utf-8') as fh:
        json.dump(result, fh, indent=1)
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(prog='headtrack_capture')
    ap.add_argument('--analyse', metavar='RUNDIR')
    a = ap.parse_args(argv)
    if a.analyse:
        print(json.dumps(analyse(a.analyse), indent=1))
        return 0
    return capture(os.path.join(hostcheck.ROOT, 'work', 'n3', 'runs'))


if __name__ == '__main__':
    sys.exit(main())
