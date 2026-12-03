"""Authorization boundaries for n3diag tests (revised after the B002 safety and technical reviews).

Levels (ordered):
  MOCK              no frames sent; bookkeeping only.
  PASSIVE           host-side reads only (PnP, descriptors via the hub, existing captures).
  ACTIVE_READONLY   sends request frames whose effect is believed to be read-only.
  ACTIVE_STATEFUL   anything that may change device state (clock, settings, modes, files).

Rules enforced here and in runner.run():
  * a test that has send steps must be ACTIVE_*; its level is not self-certifying;
  * only an exact MockTransport counts as simulated; every other transport is treated as real;
  * against a real transport NOTHING runs while REAL_HARDWARE_ENABLED is False (runtime flag,
    False in this skeleton), whatever the level;
  * an ACTIVE_* test on a real transport additionally needs ALL of: the --i-have-owner-approval
    flag, N3DIAG_ALLOW_ACTIVE == test id, and an approval record that names this test id, level,
    work order and approval id, the SHA-256 of the exact frame list, the device fingerprint and
    firmware that were *observed on the device side* (passed in separately, never taken from the
    record), an issue time and an expiry at most 2 hours later and in the future, and that has not
    been used before.
These checks stop accidents. They do not stop a determined operator who controls all inputs; the
owner's explicit approval per run remains the real control.
"""
from __future__ import annotations

import datetime as dt
import enum
import json
import os

REAL_HARDWARE_ENABLED = False      # runtime flag; change only in an approved work order
ENV_VAR = 'N3DIAG_ALLOW_ACTIVE'
MAX_APPROVAL_LIFETIME = dt.timedelta(hours=2)


class Level(enum.IntEnum):
    MOCK = 0
    PASSIVE = 1
    ACTIVE_READONLY = 2
    ACTIVE_STATEFUL = 3


class NotAuthorized(PermissionError):
    """Refusal with the exact reasons; raised before any transport is opened."""


def load_approval(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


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
    if not REAL_HARDWARE_ENABLED:
        reasons.append('real hardware is disabled in this n3diag build')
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
                (bool(approval.get('approval_id')), 'approval has no id'),
                (approval.get('approval_id') not in set(used_ids), 'approval was already used'),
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
