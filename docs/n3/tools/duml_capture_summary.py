"""Offline summary of DUML v1 traffic in a USBPcap capture (fork-local B001-A analysis tool).

Reads a .pcap/.pcapng written by USBPcapCMD, extracts bulk payloads with tshark, rebuilds the
per-endpoint byte streams, splits them into DUML v1 frames (0x55 ...), checks CRC8/CRC16 with
the project's own orchestrator/duml.py and prints a table of message kinds.

Offline only: it never opens a USB device and never sends anything. Nothing is replayed.
Printable strings are shown with serial-like tokens (10+ uppercase letters/digits) redacted;
payload bytes are not printed unless --hex is given (keep such output in the git-ignored work/).

Usage:
  python -X utf8 docs/n3/tools/duml_capture_summary.py CAPTURE [--device 13] [--json OUT] [--hex]
AGPL-3.0-or-later.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'orchestrator'))
import duml  # noqa: E402

TSHARK = os.environ.get('TSHARK', r'C:\Program Files\Wireshark\tshark.exe')
SERIALISH = re.compile(r'(?<![0-9A-Za-z])(?=[0-9A-Z]*\d)(?=[0-9A-Z]*[A-Z])[0-9A-Z]{10,}(?![0-9A-Za-z])')


def rows(capture, device):
    flt = 'usb.transfer_type==0x03 && usb.capdata'
    if device:
        flt += ' && usb.device_address==%d' % device
    out = subprocess.run([TSHARK, '-r', capture, '-Y', flt, '-T', 'fields', '-E', 'separator=\t',
                          '-e', 'frame.number', '-e', 'frame.time_relative', '-e', 'usb.endpoint_address',
                          '-e', 'usb.irp_info.direction', '-e', 'usb.capdata'],
                         capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        parts = line.split('\t')
        if len(parts) < 5 or not parts[4]:
            continue
        num, t, ep, irp_dir, data = parts[:5]
        ep_i = int(ep, 16)
        # OUT data travels with the submission (irp dir 0), IN data with the completion (irp dir 1).
        if (ep_i & 0x80) and irp_dir not in ('1', '0x01'):
            continue
        if not (ep_i & 0x80) and irp_dir not in ('0', '0x00'):
            continue
        yield int(num), float(t), ep_i, bytes.fromhex(data.replace(':', ''))


DROPPED = collections.Counter()   # bytes skipped while resynchronising / left as a partial frame


def frames(stream, key=None):
    """Split a byte stream of (time, bytes) chunks into DUML v1 frames: (time, frame, crc_ok).

    Skipped bytes and a trailing partial frame are counted in DROPPED[key], never silently lost."""
    buf = bytearray()
    times = []
    for t, chunk in stream:
        buf.extend(chunk)
        times.extend([t] * len(chunk))
        while True:
            i = buf.find(b'\x55')
            if i < 0:
                DROPPED[key] += len(buf)
                buf.clear()
                times.clear()
                break
            if i:
                DROPPED[key] += i
                del buf[:i]
                del times[:i]
            if len(buf) < 4:
                break
            n = buf[1] | ((buf[2] & 0x03) << 8)
            if n < 13 or duml.crc8(bytes(buf[:3])) != buf[3]:
                DROPPED[key] += 1
                del buf[:1]
                del times[:1]
                continue
            if len(buf) < n:
                break
            fr = bytes(buf[:n])
            ok = duml.crc16(fr[:-2]) == (fr[-2] | (fr[-1] << 8))
            yield times[0], fr, ok
            del buf[:n]
            del times[:n]
    DROPPED[key] += len(buf)


def addr(b):
    return '%d/%d' % (b & 0x1F, b >> 5)


def strings(payload):
    txt = ''.join(chr(c) if 0x20 <= c < 0x7F else '\n' for c in payload)
    found = [s.strip() for s in txt.split('\n') if len(s.strip()) >= 4]
    return [SERIALISH.sub('<redacted>', s) for s in found]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('capture')
    ap.add_argument('--device', type=int, default=0, help='USBPcap device address filter')
    ap.add_argument('--json', help='write the per-frame list here (keep under work/)')
    ap.add_argument('--hex', action='store_true', help='include payload hex (local use only)')
    a = ap.parse_args(argv)

    streams = collections.defaultdict(list)
    for _, t, ep, data in rows(a.capture, a.device):
        streams[ep].append((t, data))

    all_frames = []
    for ep, chunks in sorted(streams.items()):
        for t, fr, ok in frames(chunks, '0x%02X' % ep):
            all_frames.append(dict(t=round(t, 4), ep='0x%02X' % ep, dir='IN' if ep & 0x80 else 'OUT',
                                   len=len(fr), src=addr(fr[4]), dst=addr(fr[5]),
                                   seq=fr[6] | (fr[7] << 8), attr='0x%02X' % fr[8],
                                   kind='%02x/%02x' % (fr[9], fr[10]), crc_ok=ok,
                                   payload_len=len(fr) - 13, strings=strings(fr[11:-2]),
                                   **({'hex': fr.hex()} if a.hex else {})))
    all_frames.sort(key=lambda f: f['t'])

    raw = {ep: sum(len(d) for _, d in ch) for ep, ch in streams.items()}
    print('bulk bytes per endpoint:', {'0x%02X' % k: v for k, v in sorted(raw.items())})
    print('DUML frames: %d (CRC ok %d); bytes not in a frame: %s' % (len(all_frames), sum(f['crc_ok'] for f in all_frames),
                                                                    dict(DROPPED) or 0))
    if all_frames:
        print('first frame at t=%.3f s, last at t=%.3f s' % (all_frames[0]['t'], all_frames[-1]['t']))
    groups = collections.OrderedDict()
    for f in all_frames:
        k = (f['dir'], f['src'], f['dst'], f['kind'], f['attr'])
        g = groups.setdefault(k, dict(n=0, first=f['t'], last=f['t'], lens=set(), strings=[]))
        g['n'] += 1
        g['last'] = f['t']
        g['lens'].add(f['payload_len'])
        for s in f['strings']:
            if s not in g['strings'] and len(g['strings']) < 4:
                g['strings'].append(s[:70])
    print('\n%-4s %-6s %-6s %-6s %-5s %6s %8s %8s %-14s %s' % ('dir', 'src', 'dst', 'kind', 'attr', 'count',
                                                             'first_s', 'last_s', 'payload_len', 'strings'))
    for (d, s, t, k, at), g in groups.items():
        lens = sorted(g['lens'])
        lr = str(lens[0]) if len(lens) == 1 else '%d-%d' % (lens[0], lens[-1])
        print('%-4s %-6s %-6s %-6s %-5s %6d %8.3f %8.3f %-14s %s' % (d, s, t, k, at, g['n'], g['first'], g['last'],
                                                                   lr, ' | '.join(g['strings'])))
    if a.json:
        os.makedirs(os.path.dirname(a.json) or '.', exist_ok=True)
        with open(a.json, 'w', encoding='utf-8') as fh:
            json.dump(all_frames, fh, indent=1)
        print('\nwritten:', a.json)
    return 0


if __name__ == '__main__':
    sys.exit(main())
