"""Real DUML transport over DJI's libusb0_device driver (fork-local, B003).

Uses the product's own goggles_usb libusb0 plumbing (_libusb0_backend, _libusb0_links,
Libusb0Link) but NOT goggles_usb.Goggles.open(), which correctly refuses the N3. Bypassing that
refusal is the documented upstream rule-2 deviation and needs the owner's explicit approval.

Limits enforced here:
  * only the MI_04 node with exactly endpoints 0x04 (OUT) / 0x85 (IN);
  * only frames listed in `allowed_frames` (exact bytes) can be written; anything else raises;
  * no set_configuration, reset or clear_halt; interface released and resources disposed on close;
  * no retries: one write per frame, reads bounded by the caller's timeout.
"""
from __future__ import annotations

import os
import sys

_ORCH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'orchestrator'))
if _ORCH not in sys.path:
    sys.path.insert(0, _ORCH)

DLL = os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', 'libusb0_device.dll')
EP_OUT, EP_IN, IFACE = 0x04, 0x85, 4
EXPECTED_NODES = 5


class NotAllowed(PermissionError):
    pass


def _norm(name):
    return (name or '').split('-')[0].strip().lower()


class Libusb0RealTransport:
    """One claimed MI_04 link on the N3. Not a MockTransport, so n3diag treats it as real."""

    def __init__(self, bus_name, allowed_frames, dll=DLL):
        self.bus_name = bus_name                  # PnP bus name, e.g. 'Goggles_N3 -<serial>'
        self.allowed = [bytes(f) for f in allowed_frames]
        self.dll = dll
        self.link = None
        self.sent = []

    def open(self):
        import goggles_usb
        if not os.path.isfile(self.dll):
            raise RuntimeError(f'{self.dll} not found')
        # bus_name='' and strict=False: no string-descriptor reads on the other DJI nodes; the caller has
        # already verified from PnP that exactly one DJI 2CA3:0020 device (the N3) is present.
        links, summary, adb, n, layout = goggles_usb._libusb0_links(self.dll, {(EP_OUT, EP_IN)}, bus_name='',
                                                                    strict=False)
        links = [lk for lk in links if lk.iface == IFACE and (lk.ep_out, lk.ep_in) == (EP_OUT, EP_IN)]
        if adb or len(links) != 1:
            raise RuntimeError(f'expected exactly one MI_04 link (0x04/0x85), got {len(links)}; adb={adb}; '
                               f'nodes={n}; layout={layout}')
        # B003 Stage 1 attempt 1 showed that on DJI's libusb0_device each interface is its own node whose
        # iProduct index points at the INTERFACE string ('BULK Interface', index 12), so the device name
        # cannot be checked here. Identity comes from PnP instead (caller: exactly one DJI 2CA3:0020
        # device, named Goggles_N3, descriptor fingerprint, re-checked just before open). Here we require
        # the N3's exact libusb0 picture: five DJI nodes (MI_03..MI_07) and one 0x04/0x85 link on iface 4.
        if n != EXPECTED_NODES:
            raise RuntimeError(f'expected {EXPECTED_NODES} DJI libusb0 nodes (MI_03..MI_07), found {n}')
        self.link = links[0]
        self.link.open()                          # claim_interface(4); UsbBusy if another program holds it

    def write(self, frame):
        frame = bytes(frame)
        if frame not in self.allowed:
            raise NotAllowed('frame not in the approved allow-list: ' + frame.hex())
        self.allowed.remove(frame)                # each approved frame can be sent once
        self.sent.append(frame)
        self.link.write(frame, timeout_ms=500)

    def read(self, timeout_s):
        return self.link.read(65536, timeout_ms=max(1, int(timeout_s * 1000)))   # b'' on timeout

    def close(self):
        if self.link is None:
            return
        try:
            self.link.close()                     # release_interface
        finally:
            try:
                import usb.util
                usb.util.dispose_resources(self.link.dev)
            except Exception:  # noqa: BLE001 - closing must not raise over a test result
                pass
            self.link = None
