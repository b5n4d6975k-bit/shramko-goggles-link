"""B003 Stage 1 executor: one read-only DUML request (00/01 -> 31/0) to the owner's N3.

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
    a = ap.parse_args(argv)

    test = runner.version_test()
    frames = runner.frames_of(test)
    assert frames == [STAGE1_FRAME], 'built frame differs from the reviewed literal'
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    outdir = os.path.join(ROOT, 'work', 'n3', 'runs', f'{stamp}-stage1{"-dry" if a.dry_run else ""}')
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
            print('dry run: preconditions ok; would send exactly', frames[0].hex(), 'to MI_04 (00/01 -> 31/0)')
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
        transport = Libusb0RealTransport(dev['bus_name'], [STAGE1_FRAME])
        pcap = os.path.join(outdir, 'stage1.pcap')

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
                      dropped_bytes=res.dropped_bytes, steps=res.steps, after=after, state_changes=changes,
                      sent_by_transport=[f.hex() for f in transport.sent])
        result['capture'] = _verify_capture(pcap, frames)
        ok = (res.status == 'PASS' and not changes and result['capture']['ok'])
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
        replies = [fr for fr in in_frames if fr[9:11] == b'\x00\x01' and fr[8] & 0x80]
        version_text = ''
        if replies:
            version_text = ''.join(chr(c) if 32 <= c < 127 else ' ' for c in replies[0][11:-2]).strip()
        control, risky = _control_audit(pcap)
        return {'out_frames': len(out_frames), 'out_equal_approved': [f in frames for f in out_frames],
                'in_frames': len(in_frames), 'version_reply': redact(version_text),
                'control_requests': control, 'risky_control_requests': risky,
                'ok': len(out_frames) == len(frames) and all(f in frames for f in out_frames) and not risky}
    except Exception as e:  # noqa: BLE001 - a broken capture must never look like a pass
        return {'ok': False, 'error': repr(e)}


def _finish(outdir, result, rc):
    with open(os.path.join(outdir, 'result.json'), 'w', encoding='utf-8') as fh:
        json.dump(redact(result), fh, indent=1, default=str)
    print('report:', os.path.join(outdir, 'result.json'))
    return rc


if __name__ == '__main__':
    sys.exit(main())
