"""Transports for n3diag. Only the simulated one exists in this skeleton.

DUML framing and CRCs come from the product's own orchestrator/duml.py (reused unchanged).
"""
from __future__ import annotations

import os
import sys
import time

_ORCH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'orchestrator'))
if _ORCH not in sys.path:
    sys.path.insert(0, _ORCH)
import duml  # noqa: E402

PC = 10 | (1 << 5)            # 0x2A, the host address DJI Assistant and duml.enable_plan() use


def addr(dev_type, index):
    return dev_type | (index << 5)


def build(dst, cmd_set, cmd_id, payload=b'', seq=0x3000, attr=0x40, src=PC):
    body = bytes([src, dst, seq & 0xFF, (seq >> 8) & 0xFF, attr, cmd_set, cmd_id]) + bytes(payload)
    return duml.frame(body)


def parse(frame):
    """dict for exactly one DUML v1 frame, or None when length/header CRC/CRC16 is wrong."""
    if len(frame) < 13 or frame[0] != 0x55:
        return None
    n = frame[1] | ((frame[2] & 0x03) << 8)
    if n != len(frame) or duml.crc8(frame[:3]) != frame[3]:
        return None
    if duml.crc16(frame[:-2]) != (frame[-2] | (frame[-1] << 8)):
        return None
    return dict(src=frame[4], dst=frame[5], seq=frame[6] | (frame[7] << 8), attr=frame[8],
                cmd_set=frame[9], cmd_id=frame[10], payload=frame[11:-2])


class FrameStream:
    """Reassembles DUML frames from arbitrary read chunks (several or partial frames per read).

    .dropped counts bytes skipped while resynchronising, so loss is never silent."""

    def __init__(self):
        self.buf = bytearray()
        self.dropped = 0

    def feed(self, data):
        self.buf.extend(data)
        out = []
        while True:
            i = self.buf.find(b'\x55')
            if i < 0:
                self.dropped += len(self.buf)
                self.buf.clear()
                return out
            if i:
                self.dropped += i
                del self.buf[:i]
            if len(self.buf) < 4:
                return out
            n = self.buf[1] | ((self.buf[2] & 0x03) << 8)
            if n < 13 or duml.crc8(bytes(self.buf[:3])) != self.buf[3]:
                self.dropped += 1
                del self.buf[:1]
                continue
            if len(self.buf) < n:
                return out
            fr = bytes(self.buf[:n])
            del self.buf[:n]
            if parse(fr) is None:
                self.dropped += n
                continue
            out.append(fr)


class TransportTimeout(TimeoutError):
    pass


class MockTransport:
    """Simulated N3 control interface (MI_04). Replies come from a script keyed by (cmd_set, cmd_id).

    script values: list of payloads (one reply frame each, sent back from the request's dst to its
    src with attr 0xC0 and the request's seq), a callable(request_payload) returning such a list,
    or None for "no reply" (timeouts). unsolicited: frames injected before every reply (e.g. the
    1 Hz 00/82 status push). chunk: split replies into reads of this many bytes. Every written frame
    is kept in .sent so tests can prove what would have gone to a device.
    """

    def __init__(self, script, latency_s=0.0, unsolicited=(), chunk=0):
        self.script = dict(script)
        self.latency_s = latency_s
        self.unsolicited = list(unsolicited)
        self.chunk = chunk
        self.sent = []
        self._pending = bytearray()
        self.opened = False

    def open(self):
        self.opened = True

    def close(self):
        self.opened = False

    def write(self, frame):
        if not self.opened:
            raise RuntimeError('mock transport not open')
        req = parse(frame)
        if req is None:
            raise ValueError('malformed DUML frame')
        self.sent.append(frame)
        replies = self.script.get((req['cmd_set'], req['cmd_id']))
        if callable(replies):
            replies = replies(req['payload'])
        for fr in self.unsolicited:
            self._pending.extend(fr)
        for payload in replies or []:
            body = bytes([req['dst'], req['src'], req['seq'] & 0xFF, req['seq'] >> 8, 0xC0,
                          req['cmd_set'], req['cmd_id']]) + bytes(payload)
            self._pending.extend(duml.frame(body))

    def read(self, timeout_s):
        """Bytes available within timeout_s (possibly part of a frame), or TransportTimeout."""
        if self.latency_s:
            time.sleep(min(self.latency_s, timeout_s))
            if self.latency_s > timeout_s:
                raise TransportTimeout(f'no reply within {timeout_s:.3f} s')
        if not self._pending:
            time.sleep(timeout_s)
            raise TransportTimeout(f'no reply within {timeout_s:.3f} s')
        n = self.chunk or len(self._pending)
        out = bytes(self._pending[:n])
        del self._pending[:n]
        return out


SIMULATED_TYPES = (MockTransport,)


def is_simulated(transport):
    """Only an exact MockTransport is simulated; subclasses and anything else count as real."""
    return type(transport) in SIMULATED_TYPES


class RealTransportUnavailable(RuntimeError):
    pass


def real_transport(*_args, **_kwargs):
    """Placeholder. A future, separately approved work order may implement it over
    goggles_usb.Libusb0Link on MI_04 only (endpoints 0x04/0x85; no set_configuration, reset or
    clear_halt). This skeleton never opens a device."""
    raise RealTransportUnavailable('n3diag skeleton: real USB transport is not implemented')
