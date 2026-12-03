"""Read-only USB descriptor dump for DJI devices (VID 0x2CA3) on Windows, via the parent hub.

Fork-local B001 diagnostic for the DJI Goggles N3 work (docs/n3/). Not part of the product.

What it does, and nothing else:
  * finds present PnP nodes whose instance id contains VID_2CA3&PID_0020 (whole device, not MI_xx);
  * opens the *parent hub's* device interface (as USBView does) - the goggles' own interfaces
    are never opened, claimed or bound;
  * asks the hub driver for the port's connection information (speed, device descriptor,
    current configuration, open pipes) - IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX / _V2;
  * asks the hub driver for standard chapter-9 GET_DESCRIPTOR requests on endpoint 0:
    configuration (type 2), BOS (type 15, only if bcdUSB >= 2.01), device qualifier (type 6),
    string 0 (language ids), iManufacturer, iProduct and every iInterface string.
    The serial-number string (iSerialNumber) is NOT requested.
  * prints a decoded summary and writes the raw descriptors as hex to a JSON file
    (default: work/n3/usb-descriptors-<time>.json, which is git-ignored).

No vendor/class requests, no SET_* requests, no bulk transfers, no driver changes.
The product string is printed only up to the first '-' (the suffix carries the serial).

Usage:  python -X utf8 docs/n3/tools/win_usb_descriptors.py [--out PATH]
AGPL-3.0-or-later (same licence as the repository).
"""
from __future__ import annotations

import argparse
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import json
import os
import struct
import sys

if os.name != 'nt':
    sys.exit('Windows only.')

VIDPID = 'VID_2CA3&PID_0020'
GUID_DEVINTERFACE_USB_HUB = '{f18a0e88-c30c-11d0-8815-00a0c906bed8}'
IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX = 0x220448
IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX_V2 = 0x22045C
IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION = 0x220410
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ_WRITE = 0x3
OPEN_EXISTING = 3
INVALID_HANDLE = C.c_void_p(-1).value
SPEEDS = {0: 'low (1.5 Mbit/s)', 1: 'full (12 Mbit/s)', 2: 'high (480 Mbit/s)', 3: 'super (5 Gbit/s)'}
CLASSES = {0x00: 'per-interface', 0x02: 'CDC', 0x08: 'mass storage', 0x0A: 'CDC data', 0x0E: 'video',
           0xE0: 'wireless controller (RNDIS when 01/03)', 0xEF: 'misc', 0xFF: 'vendor specific'}

k32 = C.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.restype = C.c_void_p
k32.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]
k32.DeviceIoControl.argtypes = [C.c_void_p, W.DWORD, C.c_void_p, W.DWORD, C.c_void_p, W.DWORD,
                                C.POINTER(W.DWORD), C.c_void_p]
k32.CloseHandle.argtypes = [C.c_void_p]
cfg = C.WinDLL('cfgmgr32')
cfg.CM_Locate_DevNodeW.argtypes = [C.POINTER(W.DWORD), W.LPCWSTR, W.ULONG]
cfg.CM_Get_Parent.argtypes = [C.POINTER(W.DWORD), W.DWORD, W.ULONG]
cfg.CM_Get_Device_IDW.argtypes = [W.DWORD, W.LPWSTR, W.ULONG, W.ULONG]
cfg.CM_Get_DevNode_Registry_PropertyW.argtypes = [W.DWORD, W.ULONG, C.POINTER(W.ULONG), C.c_void_p,
                                                  C.POINTER(W.ULONG), W.ULONG]
CM_DRP_ADDRESS = 0x1D   # port number on the parent hub


def _dji_devices():
    """Instance ids of present whole-device DJI nodes, via `pnputil /enum-devices /connected`."""
    import subprocess
    out = subprocess.run(['pnputil', '/enum-devices', '/connected', '/class', 'USB'],
                         capture_output=True, text=True, errors='replace').stdout
    ids = []
    for line in out.splitlines():
        if ':' not in line:
            continue
        val = line.split(':', 1)[1].strip()
        if val.upper().startswith('USB\\' + VIDPID + '\\'):
            ids.append(val)
    return ids


def _devnode(inst):
    dn = W.DWORD()
    if cfg.CM_Locate_DevNodeW(C.byref(dn), inst, 0) != 0:
        raise OSError('CM_Locate_DevNode failed for ' + inst)
    return dn


