"""Test definitions, authorization, reply matching, model/firmware verification and reporting.

Before any transport is opened, run() checks the authorization boundary (auth.check) with the
device-side fingerprint and the owner-confirmed firmware passed in by the caller. After the
exchange it verifies model and firmware from the replies against the allow-list. Replies are
reassembled from the byte stream and matched on sequence number, source address and the reply
bit; unsolicited frames (e.g. the 1 Hz 00/82 status push) are counted and ignored.
"""
from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import json
import os
import sys
import time

from . import auth
from .log import JsonLog
from . import manifest as manifest_mod
from .transport import FrameStream, TransportTimeout, addr, build, is_simulated, parse

EXPECTED_MODEL = 'zv300'
FIRMWARE_ALLOW = {'01.00.0900'}          # the owner's verified firmware (B001-A capture)


@dataclasses.dataclass
class Step:
    name: str
    dst: int
    cmd_set: int
    cmd_id: int
    payload: bytes = b''
    attr: int = 0x40                     # pinned: same attr DJI Assistant used for these requests
    replies: int = 1
    timeout_s: float = 0.3


@dataclasses.dataclass
class DiagTest:
    test_id: str
    level: auth.Level
    steps: list
    deadline_s: float = 5.0
    description: str = ''
    verify_identity: bool = False
    seq_base: int = 0x2710               # seq of the first frame (Assistant-identical per test)
    # reply_check(i, reply_frame, state) -> 'continue' | 'done'; raising ValueError aborts the run
    # immediately (no further frames are sent). B004-F: validate manifest chunks before going on.
    reply_check: object = None


def frames_of(test):
    """The exact frames the test sends, in order (seq numbers included)."""
    return [build(s.dst, s.cmd_set, s.cmd_id, s.payload, seq=test.seq_base + i, attr=s.attr)
            for i, s in enumerate(test.steps)]


def frames_sha256(test):
    h = hashlib.sha256()
    for f in frames_of(test):
        h.update(f)
    return h.hexdigest()


# Read-only identification, split into two separately approvable stages (B002 safety review).
# Both are requests DJI Assistant 2 sends on every connect (B001-A capture); 00/4a (clock),
# 00/51, 00/32, 00/ff, 07/64, 0b/xx and 03/xx are deliberately absent.
def version_test():
    return DiagTest('n3.version', auth.Level.ACTIVE_READONLY,
                    [Step('version 00/01', addr(31, 0), 0x00, 0x01)], deadline_s=2.0,
                    description='00/01 version query to 31/0, as DJI Assistant sends it first')


def manifest_test(chunks=14):
    steps = [Step(f'manifest 00/4f #{i}', addr(28, 5), 0x00, 0x4F,
                  bytes([0x01, 0x00, i, 0x00, 0x00, 0xE8, 0x03, 0x00, 0x00])) for i in range(chunks)]
    # seq 0x2714.. as DJI Assistant (its 00/4f requests follow 00/01, 00/51, 00/32 x2)
    return DiagTest('n3.manifest', auth.Level.ACTIVE_READONLY, steps, deadline_s=8.0,
                    description='chunked firmware manifest 00/4f from 28/5', verify_identity=True,
                    seq_base=0x2714, reply_check=_manifest_chunk_check)


def _manifest_chunk_check(i, frame, state):
    """Header must be valid and 'remaining' must count down; stop sending once the document is complete."""
    length, remaining = manifest_mod.check_chunk(frame, state.get('remaining'))
    state['remaining'] = remaining
    return 'done' if remaining == 0 else 'continue'


@dataclasses.dataclass
class Result:
    test_id: str
    status: str                          # PASS, FAIL, REFUSED, TIMEOUT, ERROR
    detail: str = ''
    model: str = None
    firmware: str = None
    unsolicited: int = 0
    dropped_bytes: int = 0
    steps: list = dataclasses.field(default_factory=list)
    modules: dict = dataclasses.field(default_factory=dict)


def _is_reply_to(p, step, seq):
    return (p is not None and p['seq'] == seq and p['src'] == step.dst and bool(p['attr'] & 0x80)
            and (p['cmd_set'], p['cmd_id']) == (step.cmd_set, step.cmd_id))


