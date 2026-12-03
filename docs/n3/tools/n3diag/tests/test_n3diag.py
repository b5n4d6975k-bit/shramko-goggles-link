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


def _now():
    return dt.datetime.now(dt.timezone.utc)


class FakeReal:
    def open(self):
        raise AssertionError('a real transport must never be opened by the skeleton')


def approval(test, **over):
    base = dict(test_id=test.test_id, level=test.level.name, work_order='B00X', approval_id='B003-T-001',
                frames_sha256=frames_sha256(test), device_fingerprint='fp', firmware='01.00.0900',
                issued_utc=(_now() - dt.timedelta(minutes=5)).isoformat(),
                expires_utc=(_now() + dt.timedelta(minutes=55)).isoformat())
    base.update(over)
    return base


def check(test, appr, **kw):
    args = dict(real_device=True, has_send_steps=True, frames_sha256=frames_sha256(test),
                observed_fingerprint='fp', observed_firmware='01.00.0900', approval=appr,
                allow_active=True, env={auth.ENV_VAR: test.test_id}, now=_now())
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
    assert res.status == 'REFUSED' and 'no approval record' in res.detail      # treated as real
    res = run(DiagTest('n3.not_enabled', auth.Level.ACTIVE_READONLY, [Step('v', addr(31, 0), 0, 1)]), Sneaky({}))
    assert res.status == 'REFUSED' and 'disabled' in res.detail


def test_real_device_refused_for_tests_not_enabled_even_with_everything_set():
    t = DiagTest('n3.not_enabled', auth.Level.ACTIVE_READONLY, [Step('v', addr(31, 0), 0, 1)])
    res = run(t, FakeReal(), observed_fingerprint='fp', observed_firmware='01.00.0900',
              approval=approval(t), allow_active=True, env={auth.ENV_VAR: t.test_id})
    assert res.status == 'REFUSED' and 'disabled in this n3diag build' in res.detail


def test_only_stage1_is_enabled_for_real_hardware():
    assert auth.ENABLED_REAL_TESTS == frozenset({'n3.version', 'n3.manifest'})
    assert auth.REAL_HARDWARE_ENABLED is False


def test_stage1_on_real_device_refused_without_approval_chain():
    t = version_test()
    res = run(t, FakeReal(), observed_fingerprint='fp', observed_firmware='01.00.0900')
    assert res.status == 'REFUSED'
    for needle in ('--i-have-owner-approval', auth.ENV_VAR, 'no approval record'):
        assert needle in res.detail


@pytest.mark.parametrize('over,needle', [
    (dict(test_id='other'), 'another test'),
    (dict(frames_sha256='0' * 64), 'exact frames'),
    (dict(firmware='01.00.1000'), 'firmware differs'),
    (dict(device_fingerprint='x'), 'fingerprint differs'),
    (dict(expires_utc=(_now() - dt.timedelta(hours=1)).isoformat()), 'expired'),
    (dict(expires_utc=(_now() + dt.timedelta(hours=3)).isoformat()), 'longer than 2 h'),
    (dict(expires_utc='2026-12-03T18:30:00'), 'without time zone'),
    (dict(work_order=''), 'no work order'),
])
def test_approval_record_mismatches_are_named(monkeypatch, over, needle):
    monkeypatch.setattr(auth, 'REAL_HARDWARE_ENABLED', True)
    t = version_test()
    with pytest.raises(auth.NotAuthorized, match=needle):
        check(t, approval(t, **over))


def test_valid_approval_passes_only_for_enabled_tests(monkeypatch):
    m = DiagTest('n3.not_enabled', auth.Level.ACTIVE_READONLY, [Step('v', addr(31, 0), 0, 1)])
    with pytest.raises(auth.NotAuthorized, match='disabled'):
        check(m, approval(m))
    v = version_test()
    assert check(v, approval(v)) is None   # Stage 1 with the complete approval chain


class FakeLink:
    def __init__(self, replies):
        self.iface, self.ep_out, self.ep_in, self.dev = 4, 0x04, 0x85, object()
        self.written, self.replies, self.opened = [], list(replies), False

    def open(self):
        self.opened = True

    def close(self):
        self.opened = False

    def write(self, data, timeout_ms=500):
        self.written.append(bytes(data))

    def read(self, length=65536, timeout_ms=300):
        return self.replies.pop(0) if self.replies else b''


def _real_transport(monkeypatch, replies, frames):
    import goggles_usb
    from n3diag import transport_real
    link = FakeLink(replies)
    monkeypatch.setattr(goggles_usb, '_libusb0_links', lambda dll, wanted, bus_name='', strict=False:
                        ([link], ['4 ff/43/01'], False, 5, 'dji'))
    monkeypatch.setattr(transport_real.os.path, 'isfile', lambda p: True)
    monkeypatch.setattr(goggles_usb, '_product_of', lambda dev: 'Goggles_N3 -SERIAL')
    return transport_real.Libusb0RealTransport('Goggles_N3 -X', frames), link