def _parent_and_port(inst):
    dn = _devnode(inst)
    port = W.ULONG()
    size = W.ULONG(4)
    if cfg.CM_Get_DevNode_Registry_PropertyW(dn, CM_DRP_ADDRESS, None, C.byref(port), C.byref(size), 0) != 0:
        raise OSError('no port address for ' + inst)
    pdn = W.DWORD()
    if cfg.CM_Get_Parent(C.byref(pdn), dn, 0) != 0:
        raise OSError('no parent for ' + inst)
    buf = C.create_unicode_buffer(512)
    cfg.CM_Get_Device_IDW(pdn, buf, 512, 0)
    return buf.value, port.value


def _hub_path(hub_instance):
    # Device-interface path of a hub, the same form USBView builds.
    return '\\\\?\\' + hub_instance.replace('\\', '#') + '#' + GUID_DEVINTERFACE_USB_HUB


def _ioctl(h, code, inbuf, outlen):
    out = C.create_string_buffer(outlen)
    got = W.DWORD()
    ok = k32.DeviceIoControl(h, code, inbuf, len(inbuf), out, outlen, C.byref(got), None)
    if not ok:
        raise OSError(C.get_last_error(), 'DeviceIoControl 0x%X failed' % code)
    return out.raw[:got.value]


def _get_descriptor(h, port, dtype, index=0, langid=0, length=4096):
    """Standard GET_DESCRIPTOR (bmRequestType 0x80, bRequest 6) through the hub driver."""
    req = struct.pack('<IBBHHH', port, 0x80, 0x06, (dtype << 8) | index, langid, length)
    raw = _ioctl(h, IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION, req + b'\0' * length, len(req) + length)
    return raw[len(req):]


def _string(h, port, index, langid):
    if not index:
        return ''
    d = _get_descriptor(h, port, 3, index, langid, 255)
    return d[2:d[0]].decode('utf-16-le', 'replace') if d else ''


def _decode_config(cfgd):
    rows, i, cur = [], 0, None
    while i + 2 <= len(cfgd):
        ln, ty = cfgd[i], cfgd[i + 1]
        if ln < 2:
            break
        d = cfgd[i:i + ln]
        if ty == 2:
            rows.append({'type': 'configuration', 'wTotalLength': struct.unpack_from('<H', d, 2)[0],
                         'bNumInterfaces': d[4], 'bConfigurationValue': d[5],
                         'bmAttributes': '0x%02X' % d[7], 'bMaxPower_mA': d[8] * 2})
        elif ty == 4:
            cur = {'type': 'interface', 'bInterfaceNumber': d[2], 'bAlternateSetting': d[3],
                   'bNumEndpoints': d[4], 'class': '%02x/%02x/%02x' % (d[5], d[6], d[7]),
                   'class_name': CLASSES.get(d[5], '?'), 'iInterface': d[8], 'endpoints': []}
            rows.append(cur)
        elif ty == 5 and cur is not None:
            attrs = d[3] & 3
            cur['endpoints'].append({'address': '0x%02X' % d[2], 'dir': 'IN' if d[2] & 0x80 else 'OUT',
                                     'type': ['control', 'iso', 'bulk', 'interrupt'][attrs],
                                     'wMaxPacketSize': struct.unpack_from('<H', d, 4)[0], 'bInterval': d[6]})
        elif ty == 11:
            rows.append({'type': 'interface association', 'bFirstInterface': d[2], 'bInterfaceCount': d[3],
                         'class': '%02x/%02x/%02x' % (d[4], d[5], d[6])})
        elif ty == 0x24:
            if cur is not None:
                cur.setdefault('class_specific', []).append(d.hex())
        else:
            rows.append({'type': 'other 0x%02X' % ty, 'hex': d.hex()})
        i += ln
    return rows


def _decode_bos(bos):
    caps, i = [], 5
    names = {2: 'USB 2.0 extension', 3: 'SuperSpeed', 4: 'container id', 5: 'platform', 0x0A: 'SuperSpeed+'}
    while i + 3 <= len(bos):
        ln = bos[i]
        if ln < 3:
            break
        cap = bos[i + 2]
        entry = {'capability': names.get(cap, '0x%02X' % cap), 'hex': bos[i:i + ln].hex()}
        if cap == 2:
            attrs = struct.unpack_from('<I', bos, i + 3)[0]
            entry['LPM'] = bool(attrs & 2)
        if cap == 4:
            entry['hex'] = '(container id redacted: unique per device)'
        caps.append(entry)
        i += ln
    return caps


