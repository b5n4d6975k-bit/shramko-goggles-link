"""Robust reassembly of the N3 firmware manifest returned by DUML 00/4f (fork-local, B004).

Observed (B001-A captures): each 00/4f request `01 00 <i> 00 00 e8 03 00 00` (i = 0..13) gets one
reply whose payload is a 9-byte chunk header followed by up to 256 bytes of a document that begins
with a binary 'IM*H' container and continues with a `</dji>` XML manifest.

Why not duml.parse_version() directly: duml.reassemble() keeps the 7-byte DUML command header and
the 9-byte chunk header of every frame in its output, so 16 foreign bytes land at each chunk
boundary; any attribute that straddles a boundary is corrupted, and if `formal="` is missing the
`version="` fallback matches `<?xml version="1.0"` (returns '1.0'). This module strips both headers,
orders chunks by the request index and parses the XML text.
"""
from __future__ import annotations

import re

CHUNK_HEADER = 9
DUML_HEADER = 11          # 0x55, len, ver, crc8, src, dst, seq(2), attr, cmd_set, cmd_id
DUML_TRAILER = 2          # crc16


def chunk_data(frame):
    """Document bytes carried by one 00/4f reply frame (DUML + chunk headers removed)."""
    payload = frame[DUML_HEADER:len(frame) - DUML_TRAILER]
    return payload[CHUNK_HEADER:]


def assemble(frames_by_index):
    """Concatenate chunk data in request order: {i: reply_frame} or [(i, reply_frame), ...]."""
    items = sorted(frames_by_index.items() if isinstance(frames_by_index, dict) else frames_by_index)
    return b''.join(chunk_data(fr) for _, fr in items)


def xml_text(doc):
    start = doc.find(b'<?xml')
    if start < 0:
        start = doc.find(b'<dji')
    end = doc.find(b'</dji>')
    if start < 0 or end < 0:
        return None
    return doc[start:end + len('</dji>')].decode('utf-8', 'replace')


def parse(doc):
    """(device_id, firmware_formal, {module_name: version}) from an assembled document, or Nones."""
    text = xml_text(doc)
    if not text:
        return None, None, {}
    dev = re.search(r'<device\s+id="([^"]+)"', text)
    fw = re.search(r'<firmware\s+formal="([^"]+)"', text)
    modules = {m.group(2).strip(): m.group(1)
               for m in re.finditer(r'<module\s+id="[^"]*"\s+version="([^"]+)"[^>]*?\sname="([^"]+)"', text)}
    return (dev.group(1) if dev else None), (fw.group(1) if fw else None), modules


def check_chunk(frame, expected_remaining=None):
    """Validate one 00/4f reply chunk header (B004-F): `00 | len u16 LE | 00 00 | remaining u32 LE`.

    Returns (length, remaining). Raises ValueError on a non-zero status byte, a short payload, a
    declared length that differs from the data, or a 'remaining' value that does not count down."""
    payload = frame[DUML_HEADER:len(frame) - DUML_TRAILER]
    if len(payload) < CHUNK_HEADER:
        raise ValueError(f'reply payload too short ({len(payload)} B)')
    status = payload[0]
    length = int.from_bytes(payload[1:3], 'little')
    remaining = int.from_bytes(payload[5:9], 'little')
    if status != 0:
        raise ValueError(f'reply status 0x{status:02x}')
    if payload[3:5] != b'\x00\x00':
        raise ValueError('unexpected chunk header bytes 3..4')
    if length != len(payload) - CHUNK_HEADER:
        raise ValueError(f'declared length {length} != data {len(payload) - CHUNK_HEADER}')
    if expected_remaining is not None and remaining != expected_remaining - length:
        raise ValueError(f'remaining {remaining} does not follow {expected_remaining} - {length}')
    return length, remaining
