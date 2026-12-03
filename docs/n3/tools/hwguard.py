"""Fork-local hardware guard for running upstream tests/gates on a PC with real DJI goggles attached.

Defence in depth for B002 (docs/n3/). Upstream tests already use fakes, but this PC has a real DJI
Goggles N3 on USB and DJI's libusb0 driver bound to it. install() replaces, in this Python process:

  * winpnp.usb_nodes            -> the real read-only enumeration with DJI (VID 0x2CA3) nodes removed;
  * goggles_usb._libusb0_backend, _find_dji_dll, usb.core.find
                                -> stubs raising HardwareAccessBlocked (no real USB link can be built:
                                   every real libusb0/libusb1 device and every WinUSB path comes from
                                   these or from winpnp.interface_path below). The Libusb0Link and
                                   WinUsbLink classes are left real since B006: upstream 1.4.0 tests run
                                   them on fake devices, and they cannot reach hardware without the
                                   stubbed entry points;
  * goggles_usb.WinUsbLink.open (class level; a test that needs it sets its own on the instance),
    usb.backend.libusb0/libusb1/openusb.get_backend, win_usb_descriptors.dump (fork-local hub IOCTLs)
                                -> stubs (B007: no direct backend or device-path access either);
  * winpnp.bind_winusb, run_elevated, _post_wm_close, _terminate, interface_path
                                -> stubs (no driver change, elevation, window close or process kill);
  * socket.create_connection / socket.socket.connect to 192.168.60.0/24 and 169.254.0.0/16
                                -> refused (no traffic to the goggles' RNDIS link);
  * subprocess.Popen of adb / pnputil / devcon / USBPcapCMD
                                -> refused.

Tests that need a stubbed function monkeypatch it with their own fake, which replaces the stub for
that test. Every stub hit is counted, even when the caller swallows the exception (goggles_usb
catches broad exceptions in places); the pytest plugin fails the session if any hit occurred.

Limits (not covered; B007 review B007-G):
  * child Python processes started by tests or scripts (they do not inherit the stubs);
  * ctypes CreateFileW / DeviceIoControl / WinDLL('winusb') on device paths outside
    WinUsbLink.open (no such caller in upstream product code, scripts, mac or tests at review time);
  * private pyusb internals (usb.backend.*._LibUSB, _load_library, usb.core.Device built directly)
    and names captured before install() (e.g. `from usb.core import find` at import time);
  * win_usb_descriptors: only dump() is stubbed (_ioctl, _get_descriptor, main are not); running it
    as a script under this wrapper is refused below. It is a lead-only, owner-approved tool;
  * modules loaded by path under another name.
The real device is additionally protected by the product's own N3 refusal (device_profiles).

Use:
  pytest:   PYTHONPATH=docs/n3/tools python -m pytest -p hwguard tests
  a script: python docs/n3/tools/hwguard.py scripts/simulate_waiting.py [args]
  all gates: python docs/n3/tools/gates_guarded.py

Not product code. AGPL-3.0-or-later.
"""
from __future__ import annotations

import importlib
import ipaddress
import os
import runpy
import socket
import subprocess
import sys

# Guard the checkout being tested: HWGUARD_ROOT, else the current directory if it is a repo root
# (e.g. an agent worktree on another branch), else the checkout this file lives in (B005 finding).
_HERE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
ROOT = os.environ.get('HWGUARD_ROOT') or (
    os.getcwd() if os.path.isdir(os.path.join(os.getcwd(), 'orchestrator')) else _HERE_ROOT)
DJI_VID = 0x2CA3
BLOCKED = []          # names of the stubbed entry points
HITS = []             # (name, detail) of every blocked call
_NETS = [ipaddress.ip_network('192.168.60.0/24'), ipaddress.ip_network('169.254.0.0/16')]
_TOOLS = ('adb', 'pnputil', 'devcon', 'usbpcapcmd')


class HardwareAccessBlocked(RuntimeError):
    """A test or script reached a real-hardware entry point that its fakes did not replace."""


def _hit(name, detail=''):
    HITS.append((name, detail))
    raise HardwareAccessBlocked(f'hwguard: {name} would touch real hardware or system state {detail}'.strip())


def _stub(name):
    def blocked(*args, **kwargs):
        _hit(name)
    blocked.__name__ = 'blocked_' + name.replace('.', '_')
    return blocked


def _blocked_host(address):
    try:
        host = address[0] if isinstance(address, tuple) else address
        return any(ipaddress.ip_address(host) in n for n in _NETS)
    except (ValueError, TypeError, IndexError):
        return False