def test_real_transport_allow_list_blocks_anything_else(monkeypatch):
    from n3diag.transport_real import NotAllowed
    frames = frames_of(version_test())
    tr, link = _real_transport(monkeypatch, [], frames)
    tr.open()
    with pytest.raises(NotAllowed):
        tr.write(build(addr(28, 1), 0x00, 0x4A, b'\x01'))      # e.g. the clock request
    tr.write(frames[0])
    with pytest.raises(NotAllowed):
        tr.write(frames[0])                                   # each approved frame only once
    assert link.written == [frames[0]]
    tr.close()
    assert not link.opened


def test_stage1_end_to_end_over_fake_real_link(monkeypatch):
    t = version_test()
    frames = frames_of(t)
    reply = build(addr(10, 1), 0x00, 0x01, b'\x00\x12' + b'zv300 gl Ver.A'.ljust(29, b'\x00'),
                  seq=0x2710, attr=0xC0, src=addr(31, 0))
    push = mockdev.status_push()
    tr, link = _real_transport(monkeypatch, [b'', push[:10], push[10:] + reply[:7], reply[7:]], frames)
    res = run(t, tr, observed_fingerprint='fp', observed_firmware='01.00.0900', approval=approval(t),
              allow_active=True, env={auth.ENV_VAR: t.test_id})
    assert res.status == 'PASS', res.detail
    assert link.written == frames and res.unsolicited == 1 and not link.opened


def test_used_approval_and_missing_observations_are_refused(monkeypatch):
    monkeypatch.setattr(auth, 'REAL_HARDWARE_ENABLED', True)
    t = version_test()
    with pytest.raises(auth.NotAuthorized, match='already used'):
        check(t, approval(t), used_ids=['B003-T-001'])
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


def test_stage1_frame_is_the_reviewed_literal_and_assistant_identical():
    from n3diag import stage1
    assert frames_of(version_test()) == [stage1.STAGE1_FRAME]
    assert stage1.STAGE1_FRAME.hex() == '550d04332a1f1027400001c24a'      # DJI Assistant's S2/S3 frame


def test_open_failure_is_reported_and_closes(monkeypatch):
    class Boom(FakeReal):
        closed = False

        def open(self):
            raise RuntimeError('UsbBusy')

        def close(self):
            Boom.closed = True
    t = version_test()
    burned = []
    res = run(t, Boom(), observed_fingerprint='fp', observed_firmware='01.00.0900', approval=approval(t),
              allow_active=True, env={auth.ENV_VAR: t.test_id}, on_authorized=lambda: burned.append(1))
    assert res.status == 'ERROR' and 'UsbBusy' in res.detail and Boom.closed and burned == [1]


def test_failed_last_moment_check_aborts_before_open():
    t = version_test()

    def boom():
        raise RuntimeError('DJIService started')
    res = run(t, FakeReal(), observed_fingerprint='fp', observed_firmware='01.00.0900', approval=approval(t),
              allow_active=True, env={auth.ENV_VAR: t.test_id}, on_authorized=boom)
    assert res.status == 'REFUSED' and 'DJIService' in res.detail


@pytest.mark.parametrize('bad', [123, 'a b c d', 'x', None])
def test_malformed_approval_ids_are_refused(bad):
    t = version_test()
    with pytest.raises(auth.NotAuthorized, match='approval id'):
        check(t, approval(t, approval_id=bad))


def test_malformed_approval_file_is_refused(tmp_path):
    f = tmp_path / 'a.json'
    f.write_text('[1, 2]', encoding='utf-8')
    with pytest.raises(auth.NotAuthorized, match='not a JSON object'):
        auth.load_approval(str(f))
    f.write_text('{broken', encoding='utf-8')
    with pytest.raises(auth.NotAuthorized, match='unreadable'):
        auth.load_approval(str(f))


def test_real_transport_refuses_an_unexpected_libusb0_picture(monkeypatch):
    import goggles_usb
    frames = frames_of(version_test())
    tr, link = _real_transport(monkeypatch, [], frames)
    monkeypatch.setattr(goggles_usb, '_libusb0_links', lambda dll, wanted, bus_name='', strict=False:
                        ([link], ['4 ff/43/01'], False, 10, 'dji'))      # e.g. two DJI devices
    with pytest.raises(RuntimeError, match='expected 5 DJI libusb0 nodes'):
        tr.open()
    assert not link.opened and link.written == []


def test_real_transport_reads_no_string_descriptors(monkeypatch):
    import goggles_usb
    frames = frames_of(version_test())
    tr, link = _real_transport(monkeypatch, [], frames)
    monkeypatch.setattr(goggles_usb, '_product_of', lambda dev: (_ for _ in ()).throw(AssertionError('no')))
    tr.open()
    assert link.opened
    tr.close()


# --- Stage 2 preparation (B004) ---------------------------------------------------------------

def _reply_frames(doc, chunk=256, seq_base=0x2714, header_style='countdown'):
    """Synthetic 00/4f replies carrying `doc` in 256-byte chunks, as the N3 sends them."""
    chunks = [doc[i:i + chunk] for i in range(0, len(doc), chunk)]
    out = {}
    for i, part in enumerate(chunks):
        remaining = sum(len(c) for c in chunks[i + 1:])
        hdr = (bytes([0]) + len(part).to_bytes(2, 'little') + bytes(2) + remaining.to_bytes(4, 'little')
               if header_style == 'countdown' else bytes(9))
        out[i] = build(addr(10, 1), 0x00, 0x4F, hdr + part, seq=seq_base + i, attr=0xC0, src=addr(28, 5))
    return out


