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


class Capture:
    def __init__(self, path, address, control=CONTROL):
        self.path, self.address, self.control, self.proc = path, address, control, None

    def __enter__(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.proc = subprocess.Popen([USBPCAPCMD, '-d', self.control, '--devices', str(self.address),
                                      '--inject-descriptors', '-s', '65535', '-b', '8388608', '-o', self.path],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # wait until the pcap header and the injected descriptors are on disk (B003-T6 F3)
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f'USBPcapCMD exited early with {self.proc.returncode}')
            if os.path.exists(self.path) and os.path.getsize(self.path) > 24 + 200:
                time.sleep(0.5)
                return self
            time.sleep(0.2)
        self.proc.kill()
        raise RuntimeError('capture file did not become ready within 10 s')

    def __exit__(self, *exc):
        time.sleep(1.5)
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
