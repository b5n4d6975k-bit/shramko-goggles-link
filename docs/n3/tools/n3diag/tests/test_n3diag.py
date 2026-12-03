"""Tests for the fork-local n3diag skeleton. Mock devices only; no USB is opened.

Run: python -X utf8 -m pytest -q docs/n3/tools/n3diag/tests
"""
import datetime as dt
import json
import os
import sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..')))

from n3diag import auth, mockdev  # noqa: E402
from n3diag.log import JsonLog, redact  # noqa: E402
from n3diag.runner import (DiagTest, Step, frames_of, frames_sha256, manifest_test, report,  # noqa: E402
                           run, version_test)
from n3diag.transport import FrameStream, MockTransport, addr, build, parse  # noqa: E402

EVIDENCE = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'evidence', 'b001a-assistant-discovery-summary.json'))
NOW = dt.datetime(2026, 12, 3, 18, 0, tzinfo=dt.timezone.utc)


class FakeReal:
    def open(self):
        raise AssertionError('a real transport must never be opened by the skeleton')


def approval(test, **over):
    base = dict(test_id=test.test_id, level=test.level.name, work_order='B00X', approval_id='A1',
                frames_sha256=frames_sha256(test), device_fingerprint='fp', firmware='01.00.0900',
                issued_utc=(NOW - dt.timedelta(minutes=5)).isoformat(),
                expires_utc=(NOW + dt.timedelta(minutes=55)).isoformat())
    base.update(over)
    return base


def check(test, appr, **kw):
    args = dict(real_device=True, has_send_steps=True, frames_sha256=frames_sha256(test),
                observed_fingerprint='fp', observed_firmware='01.00.0900', approval=appr,
                allow_active=True, env={auth.ENV_VAR: test.test_id}, now=NOW)
    args.update(kw)
    return auth.check(test.test_id, test.level, **args)


# --- simulated runs -------------------------------------------------------------------------

def test_version_stage_passes_and_ignores_the_status_push():
    res = run(version_test(), mockdev.n3())
    assert res.status == 'PASS' and res.unsolicited >= 1


def test_manifest_stage_verifies_model_and_firmware():
    res = run(manifest_test(), mockdev.n3())
    assert res.status == 'PASS', res.detail
    assert (res.model, res.firmware) == ('zv300', '01.00.0900')


def test_manifest_survives_partial_reads():
    res = run(manifest_test(), mockdev.n3(chunk=7))
    assert res.status == 'PASS', res.detail
    assert res.dropped_bytes == 0


def test_only_observed_read_only_kinds_are_sent():
    dev = mockdev.n3()
    run(version_test(), dev)
    run(manifest_test(), dev)
    kinds = {(parse(f)['cmd_set'], parse(f)['cmd_id']) for f in dev.sent}
    assert kinds == {(0x00, 0x01), (0x00, 0x4F)}          # never 00/4a (clock), 07/64, 0b/xx, 03/xx


def test_frames_match_the_requests_dji_assistant_sent():
    ev = json.load(open(EVIDENCE, encoding='utf-8'))
    cap = next(c for c in ev['captures'] if c.get('request_payloads_hex'))
    reqs = cap['request_payloads_hex']
    kinds = {(r['dir'], r['dst'], r['cmd_set/cmd_id']): r['attr'] for r in cap['message_kinds']}
    v = parse(frames_of(version_test())[0])
    assert (v['src'], v['dst'], v['attr'], v['payload'].hex()) == (addr(10, 1), addr(31, 0), 0x40, '')
    assert kinds[('OUT', '31/0', '00/01')] == '0x40' and reqs['00/01 -> 31/0'] == ['']
    mf = [parse(f) for f in frames_of(manifest_test())]
    assert all((p['src'], p['dst'], p['attr']) == (addr(10, 1), addr(28, 5), 0x40) for p in mf)
    assert [p['payload'].hex() for p in mf[:3]] == reqs['00/4f -> 28/5']
    assert kinds[('OUT', '28/5', '00/4f')] == '0x40'


def test_unknown_firmware_and_wrong_model_fail():
    assert run(manifest_test(), mockdev.n3(firmware='01.00.1300')).status == 'FAIL'
    assert run(manifest_test(), mockdev.n3(model='zv902')).status == 'FAIL'


def test_silent_device_times_out():
    res = run(manifest_test(), mockdev.n3(silent=[(0x00, 0x4F)]))
    assert res.status == 'TIMEOUT'


def test_overall_deadline_is_enforced():
    t = DiagTest('t.deadline', auth.Level.ACTIVE_READONLY, [Step('v', addr(31, 0), 0, 1)] * 50, deadline_s=0.05)
    assert run(t, mockdev.n3(latency_s=0.02)).status == 'TIMEOUT'


# --- authorization boundary ------------------------------------------------------------------