def _guard_network():
    real_cc = socket.create_connection
    real_connect = socket.socket.connect

    def create_connection(address, *a, **kw):
        if _blocked_host(address):
            _hit('socket.create_connection', str(address))
        return real_cc(address, *a, **kw)

    def connect(self, address):
        if _blocked_host(address):
            _hit('socket.socket.connect', str(address))
        return real_connect(self, address)
    socket.create_connection = create_connection
    socket.socket.connect = connect
    BLOCKED.append('sockets to 192.168.60.0/24 and 169.254.0.0/16')


def _guard_subprocess():
    real_init = subprocess.Popen.__init__

    def init(self, args, *a, **kw):
        first = args if isinstance(args, str) else (args[0] if args else '')
        name = os.path.basename(str(first)).lower()
        if name.endswith('.exe'):
            name = name[:-4]
        if name in _TOOLS:
            _hit('subprocess', name)
        return real_init(self, args, *a, **kw)
    subprocess.Popen.__init__ = init
    BLOCKED.append('subprocess: ' + '/'.join(_TOOLS))


def install():
    for sub in ('orchestrator', 'eyepiece-pc'):
        p = os.path.join(ROOT, sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    import goggles_usb
    import winpnp

    real_nodes = winpnp.usb_nodes

    def nodes_without_dji(present=True):
        return [n for n in real_nodes(present) if n.get('vid') != DJI_VID]
    winpnp.usb_nodes = nodes_without_dji
    BLOCKED.append('winpnp.usb_nodes (DJI nodes hidden)')

    for mod, names in ((goggles_usb, ('_libusb0_backend', '_find_dji_dll')),
                       (winpnp, ('bind_winusb', 'run_elevated', '_post_wm_close', '_terminate', 'interface_path'))):
        for name in names:
            if hasattr(mod, name):
                setattr(mod, name, _stub(f'{mod.__name__}.{name}'))
                BLOCKED.append(f'{mod.__name__}.{name}')
    try:
        import usb.core
        usb.core.find = _stub('usb.core.find')
        BLOCKED.append('usb.core.find')
    except ImportError:
        pass
    # B007 hardening (B006-G proposals): class-level open of the WinUSB link, direct pyusb backends,
    # and the fork-local hub-descriptor tool.
    if hasattr(goggles_usb, 'WinUsbLink') and hasattr(goggles_usb.WinUsbLink, 'open'):
        goggles_usb.WinUsbLink.open = _stub('goggles_usb.WinUsbLink.open')
        BLOCKED.append('goggles_usb.WinUsbLink.open')
    for backend in ('libusb0', 'libusb1', 'openusb'):
        try:
            mod = importlib.import_module('usb.backend.' + backend)
        except Exception:  # noqa: BLE001 - backend module missing or not loadable here
            continue
        mod.get_backend = _stub(f'usb.backend.{backend}.get_backend')
        BLOCKED.append(f'usb.backend.{backend}.get_backend')
    try:
        import win_usb_descriptors
        win_usb_descriptors.dump = _stub('win_usb_descriptors.dump')
        BLOCKED.append('win_usb_descriptors.dump')
    except Exception:  # noqa: BLE001 - not on the path, or not Windows
        pass
    _guard_network()
    _guard_subprocess()
    os.environ['SHRAMKO_HWGUARD'] = '1'
    return BLOCKED


def summary():
    return 'hwguard active: %d guards, %d blocked hit(s)%s' % (
        len(BLOCKED), len(HITS), (': ' + '; '.join(f'{n} {d}'.strip() for n, d in HITS)) if HITS else '')


# pytest plugin hooks (python -m pytest -p hwguard ...)
def pytest_configure(config):
    install()


def pytest_report_header(config):
    return 'hwguard: ' + ', '.join(BLOCKED)


def pytest_sessionfinish(session, exitstatus):
    print('\n' + summary(), flush=True)
    if HITS and session.exitstatus == 0:
        session.exitstatus = 3          # a real-hardware entry point was reached: fail the run


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('usage: hwguard.py SCRIPT [args...]')
    if os.path.basename(sys.argv[1]).lower() == 'win_usb_descriptors.py':
        sys.exit('hwguard: refused: win_usb_descriptors.py reads hub descriptors directly; it is not '
                 'protected by this wrapper (lead-only, owner-approved tool)')
    install()
    print('hwguard: ' + ', '.join(BLOCKED), flush=True)
    script = sys.argv[1]
    sys.argv = sys.argv[1:]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    rc = 0
    try:
        runpy.run_path(script, run_name='__main__')
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    print(summary(), flush=True)
    sys.exit(rc or (3 if HITS else 0))
