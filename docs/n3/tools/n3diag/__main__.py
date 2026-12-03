"""CLI: python -X utf8 -m n3diag (run from docs/n3/tools).

  python -m n3diag mock                 run both identification stages against the simulated N3
  python -m n3diag real --approval F    demonstrates the refusal path: no real transport exists and
                                        REAL_HARDWARE_ENABLED is False
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import auth, mockdev
from .log import JsonLog
from .runner import manifest_test, report, run, version_test


class _RealPlaceholder:
    """Stands for a real device in the authorization check only; it cannot open anything."""

    def open(self):
        raise RuntimeError('n3diag skeleton: no real transport')


def main(argv=None):
    ap = argparse.ArgumentParser(prog='n3diag')
    sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('mock')
    m.add_argument('--firmware', default='01.00.0900')
    m.add_argument('--out', default=os.path.join('work', 'n3', 'n3diag'))
    r = sub.add_parser('real')
    r.add_argument('--approval')
    r.add_argument('--fingerprint', help='device fingerprint observed on the device side')
    r.add_argument('--firmware', help='firmware the owner confirmed in the goggles menu today')
    r.add_argument('--i-have-owner-approval', action='store_true')
    a = ap.parse_args(argv)

    if a.cmd == 'mock':
        os.makedirs(a.out, exist_ok=True)
        log = JsonLog(os.path.join(a.out, 'events.jsonl'))
        results = [run(version_test(), mockdev.n3(firmware=a.firmware), log),
                   run(manifest_test(), mockdev.n3(firmware=a.firmware), log)]
        doc = report(results, os.path.join(a.out, 'report.json'))
        for res in results:
            print(res.test_id, res.status, res.detail, f'(unsolicited {res.unsolicited})')
        print(json.dumps(doc['summary']))
        return 0 if all(r.status == 'PASS' for r in results) else 1

    approval = auth.load_approval(a.approval) if a.approval else None
    res = run(version_test(), _RealPlaceholder(), JsonLog(), observed_fingerprint=a.fingerprint,
              observed_firmware=a.firmware, approval=approval, allow_active=a.i_have_owner_approval)
    print(res.status, res.detail)
    return 2


if __name__ == '__main__':
    sys.exit(main())
