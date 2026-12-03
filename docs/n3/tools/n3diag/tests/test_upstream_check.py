"""upstream_check (B007): redaction, interface-aware capture verdict, refusals. Fakes only."""
import json
import os
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..')))

from n3diag import upstream_check as uc  # noqa: E402

SER = 'ABC123XYZ'


def test_redact_serial_instance_and_home():
    home = os.path.expanduser('~')
    text = (f'INFO  DJI device Goggles_N3 -{SER} (USB\\VID_2CA3&PID_0020\\{SER}) port Port_#0003\n'
            f'ffmpeg {home}\\tools\\ffmpeg.exe')
    out = uc._redact(text, [SER])
    assert SER not in out and home not in out
    assert 'Goggles_N3 -<serial>' in out and '%USERPROFILE%' in out


def _fake_tshark(monkeypatch, rows):
    def fake_run(args, **kw):
        return types.SimpleNamespace(stdout='\n'.join(','.join(r) for r in rows), returncode=0)
    monkeypatch.setattr(uc.subprocess, 'run', fake_run)


def _runs(tmp_path, start=100.0, end=110.0):
    (tmp_path / 'runs.json').write_text(json.dumps([{'label': 'normal', 'start_epoch': start,
                                                     'end_epoch': end}]), encoding='utf-8')


# fields: time, transfer_type, endpoint, irp direction, bmRequestType, bRequest, wValue, wIndex, data_len
def test_windows_rndis_and_storage_traffic_is_not_a_finding(monkeypatch, tmp_path):
    _runs(tmp_path)
    _fake_tshark(monkeypatch, [
        ('101.0', '0x02', '0x00', '0x00', '0x21', '0x00', '0x0000', '0x0000', '24'),   # RNDIS SEND_ENCAPSULATED, iface 0
        ('102.0', '0x03', '0x01', '0x00', '', '', '', '', '342'),                    # RNDIS bulk data out
        ('103.0', '0x03', '0x02', '0x00', '', '', '', '', '31'),                     # mass-storage CBW
        ('104.0', '0x02', '0x80', '0x00', '0x80', '0x06', '0x0300', '0x0000', '0'),  # GET_DESCRIPTOR
    ])
    uc.analyse(str(tmp_path))
    res = json.loads((tmp_path / 'analysis.json').read_text(encoding='utf-8'))
    assert res['verdict'].startswith('NOTHING sent')


def test_vendor_interface_traffic_is_flagged(monkeypatch, tmp_path):
    _runs(tmp_path)
    _fake_tshark(monkeypatch, [
        ('105.0', '0x03', '0x04', '0x00', '', '', '', '', '13'),                     # bulk OUT on MI_04
        ('106.0', '0x02', '0x00', '0x00', '0x41', '0x01', '0x0000', '0x0004', '0'),  # vendor request to iface 4
        ('107.0', '0x02', '0x00', '0x00', '0x00', '0x09', '0x0001', '0x0000', '0'),  # SET_CONFIGURATION
    ])
    uc.analyse(str(tmp_path))
    res = json.loads((tmp_path / 'analysis.json').read_text(encoding='utf-8'))
    assert res['verdict'] == 'TRAFFIC TO REVIEW'
    assert len(res['vendor_interface_or_config_requests']['normal']) == 3


def test_traffic_outside_the_run_window_is_not_attributed(monkeypatch, tmp_path):
    _runs(tmp_path)
    _fake_tshark(monkeypatch, [('50.0', '0x03', '0x04', '0x00', '', '', '', '', '13')])
    uc.analyse(str(tmp_path))
    res = json.loads((tmp_path / 'analysis.json').read_text(encoding='utf-8'))
    assert res['verdict'].startswith('NOTHING sent')
    assert res['host_to_device_by_window']['outside runs'] == {'bulk 0x04 OUT': 1}


def test_run_refuses_without_capture_and_when_elevated(monkeypatch, tmp_path):
    called = []
    monkeypatch.setattr(uc.subprocess, 'run', lambda *a, **k: called.append(a))
    monkeypatch.setattr(uc, '_elevated', lambda: False)
    assert uc.run(str(tmp_path), str(tmp_path), ['x'], 5) == 2          # no capture.ready
    (tmp_path / 'capture.ready').write_text('1', encoding='utf-8')
    monkeypatch.setattr(uc, '_elevated', lambda: True)
    assert uc.run(str(tmp_path), str(tmp_path), ['x'], 5) == 2          # elevated
    assert not called


def test_subprocess_module_is_real_for_other_tests():
    assert uc.subprocess is subprocess
