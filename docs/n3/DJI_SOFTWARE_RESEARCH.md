# Official DJI software and protocol research (B001-A)

Work order B001-A (extension of B001), 2026-12-03. Scope: DJI Assistant 2 (Consumer Drones
Series), DJI Fly, official DJI USB drivers, public firmware packages and public protocol
research, as a reference for an **independently implemented** interoperable N3 path.

Method: static inspection of files on this PC, reading existing logs/configuration, the
official DJI pages, upstream's offline analysis ([docs/research/n3/](../research/n3/README.md))
and public research. **We did not launch, modify or decrypt any DJI software; sent nothing
to the goggles; replayed nothing; and copied no DJI code or binaries into the repository.**
Labels as in [PROJECT.md](PROJECT.md#evidence-labels-used-in-these-documents).

## 1. Software components and versions

| Component | Version / identity | Where | Label |
|---|---|---|---|
| DJI Assistant 2 (Consumer Drones Series), Windows | `V2.1.42.0` (DJI page date 2026-09-22). Installer `DJI Assistant 2(Consumer Drones Series) 2.1.42.exe`, 371,372,808 B, SHA-256 `95766b985f38658b3aa8ed7c0b79bada38b9c9571111e55a2f1225349a8c5d33`, Authenticode **Valid**, EV signer "Shanghai Feilai Information Technology Co., Ltd." (GlobalSign EV CA), DigiCert timestamp | Downloaded by the owner 17:27, installed 17:29–17:31 to `C:\Program Files (x86)\DJI Product\DJI Assistant 2 (Consumer Drones Series)\` (1,122 files, 970 MB) | Verified |
| Same installer in upstream research | Same SHA-256 as upstream's analysed installer ([N3_ASSISTANT_CONTROL.md](../research/n3/N3_ASSISTANT_CONTROL.md)) | — | Verified (hash match) |
| DJI USB bulk driver | `DEVICE_BULK.inf`, provider "libusb-win32", `5.0.0.7` (2024-03-27), service `libusb0_device`; now in the driver store and bound to N3 MI_03…MI_07 | `Drivers\Drivers_Other\BULK_DRIVER\` | Verified |
| Other bundled drivers (not bound to N3) | `DJI_BULK` (`libusb0_dji`, older pack), VCOM, Vision, WinUSB INF, FTDI, CP210x, STM VCOM, RockUSB | `Drivers\` | Verified (present) |
| Assistant runtime | `DJIService.exe` (Qt 5.14.2 native service; per-product plugins in `DJIEngine\DJIServices\`, incl. `DJIGlsService.dll` 6,875,136 B — same size as upstream's analysed copy), `DJIBrowser.exe` (Electron UI, `DJIApp\app.asar`), `DJISimulatorUI.exe` | install dir | Verified |
| DJI Fly | Android/iOS `V1.21.18` is current on DJI's N3 page; upstream analysed exactly `1.21.18` (code `3132440`) offline. Not installed on this PC (mobile app). | [DJI downloads](https://www.dji.com/goggles-n3/downloads) | Reported |
| N3 firmware | DJI page lists N3 release notes dated 2026-10-20 (no version on the page). Public OTA modules 0112–1000 are plain and analysable, 1100/1300 are `UFIE`-encrypted ([version matrix](../research/n3/N3_VERSION_MATRIX.md)) | — | Reported |
| **Firmware on the owner's N3** | **`01.00.0900`**, from the device record that Assistant stored in its local storage after it identified the connected goggles (see §2.3) | `%APPDATA%\DJIAssistant2\Local Storage` | Observed via official software, then **Verified** from the device's own manifest in the B001-A capture (§11) |

## 2. Relevant files and findings

### 2.1 How the official software identifies N3 and Goggles 3

- **Model strings (Verified, static).** `DJIService.exe`, `DJIGlsService.dll` and
  `DJIGlsAccessoriesService.dll` contain `zv300_gl`, `ZV300_E3T`, `ZV300_GFSK` and an RTTI
  name `ZV300ProductConfig`; Goggles 3 appears as `zv902_gl`, `ZV902_E3T`, `ZV902_GFSK`.
  `app.asar` contains all four goggles codes (`zv300/zv900/zv901/zv902`, ~84 times each).
  Interpretation (Hypothesis, consistent with Reported evidence): the device is identified
  by model code from the DUML identity reply (`E3T ZV300 …`), with two sub-modules —
  **E3T** = main goggles system (matches the identity text), **GFSK** = the separate radio
  module (matches `zv300_1403` GFSK in the version matrix). N3 and Goggles 3 share one
  goggles plugin (`DJIGlsService.dll`) with a per-model product configuration.
- **App profile (Reported).** `app.asar` maps `Gl_zv300_gl` → page `GLASS`, initial view
  `#/upgrade`; the goggles page has firmware upgrade, flight-log export and data
  maintenance, **no live-video or simulator view** ([N3_ASSISTANT_CONTROL.md](../research/n3/N3_ASSISTANT_CONTROL.md)).
- **USB identity is shared.** The bulk driver INF binds the same `VID_2CA3&PID_0020&MI_03…07`
  hardware IDs for every DJI product using that composition (driver release note V4.7.8,
  2020) — the driver cannot distinguish N3 from Goggles 3; only the bus product string
  (`Goggles_N3` vs `Goggles3`) and the DUML identity can.

### 2.2 Shared vs model-specific components

| Shared across DJI products | N3-specific (as far as found) |
|---|---|
| `libusb0_device` bulk driver, VID:PID `2CA3:0020`, vendor class `ff/43/01` | `ZV300ProductConfig`, `zv300_gl` profile, `ZV300_E3T`/`ZV300_GFSK` module names |
| `DJIService.exe` routing core, WebSocket API on `localhost:19870/19871` (Verified listening on `::` port 19870 while Assistant runs) | Goggles page rules selecting the newer upgrade component and `flight-log-v4` for `zv300_gl` (Reported) |
| `DJIGlsService.dll` routes: `/upgrade`, `/controller/upgrade`, `/controller/module_activate`, `/controller/flight_record`, `/controller/p4_ext`, `/config/glass`, `/controller/config/user`, `/data_clean` — the same set appears in the stored N3 device record (Observed) | — |
| `dbus_pc.json` (Verified): for some aircraft families it maps `2CA3:0020` **interface 5 → "v1"** (DUML v1) and **interface 3 → "dbus"**, self address type 10 / index 7 (PC). No goggles entry. | Which MI Assistant uses for the N3 is **not** established (to be observed by capture) |

### 2.3 What Assistant did on this PC (Observed, passive)

- Installing Assistant installed and bound `libusb0_device` on the N3 vendor interfaces
  (previously Code 28) and started `DJIService.exe` + `DJIBrowser.exe` at 17:31. This was
  the owner's installation, not a step of this work order; it is a host driver change on
  the vendor interfaces.
- Within seconds Assistant **identified the N3 over USB** and stored a device record with
  the eight goggles routes, the serial number (not reproduced), `UPGRADING: false` and
  `VERSION: "01.00.0900"`. The traffic itself was captured later, after the owner installed
  USBPcap: see §11.
- RNDIS counters: 0 unicast packets sent/received, 47 broadcast sent (Windows DHCP/ND).
  Assistant does **not** use the RNDIS network for identification (Observed for this window).
- `DJIService.exe` holds HTTPS connections to DJI/CloudFront servers (firmware catalogue,
  account, telemetry — content not inspected). The goggles page opens on **firmware upgrade**.
- Assistant logs (`%APPDATA%\DJI Assistant 2\Consumer\log\*.log`, `DJIApp\ui_ass2.log`) are
  **encrypted/encoded**; they were not decrypted (B001-A restriction).
- `DJIData\auth.ini` holds account/serial keys (values not read into this repository).

### 2.4 Video, decoding, simulator and head-tracking references

| Reference | Finding | Label |
|---|---|---|
| `/controller/live_video/`, `/controller/fpv_live_video/`, `/controller/h1_live_video/`, `/controller/simulator/` in shared frontend | Declared in the multi-product JS; **not registered** by the goggles plugin | Reported (upstream), strings Verified present (`live_video` ×8 in `app.asar`) |
| `start_lite_simulator` | Launches the local PC program `DJISimulatorUI.exe` (aircraft simulator); no frame transport to goggles | Reported (upstream trace); file present (Verified) |
| N3 firmware simulator path | DUML `0b/53` simulator stream parser present, but `simulator` media work mode **disabled** and its library a **stub** in 0600; 0900/1000 comparisons the same | Reported |
| N3 native player | Network-source player driven only by local UI IPC | Reported |
| DJI FAQ | Flight simulators: **not supported**; no HDMI in/out; head/motion control **requires RC Motion 3** | Reported (DJI) |
| DJI specs | Single 3.5-inch 1920×1080 screen, **up to 60 Hz**, FOV 54°; records 1080p60 | Reported (DJI) |

Head tracking: DJI documents N3 motion control only through the RC Motion 3; no goggles-IMU
head-tracking feature or data path was found in the official software. **Unknown** whether
the goggles have a usable IMU.

## 3. Protocol evidence

**DUML v1 framing (Reported, public; implemented independently upstream in
`orchestrator/duml.py`):** `0x55`, 10-bit length + version, header CRC8 (seed `0x77`),
sender/receiver as type/index, 16-bit sequence, attribute byte (request/ack bits), `cmd_set`,
`cmd_id`, payload, CRC16 (seed `0x3692`). PC = type 10. Goggles = type 28 (indices 0/1/…).
Sources: [goggles-bridge PROTOCOL.md](https://github.com/Ammaar-Alam/goggles-bridge/blob/b307f4d08f3c361a5b823094d487328dd7d08738/docs/PROTOCOL.md),
[samuelsadok/dji_protocol](https://github.com/samuelsadok/dji_protocol).

**Initialization / capability negotiation:**

| Step | Goggles 2 / Integra (Virtual Flight, stock) | Goggles 3 (this product) | N3 |
|---|---|---|---|
| Heartbeat `00/00` | yes, every 500 ms | — | answered (0600, Reported) |
| Identity `00/ff` to 28/1 | `E3T ZV900/ZV901` | `E3T ZV902` | `E3T ZV300 AC <build>` (0600), `zv300`/`01.00.0500` (0500) |
| Simulator mode `0b/1a` | enables Virtual Flight | rejected | not tested; firmware mode disabled (Reported) |
| Video `0b/53` host→goggles | 32-byte header + ≤978 B H.264 per fragment | not used | parser present, pipeline disabled (Reported) |
| ADB enable `07/64` WMS `0x1B` | — | works (temporary root) | no-op (0500, 1100) |
| Capability query | — | — | Assistant's table manager (`DJIParameterTableView`) sends table commands via a host builder (op `0xe9`); runtime N3 table list unknown (Reported) |

**PC OTG vs mobile OTG (Reported, DJI FAQ + public research):**

| | PC mode ("OTG Wired Connection to Computer", Settings → About) | Mobile mode ("OTG Wired Connection to Mobile Device") |
|---|---|---|
| USB role | Goggles = USB **device** | Goggles start as USB **host**, then a vendor request (`bmRequestType 0x40`, `bRequest 0x51`) triggers a role swap (Apple MFi phones) |
| VID:PID | `2CA3:0020` (Verified here) | `2CA3:1002` (samuelsadok) |
| Interfaces | RNDIS, mass storage, 5× vendor bulk `ff/43/01` (Verified) | `iAP` (`ff/f0`) + `com.dji.logiclink` (alt 1: bulk `0x82` IN / `0x02` OUT) |
| Transport | DUML v1 on bulk; RNDIS IP `192.168.60.2` | Port-multiplexed stream (`55 CC`, port, length): port 30000 IN = DUML, 22345 OUT = DUML, 22346 IN = **raw H.264 from goggles** |
| Video | No inbound path found | **Outbound only** (goggles → phone), needs two DUML start commands repeated every 5 s; N3 verified by that author |
| DJI note | Disable OTG option when not in use (can affect flight performance) | same |

Android-phone behaviour: undocumented (samuelsadok: unknown). The firmware's OTG manager
handles a two-byte status for "mobile and PC" (`OtgManager::handleOtgStatusPushSupportMobileAndPc`,
Reported) — a state-changing path, not a query.

## 4. Differences between N3 and Goggles 3 (relevant to this project)

| | Goggles 3 | N3 |
|---|---|---|
| Assistant model id | `zv902_gl` / `ZV902_E3T` | `zv300_gl` / `ZV300_E3T` (own `ZV300ProductConfig`) |
| Display | dual micro-OLED 1080p, up to 100 Hz | single LCD 1080p, **up to 60 Hz** |
| Head tracking | goggles IMU (used by this product via Eyepiece POSE) | motion control via RC Motion 3; goggles IMU access unknown |
| DJI Fly screen mirroring | listed for Goggles 3 (Fly capability map, Reported) | **not listed** |
| Stock PC composition | varies; this product enables ADB via `07/64` | RNDIS+storage+bulk; `07/64` no-op |
| Current owner firmware | — | `01.00.0900` (plain OTA, offline-analysable; E420Z's claimed root route targets exactly 0900 — unverified) |

## 5. Potential communication pathways for PC → N3 video

| # | Pathway | Status | Notes |
|---|---|---|---|
| P1 | DUML v1 simulator stream `0b/1a` + `0b/53` on MI_04 (Goggles 2 method) | **Potentially blocked** | Firmware parser exists, but mode disabled / library stub (0600–1000, Reported). Testing would send undocumented commands — not authorized. |
| P2 | Stock network player over RNDIS (`192.168.60.2`) | **Unknown** | Player exists; no PC-reachable source-select/start operation found (Reported). |
| P3 | Assistant table commands / goggles plugin routes | **No evidence** | Routes are maintenance (upgrade, logs, data clean, activation, parameters). |
| P4 | Mobile-mode logiclink ports (22345/22346/30000) | **Outbound video only** | No inbound media port documented. |
| P5 | Temporary root on 0900 + goggles-side receiver (E420Z-style: stock `dji_blackbox` log-export command injection over RNDIS, `/vendor` writes) | **Unknown, high risk** | Now firmware-matched to the owner's 0900 (claim, unverified). Bypassing access controls is outside B001-A; needs explicit owner decision and a separate risk review. |
| P6 | DJI Fly-style screen mirroring | **Not available for N3** | Fly's capability map lists Goggles 3 only (Reported). |

Conclusion: **no inbound video interface is established on stock N3 firmware.** The
composition exposes no video-class interface; the only firmware-level inbound stream code
found (simulator) is disabled.

## 6. Comparison with Shramko Goggles Link

| Topic | Official software | Shramko Goggles Link (1.3.2) |
|---|---|---|
| Driver | Installs `libusb0_device` 5.0.0.7 on MI_03–07 | Supports `libusb0_device`, `libusb0_dji`, stock libusb0, WinUSB; binds WinUSB itself only for zv902/unknown (`goggles_usb.py:1-15`, `shramko_goggles_link.py:726-751`) |
| Model identification | DUML identity → `ZV300_E3T` etc. | PnP bus name/layout first (`winpnp.dji_devices`), DUML identity only for zv902/unknown; N3 refused before any packet (Verified on this device) |
| Control interface | MI_03/MI_05 roles per product (`dbus_pc.json`); goggles MI not yet observed | MI_04 `0x04/0x85` |
| Exclusive access | `DJIService.exe` keeps running and may hold the interface | `UsbBusy` handling closes DJI Assistant (`winpnp.close_dji_assistant`) — relevant once N3 is supported |
| Video to goggles | none for N3 | Eyepiece over ADB (Goggles 3 only) |

## 7. Required diagnostic tools

| Tool | Purpose | Status |
|---|---|---|
| Wireshark + tshark, USBPcap | Passive USB capture of Assistant ↔ N3; offline decoding | **Installed by the owner** after B001-A (Wireshark/tshark 5.0.0, USBPcapCMD 1.5.4.0, driver running, PC restarted). `tshark -D` does not list USBPcap here; `USBPcapCMD.exe` is used directly. |
| DUML parser | Decode captured frames | Fork-local [tools/duml_capture_summary.py](tools/duml_capture_summary.py) using upstream `orchestrator/duml.py` CRCs (no third-party dissector used) |
| Python venv (`pytest`, `pyusb`, `ruff`) | Gates and analysis scripts | Installed in B002 (`.venv`, CI pins) |

## 8. Reproducible passive capture procedure (executed 2026-12-03, results in §11)

Pre-conditions: owner approval to install Wireshark with USBPcap; N3 connected **directly**
to a root port in PC OTG mode; no Shramko Goggles Link instance running; goggles in their
normal menu. **We send nothing; captures are never replayed; raw captures stay in the
git-ignored `work/n3/captures/` because they contain the serial number.**

1. Identify the root hub and device address without the interactive menu:
   `USBPcapCMD.exe --extcap-interfaces` (lists `\\.\USBPcapN`), then
   `USBPcapCMD.exe --extcap-interface \\.\USBPcap1 --extcap-config` and find the composite
   device whose children are *Remote NDIS…, USB Mass Storage Device, Linux File-Stor Gadget,
   MI03…MI07* (on this PC: address **13**; the address can change after re-plugging).
2. Capture only that device, full packets:
   `USBPcapCMD.exe -d \\.\USBPcapN --devices <addr> -s 65535 -b 1048576 -o work\n3\captures\<scenario>.pcap`
   (stop with Ctrl+C), or tshark: `tshark -i \\.\USBPcapN -w work\n3\captures\<scenario>.pcapng -a duration:90`.
   Use `--inject-descriptors` so the file carries the descriptors.
   As executed (PowerShell, capture process started hidden and stopped with `Stop-Process`
   after the scenario; the last record may be truncated, tshark tolerates it):
   `Start-Process USBPcapCMD.exe -ArgumentList '-d','\\.\USBPcap1','--devices','13','--inject-descriptors','-s','65535','-b','8388608','-o',<file>`.
   Packets injected by `--inject-descriptors` (GET_DESCRIPTOR/SET_CONFIGURATION at t≈0) are
   synthetic, not bus traffic.
3. Scenarios (one file each, 60–90 s, timestamps noted; S0, S2 and a repeat/shutdown run S3
   were executed, S1 and the goggles power-off step of S4 were not needed/not done):
   - **S0** Assistant fully closed (end `DJIBrowser.exe` and `DJIService.exe` via its UI), goggles idle → baseline.
   - **S1** Unplug/replug with Assistant closed → Windows enumeration only.
   - **S2** Start Assistant, wait for the N3 to appear, **click nothing**.
   - **S3** Open only the goggles page's information views. **Do not** press Upgrade,
     Firmware, Log export, Data clean, Activate, Restore or any setting.
   - **S4** Close Assistant; then switch the goggles off with the cable in.
4. Analyse offline:
   `tshark -r <f> -Y "usb.transfer_type==0x03 && usb.capdata" -T fields -e frame.time_relative -e usb.endpoint_address -e usb.capdata > <f>.tsv`,
   then a fork-local script splits `55…` frames, checks CRC8/CRC16 with `duml.py`, and
   tabulates per endpoint: sender/receiver, `cmd_set/cmd_id`, attribute, length, timing.
   Compare: which MI/endpoints Assistant uses, the identity/version exchange, any capability
   or table enumeration, heartbeat rate, behaviour on S4.
5. Redact before committing any derived table: serial numbers, MAC-derived values, account
   tokens; replace payload bytes of unknown commands with lengths only.

## 9. Technical risks and uncertainties

1. **Firmware upgrade risk (high).** Assistant opens the N3 page on firmware upgrade and is
   online; an accidental upgrade would move the device to an encrypted-payload build
   (1100/1300) and invalidate all 0900 analysis. Do not upgrade; consider keeping
   Assistant closed when not capturing.
2. **Driver change already happened.** `libusb0_device` is now bound to MI_03–07; the vendor
   interfaces are usable by any libusb0 program on this PC, including the upstream app (which
   still refuses N3). Uninstalling Assistant does not necessarily remove the driver package (`oem90.inf`).
3. **Exclusive access.** While `DJIService.exe` runs, other programs may get `UsbBusy`.
4. **Firmware fact source.** `01.00.0900` comes from Assistant's stored record (strong but
   indirect); owner's menu reading still to confirm.
5. **Static coverage.** Assistant's native transport (which MI, which commands on connect)
   is not traced statically; only a capture can show it. Encrypted logs remain opaque by choice.
6. **Licensing.** Static inspection of DJI files for interoperability: we record names,
   sizes, hashes and short identifiers only; no DJI code, resources or binaries enter the
   repository (AGPL project).
7. **Privacy.** Assistant stores the goggles' serial and account fields locally and talks to
   DJI servers.
8. **USBPcap** filter driver can affect USB devices on the filtered root hub; install/remove
   is a system change.

## 10. Recommended next experiments (each needs owner approval where marked)

1. Owner: confirm firmware `01.00.09.00` in Settings → About and record the OTG setting.
   Do not upgrade.
2. **[Approval: install]** Wireshark + USBPcap; run capture scenarios S0–S4 (§8) with the
   owner operating Assistant. Analyse offline; document Assistant's N3 channel, identity and
   any capability/table exchange.
3. Offline, no device: compare the public 0900 system image against upstream's 0600 findings
   (simulator mode, media library, OTG manager, `dji_blackbox` log export), using LAP87's
   per-build tables to pick the changed files. Obtaining the archive is a **download
   (approval)** and must come from an official or hash-verified source.
4. Offline: review E420Z's current code against 0900 (access mechanism, every write, rollback,
   listeners), extending [N3_ROOT_RISKS.md](../research/n3/N3_ROOT_RISKS.md) — read only, no execution.
5. Decision gate (owner + reviewer): stock route (P1/P2 research) vs temporary-access route
   (P5) vs stop.

## 11. Passive capture results (2026-12-03, 17:45–17:53)

Captures: USBPcapCMD on `\\.\USBPcap1`, **device 13 only** (the N3; keyboard, mouse, headset,
webcam and other devices on the same root hub excluded). Raw files in git-ignored
`work/n3/captures/`; redacted summary:
[evidence/b001a-assistant-discovery-summary.json](evidence/b001a-assistant-discovery-summary.json).
Decoder: [tools/duml_capture_summary.py](tools/duml_capture_summary.py) (offline; all frames
CRC-valid). DJI Assistant was launched by the agent with the owner's authorization and closed
via its window close; nothing was clicked inside it; no firmware action.

| Run | What | Result |
|---|---|---|
| S0 | 30 s, Assistant closed | 0 DUML frames. Only Windows USBSTOR polling (Test Unit Ready → Check Condition / Request Sense, ~1/s, "No Media") and RNDIS encapsulated-command + interrupt keep-alives. No traffic on MI_03…MI_07. |
| S2 | Launch Assistant, 120 s idle, close | **361 DUML frames**, all on **MI_04** (OUT `0x04`, IN `0x85`). RNDIS data: 0 unicast either way (9 Windows broadcasts). |
| S3 | Repeat: launch, 60 s, close, 45 s | 209 frames, **identical sequence**; traffic stops at the window close with no goodbye/reset message; afterwards only USBSTOR/RNDIS keep-alives. |

**Verified device identity.** Product string `Goggles_N3`, same 231-byte descriptor set, and the
device's own replies: `00/01` → `zv300 gl Ver.A` (from 31/0) / `zv300 gl Ver.02` (from 28/5);
`00/4f` → the `</dji>` firmware manifest `device id="zv300"`, **`firmware formal="01.00.0900"`**,
modules `ZV300_E3T` 10.00.59.41 (build 2026-03-25, address `0x1c01` = type 28 index 1) and
`ZV300_GFSK` 48.00.07.47 (build 2026-01-13, address `0x0e03`). Upstream's own
`duml.parse_version()` parses this reply as `('zv300', '01.00.0900')` (offline).

**Discovery sequence (PC address 10/1, then 10/0), as observed:**

| # | Request (PC → goggles) | Reply | Meaning (label) |
|---|---|---|---|
| 1 | `00/01` to 31/0, empty | 31 B, `zv300 gl Ver.A` | version/identity query (Observed) |
| 2 | `00/51` to 28/2, payload `04` | 21 B, contains the serial | device info (Observed; serial withheld) |
| 3 | `00/32` to 28/4, attr `0x42`, payload `00`, then `31 31 00 00 00` | 2 B, then 60 B with the serial | (Observed; content withheld) |
| 4 | `00/4f` to 28/5, payload `01 00 <i> 00 00 e8 03 00 00`, i = 0…13 | 14 × ≤265 B | chunked manifest: a binary `IM*H` container (chunks 0–2) followed by the `</dji>` firmware/upgrade XML (Observed) |
| 5 | `00/4a` to 28/1, 7 B = year(LE16) month day hour min sec of the PC clock | 1 B `00` | **sets the goggles' date/time** (Hypothesis from payload; a state change made by DJI's software) |
| 6 | `00/01`, `00/ff` to **25/2** (from 10/0) | `bsp001…`; `NAVI dji aircraft 20220411` | a second DUML node inside the goggles (type 25, index 2) (Observed) |
| 7 | `03/e0`, `03/e5`, `03/e9` (`ffff`), `03/e1` ×15, `03/e2` ×2 to 25/2 | 2–61 B | parameter-table enumeration; names seen include `i2c2_recovery_count` and **`headtrack_config_param.force_send_open`** (Observed) |
| 8 | continuous: goggles 28/5 → PC `00/82` (64 B, starts `ZV300`) ~1 Hz; PC acks `00/82` attr `0x80` payload `00` | — | status push / keep-alive while Assistant runs (Observed) |

Not observed: `00/ff` identity to 28/1 (the upstream app's only allowed request to unknown
devices), `07/64` ADB enable, `0b/1a` simulator, `0b/53` video, any vendor control request,
any RNDIS IP traffic, any bulk traffic on MI_03/MI_05–07.

**Comparison with Shramko Goggles Link.** The four-step handshake in
`orchestrator/duml.py:123-142` (`enable_plan()`: `00/01`→`0x1F`, `00/51 04`→`0x5C`,
`00/32 00` and `00/32 "11\0\0\0"`→`0x9C` attr `0x42`, `00/4f 01 00 i 00 00 e8 03 00 00`→`0xBC`)
is **byte-for-byte the same** as DJI Assistant's discovery requests to the N3: the 18 whole frames
(`00/01`, `00/51`, `00/32` ×2, `00/4f` ×14) equal `enable_plan()[:18]` in both captures, including
seq `0x2710–0x2721` and CRCs (verified in B002). Assistant read 14 manifest chunks; the app may send
up to 24 (i = 14…23 never observed). The N3 answered every request that was sent. This
is evidence of what DJI's own software sends during discovery; it does **not** authorize this
project to send them, and it says nothing about `07/64` or video.

**Implications.**
- Identity and firmware can be read by the same mechanism the official software uses on every
  connect — a candidate for a future, separately approved read-only identification step.
- The parameter-table node 25/2 lists a head-tracking configuration parameter: a lead for the
  head-tracking question (Unknown → needs offline analysis, no writes).
- No inbound video channel appeared in normal Assistant operation.
