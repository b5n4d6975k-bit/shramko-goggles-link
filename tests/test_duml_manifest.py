"""parse_version on DUML frames: manifest chunks, header stripping, XML declaration (fakes only)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'orchestrator'))
import duml  # noqa: E402

HDR = bytes([0x2A, 0xBC, 1, 0, 0x40, 0x00, 0x4F])  # 7-byte command header, cmd 00/4f

MANIFEST = ('<?xml version="1.0" encoding="utf-8"?>\n<dji>\n<device id="zv300">\n'
            '<firmware formal="01.00.0900" release="x">\n<file name="a.bin"/>\n</firmware>\n</device>\n</dji>\n'
            ).encode()


def chunks(data, size):
    """00/4f replies: command header + 9-byte chunk header + data, one frame per chunk."""
    out = bytearray()
    for off in range(0, len(data), size):
        d = data[off:off + size]
        remaining = len(data) - off - len(d)
        ch = bytes([0, len(d) & 0xFF, len(d) >> 8, 0, 0]) + remaining.to_bytes(4, 'little')
        out += duml.frame(HDR + ch + d)
    return bytes(out)


def test_attribute_straddles_chunk_boundary():
    pos = MANIFEST.index(b'formal="')
    for size in range(pos - 3, pos + len(b'formal="01.00.0900') + 2):
        assert duml.parse_version(chunks(MANIFEST, size)) == ('zv300', '01.00.0900'), size


def test_payload_strips_headers():
    assert duml.reassemble_payload(chunks(MANIFEST, 40)) == MANIFEST


def test_bad_chunk_header_is_kept():
    body = HDR + bytes([1, 5, 0, 0, 0, 0, 0, 0, 0]) + b'abcde'  # status 1: not a chunk header
    assert duml.reassemble_payload(duml.frame(body)) == body[7:]


def test_missing_formal_gives_no_false_version():
    xml = b'<?xml version="1.0" encoding="utf-8"?>\n<dji>\n<device id="zv300">\n</device>\n</dji>'
    assert duml.parse_version(chunks(xml, 256)) == ('zv300', None)
    assert duml.parse_version(b'<?xml version="1.0"?>') == (None, None)


def test_version_attribute_on_root_still_used():
    assert duml.parse_version(b'<dji version="02.00" id="zv902">') == ('zv902', '02.00')


def test_goggles3_plain_reply():
    reply = duml.frame(HDR + b'<dji><device id="zv902"><firmware formal="01.02.0304"/></device></dji>')
    assert duml.parse_version(reply) == ('zv902', '01.02.0304')


def test_identity_unchanged():
    reply = duml.frame(HDR + b'\x00E3T ZV902\x00')
    assert duml.parse_identity(reply) == duml.parse_identity(duml.reassemble(reply))
    assert duml.parse_identity(reply) == 'zv902'


def chunk_frame(data, length=None, status=0, remaining=0):
    """One 00/4f reply frame with a 9-byte chunk header (status, len u16 LE, 2 zero bytes, remaining u32 LE)."""
    n = len(data) if length is None else length
    return duml.frame(HDR + bytes([status, n & 0xFF, n >> 8, 0, 0]) + remaining.to_bytes(4, 'little') + data)


def test_truncated_stream_does_not_raise():
    blob = chunks(MANIFEST, 40)
    for cut in range(0, len(blob), 7):
        dev, fw = duml.parse_version(blob[:cut])
        assert dev in (None, 'zv300') and (fw is None or isinstance(fw, str)), cut


def test_chunk_length_field_mismatch_keeps_header():
    for n in (3, 200):                                  # declared length too small / too large
        frame = chunk_frame(b'abcde', length=n)
        assert duml.reassemble_payload(frame) == bytes([0, n & 0xFF, n >> 8, 0, 0, 0, 0, 0, 0]) + b'abcde'


def test_remaining_counter_is_not_used():
    blob = b''.join(chunk_frame(MANIFEST[i:i + 50], remaining=7) for i in range(0, len(MANIFEST), 50))
    assert duml.parse_version(blob) == ('zv300', '01.00.0900')


def test_duplicate_and_reordered_chunks():
    frames = [chunk_frame(MANIFEST[i:i + 30]) for i in range(0, len(MANIFEST), 30)]
    assert duml.parse_version(b''.join(frames + frames[-1:])) == ('zv300', '01.00.0900')
    swapped = frames[:1] + frames[2:3] + frames[1:2] + frames[3:]
    dev, fw = duml.parse_version(b''.join(swapped))     # degraded input: no exception, only str or None
    assert all(v is None or isinstance(v, str) for v in (dev, fw))


def test_other_command_payload_is_kept_verbatim():
    other = duml.frame(bytes([0x2A, 0xBC, 2, 0, 0x40, 0x00, 0x01]) + bytes([0, 5, 0, 0, 0, 0, 0, 0, 0]) + b'abcde')
    blob = chunk_frame(b'<dji>') + other + chunk_frame(b'</dji>')
    assert duml.reassemble_payload(blob) == b'<dji>' + bytes([0, 5, 0, 0, 0, 0, 0, 0, 0]) + b'abcde</dji>'


def test_degenerate_frames():
    assert duml.reassemble_payload(b'\x55\xff\x03\x00') == b''         # length beyond the blob
    assert duml.reassemble_payload(duml.frame(b'')) == b''
    assert duml.reassemble_payload(chunk_frame(b'')) == b''            # zero-length chunk: header only
    for blob in (b'', b'\x55', bytes(2000), b'\x55' * 4096):
        assert duml.parse_version(blob) == (None, None)


def test_chunk_of_256_bytes():
    xml = MANIFEST.replace(b'release="x"', b'release="' + b'x' * 300 + b'"')
    assert duml.reassemble_payload(chunks(xml, 256)) == xml
    assert duml.parse_version(chunks(xml, 256)) == ('zv300', '01.00.0900')


def test_version_only_from_the_dji_start_tag():
    assert duml.parse_version(b'<device id="zv300"><firmware formal="1"/>') == ('zv300', '1')
    assert duml.parse_version(b'<dji><device id="a"><file version="2"/></device></dji>') == ('a', None)
    assert duml.parse_version(b'<?xml version="1.0"?><dji version="9"><device id="a"><file version="2"/>') == ('a', '9')
    assert duml.parse_version(b'<dji><device id="a"/></dji><x version="3"/>') == ('a', None)


def test_non_ascii_bytes():
    assert duml.parse_version(b'\xff\xfe<dji id="zv902" version="1">') == ('zv902', '1')


def test_identity_unchanged_for_chunked_replies():
    blob = chunks(MANIFEST, 40)
    assert duml.parse_identity(blob) == duml.parse_identity(duml.reassemble(blob))