def run(test, transport, log=None, *, observed_fingerprint=None, observed_firmware=None,
        approval=None, allow_active=False, used_ids=(), env=None, on_authorized=None):
    """on_authorized(): called once after authorization and BEFORE the transport is opened (used to
    burn a single-use approval on attempt, and for last-moment host re-checks; raising there aborts)."""
    log = log or JsonLog()
    simulated = is_simulated(transport)
    log.event('test_start', test=test.test_id, level=test.level.name, simulated=simulated)
    try:
        auth.check(test.test_id, test.level, real_device=not simulated, has_send_steps=bool(test.steps),
                   frames_sha256=frames_sha256(test), observed_fingerprint=observed_fingerprint,
                   observed_firmware=observed_firmware, approval=approval, allow_active=allow_active,
                   used_ids=used_ids, env=env)
    except auth.NotAuthorized as e:
        log.event('refused', test=test.test_id, reason=str(e))
        return Result(test.test_id, 'REFUSED', str(e))
    res = Result(test.test_id, 'PASS')
    stream = FrameStream()
    replies = {}
    check_state = {}
    try:
        if on_authorized is not None:
            on_authorized()
    except Exception as e:  # noqa: BLE001 - a failed last-moment check aborts before opening
        log.event('aborted_before_open', detail=repr(e))
        return Result(test.test_id, 'REFUSED', f'aborted before opening: {e}')
    t_end = None
    try:
        transport.open()
        t_end = time.monotonic() + test.deadline_s    # deadline starts after opening (B003-T6 F1)
        for i, (step, frame) in enumerate(zip(test.steps, frames_of(test))):
            seq = test.seq_base + i
            if time.monotonic() > t_end:
                res.status, res.detail = 'TIMEOUT', f'overall deadline {test.deadline_s} s'
                break
            transport.write(frame)
            log.event('sent', step=step.name, kind=f'{step.cmd_set:02x}/{step.cmd_id:02x}', length=len(frame))
            got = 0
            step_end = min(t_end, time.monotonic() + step.timeout_s)
            while got < step.replies:
                remaining = step_end - time.monotonic()
                if remaining <= 0:
                    raise TransportTimeout(f'{step.name}: no reply within {step.timeout_s} s')
                data = transport.read(remaining)
                if not data:
                    continue                 # an empty read is "nothing yet", never a reply
                for fr in stream.feed(data):
                    p = parse(fr)
                    if _is_reply_to(p, step, seq):
                        got += 1
                        replies.setdefault(i, fr)
                    else:
                        res.unsolicited += 1
            res.steps.append({'step': step.name, 'replies': got})
            log.event('reply', step=step.name, frames=got)
            if test.reply_check is not None:
                try:
                    verdict = test.reply_check(i, replies[i], check_state)
                except ValueError as e:
                    res.status, res.detail = 'FAIL', f'{step.name}: reply check failed: {e}; no further frames sent'
                    log.event('reply_check_failed', step=step.name, detail=str(e))
                    break
                if verdict == 'done':
                    log.event('complete', step=step.name)
                    break
    except TransportTimeout as e:
        res.status, res.detail = 'TIMEOUT', str(e)
        log.event('timeout', detail=str(e))
    except Exception as e:  # noqa: BLE001 - reported, never swallowed silently
        res.status, res.detail = 'ERROR', repr(e)
        log.event('error', detail=repr(e))
    finally:
        transport.close()
    res.dropped_bytes = stream.dropped
    if res.status == 'PASS' and test.verify_identity:
        res.model, res.firmware, res.modules = manifest_mod.parse(manifest_mod.assemble(replies))
        res.status, res.detail = verify_identity(res.model, res.firmware)
    log.event('test_end', test=test.test_id, status=res.status, detail=res.detail, model=res.model,
              firmware=res.firmware, unsolicited=res.unsolicited, dropped_bytes=res.dropped_bytes)
    return res


def verify_identity(model, firmware):
    if model != EXPECTED_MODEL:
        return 'FAIL', f'model {model!r} is not {EXPECTED_MODEL!r}'
    if firmware not in FIRMWARE_ALLOW:
        return 'FAIL', f'firmware {firmware!r} not in allow-list {sorted(FIRMWARE_ALLOW)}'
    return 'PASS', 'model and firmware verified'


def report(results, path=None):
    doc = {'tool': 'n3diag', 'utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
           'python': sys.version.split()[0], 'results': [dataclasses.asdict(r) for r in results],
           'summary': {s: sum(r.status == s for r in results)
                       for s in ('PASS', 'FAIL', 'REFUSED', 'TIMEOUT', 'ERROR')}}
    if path:
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(doc, fh, indent=1)
    return doc