def _doc_with_formal_at(offset):
    """Binary prefix sized so that 'formal="01.00.0900"' starts at `offset` in the document."""
    xml = mockdev.manifest()[mockdev.manifest().find(b'<?xml'):]
    pos = xml.find(b'formal="')
    return b'IM*H' + bytes(max(0, offset - pos - 4)) + xml


@pytest.mark.parametrize('boundary_shift', [-12, -9, -5, -1, 0, 3, 8])
def test_manifest_parser_survives_values_split_across_chunks(boundary_shift):
    from n3diag import manifest
    doc = _doc_with_formal_at(512 + boundary_shift)        # straddles the 2nd/3rd chunk boundary
    dev, fw, mods = manifest.parse(manifest.assemble(_reply_frames(doc)))
    assert (dev, fw) == ('zv300', '01.00.0900') and mods.get('ZV300_E3T') == '10.00.59.41'


def test_product_parse_version_is_fragile_at_chunk_boundaries():
    """Documents the upstream fragility (B002 review): duml.reassemble keeps 16 header bytes per chunk."""
    import duml
    doc = _doc_with_formal_at(512 - 5)
    blob = b''.join(fr for _, fr in sorted(_reply_frames(doc).items()))
    assert duml.parse_version(blob) != ('zv300', '01.00.0900')


def test_product_version_fallback_misreads_xml_declaration():
    import duml
    from n3diag import manifest
    xml = b'<?xml version="1.0" encoding="utf-8"?>\n<dji>\n<device id="zv300">\n</device>\n</dji>\n'
    frames = _reply_frames(xml)
    assert duml.parse_version(b''.join(frames.values()))[1] == '1.0'        # upstream fallback bug
    assert manifest.parse(manifest.assemble(frames))[1] is None              # ours: no firmware claimed


def test_manifest_out_of_order_and_missing_chunks():
    from n3diag import manifest
    doc = _doc_with_formal_at(300)
    frames = _reply_frames(doc)
    shuffled = list(reversed(list(frames.items())))
    assert manifest.parse(manifest.assemble(shuffled))[:2] == ('zv300', '01.00.0900')
    partial = {i: f for i, f in frames.items() if i < 1}                    # XML never completes
    assert manifest.parse(manifest.assemble(partial)) == (None, None, {})


def test_stage2_frames_are_assistant_identical_literals():
    from n3diag import stage1
    built = frames_of(manifest_test())
    assert built == stage1.STAGE2_FRAMES and len(built) == 14
    p = [parse(f) for f in built]
    assert [x['seq'] for x in p] == list(range(0x2714, 0x2722))
    assert all((x['src'], x['dst'], x['attr'], x['cmd_set'], x['cmd_id']) == (0x2A, 0xBC, 0x40, 0x00, 0x4F) for x in p)
    assert [x['payload'][2] for x in p] == list(range(14))


def test_stage1_approval_cannot_be_used_for_stage2():
    v, m = version_test(), manifest_test()
    with pytest.raises(auth.NotAuthorized) as e:
        check(m, approval(v))
    assert 'another test' in str(e.value) and 'exact frames' in str(e.value)


def test_manifest_run_over_mock_verifies_modules():
    res = run(manifest_test(), mockdev.n3())
    assert res.status == 'PASS' and res.modules.get('ZV300_E3T') == '10.00.59.41'



def test_chunk_check_accepts_the_real_header_layout():
    from n3diag import manifest
    frames = _reply_frames(_doc_with_formal_at(600))
    state = None
    for i in sorted(frames):
        length, state = manifest.check_chunk(frames[i], state)
    assert state == 0


@pytest.mark.parametrize('mutate,needle', [
    (lambda b: b[:11] + bytes([0x05]) + b[12:], 'status 0x05'),
    (lambda b: b[:12] + (999).to_bytes(2, 'little') + b[14:], 'declared length'),
])
def test_chunk_check_rejects_bad_headers(mutate, needle):
    from n3diag import manifest
    fr = _reply_frames(_doc_with_formal_at(600))[0]
    with pytest.raises(ValueError, match=needle):
        manifest.check_chunk(mutate(fr))


def test_error_reply_aborts_manifest_run_without_further_frames():
    def bad_reply(req):
        return [bytes([0x05]) + bytes(8)]                 # status 5, empty chunk
    dev = mockdev.n3()
    dev.script[(0x00, 0x4F)] = bad_reply
    res = run(manifest_test(), dev)
    assert res.status == 'FAIL' and 'status 0x05' in res.detail and len(dev.sent) == 1


def test_manifest_run_stops_when_document_complete():
    dev = mockdev.n3()
    res = run(manifest_test(), dev)
    n_chunks = -(-len(mockdev.manifest()) // mockdev.CHUNK)
    assert res.status == 'PASS' and len(dev.sent) == n_chunks < 14
