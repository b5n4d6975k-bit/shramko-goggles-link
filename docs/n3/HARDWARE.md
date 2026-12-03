# DJI Goggles N3 — hardware discovery and safety restrictions

> **Historical vs current.** Sections 1–6 record the B001 discovery session (2026-12-03,
> 17:10–17:25), *before* DJI Assistant 2 was installed. The current state (driver bound,
> firmware verified, tools installed) is in [PROJECT.md → Current state](PROJECT.md#current-state-b002-2026-12-03)
> and in the update notes at the end of §4.

Discovery session: **2026-12-03, ~17:10–17:25 local (UTC+1)**, B001. All operations were
read-only queries of Windows (PnP, SetupAPI/CfgMgr, NDIS, storage, event log) plus standard
USB chapter-9 `GET_DESCRIPTOR` requests issued through the parent hub driver. **No vendor,
class or DUML command, no bulk transfer, no driver change, no ping/ARP was sent by us.**
Serial numbers, MAC-derived addresses and the BOS container ID are redacted.

## 1. Host

| Item | Value | Label |
|---|---|---|
| OS | Windows 11 Pro 10.0.26200 (64-bit), Norwegian locale | Verified |
| USB controller | Intel USB 3.20 xHCI (`PCI\VEN_8086&DEV_7A60`), USB 3.0 root hub | Verified |
| Path to goggles | Root hub → **ASMedia ASM107x hub** (`USB\VID_174C&PID_2074`, "Generic USB hub", USB 1.1/2.0 port protocols) → port 3 → N3 | Verified |
| GPU | NVIDIA GeForce RTX 4070 Ti, driver 32.0.16.1692 (NVENC-class GPU) | Verified |
| DJI software | At discovery time: no DJI Assistant 2 / DJI driver pack, no DJI INF in the driver store. From 17:29–17:31 the owner installed DJI Assistant 2 2.1.42 (see [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md)) | Verified |
| libusb | `libusb0.dll`, `libusbK.dll` in System32 (from unrelated libwdi installs: two libusbK INFs for non-DJI devices) | Verified |

The goggles' first enumeration on this host: `2026-12-03 17:10:10` (Kernel-PnP events 400/410).

## 2. Device identification

| Field | Value | Label |
|---|---|---|
| VID / PID | `0x2CA3` / `0x0020` (DJI; shared with Goggles 3, Goggles 2, Integra and other DJI products) | Verified |
| bcdUSB / bcdDevice | `2.10` / `0504` (USB device revision — **not** a firmware version) | Verified |
| Device class | `00/00/00` (per-interface), bMaxPacketSize0 64, 1 configuration | Verified |
| Manufacturer string | `DJI` | Verified |
| Product string (bus-reported) | `Goggles_N3-<serial redacted>`; Windows' BusReportedDeviceDesc shows `Goggles_N3 -<serial redacted>` | Verified |
| Serial string | index 3, **not requested**; Windows' instance id holds a generic-looking serial (redacted) | — |
| Speed | **High Speed (480 Mbit/s)** | Verified |
| Device qualifier | `0a061002000000400100` (other-speed config count 1) | Verified |
| BOS | USB 2.0 Extension (LPM supported); **SuperSpeed capability** (`wSpeedsSupported=0x000F`, functionality from full speed); container ID (redacted) | Verified |
| Descriptor fingerprint | device + configuration = 231 bytes, SHA-256 `467f73edfc4665762ab3c3633aff7cd25a03483d3ae7d340e4a51098147f9ee0` | Verified |

**Match with upstream evidence.** The 231-byte descriptor set is **byte-identical** to the
upstream record of an N3 on owner-reported firmware `01.00.06.00`
([n3_usb_cache.json](../research/n3/evidence/n3_usb_cache.json), Linux sysfs). This shows the
USB composition is the same; it does **not** establish this unit's firmware version
(a reporter on 0400 also described the same layout in issue #7).

**Hypothesis (SuperSpeed).** The BOS advertises SuperSpeed capability, but the device ran at
High Speed behind a USB 2.0 hub port. Whether a direct USB 3 root-port connection enumerates
at 5 Gbit/s is untested (upstream's Linux capture was also 480 Mbit/s; that port's
capability is unknown). Relevant only if bandwidth becomes a constraint (1080p H.264 at
tens of Mbit/s fits comfortably in High Speed).

## 3. Interfaces — historical, at B001 discovery (configuration 1, 213 bytes, 8 interfaces, bus-powered attr 0x80, 2 mA)

| MI | Class | Interface string | Endpoints | Windows driver (B001 discovery) | Status (B001 discovery; MI_03–07 now `libusb0_device`, OK) |
|---|---|---|---|---|---|
| IAD 0–1 | `e0/01/03` | — | — | — | — |
| 0 | `e0/01/03` RNDIS control | RNDIS Communications Control | `0x82` IN interrupt 8 B | `usbrndis6` (wceisvista.inf, in-box) | OK |
| 1 | `0a/00/00` CDC data | RNDIS Ethernet Data | `0x81` IN, `0x01` OUT, bulk 512 | (part of RNDIS) | OK |
| 2 | `08/06/50` mass storage (SCSI, BBB) | Mass Storage | `0x83` IN, `0x02` OUT, bulk 512 | `USBSTOR` (in-box) | OK |
| 3 | `ff/43/01` vendor | BULK Interface | `0x03` OUT, `0x84` IN, bulk 512 | none | **Code 28** (no driver) |
| 4 | `ff/43/01` vendor | BULK Interface | `0x04` OUT, `0x85` IN, bulk 512 | none | **Code 28** |
| 5 | `ff/43/01` vendor | BULK Interface | `0x05` OUT, `0x86` IN, bulk 512 | none | **Code 28** |
| 6 | `ff/43/01` vendor | BULK Interface | `0x06` OUT, `0x87` IN, bulk 512 | none | **Code 28** |
| 7 | `ff/43/01` vendor | BULK Interface | `0x07` OUT, `0x88` IN, bulk 512 | none | **Code 28** |

- No ADB-class, serial (CDC ACM), UVC/video or HID interface is exposed in this mode.
- MI_04 (`0x04`/`0x85`) is the interface upstream uses for DUML on Goggles 3 and that
  upstream research used for the N3 identity exchange.
- *At B001 discovery* the vendor interfaces had no driver. **Current:** the owner's DJI
  Assistant 2 installation bound DJI's `libusb0_device` 5.0.0.7 (WHQL-signed) to MI_03–MI_07;
  no driver was installed or replaced by this work.

## 4. Function-level observations

**RNDIS network (Observed).** Adapter "Ethernet 2", *Remote NDIS based Internet Sharing
Device*, status Up, reported link speed 426 Mbit/s. No DHCP server answered: IPv4 is APIPA
`169.254.x.x/16`; network profile *Public*, IPv4 connectivity *NoTraffic*. Windows' own
neighbour discovery lists one IPv6 link-local peer (MAC-derived, redacted) as *Unreachable*.
Upstream offline tracing found the stock goggles address `192.168.60.2` on `rndis0`
(Reported, [N3_USB_NETWORK.md](../research/n3/N3_USB_NETWORK.md)); we sent nothing to it.
Note: Windows itself emits DHCP/ND traffic on any new adapter; that is OS behaviour, not
traffic initiated by this work.

**Mass storage (Observed).** Disk "Linux File-Stor Gadget USB Device" (`USBSTOR\DISK&VEN_LINUX&PROD_FILE-STOR_GADGET&REV_0504`),
size 0, **No Media**, RAW. Most likely no microSD card inserted or storage not exported in
this mode (Hypothesis). Nothing was read from or written to it.

**Firmware version: not available from descriptors.** No standard descriptor carries it.
*Update (B001-A, 17:31):* after the owner installed DJI Assistant 2 (2.1.42), Assistant
identified the goggles and stored a device record with `VERSION: "01.00.0900"`
(Observed via official software, read passively from its local storage; see
[DJI_SOFTWARE_RESEARCH.md §2.3](DJI_SOFTWARE_RESEARCH.md#23-what-assistant-did-on-this-pc-observed-passive)).
**Verified later in B001-A:** the device's own `</dji>` manifest, captured passively while DJI
Assistant ran, states `firmware formal="01.00.0900"`, `ZV300_E3T` 10.00.59.41 and
`ZV300_GFSK` 48.00.07.47 ([DJI_SOFTWARE_RESEARCH.md §11](DJI_SOFTWARE_RESEARCH.md#11-passive-capture-results-2026-12-03-17451753)).
Re-check after the PC restart (17:4x): same `Goggles_N3` device on the same hub port, RNDIS
still only `169.254.x.x/16` (no DHCP), IPv6 neighbour still unreachable.

**Driver state changed after discovery (B001-A).** The Assistant installer bound DJI's
`libusb0_device` 5.0.0.7 (`oem90.inf`) to MI_03…MI_07, which are now Status OK instead of
Code 28. The tables above record the state *before* that installation.

**USB mode.** The goggles enumerated as a USB device (not host). Issue #7 reports N3 must be
set to USB client / "Wired Connection to Computer" mode for a PC connection, and that with
the display off it switches to USB host (Reported). The owner's current menu setting is not
yet recorded (owner action).

## 5. How the upstream application sees this device (read-only, Verified)

Running only the app's PnP classifier (`winpnp.dji_devices()`, `pick_device()`; SetupAPI
reads, no USB I/O) on live data:

```
bus_name: Goggles_N3 -<redacted>     (B002 correction: the real name has a space before '-'; the
                                    B001 redaction stripped it)
layout: {0: 'rndis', 5: 'bulk', 6: 'bulk', 2: 'storage', 7: 'bulk', 3: 'bulk', 4: 'bulk'}
code: zv300 verdict: not_zv902 kind: goggles
mode(): stock
pick_device verdict: not_zv902
lookup(zv300): Profile(code='zv300', name='DJI Goggles N3', path='refused', service_mode_allowed=False, supported=False, ...)
```

With verdict `not_zv902`, `goggles_usb.Goggles.open()` raises `NotGoggles3` before opening
any interface (`orchestrator/goggles_usb.py:383-384`), and the launcher prints the refusal
(`shramko_goggles_link.py:722-725`). This confirms by code + live PnP data that 1.3.2 sends
nothing to this N3 on Windows. The launcher itself was **not** run (B001 rule), and USB
traffic was not captured, so "nothing sent" rests on code reading for the step after
classification.

## 6. Commands used (reproducible)

```powershell
Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -match 'VID_2CA3' }
Get-PnpDeviceProperty -InstanceId <id> -KeyName DEVPKEY_Device_BusReportedDeviceDesc,DEVPKEY_Device_Service,DEVPKEY_Device_ProblemCode,...
Get-NetAdapter -IncludeHidden | Where-Object { $_.PnPDeviceID -match 'VID_2CA3' }; Get-NetIPAddress -InterfaceIndex <n>
Get-Disk | Where-Object BusType -eq 'USB'
pnputil /enum-drivers
Get-WinEvent -LogName 'Microsoft-Windows-Kernel-PnP/Configuration'
python -X utf8 docs/n3/tools/win_usb_descriptors.py      # hub-IOCTL descriptor dump, see the tool's docstring
python -X utf8 -c "import sys; sys.path.insert(0,'orchestrator'); import winpnp; print(winpnp.dji_devices())"
```

Full decoded output: [evidence/b001-usb-descriptors-win.json](evidence/b001-usb-descriptors-win.json).
Raw unredacted output stays in the git-ignored `work/n3/`.

## 7. Hardware safety restrictions (mandatory; from B001, in force until revised by the owner)


**Firmware preservation (D-041, permanent, 2026-12-04):** the N3 stays on 01.00.0900. No upgrade,
downgrade, refresh, recovery, automatic update or flash without separate, explicit owner approval.

Permitted: passive USB discovery; standard descriptor inspection; reading Windows device
information; reading existing logs; source analysis; public research; passive USB capture
with already-installed tools (none installed today).

Prohibited without explicit owner approval for the specific action:

1. Firmware modification or flashing; bootloader modification.
2. Writing to device storage or system partitions (and, from upstream, never `/system`).
3. Sending undocumented or unverified vendor-specific commands — in this project this
   includes **every** DUML packet (even the identity request `00/ff`) and any bulk transfer.
4. Starting the existing application's communication against N3 before its initialization
   sequence is reviewed for N3 — including `shramko_goggles_link.py`, `Goggles.open()`,
   `detect()`, `enable()`, `deploy_goggles3`, `mac/debug_usb.py`, `linux/goggles_link_linux.py`.
5. Bypassing model compatibility restrictions (`device_profiles`, `--experimental-*`).
6. Replacing USB drivers; installing Zadig, WinUSB, libusb or DJI drivers.
7. Changing device operating or USB modes.
8. Executing unreviewed third-party scripts or binaries (e.g. published N3 root tools).
9. Any operation that could permanently modify or disable the goggles.

Also: a successful USB transfer is never evidence that a command is safe; one live session at
a time; record before/after device state for any approved active step.

## 8. B003 Stage 1 — first independent communication (2026-12-03)

Owner-approved, fork-local, one read-only request; full record in
[reports/B003_REPORT.md](reports/B003_REPORT.md) §2 and [evidence](evidence/b003-stage1-summary.json).

| Attempt | Result | Evidence |
|---|---|---|
| 1 (`B003-S1-001`, 19:25) | Aborted in `open()` before any write: on DJI's `libusb0_device` each interface is its own libusb0 node and its iProduct index points at the interface string (`BULK Interface`, string 12), so the device-name check could not pass | Capture: 0 bytes of MI_04 bulk data; device saw only 5 × GET_CONFIGURATION + 2 × GET_DESCRIPTOR (string 0, string 12); no state change. USBPcapCMD re-launched itself elevated after a UAC prompt the owner accepted and had to be stopped by the owner |
| 2 (`B003-S1-002`, 20:49, owner-started elevated PowerShell) | **PASS**: `550d04332a1f1027400001c24a` (00/01 → 31/0, seq 0x2710, byte-identical to DJI Assistant's) answered after ~11 ms by 31/0 with `zv300 gl Ver.A` (31-byte payload) | Capture: exactly 1 OUT and 1 IN DUML frame on MI_04; host requests to the device: 5 × GET_CONFIGURATION, claim/release (host-side), the two bulk transfers; no risky control requests; before/after state identical; owner: goggles menu normal |

## 9. B004 — Stage 2 and passive head-tracking capture (2026-12-03)

- **Stage 2 PASS** (`B004-S2-001`): 14 Assistant-identical `00/4f` requests; manifest `zv300`,
  `01.00.0900`, `ZV300_E3T` 10.00.59.41, `ZV300_GFSK` 48.00.07.47; answered without Assistant's
  `00/51`/`00/32` prefix; capture-verified; no state change ([evidence](evidence/b004-stage2-summary.json)).
- **Head tracking:** with DJI Assistant reading MI_04, still/yaw/pitch/still phases showed only `00/82`
  at 1.0/s with one identical payload throughout ([evidence](evidence/b004-headtrack-summary.json)).

## 10. B007 — upstream 1.4.0 write-nothing check (2026-12-04 00:03 local)

The maintainer asked for this data point in issue #7. It was owner-approved, with the battery at 30 % or
more.

**Setup:**
- Program: `v1.4.0` from source (tag object `9ff5078` → `79be78b`, matching GitHub's refs), run
  **non-elevated** by the lead.
- adb: replaced by the `n3diag` adb stub, so no adb server was started.
- `SHRAMKO_GOGGLES` was unset, and DJI Assistant was closed.
- Capture: USBPcap on the N3 only, started by the owner from an elevated PowerShell (D-020) with
  `n3diag.upstream_check`.

| Run | Result | Capture (host → device in the run window) |
|---|---|---|
| `--selfcheck` | `-> DJI Goggles N3`; `USB link: … is not a Goggles 3`; FAIL only because FFmpeg was not configured | Only Windows' RNDIS (iface 0/1) and mass-storage (EP 0x02/0x83) traffic |
| normal start (`--no-update-check`) | "DJI Goggles N3 found on USB. It is not a DJI Goggles 3, so this program leaves it as it is … Nothing was sent to it"; exit 1 after 0.4 s | Same |

**Verdict (Verified):**
- Nothing was sent to the vendor interfaces MI_03–07, including the DUML interface MI_04.
- No class or vendor request was addressed to them, and no configuration change was made.
- The PnP state was identical before and after.
- The owner reported the goggles' menu as normal.
- The SET_CONFIGURATION and GET_DESCRIPTOR records at capture start are USBPcap's injected descriptors.

**Side finding:** the 1.4.0 log prints the bus name with a trailing space (`Goggles_N3 `).

Evidence: [evidence/b007-upstream140-n3-summary.json](evidence/b007-upstream140-n3-summary.json).
