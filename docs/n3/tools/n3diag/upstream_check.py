"""Capture-verified run of an upstream release against the N3 (B007 §6). This tool sends NOTHING.

The maintainer asked N3 owners for one write-nothing data point: start the program once with the N3
connected and attach the newest log (issue #7). This tool makes that run verifiable without running
the program elevated:

1. The owner starts the passive USBPcap capture from an ELEVATED PowerShell (D-020), from docs/n3/tools:
       python -X utf8 -m n3diag.upstream_check capture --run <run dir>
   It checks the preconditions, starts USBPcap on the N3 only, writes <run dir>/capture.ready and waits
   until the lead writes <run dir>/stop (or 15 minutes pass), then stops the capture.
2. The lead, in a NON-elevated shell, runs the program under test:
       python -X utf8 -m n3diag.upstream_check run --run <run dir> --cwd <checkout> -- <command ...>
   It refuses to run elevated, takes a PnP snapshot before and after, records start/end times, keeps
   stdout/stderr, copies the newest program log with the serial redacted, and writes <run dir>/stop.
3. Offline: python -X utf8 -m n3diag.upstream_check analyse <run dir>
   Every USB request the host sent to the N3 during the runs, split by interface. Windows itself keeps
   talking to MI_00/01 (RNDIS) and MI_02 (mass storage); the program under test must send nothing to the
   vendor interfaces MI_03..07 (bulk OUT 0x03..0x07, IN 0x84..0x88) and no class/vendor control request
   addressed to them, and no SET_CONFIGURATION / SET_INTERFACE. Several runs share one capture with
   --keep on all but the last.

Not product code. AGPL-3.0-or-later.
"""
from __future__ import annotations

import argparse
import collections
import ctypes
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from n3diag import hostcheck  # noqa: E402

TSHARK = os.environ.get('TSHARK', r'C:\Program Files\Wireshark\tshark.exe')
WAIT_LIMIT_S = 15 * 60


def _now():
    return dt.datetime.now(dt.timezone.utc).timestamp()


def _elevated():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:  # noqa: BLE001
        return False


def _preconditions():
    procs = [p.lower() for p in hostcheck.blocking_processes()]
    if any(p.startswith('dji') for p in procs):
        return ('Et DJI-program kjører (%s). Lukk DJI Assistant 2 helt (også i systemfeltet nede til høyre) '
                'og prøv igjen.' % ', '.join(procs))
    if any(p.startswith('shramkogoggleslink') for p in procs):
        return 'Shramko Goggles Link kjører allerede. Lukk det og prøv igjen.'
    try:
        dev = hostcheck.dji_device()
    except Exception as e:  # noqa: BLE001 - none or several DJI devices
        return f'Fant ikke nøyaktig én DJI-enhet på USB ({e}).'
    if hostcheck.norm_name(dev['bus_name']) != 'goggles_n3':
        return 'Fant ikke DJI Goggles N3 på USB. Sjekk kabelen og at OTG står på "koble til datamaskin".'
    return None


def capture(rundir):
    from n3diag.usbcapture import Capture, find_n3_address
    problem = _preconditions()
    if problem:
        print(problem)
        return 2
    os.makedirs(rundir, exist_ok=True)
    pcap = os.path.join(rundir, 'upstream-run.pcap')
    stop = os.path.join(rundir, 'stop')
    if os.path.exists(stop):
        os.remove(stop)
    with hostcheck.Lock('n3diag.upstream_check'):
        with Capture(pcap, find_n3_address()):
            with open(os.path.join(rundir, 'capture.ready'), 'w', encoding='utf-8') as fh:
                fh.write(str(_now()))
            print('\nOpptaket er i gang. Ikke rør brillene eller kabelen. Claude starter programmet nå.'
                  '\nDette vinduet stopper opptaket av seg selv når Claude er ferdig (høyst 15 minutter).\n',
                  flush=True)
            deadline = time.monotonic() + WAIT_LIMIT_S
            while not os.path.exists(stop) and time.monotonic() < deadline:
                time.sleep(1)
            if not os.path.exists(stop):
                print('Tidsgrensen er nådd; opptaket stoppes.', flush=True)
    os.remove(os.path.join(rundir, 'capture.ready'))
    print('FERDIG. Opptaket er stoppet. Du kan lukke dette vinduet.', flush=True)
    return 0


