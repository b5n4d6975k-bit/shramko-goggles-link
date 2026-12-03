"""Structured JSON-lines logging with redaction of identifiers."""
from __future__ import annotations

import datetime as dt
import json
import re

# serial-like: 10+ uppercase letters/digits containing both, not inside a longer alphanumeric run
_SERIALISH = re.compile(r'(?<![0-9A-Za-z])(?=[0-9A-Z]*\d)(?=[0-9A-Z]*[A-Z])[0-9A-Z]{10,}(?![0-9A-Za-z])')
_MAC = re.compile(r'(?<![0-9A-Fa-f])[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}(?![0-9A-Fa-f])')
_GUID = re.compile(r'\{?[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}?')


def redact(value):
    """Mask serial-like tokens, MAC addresses (with separators) and GUIDs such as container IDs."""
    if isinstance(value, str):
        return _SERIALISH.sub('<serial>', _MAC.sub('<mac>', _GUID.sub('<guid>', value)))
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(v) for v in value]
    return value


class JsonLog:
    """Append-only event log; every record carries a UTC timestamp, an event name and fields."""

    def __init__(self, path=None, clock=None):
        self.path = path
        self.records = []
        self._clock = clock or (lambda: dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds'))

    def event(self, name, **fields):
        rec = redact({'utc': self._clock(), 'event': name, **fields})
        self.records.append(rec)
        if self.path:
            with open(self.path, 'a', encoding='utf-8') as fh:
                fh.write(json.dumps(rec, sort_keys=True) + '\n')
        return rec
