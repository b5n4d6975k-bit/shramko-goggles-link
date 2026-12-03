"""A synthetic N3 for n3diag: reply shapes follow the B001-A capture, contents are made up.

No captured bytes are reused. Like the real reply, the manifest starts with a binary container
(here a synthetic 'IM*H'-tagged blob) before the </dji> text, is served in 256-byte chunks with the
observed 9-byte chunk header (status, length, remaining bytes), and the goggles push an unsolicited 00/82 status
frame. There is no serial number anywhere.
"""
from __future__ import annotations

from .transport import MockTransport, addr, build

CHUNK = 256


def manifest(model='zv300', firmware='01.00.0900'):
    binary = b'IM*H' + bytes(range(256)) * 2          # synthetic container stand-in
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<dji>\n    <device id="%s">\n'
           '        <firmware formal="%s">\n            <release version="%s">\n'
           '                <module id="2805" version="10.00.59.41" name="ZV300_E3T">synthetic</module>\n'
           '            </release>\n        </firmware>\n    </device>\n</dji>\n'
           % (model, firmware, firmware)).encode()
    return binary + xml


def status_push():
    """Unsolicited 00/82 from 28/5 to the PC, as observed every second (synthetic body)."""
    return build(addr(10, 1), 0x00, 0x82, b'ZV300'.ljust(64, b'\x00'), seq=0x0B53, attr=0x40, src=addr(28, 5))


def n3(model='zv300', firmware='01.00.0900', silent=(), latency_s=0.0, push=True, chunk=0):
    """MockTransport behaving like the N3 for the identification tests."""
    doc = manifest(model, firmware)
    chunks = [doc[i:i + CHUNK] for i in range(0, len(doc), CHUNK)]

    def manifest_reply(req):
        i = req[2] if len(req) > 2 else 0
        part = chunks[i] if i < len(chunks) else b''
        remaining = sum(len(c) for c in chunks[i + 1:]) if i < len(chunks) else 0
        # real layout (B004-F): 00 | len u16 LE | 00 00 | remaining u32 LE
        return [bytes([0]) + len(part).to_bytes(2, 'little') + bytes(2) + remaining.to_bytes(4, 'little') + part]

    script = {
        (0x00, 0x01): [b'\x00\x12' + ('%s gl Ver.A' % model).encode().ljust(29, b'\x00')],
        (0x00, 0x4F): manifest_reply,
    }
    for kind in silent:
        script[kind] = None
    return MockTransport(script, latency_s=latency_s, unsolicited=[status_push()] if push else (), chunk=chunk)