def _redact(text, serials):
    for s in serials:
        if s:
            text = text.replace(s, '<serial>')
    text = re.sub(r'(Goggles_N3 -)[A-Za-z0-9]+', r'\1<serial>', text)
    text = re.sub(r'(VID_2CA3&PID_0020[^\\\s]*\\)[A-Za-z0-9&]+', r'\1<serial>', text)
    home = os.path.expanduser('~')
    return text.replace(home, '%USERPROFILE%').replace(home.replace('\\', '/'), '%USERPROFILE%')


def run(rundir, cwd, command, timeout, keep=False, label='run'):
    if _elevated():
        print('refused: run the program under test from a NON-elevated shell')
        return 2
    if not os.path.exists(os.path.join(rundir, 'capture.ready')):
        print('refused: the capture is not running (no capture.ready)')
        return 2
    problem = _preconditions()
    if problem:
        print('refused: ' + problem)
        return 2
    dev = hostcheck.dji_device()
    serial = dev['instance_id'].rsplit('\\', 1)[-1] if dev.get('instance_id') else ''
    logdir = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ShramkoGogglesLink', 'logs')
    logs_before = set(glob.glob(os.path.join(logdir, '*')))
    before = hostcheck.snapshot()
    start = _now()
    try:
        p = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding='utf-8',
                           errors='replace', timeout=timeout)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, out, err = 'timeout', e.stdout or '', e.stderr or ''
        out = out.decode('utf-8', 'replace') if isinstance(out, bytes) else out
        err = err.decode('utf-8', 'replace') if isinstance(err, bytes) else err
    end = _now()
    time.sleep(2)
    after = hostcheck.snapshot()
    new_logs = sorted(set(glob.glob(os.path.join(logdir, '*'))) - logs_before, key=os.path.getmtime)
    copied = []
    for lg in new_logs[-3:]:
        try:
            text = open(lg, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        name = os.path.basename(lg)
        dst = os.path.join(rundir, 'program-log-redacted-' + _redact(name, [serial]))
        with open(dst, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(_redact(text, [serial]))
        copied.append(os.path.basename(dst))
    result = {'command': [_redact(c, [serial]) for c in command], 'cwd': _redact(cwd, [serial]),
              'exit_code': rc, 'start_epoch': start, 'end_epoch': end, 'seconds': round(end - start, 2),
              'stdout_redacted': _redact(out, [serial]), 'stderr_redacted': _redact(err, [serial]),
              'program_logs_copied': copied, 'pnp_diff': hostcheck.diff(before, after)}
    result['label'] = label
    runs_path = os.path.join(rundir, 'runs.json')
    runs = json.load(open(runs_path, encoding='utf-8')) if os.path.exists(runs_path) else []
    runs.append(result)
    with open(runs_path, 'w', encoding='utf-8') as fh:
        json.dump(runs, fh, indent=1, default=str)
    if not keep:
        with open(os.path.join(rundir, 'stop'), 'w', encoding='utf-8') as fh:
            fh.write(str(end))
    print(json.dumps({k: result[k] for k in ('label', 'exit_code', 'seconds', 'program_logs_copied', 'pnp_diff')},
                     indent=1, default=str))
    print('--- stdout (redacted) ---\n' + result['stdout_redacted'][-4000:])
    if result['stderr_redacted'].strip():
        print('--- stderr (redacted) ---\n' + result['stderr_redacted'][-2000:])
    return 0


VENDOR_OUT = {0x03, 0x04, 0x05, 0x06, 0x07}
VENDOR_IN = {0x84, 0x85, 0x86, 0x87, 0x88}
VENDOR_IFACES = {3, 4, 5, 6, 7}


def analyse(rundir):
    runs = json.load(open(os.path.join(rundir, 'runs.json'), encoding='utf-8'))
    windows = [(r['label'], r['start_epoch'] - 1.0, r['end_epoch'] + 3.0) for r in runs]
    fields = ['frame.time_epoch', 'usb.transfer_type', 'usb.endpoint_address', 'usb.irp_info.direction',
              'usb.bmRequestType', 'usb.setup.bRequest', 'usb.setup.wValue', 'usb.setup.wIndex',
              'usb.data_len']
    args = [TSHARK, '-r', os.path.join(rundir, 'upstream-run.pcap'), '-T', 'fields', '-E', 'separator=,']
    for f in fields:
        args += ['-e', f]
    out = subprocess.run(args, capture_output=True, text=True, timeout=120).stdout
    per = {lbl: collections.Counter() for lbl, _, _ in windows}
    per['outside runs'] = collections.Counter()
    findings = collections.defaultdict(list)
    for line in out.splitlines():
        v = line.split(',')
        if len(v) < len(fields) or not v[0]:
            continue
        t, ttype, ep, irp = float(v[0]), v[1], v[2], v[3]
        if irp not in ('0', '0x00'):          # only host -> device submissions
            continue
        lbl = next((lb for lb, a, b in windows if a <= t <= b), 'outside runs')
        epn = int(ep, 16) if ep else 0
        if ttype in ('0x02', '2'):
            if not v[4]:
                continue
            bm, req = int(v[4], 16), int(v[5], 16) if v[5] else -1
            widx = int(v[7], 16) if v[7] else -1
            kind = {0: 'standard', 1: 'class', 2: 'vendor'}.get((bm >> 5) & 3, 'reserved')
            key = f'control {kind} bm=0x{bm:02X} bRequest=0x{req:02X} wIndex={widx}'
            per[lbl][key] += 1
            if lbl != 'outside runs':
                if kind in ('class', 'vendor') and (bm & 0x1F) == 1 and (widx & 0xFF) in VENDOR_IFACES:
                    findings[lbl].append(key)
                if kind == 'standard' and req in (0x09, 0x0B):   # SET_CONFIGURATION, SET_INTERFACE
                    findings[lbl].append(key)
        elif ttype in ('0x03', '3', '0x01', '1'):
            kind = 'bulk' if ttype in ('0x03', '3') else 'interrupt'
            key = f'{kind} 0x{epn:02X} ' + ('IN-request' if epn & 0x80 else 'OUT')
            per[lbl][key] += 1
            if lbl != 'outside runs' and epn in VENDOR_OUT:
                findings[lbl].append(key)
            if lbl != 'outside runs' and epn in VENDOR_IN:
                findings[lbl].append(key + ' (vendor interface read)')
    result = {'runs': [{'label': lb, 'window_s': round(b - a, 1)} for lb, a, b in windows],
              'host_to_device_by_window': {k: dict(c) for k, c in per.items()},
              'vendor_interface_or_config_requests': {k: v for k, v in findings.items()},
              'verdict': ('NOTHING sent to the vendor interfaces MI_03..07 and no configuration change'
                          if not any(findings.values()) else 'TRAFFIC TO REVIEW')}
    with open(os.path.join(rundir, 'analysis.json'), 'w', encoding='utf-8') as fh:
        json.dump(result, fh, indent=1)
    print(json.dumps(result, indent=1))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='upstream_check')
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('capture')
    c.add_argument('--run', required=True)
    r = sub.add_parser('run')
    r.add_argument('--run', required=True)
    r.add_argument('--cwd', required=True)
    r.add_argument('--timeout', type=int, default=120)
    r.add_argument('--keep', action='store_true', help='leave the capture running for another run')
    r.add_argument('--label', default='run')
    r.add_argument('command', nargs=argparse.REMAINDER)
    a = sub.add_parser('analyse')
    a.add_argument('run')
    ns = ap.parse_args(argv)
    if ns.cmd == 'capture':
        return capture(os.path.abspath(ns.run))
    if ns.cmd == 'run':
        cmd = ns.command[1:] if ns.command and ns.command[0] == '--' else ns.command
        if not cmd:
            ap.error('give the command after --')
        return run(os.path.abspath(ns.run), os.path.abspath(ns.cwd), cmd, ns.timeout, ns.keep, ns.label)
    return analyse(os.path.abspath(ns.run))


if __name__ == '__main__':
    sys.exit(main())
