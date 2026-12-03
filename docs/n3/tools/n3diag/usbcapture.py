"""Passive USBPcap capture of one device for the duration of a hardware session (Windows)."""
from __future__ import annotations

import os
import re
import subprocess
import time

USBPCAPCMD = r'C:\Program Files\USBPcap\USBPcapCMD.exe'
CONTROL = r'\\.\USBPcap1'


def find_n3_address(control=CONTROL):
    """USBPcap device address of the composite whose children include RNDIS and MI04 (read-only)."""
    out = subprocess.run([USBPCAPCMD, '--extcap-interface', control, '--extcap-config'],
                         capture_output=True, text=True, timeout=30).stdout
    parents, children = {}, {}
    for line in out.splitlines():
        m = re.search(r'\{value=(\d+)(?:_(\d+))?\}\{display=([^}]*)\}', line)
        if not m:
            continue
        top, sub, name = m.group(1), m.group(2), m.group(3)
        if sub is None:
            parents[top] = name
        else:
            children.setdefault(top, []).append(name)
    hits = [a for a, names in children.items()
            if any('Remote NDIS' in n for n in names) and any(n.strip() == 'MI04' for n in names)]
    if len(hits) != 1:
        raise RuntimeError(f'expected one N3-like device in USBPcap list, found {hits}')
    return int(hits[0])


def _ps(script):
    return subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', script],
                          capture_output=True, text=True, timeout=60).stdout.strip()


def capture_processes():
    """[(pid, path_or_empty)] of running USBPcapCMD processes. An empty path means this user cannot
    inspect the process, i.e. it runs elevated and cannot be stopped from here."""
    out = _ps("Get-Process USBPcapCMD -ErrorAction SilentlyContinue | ForEach-Object { "
              "'{0}|{1}' -f $_.Id, $_.Path }")
    rows = []
    for line in out.splitlines():
        pid, _, path = line.partition('|')
        if pid.strip().isdigit():
            rows.append((int(pid), path.strip()))
    return rows


class Capture:
    """USBPcapCMD started the same way as in B001-A (PowerShell Start-Process, same integrity level).

    B003 attempt 1: started via Python's Popen, USBPcapCMD re-launched itself elevated; the elevated
    child could not be stopped and locked the file. Now: refuse if any USBPcapCMD already runs, start
    with Start-Process -PassThru, refuse to continue if the capture process is not inspectable
    (elevated), stop with Stop-Process -Force and verify that no USBPcapCMD remains."""

    def __init__(self, path, address, control=CONTROL):
        self.path, self.address, self.control, self.pid = path, address, control, None

    def __enter__(self):
        if capture_processes():
            raise RuntimeError('a USBPcapCMD process is already running')
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        args = ','.join(f"'{a}'" for a in ['-d', self.control, '--devices', str(self.address),
                                            '--inject-descriptors', '-s', '65535', '-b', '8388608',
                                            '-o', '"' + self.path + '"'])
        pid = _ps(f"(Start-Process -FilePath '{USBPCAPCMD}' -ArgumentList @({args}) -WindowStyle Hidden "
                  "-PassThru).Id")
        if not pid.isdigit():
            raise RuntimeError(f'could not start USBPcapCMD: {pid!r}')
        self.pid = int(pid)
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            procs = capture_processes()
            if any(not path for _, path in procs):
                self._stop()
                raise RuntimeError('USBPcapCMD runs elevated; it could not be stopped from here (owner action)')
            if os.path.exists(self.path) and os.path.getsize(self.path) > 24 + 200 and procs:
                time.sleep(0.5)
                return self
            time.sleep(0.2)
        self._stop()
        raise RuntimeError('capture file did not become ready within 10 s')

    def _stop(self):
        for pid, _path in capture_processes():
            _ps(f'Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue')
        time.sleep(0.8)
        left = capture_processes()
        if left:
            raise RuntimeError(f'USBPcapCMD still running after stop: {[p for p, _ in left]} (owner action)')

    def __exit__(self, *exc):
        time.sleep(1.5)
        self._stop()