def test_sending_test_must_be_active_even_on_the_mock():
    t = DiagTest('t.mocklabel', auth.Level.MOCK, [Step('v', addr(31, 0), 0, 1)])
    res = run(t, mockdev.n3())
    assert res.status == 'REFUSED' and 'must be ACTIVE' in res.detail


def test_subclass_of_mock_counts_as_real_and_is_refused():
    class Sneaky(MockTransport):
        pass
    res = run(version_test(), Sneaky({}))
    assert res.status == 'REFUSED' and 'disabled' in res.detail


def test_real_device_refused_even_with_everything_set():
    t = version_test()
    res = run(t, FakeReal(), observed_fingerprint='fp', observed_firmware='01.00.0900',
              approval=approval(t), allow_active=True, env={auth.ENV_VAR: t.test_id})
    assert res.status == 'REFUSED' and 'disabled in this n3diag build' in res.detail


@pytest.mark.parametrize('over,needle', [
    (dict(test_id='other'), 'another test'),
    (dict(frames_sha256='0' * 64), 'exact frames'),
    (dict(firmware='01.00.1000'), 'firmware differs'),
    (dict(device_fingerprint='x'), 'fingerprint differs'),
    (dict(expires_utc='2026-12-03T17:00:00+00:00'), 'expired'),
    (dict(expires_utc='2026-12-03T23:00:00+00:00'), 'longer than 2 h'),
    (dict(expires_utc='2026-12-03T18:30:00'), 'without time zone'),
    (dict(work_order=''), 'no work order'),
])
def test_approval_record_mismatches_are_named(monkeypatch, over, needle):
    monkeypatch.setattr(auth, 'REAL_HARDWARE_ENABLED', True)
    t = version_test()
    with pytest.raises(auth.NotAuthorized, match=needle):
        check(t, approval(t, **over))


def test_valid_approval_passes_only_when_hardware_flag_on(monkeypatch):
    t = version_test()
    with pytest.raises(auth.NotAuthorized):
        check(t, approval(t))
    monkeypatch.setattr(auth, 'REAL_HARDWARE_ENABLED', True)
    assert check(t, approval(t)) is None


def test_used_approval_and_missing_observations_are_refused(monkeypatch):
    monkeypatch.setattr(auth, 'REAL_HARDWARE_ENABLED', True)
    t = version_test()
    with pytest.raises(auth.NotAuthorized, match='already used'):
        check(t, approval(t), used_ids=['A1'])
    with pytest.raises(auth.NotAuthorized, match='no device fingerprint observed'):
        check(t, approval(t, device_fingerprint=None), observed_fingerprint=None)
    with pytest.raises(auth.NotAuthorized, match='no firmware observed'):
        check(t, approval(t, firmware=None), observed_firmware=None)


def test_flag_and_env_are_both_required(monkeypatch):
    monkeypatch.setattr(auth, 'REAL_HARDWARE_ENABLED', True)
    t = version_test()
    with pytest.raises(auth.NotAuthorized, match='--i-have-owner-approval'):
        check(t, approval(t), allow_active=False)
    with pytest.raises(auth.NotAuthorized, match=auth.ENV_VAR):
        check(t, approval(t), env={})


# --- helpers ---------------------------------------------------------------------------------

def test_log_redacts_serials_macs_and_guids(tmp_path):
    log = JsonLog(str(tmp_path / 'e.jsonl'))
    rec = log.event('x', text='Goggles_N3 -ABCDEF123456 at aa:bb:cc:dd:ee:ff id_ABCDEF123456 '
                              '{0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0}', model='ZV300_E3T')
    assert rec['text'].count('<serial>') == 2 and '<mac>' in rec['text'] and '<guid>' in rec['text']
    assert rec['model'] == 'ZV300_E3T'
    assert (tmp_path / 'e.jsonl').read_text(encoding='utf-8').count('"event": "x"') == 1
    assert redact(['01.00.0900']) == ['01.00.0900']


def test_frame_stream_handles_split_merged_and_garbage():
    a, b = build(addr(28, 5), 0, 0x4F, b'\x01'), build(addr(31, 0), 0, 1)
    s = FrameStream()
    out = s.feed(b'\x00\x01' + a[:5]) + s.feed(a[5:] + b + b'\x55')
    assert out == [a, b] and s.dropped == 2 and bytes(s.buf) == b'\x55'


def test_frames_round_trip_with_product_crc():
    f = build(addr(28, 5), 0x00, 0x4F, b'\x01\x00\x00')
    p = parse(f)
    assert (p['dst'], p['cmd_set'], p['cmd_id'], p['payload']) == (addr(28, 5), 0, 0x4F, b'\x01\x00\x00')
    assert parse(f[:-1] + bytes([f[-1] ^ 1])) is None


def test_report_summary(tmp_path):
    res = run(manifest_test(), mockdev.n3())
    doc = report([res], str(tmp_path / 'r.json'))
    assert doc['summary']['PASS'] == 1 and (tmp_path / 'r.json').exists()
