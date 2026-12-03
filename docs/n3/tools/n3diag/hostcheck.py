"""Host-side, read-only state checks for a hardware session (Windows): PnP, descriptors, events,
RNDIS, processes, lock. Nothing here sends anything to the goggles except the standard chapter-9
GET_DESCRIPTOR requests issued through the parent hub by win_usb_descriptors.dump().
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys

TOOLS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ROOT = os.path.abspath(os.path.join(TOOLS, '..', '..', '..'))
for p in (TOOLS, os.path.join(ROOT, 'orchestrator')):
    if p not in sys.path:
        sys.path.insert(0, p)

EXPECTED_DESCRIPTOR_SHA256 = '467f73edfc4665762ab3c3633aff7cd25a03483d3ae7d340e4a51098147f9ee0'
LOCK = os.path.join(ROOT, 'work', 'n3', '.goggles-lock')
BLOCKING_PROCESSES = ('dji', 'shramkogoggleslink')     # name prefixes (lower case)


def _ps(script):
    out = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', script],
                         capture_output=True, text=True, timeout=60)
    return out.stdout.strip()


def norm_name(bus_name):
    """'Goggles_N3 -SERIAL' -> 'goggles_n3' (Windows reports a space before '-')."""
    return (bus_name or '').split('-')[0].strip().lower()


def dji_device():
    """The single DJI 2CA3:0020 device from PnP (read-only), or raise with the reason."""
    import winpnp
    devs = winpnp.dji_devices()
    if len(devs) != 1:
        raise RuntimeError(f'expected exactly one DJI device on USB, found {len(devs)}')
    return devs[0]


def descriptor_sha256(instance_id):
    import hashlib

    import win_usb_descriptors as wud
    rec = wud.dump(instance_id)
    raw = bytes.fromhex(rec['device_descriptor']['raw_hex']) + bytes.fromhex(rec['configuration_descriptor_hex'])
    return hashlib.sha256(raw).hexdigest(), rec['connection']['speed']


def blocking_processes():
    out = _ps('Get-Process | Select-Object -ExpandProperty ProcessName')
    return sorted({n for n in out.splitlines() if n.strip().lower().startswith(BLOCKING_PROCESSES)})


def pnp_event_count():
    return int(_ps("(Get-WinEvent -LogName 'Microsoft-Windows-Kernel-PnP/Configuration' -MaxEvents 5000 "
                   "-ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'VID_2CA3' }).Count") or 0)


def rndis_state():
    raw = _ps("$a = Get-NetAdapter -IncludeHidden | Where-Object { $_.PnPDeviceID -match 'VID_2CA3' }; "
              "if ($a) { $s = Get-NetAdapterStatistics -Name $a.Name; "
              "[pscustomobject]@{Status=[string]$a.Status; SentUnicast=$s.SentUnicastPackets; "
              "RecvUnicast=$s.ReceivedUnicastPackets} | ConvertTo-Json -Compress }")
    return json.loads(raw) if raw else None


def snapshot():
    """Read-only state of the host and the goggles' USB presentation."""
    dev = dji_device()
    nodes = sorted((n['mi'] if n['mi'] is not None else -1, n['service'] or '', n['problem']) for n in dev['nodes'])
    sha, speed = descriptor_sha256(dev['instance_id'])
    return {
        'utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
        'device_name': norm_name(dev['bus_name']), 'verdict': dev['verdict'], 'code': dev['code'],
        'mode': __import__('winpnp').mode(dev['nodes']), 'nodes': nodes,
        'descriptor_sha256': sha, 'speed': speed, 'pnp_events_vid2ca3': pnp_event_count(),
        'rndis': rndis_state(), 'blocking_processes': blocking_processes(),
        'instance_id_hash': __import__('hashlib').sha256(dev['instance_id'].encode()).hexdigest()[:16],
    }


def diff(before, after):
    keys = ('device_name', 'verdict', 'code', 'mode', 'nodes', 'descriptor_sha256', 'speed', 'pnp_events_vid2ca3',
            'blocking_processes', 'instance_id_hash', 'usbpcap_address')
    out = {k: (before.get(k), after.get(k)) for k in keys if before.get(k) != after.get(k)}
    rb, ra = before.get('rndis') or {}, after.get('rndis') or {}
    if rb.get('Status') != ra.get('Status'):
        out['rndis_status'] = (rb.get('Status'), ra.get('Status'))
    return out


class Lock:
    """Exclusive hardware lock (fork-local equivalent of upstream rule 7's lock file)."""

    def __init__(self, holder, path=LOCK):
        self.path, self.holder, self.fd = path, holder, None

    def __enter__(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise RuntimeError(f'hardware lock held: {open(self.path, encoding="utf-8").read().strip()}') from None
        os.write(self.fd, f'{self.holder} {dt.datetime.now(dt.timezone.utc).isoformat()}'.encode())
        return self

    def __exit__(self, *exc):
        os.close(self.fd)
        os.remove(self.path)
