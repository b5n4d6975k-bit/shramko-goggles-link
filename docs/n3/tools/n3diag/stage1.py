"""Stage executor (B003 Stage 1, B004 Stage 2): read-only DUML requests to the owner's N3.

--test n3.version  (Stage 1): one 00/01 -> 31/0.
--test n3.manifest (Stage 2): fourteen 00/4f -> 28/5 (firmware manifest chunks).
Both are byte-identical to requests DJI Assistant 2 sends on every connect.

Fork-local. Runs ONLY with the owner's explicit approval (approval record + env var + flag) and
documents a deviation from upstream device-safety rule 2 (a device known as another model gets
nothing in the product). Sequence:

  1. exclusive lock; refuse if DJI Assistant / Shramko app processes run
  2. read-only preconditions: one DJI device, name 'goggles_n3', verdict not_zv902, mode stock,
     MI_04 on libusb0_device, descriptor SHA-256 == expected, owner-confirmed firmware == allow-list
  3. snapshot before (PnP nodes, descriptor hash, speed, Kernel-PnP event count, RNDIS, processes)
  4. passive USBPcap capture of the N3 address only
  5. n3diag.run(version_test) over Libusb0RealTransport with an exact one-frame allow-list
  6. capture stopped; snapshot after; diff must be empty
  7. capture decoded: exactly one OUT DUML frame, equal to the approved frame
  8. approval marked used; redacted report under work/n3/runs/ (git-ignored)

--dry-run performs 1-3 only (read-only, nothing is sent) and prints what would be sent.
No retries anywhere. Exit codes: 0 PASS, 1 FAIL/TIMEOUT/ERROR, 2 REFUSED/precondition.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from n3diag import auth, hostcheck, runner  # noqa: E402
from n3diag.log import JsonLog, redact  # noqa: E402

ROOT = hostcheck.ROOT
USED = os.path.join(ROOT, 'work', 'n3', 'n3diag', 'used_approvals.txt')
# The one frame Stage 1 may send, as a literal (independent of the builder): DUML v1, 13 bytes,
# src 0x2A (10/1) -> dst 0x1F (31/0), seq 0x2710, attr 0x40, cmd_set 0x00, cmd_id 0x01, no payload.
STAGE1_FRAME = bytes.fromhex('550d04332a1f1027400001c24a')    # byte-identical to DJI Assistant's request
# Stage 2 (B004, needs its own approval): the 14 manifest requests 00/4f -> 28/5, payload
# 01 00 <i> 00 00 e8 03 00 00, seq 0x2714..0x2721 -- byte-identical to DJI Assistant's (S2/S3 captures).
STAGE2_FRAMES = [bytes.fromhex(h) for h in (
    '551604fc2abc142740004f0100000000e80300005a6f', '551604fc2abc152740004f0100010000e8030000658e',
    '551604fc2abc162740004f0100020000e803000035a5', '551604fc2abc172740004f0100030000e80300000a44',
    '551604fc2abc182740004f0100040000e8030000f61c', '551604fc2abc192740004f0100050000e8030000c9fd',
    '551604fc2abc1a2740004f0100060000e803000099d6', '551604fc2abc1b2740004f0100070000e8030000a637',
    '551604fc2abc1c2740004f0100080000e8030000d55e', '551604fc2abc1d2740004f0100090000e8030000eabf',
    '551604fc2abc1e2740004f01000a0000e8030000ba94', '551604fc2abc1f2740004f01000b0000e80300008575',
    '551604fc2abc202740004f01000c0000e8030000115e', '551604fc2abc212740004f01000d0000e80300002ebf')]
TESTS = {'n3.version': (runner.version_test, [STAGE1_FRAME]),
         'n3.manifest': (runner.manifest_test, STAGE2_FRAMES)}


def used_ids():
    return open(USED, encoding='utf-8').read().split() if os.path.exists(USED) else []


def mark_used(approval_id):
    os.makedirs(os.path.dirname(USED), exist_ok=True)
    with open(USED, 'a', encoding='utf-8') as fh:
        fh.write(approval_id + '\n')


def preconditions(firmware):
    problems = []
    procs = hostcheck.blocking_processes()
    if procs:
        problems.append(f'close these programs first: {procs}')
    dev = hostcheck.dji_device()
    if hostcheck.norm_name(dev['bus_name']) != 'goggles_n3':
        problems.append('device is not named Goggles_N3')
    if (dev['code'], dev['verdict']) != ('zv300', 'not_zv902'):
        problems.append(f'unexpected classification {dev["code"]}/{dev["verdict"]}')
    import winpnp
    if winpnp.mode(dev['nodes']) != 'stock':
        problems.append('goggles not in stock PC mode')
    mi4 = next((n for n in dev['nodes'] if n['mi'] == 4), None)
    if not mi4 or (mi4['service'] or '').lower() != 'libusb0_device' or mi4['problem']:
        problems.append('MI_04 is not on a working libusb0_device driver')
    sha, _speed = hostcheck.descriptor_sha256(dev['instance_id'])
    if sha != hostcheck.EXPECTED_DESCRIPTOR_SHA256:
        problems.append('descriptor fingerprint differs from the N3 record')
    if firmware not in runner.FIRMWARE_ALLOW:
        problems.append(f'owner-confirmed firmware {firmware!r} not in allow-list')
    return dev, sha, problems


def main(argv=None):
    ap = argparse.ArgumentParser(prog='stage1')
    ap.add_argument('--approval', help='approval record JSON (required unless --dry-run)')
    ap.add_argument('--firmware', required=True, help="firmware the owner attested from the goggles' menu today")
    ap.add_argument('--i-have-owner-approval', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--test', choices=sorted(TESTS), default='n3.version')
    a = ap.parse_args(argv)

    factory, literal = TESTS[a.test]
    test = factory()
    frames = runner.frames_of(test)
    assert frames == literal, 'built frames differ from the reviewed literals'
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    tag = 'stage1' if a.test == 'n3.version' else 'stage2'
    outdir = os.path.join(ROOT, 'work', 'n3', 'runs', f'{stamp}-{tag}{"-dry" if a.dry_run else ""}')
    os.makedirs(outdir, exist_ok=True)
    log = JsonLog(os.path.join(outdir, 'events.jsonl'))
    result = {'test': test.test_id, 'frames_sha256': runner.frames_sha256(test),
              'frames_hex': [f.hex() for f in frames], 'dry_run': a.dry_run}

    with hostcheck.Lock('n3diag.stage1'):
        dev, fingerprint, problems = preconditions(a.firmware)
        result['fingerprint'] = fingerprint
        result['preconditions'] = problems or 'ok'
        log.event('preconditions', problems=problems)
        if problems:
            print('REFUSED (preconditions):', '; '.join(problems))
            return _finish(outdir, result, 2)
        before = hostcheck.snapshot()
        result['before'] = before
        if a.dry_run:
            print(f'dry run: preconditions ok; {a.test} would send exactly {len(frames)} frame(s) to MI_04:',
                  ' '.join(f.hex() for f in frames))
            return _finish(outdir, result, 0)

        try:
            approval = auth.load_approval(a.approval) if a.approval else None
        except auth.NotAuthorized as e:
            print('REFUSED:', e)
            result.update(status='REFUSED', detail=str(e))
            return _finish(outdir, result, 2)
        from n3diag.transport_real import Libusb0RealTransport
        from n3diag.usbcapture import Capture, find_n3_address
        address = find_n3_address()
        before['usbpcap_address'] = address
        transport = Libusb0RealTransport(dev['bus_name'], list(literal))
        pcap = os.path.join(outdir, f'{tag}.pcap')

        def last_moment():
            # burn the approval on attempt (before anything can be sent), then re-check the host
            mark_used(approval['approval_id'])
            procs = hostcheck.blocking_processes()
            if procs:
                raise RuntimeError(f'programs started during the session: {procs}')
            now = hostcheck.dji_device()
            if now['instance_id'] != dev['instance_id'] or find_n3_address() != address:
                raise RuntimeError('device re-enumerated or moved since the preconditions')

        try:
            with Capture(pcap, address):
                res = runner.run(test, transport, log, observed_fingerprint=fingerprint,
                                 observed_firmware=a.firmware, approval=approval,
                                 allow_active=a.i_have_owner_approval, used_ids=used_ids(),
                                 on_authorized=last_moment)
        except Exception as e:  # noqa: BLE001 - always leave a report
            transport.close()
            result.update(status='ERROR', detail=repr(e), sent_by_transport=[f.hex() for f in transport.sent])
            print('ERROR', e)
            return _finish(outdir, result, 1)
        after = hostcheck.snapshot()
        after['usbpcap_address'] = find_n3_address()
        changes = hostcheck.diff(before, after)
        result.update(status=res.status, detail=res.detail, unsolicited=res.unsolicited,
                      model=res.model, firmware=res.firmware, modules=res.modules,
                      dropped_bytes=res.dropped_bytes, steps=res.steps, after=after, state_changes=changes,
                      sent_by_transport=[f.hex() for f in transport.sent])
        sent = list(transport.sent)
        result['sent_is_prefix_of_approved'] = sent == list(literal)[:len(sent)]
        result['capture'] = _verify_capture(pcap, sent)
        ok = (res.status == 'PASS' and not changes and result['capture']['ok'] and result['sent_is_prefix_of_approved'])
        print(res.status, res.detail, '| state changes:', changes or 'none', '| capture:', result['capture'])
        return _finish(outdir, result, 0 if ok else (2 if res.status == 'REFUSED' else 1))


RISKY_STANDARD = {0x01: 'CLEAR_FEATURE', 0x03: 'SET_FEATURE', 0x05: 'SET_ADDRESS', 0x07: 'SET_DESCRIPTOR',
                  0x09: 'SET_CONFIGURATION', 0x0B: 'SET_INTERFACE'}
INJECTED_FRAMES = 6        # --inject-descriptors writes 6 synthetic control records first (seen in S0)


def _control_audit(pcap):
    """Every control request after the injected records: risky standard or vendor requests must be 0."""
    import subprocess
    out = subprocess.run([os.environ.get('TSHARK', r'C:\Program Files\Wireshark\tshark.exe'), '-r', pcap,
                          '-Y', 'usb.transfer_type==0x02 && usb.bmRequestType', '-T', 'fields', '-E', 'separator=\t',
                          '-e', 'frame.number', '-e', 'usb.bmRequestType', '-e', 'usb.setup.bRequest'],
                         capture_output=True, text=True, timeout=60).stdout
    counts, risky = {}, []
    for line in out.splitlines():
        num, bm, req = (line.split('\t') + ['', '', ''])[:3]
        if not num or int(num) <= INJECTED_FRAMES or not bm:
            continue
        bm, req = int(bm, 16), int(req or '0')
        kind = ('standard', 'class', 'vendor', 'reserved')[(bm >> 5) & 3]
        key = f'{kind} bm=0x{bm:02x} req=0x{req:02x}'
        counts[key] = counts.get(key, 0) + 1
        if kind == 'vendor' or (kind == 'standard' and req in RISKY_STANDARD):
            risky.append(key)
    return counts, risky


def _verify_capture(pcap, frames):
    try:
        sys.path.insert(0, hostcheck.TOOLS)
        import collections

        import duml_capture_summary as dcs
        streams = collections.defaultdict(list)
        for _, t, ep, data in dcs.rows(pcap, 0):
            if ep in (0x04, 0x85):                     # MI_04 only (B003-T6 F2)
                streams[ep].append((t, data))
        out_frames = [fr for _, fr, _ok in dcs.frames(streams[0x04], 0x04)]
        in_frames = [fr for _, fr, _ok in dcs.frames(streams[0x85], 0x85)]
        # every approved request must have exactly one matching reply (same seq, from its dst, reply bit)
        matched = 0
        for f in frames:
            want_src, seq, kind = f[5], f[6:8], f[9:11]
            if any(r[4] == want_src and r[6:8] == seq and r[9:11] == kind and r[8] & 0x80 for r in in_frames):
                matched += 1
        replies = [fr for fr in in_frames if fr[9:11] == bytes([0x00, 0x01]) and fr[8] & 0x80]
        version_text = ''
        if replies:
            version_text = ''.join(chr(c) if 32 <= c < 127 else ' ' for c in replies[0][11:-2]).strip()
        control, risky = _control_audit(pcap)
        return {'out_frames': len(out_frames), 'out_exactly_approved_in_order': out_frames == list(frames),
                'in_frames': len(in_frames), 'replies_matched': matched, 'version_reply': redact(version_text),
                'control_requests': control, 'risky_control_requests': risky,
                'ok': out_frames == list(frames) and matched == len(frames) and not risky}
    except Exception as e:  # noqa: BLE001 - a broken capture must never look like a pass
        return {'ok': False, 'error': repr(e)}


def _finish(outdir, result, rc):
    with open(os.path.join(outdir, 'result.json'), 'w', encoding='utf-8') as fh:
        json.dump(redact(result), fh, indent=1, default=str)
    print('report:', os.path.join(outdir, 'result.json'))
    return rc


if __name__ == '__main__':
    sys.exit(main())
