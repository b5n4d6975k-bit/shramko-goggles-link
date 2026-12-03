"""Authorization boundaries for n3diag tests (revised after the B002 safety and technical reviews).

Levels (ordered):
  MOCK              no frames sent; bookkeeping only.
  PASSIVE           host-side reads only (PnP, descriptors via the hub, existing captures).
  ACTIVE_READONLY   sends request frames whose effect is believed to be read-only.
  ACTIVE_STATEFUL   anything that may change device state (clock, settings, modes, files).

Rules enforced here and in runner.run():
  * a test that has send steps must be ACTIVE_*; its level is not self-certifying;
  * only an exact MockTransport counts as simulated; every other transport is treated as real;
  * against a real transport nothing runs unless the test id is in ENABLED_REAL_TESTS (B003:
    only 'n3.version') or the global REAL_HARDWARE_ENABLED switch is on (it is off), whatever the level;
  * an ACTIVE_* test on a real transport additionally needs ALL of: the --i-have-owner-approval
    flag, N3DIAG_ALLOW_ACTIVE == test id, and an approval record that names this test id, level,
    work order and approval id, the SHA-256 of the exact frame list, the device fingerprint
    (descriptor hash measured on the host) and the firmware the **owner attested** from the goggles'
    menu (both passed in separately, never taken from the record), an issue time and an expiry at most 2 hours later and in the future, and that has not
    been used before.
These checks stop accidents. They do not stop a determined operator who controls all inputs; the
owner's explicit approval per run remains the real control.
"""
from __future__ import annotations

import datetime as dt
import enum
import json
import os
import re

REAL_HARDWARE_ENABLED = False      # legacy global switch, kept False; real runs are enabled per test below
# Real hardware may be used only by these test ids (each still needs the full approval chain).
# B003: Stage 1 'n3.version'. B004: Stage 2 'n3.manifest' added after the owner's approval "Ja, begge".
ENABLED_REAL_TESTS = frozenset({'n3.version', 'n3.manifest'})
ENV_VAR = 'N3DIAG_ALLOW_ACTIVE'
MAX_APPROVAL_LIFETIME = dt.timedelta(hours=2)
APPROVAL_ID = re.compile(r'^[A-Za-z0-9._-]{4,64}$')


class Level(enum.IntEnum):
    MOCK = 0
    PASSIVE = 1
    ACTIVE_READONLY = 2
    ACTIVE_STATEFUL = 3


class NotAuthorized(PermissionError):
    """Refusal with the exact reasons; raised before any transport is opened."""


def load_approval(path):
    """Approval record as a dict; any unreadable or malformed file raises NotAuthorized."""
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, ValueError) as e:
        raise NotAuthorized(f'approval record unreadable: {e}') from None
    if not isinstance(data, dict):
        raise NotAuthorized('approval record is not a JSON object')
    return data


def _utc(value):
    t = dt.datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError('timestamp without time zone')
    return t


def check(test_id, level, *, real_device, has_send_steps, frames_sha256=None,
          observed_fingerprint=None, observed_firmware=None, approval=None,
          allow_active=False, used_ids=(), env=None, now=None):
    """Return None when the test may run, otherwise raise NotAuthorized with every reason."""
    env = os.environ if env is None else env
    if has_send_steps and level < Level.ACTIVE_READONLY:
        raise NotAuthorized(f'{test_id} ({level.name}) refused: a test that sends frames must be ACTIVE_*')
    if not real_device:
        return None
    reasons = []
    if not (REAL_HARDWARE_ENABLED or test_id in ENABLED_REAL_TESTS):
        reasons.append('real hardware is disabled in this n3diag build for this test')
    if level >= Level.ACTIVE_READONLY:
        if not allow_active:
            reasons.append('no --i-have-owner-approval flag')
        if env.get(ENV_VAR) != test_id:
            reasons.append(f'{ENV_VAR} is not set to {test_id!r}')
        if not observed_fingerprint:
            reasons.append('no device fingerprint observed')
        if not observed_firmware:
            reasons.append('no firmware observed/confirmed on the device side')
        if not approval:
            reasons.append('no approval record')
        elif not isinstance(approval, dict):
            reasons.append('approval record is not a JSON object')
        else:
            now = now or dt.datetime.now(dt.timezone.utc)
            try:
                issued, expires = _utc(approval.get('issued_utc', '')), _utc(approval.get('expires_utc', ''))
                timing_ok = issued <= now < expires and expires - issued <= MAX_APPROVAL_LIFETIME
            except (ValueError, TypeError):
                timing_ok = False
            checks = [
                (approval.get('test_id') == test_id, 'approval is for another test'),
                (approval.get('level') == level.name, 'approval is for another level'),
                (bool(approval.get('work_order')), 'approval names no work order'),
                (isinstance(approval.get('approval_id'), str)
                 and bool(APPROVAL_ID.match(approval.get('approval_id'))), 'approval id missing or malformed'),
                (approval.get('approval_id') not in {str(u) for u in used_ids}, 'approval was already used'),
                (bool(frames_sha256) and approval.get('frames_sha256') == frames_sha256,
                 'approval does not match the exact frames of this test'),
                (bool(observed_fingerprint) and approval.get('device_fingerprint') == observed_fingerprint,
                 'device fingerprint differs from the approval'),
                (bool(observed_firmware) and approval.get('firmware') == observed_firmware,
                 'firmware differs from the approval'),
                (timing_ok, 'approval not yet valid, expired, longer than 2 h, or timestamps without time zone'),
            ]
            reasons += [msg for ok, msg in checks if not ok]
    if reasons:
        raise NotAuthorized(f'{test_id} ({level.name}) refused: ' + '; '.join(reasons))
    return None