def dump(inst):
    hub, port = _parent_and_port(inst)
    rec = {'hub_instance': hub, 'port': port}
    h = k32.CreateFileW(_hub_path(hub), GENERIC_WRITE, FILE_SHARE_READ_WRITE, None, OPEN_EXISTING, 0, None)
    if not h or h == INVALID_HANDLE:
        raise OSError(C.get_last_error(), 'cannot open hub ' + hub)
    try:
        info = _ioctl(h, IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX, struct.pack('<I', port) + b'\0' * 2048, 2052)
        dev = info[4:22]
        cur_cfg, speed, is_hub = info[22], info[23], info[24]
        addr, npipes, status = struct.unpack_from('<HII', info, 25)
        pipes = []
        for k in range(npipes):
            off = 35 + k * 11
            ep = info[off:off + 7]
            pipes.append({'address': '0x%02X' % ep[2], 'type': ['control', 'iso', 'bulk', 'interrupt'][ep[3] & 3],
                          'wMaxPacketSize': struct.unpack_from('<H', ep, 4)[0]})
        f = struct.unpack('<BBHBBBBHHHBBBB', dev)
        rec['device_descriptor'] = {'bcdUSB': '%x.%02x' % (f[2] >> 8, f[2] & 0xFF),
                                    'class': '%02x/%02x/%02x' % (f[3], f[4], f[5]), 'bMaxPacketSize0': f[6],
                                    'idVendor': '0x%04X' % f[7], 'idProduct': '0x%04X' % f[8],
                                    'bcdDevice': '%02x%02x' % (f[9] >> 8, f[9] & 0xFF),
                                    'iManufacturer': f[10], 'iProduct': f[11], 'iSerialNumber': f[12],
                                    'bNumConfigurations': f[13], 'raw_hex': dev.hex()}
        rec['connection'] = {'speed_code': speed, 'speed': SPEEDS.get(speed, '?'), 'current_configuration': cur_cfg,
                             'device_is_hub': bool(is_hub), 'connection_status': status,
                             'open_pipes_seen_by_hub': pipes}
        try:
            v2 = _ioctl(h, IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX_V2,
                        struct.pack('<IIII', port, 16, 7, 0), 16)
            _, _, protos, flags = struct.unpack('<IIII', v2)
            rec['connection']['port_protocols'] = [n for b, n in ((1, 'USB1.1'), (2, 'USB2.0'), (4, 'USB3.0'))
                                                   if protos & b]
            rec['connection']['v2_flags'] = {'device_is_operating_at_superspeed_or_higher': bool(flags & 1),
                                             'device_is_superspeed_capable_or_higher': bool(flags & 2),
                                             'device_is_operating_at_superspeedplus_or_higher': bool(flags & 4),
                                             'device_is_superspeedplus_capable_or_higher': bool(flags & 8)}
        except OSError as e:
            rec['connection']['v2_error'] = str(e)
        cfgd = _get_descriptor(h, port, 2, 0, 0, 4096)
        rec['configuration_descriptor_hex'] = cfgd.hex()
        rec['configuration'] = _decode_config(cfgd)
        if f[2] >= 0x201:
            bos = _get_descriptor(h, port, 0x0F, 0, 0, 512)
            rec['bos'] = _decode_bos(bos)
        try:
            q = _get_descriptor(h, port, 6, 0, 0, 10)
            rec['device_qualifier_hex'] = q.hex()
        except OSError as e:
            rec['device_qualifier'] = 'not returned (%s)' % e.strerror if e.strerror else str(e)
        langs = _get_descriptor(h, port, 3, 0, 0, 255)
        langid = struct.unpack_from('<H', langs, 2)[0] if len(langs) >= 4 else 0x0409
        rec['langid'] = '0x%04X' % langid
        rec['manufacturer'] = _string(h, port, f[10], langid)
        product = _string(h, port, f[11], langid)
        rec['product_redacted'] = product.split('-')[0].rstrip() + ('-<redacted>' if '-' in product else '')
        rec['serial_string'] = 'not requested (index %d)' % f[12]
        for row in rec['configuration']:
            if row.get('type') == 'interface' and row.get('iInterface'):
                row['interface_string'] = _string(h, port, row['iInterface'], langid)
    finally:
        k32.CloseHandle(h)
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', help='JSON output path (default work/n3/usb-descriptors-<utc>.json)')
    a = ap.parse_args(argv)
    ids = _dji_devices()
    if not ids:
        print('No present USB device with ' + VIDPID)
        return 1
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    result = {'tool': 'docs/n3/tools/win_usb_descriptors.py', 'utc': stamp, 'devices': []}
    for inst in ids:
        try:
            rec = dump(inst)
        except OSError as e:
            rec = {'error': str(e)}
        rec['instance'] = inst.rsplit('\\', 1)[0] + '\\<redacted>'
        result['devices'].append(rec)
    out = a.out or os.path.join('work', 'n3', 'usb-descriptors-%s.json' % stamp)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(result, fh, indent=2)
    print(json.dumps(result, indent=2))
    print('\nwritten: ' + out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
