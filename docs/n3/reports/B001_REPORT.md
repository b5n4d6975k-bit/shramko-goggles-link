# B001 report — project initialization, source analysis and hardware discovery

Date: 2026-12-03. Branch `feature/dji-n3-support`, base `ae539e7` (= `upstream/main` = release
1.3.2 + PR #84). Author: Claude Code (Opus 5.5) for the project owner. Status: **delivered,
awaiting technical review.** No application source was changed; no command was sent to the
goggles by this work. Extended by work order **B001-A** (official DJI software research);
see §13 and [DJI_SOFTWARE_RESEARCH.md](../DJI_SOFTWARE_RESEARCH.md).

## Corrections after review (B002, 2026-12-03)

The technical review accepted B001/B001-A subject to these corrections. Statements below that
describe the PC *at B001 discovery time* (17:10–17:25) are kept as history; the current state is
in [PROJECT.md → Current state](../PROJECT.md#current-state-b002-2026-12-03).

| Topic | At B001 discovery | Current (B002) |
|---|---|---|
| Diagnostic tools | pytest, pyusb, ruff, FFmpeg, Wireshark/tshark, USBPcap missing | All present: `.venv` (Py 3.14.2 + CI pins), FFmpeg 9.1 in `work/tools/`, Wireshark/tshark 5.0.0 + USBPcap 1.5.4.0 (owner-installed) |
| Vendor-interface driver | none, Code 28 on MI_03–07 | DJI `libusb0_device` 5.0.0.7 on MI_03–07, installed by the owner's DJI Assistant install |
| Firmware | unknown; then `01.00.0900` from Assistant's stored record | **Verified `01.00.0900`** from the device manifest in a passive capture |
| Passive captures | not possible | Done: S0 baseline, S2 discovery, S3 repeat + shutdown (N3-only) |
| Observed Assistant communication | inferred from its stored record | Captured and decoded: MI_04 DUML, sequence in [DJI_SOFTWARE_RESEARCH.md §11](../DJI_SOFTWARE_RESEARCH.md#11-passive-capture-results-2026-12-03-17451753) |
| Device state changed by official software | not recorded | Driver binding on install; Assistant sends `00/4a` with the PC's date/time on connect (2 of 2 captures; that it *sets the clock* is a Hypothesis from the payload); the goggles push `00/82` about once per second while a host reads MI_04 (first push arrived before any PC reply) and the PC acknowledges each |
| Upstream gates | only G1, G6, LINKS run | G1–G6 + LINKS pass (G3/G4 under the fork-local hardware guard) |
| Scope of evidence | — | Shows identification, USB transport and DUML compatibility **during DJI Assistant communication** only; not independent app communication, inbound video, ADB access or head tracking |

## 1. Executive summary

- The physical **DJI Goggles N3 was discovered passively on Windows 11**: VID:PID `2CA3:0020`,
  product `Goggles_N3`, bcdDevice `0504`, High Speed, one configuration with 8 interfaces
  (RNDIS 0–1, mass storage 2, vendor bulk `ff/43/01` 3–7). At discovery the vendor interfaces had **no
  driver** (Code 28); DJI's `libusb0_device` was bound later by the owner's Assistant install. The 231-byte descriptor set is **byte-identical**
  (SHA-256 `467f73ed…9ee0`) to upstream's record of an N3 on firmware 01.00.06.00.
- **Firmware: `01.00.0900`** — not readable from descriptors; first seen in DJI Assistant's
  stored record, then **verified from the goggles' own firmware manifest** in a passive USB
  capture (B001-A, §13): `ZV300_E3T` 10.00.59.41, `ZV300_GFSK` 48.00.07.47. Upstream's detailed analysis was on 0600; 0900 is the build the
  third-party root tool claims.
- The upstream app (1.3.2) **refuses N3 by design**: the read-only PnP classifier returns
  `zv300` / `not_zv902` on this live device, so `Goggles.open()` stops before any packet.
- **Why N3 is unsupported:** the Goggles 3 ADB-enable command is a no-op on N3 (0500,
  1100); no stock PC-video input has been found in firmware 0600/0900/1000; the only claimed
  PC→N3 video (E420Z) uses a stock-service command injection for temporary root on firmware
  0900 only, writes `/vendor`, and is unverified.
- **Feasibility:** detection Verified; DUML transport Likely feasible; stock video
  Potentially blocked; rooted video Unknown (high risk); head tracking Unknown.
- **Recommendation:** keep `zv300` refused in the product; B002 = owner facts (firmware,
  USB mode), approved tool setup and full offline gate baseline, offline review of the
  current E420Z code against the owner's firmware, and a route-decision gate — still no
  active device commands unless individually approved.

## 2. Repository findings

Verified: `git status` clean; branch `feature/dji-n3-support` tracking
`origin/feature/dji-n3-support`; `origin` = `b5n4d6975k-bit/shramko-goggles-link`, `upstream`
= `AndriiShramko/shramko-goggles-link`; `git fetch upstream` → 0 commits ahead of HEAD.
257 tracked files.

| Area | Finding | Reference |
|---|---|---|
| Languages / build | Python PC side; C receiver via NDK r26+; PyInstaller one-file; Swift macOS helper | `AGENTS.md`, `goggles-mods/build.sh`, `packaging/` |
| USB | pyusb over DJI libusb0 forks, stock libusb0, WinUSB (ctypes), libusb1 on macOS/Linux; DUML on MI_04 `0x04/0x85` | `orchestrator/goggles_usb.py:1-35, 341-431` |
| Detection | PnP grouping and model classification before any packet; bus-name rules; two-goggles guard | `orchestrator/winpnp.py:202-351`, `orchestrator/device_profiles.py:81-109` |
| Device commands | DUML frame/CRC; identity `00/ff`; Goggles 3 handshake `00/01,00/51,00/32,00/4f`; enable `07/64` to WMS `0x1B` | `orchestrator/duml.py`, `docs/wip/train-plan/00-common.md:323-330` |
| Video | Desktop capture → NVENC/AMF/QSV/x264 H.264 (1080p, 1 ref, no B, AUD, 4-bit frame_num) → Eyepiece protocol over `adb forward` TCP 42420 | `eyepiece-pc/`, `docs/ARCHITECTURE.md` |
| Head tracking | Eyepiece `POSE` (0x81) from goggles → opentrack UDP 4242 | `eyepiece-pc/eyepiece_pc.py`, `docs/ARCHITECTURE.md` |
| Firmware dependencies | Goggles 3 SELinux `/dev/mem` patch keyed to known builds; receiver hooks the stock UI | `orchestrator/deploy_goggles3.py`, `00-common.md` rule 4 |
| Init / shutdown | service mode → adb → `/vendor` rw push (checksummed) → ro → inject → forward → stream; watchdog, deadman, `--uninstall` | `shramko_goggles_link.py:643-818`, `orchestrator/deadman.py` |
| Error handling | Typed exceptions, waiting loops with hints, logs in `%LOCALAPPDATA%` | `shramko_goggles_link.py:467-585` |
| Model restrictions | `zv902` only; `zv300` → `refused`; `zv900/901` → experimental bridge | `device_profiles.py:30-38` |
| N3 references | `docs/research/n3/` (24 reports + evidence), `device_profiles.py`, `README`, `CONTRIBUTING.md:20`, `t4-integra-models.md:17-18` | — |
| Relevant history | `d428891`/`be07560` N3 pack (PR #20, moved from `docs/n3/`); `4f28ca3`, `88de74d`, `3d65485`, `909acfa` 1.3.0 model guards; `2ec0a05`..`4902b08` N3 version matrix (PR #70/#81/#84); `ecea7ca` experimental bridge | `git log` |
| Agent rules | `CLAUDE.md`/`AGENTS.md`/`llms.txt`/`.github/` are maintainer-owned; G6 flags edits as NOTICE | `AGENTS.md`, `scripts/scan_injection.py` |

Details: [ARCHITECTURE.md](../ARCHITECTURE.md) §1.

## 3. Upstream N3 development status

- **Issues:** #7 (open, main N3 thread: 0500 handshake + no-op enable, `0x60-0x6F` scan
  harmless, USB-client-mode tip, 1100 log, 0400 macOS detect/refuse), #2 (closed, logs),
  #49 (0900, 1.2.0 refused), #66 (1.3.0 refuses N3, logs). **PRs:** #20/#46 research pack,
  #70/#81 version matrix, #84 gist link — all docs; **no N3 code PR exists.** Releases:
  1.3.0–1.3.2 (2026-12-02) add the model guard. No upstream branch is N3-specific.
- **Discussions** #10/#18 (Reported): Zethrus (pack), plisek98 (research files on a fork
  branch, no PR), E420Z (claims PC→N3 video on 0900, 2026-12-03). The maintainer has no N3,
  gives no date, and requires: fork → PR to protected `main`; read-only research; no unknown
  commands; no probe scripts in the product; contributors state licence, what is written to
  the goggles and how to undo it; agent-steering/CI/install files maintainer-only; changes to
  what is sent to goggles go through a separate goggles-safety review.
- Maintainer request in #7 (2026-12-02): an N3 log from 1.3.1 on Windows showing the refusal
  would be welcome. Our live-PnP check covers the classification part without running the
  launcher.

Details and the attempt table: [RESEARCH.md](../RESEARCH.md).

## 4. Local environment findings

| Tool | State | Relevance |
|---|---|---|
| Git 2.52.0 | OK | required |
| PowerShell 5.1.26100 | OK | discovery |
| Python 3.14.2 | OK (CI uses 3.13; ruff target py311) | required |
| pip packages `pytest`, `pyusb`, `ruff` | **missing** at B001 (installed in `.venv` in B002) | gates G3/G4/G5, USB code |
| Node.js 26.13.1 | OK | not used by this repo |
| FFmpeg | **missing** at B001 (9.1 in `work/tools/` since B002) | G2 sender self-test, video tests (release bundles its own) |
| Wireshark / tshark / USBPcap | **missing** at B001 (owner-installed during B001-A) | passive USB capture |
| ADB (platform-tools) | **missing** | only if an N3 route exposes ADB |
| Android NDK r26+, bash | **missing** (Git Bash used by the agent harness only) | receiver builds |
| Rust, C/C++ (MSVC/gcc/clang), CMake | **missing** | not needed by this repo |
| gh CLI | **missing** | public GitHub API via curl was sufficient |
| USB utilities | `pnputil` (in-box); USBView/USBTreeView missing; replaced by a fork-local read-only script | discovery |
| GPU | RTX 4070 Ti (NVENC) | encoder path |
| DJI Assistant 2 / DJI USB driver | not installed at discovery; **installed by the owner at 17:29–17:31** (2.1.42, `libusb0_device` 5.0.0.7 now bound to MI_03–07) | vendor-interface driver; official reference (B001-A) |

Gate G1 run: `python -X utf8 orchestrator/duml.py` → `duml self-check OK; enable packet
550e04662a1b112740076401349d`. G3/G4/G5 not run at B001 (packages missing; D-006). No software was
installed by B001. (B002: all gates pass; see the B002 report.)

## 5. Actual hardware discovery results

Performed live on the connected N3 (all read-only). Summary; full tables, commands and
outputs in [HARDWARE.md](../HARDWARE.md); redacted raw decode in
[b001-usb-descriptors-win.json](../evidence/b001-usb-descriptors-win.json).

```
device_descriptor: 1201100200000040a32c2000040501020301
  bcdUSB 2.10, class 00/00/00, EP0 64, VID 0x2CA3, PID 0x0020, bcdDevice 0504, 1 config
connection: speed high (480 Mbit/s), port protocols USB1.1/USB2.0 (ASM107x hub port 3),
            superspeed-capable flag true (BOS), configuration 1
configuration: 213 bytes, 8 interfaces, attr 0x80, 2 mA
  IAD 0-1 e0/01/03 | MI0 e0/01/03 RNDIS ctrl  0x82 int 8
  MI1 0a/00/00 RNDIS data  0x81/0x01 bulk 512 | MI2 08/06/50 storage 0x83/0x02 bulk 512
  MI3..MI7 ff/43/01 "BULK Interface"  OUT 0x03..0x07 / IN 0x84..0x88 bulk 512
strings: manufacturer "DJI", product "Goggles_N3 -<redacted>" (space before '-', B002 correction), serial not requested
sha256(device+config, 231 B) = 467f73edfc4665762ab3c3633aff7cd25a03483d3ae7d340e4a51098147f9ee0  (= upstream 0600 record)
Windows drivers: MI0/1 usbrndis6 OK; MI2 USBSTOR OK ("Linux File-Stor Gadget", No Media);
                 MI3..MI7 no driver, problem code 28
RNDIS: link up 426 Mbit/s, APIPA 169.254.x.x (no DHCP from goggles), profile Public/NoTraffic
app classifier on live PnP: code zv300, verdict not_zv902, mode stock -> refused before any packet
```

Not obtained by this descriptor-level discovery: firmware version (later verified as
`01.00.0900` from the device's manifest in a passive capture, B001-A §13); any
debug/serial/ADB/video interface (none exposed in this mode); SuperSpeed behaviour on a direct
USB 3 port (untested hypothesis). Owner observation still needed: goggles' USB/OTG mode
setting and on-screen state during discovery.

## 6. Communication protocol findings

- **Transport (Reported, consistent with Verified descriptors):** DUML v1 frames over bulk
  MI_04 (`0x04` OUT / `0x85` IN), same as Goggles 2/3/Integra. N3 answers heartbeat `00/00`
  and identity `00/ff` with valid CRCs; identity text `E3T ZV300 AC <build date>`.
- **Service mode:** Goggles 3 enable `07/64` → no-op on N3 0500/1100; scan `0x60-0x6F` → no
  change (0500). No N3 ADB-enable command known.
- **Network:** RNDIS gadget; stock goggles address `192.168.60.2` (Reported, ARP-confirmed
  once). A third party reports an unauthenticated command injection in the stock
  `dji_blackbox` log export reachable over this link (TCP 4444 shell in their tool) on 0900 —
  a security risk for users regardless of this project; not verified here.
- **Video in:** none found on stock firmware (simulator disabled/stubbed; native player
  driven only by local UI IPC). **Video out** (goggles → host) exists in a DJI "mobile" mode
  (samuelsadok/dji_protocol; N3Live WIP) — not this project's direction.
- **Head tracking:** no N3-specific evidence.

References: [RESEARCH.md](../RESEARCH.md) §§2–4.

## 7. Technical feasibility assessment

| Capability | Class | Key evidence | Main uncertainty |
|---|---|---|---|
| N3 device detection | Verified | Live PnP classification; descriptor match | Firmware version only via active request or menu |
| USB communication | Likely feasible | Identity replies on 0500 (Windows/WinUSB) and 0600 (Linux) | Needs a driver on MI_04 here (approval); safe command set beyond identity unknown |
| PC screen mirroring | Potentially blocked (stock); Unknown (rooted) | No stock input path found; one unverified 0900 root claim | Firmware-specific access, `/vendor` writes, recovery |
| Video streaming | Same as above | Sender side reusable (Verified on Goggles 3 upstream) | N3 decoder limits, receiver |
| Head tracking | Unknown | Needs goggles-side IMU access | N3 capability not established |
| Windows compatibility | Likely feasible (enumeration Verified) | In-box RNDIS/USBSTOR; DJI `libusb0_device` now bound (B002: no WinUSB needed) | — |
| Cross-platform | Likely feasible (detection) | macOS 0400 and Linux 0600 detection reports | Video path as above |

No item is Confirmed unsupported. No confidence percentages are given.

## 8. Architecture recommendation

Keep the product's `zv300` refusal until a video path is proven on real N3 hardware. Build
research tooling fork-locally (not in the product). When a route is proven, integrate via the
existing registry: a new `path` for `zv300` behind an experimental flag and an exact firmware
allow-list, an isolated `orchestrator/deploy_n3.py` (or stock-route module), launcher dispatch
by `profile.path` (upstream's planned lane `t4-b-registry-ui`), reuse of `eyepiece-pc` if the
receiver speaks the Eyepiece protocol, and tests with fakes. No changes to the Goggles 3 path;
no generic abstraction layer. Full text: [ARCHITECTURE.md](../ARCHITECTURE.md) §3.

## 9. Risks and blockers

| # | Type | Risk / blocker | Mitigation |
|---|---|---|---|
| R1 | Technical, **blocker for video** | No known stock video input; the only claimed route needs temporary root via a command injection, firmware 0900 only | Owner decision gate in B002; offline analysis first |
| R2 | Hardware safety | Root route writes `/vendor`, can kill the UI and drop the USB composite until power-cycle; a `/system` write can brick (dm-verity restart_on_corruption, no known unbrick) | Never `/system`; full write list + rollback; bench-only; per-action approval |
| R3 | Firmware fragmentation | Offsets/behaviour differ per build; 1100/1300 payloads encrypted (no offline analysis); owner's firmware unknown | Exact firmware allow-list; get the owner's version |
| R4 | Regression | No Goggles 3 available to this fork; shared files (`device_profiles`, `goggles_usb`, `winpnp`, launcher) | Isolated module; tests with fakes; maintainer's live G8 |
| R5 | Process / acceptance | Maintainer has no N3; agent-steering files are maintainer-only; separate goggles-safety review; no probe scripts in product | D-001..D-003; small, well-tested PR; research to `docs/research/n3/` |
| R6 | Security | Unauthenticated listeners (root shell 4444, video 5572 in third-party tool) on a network link; stock RCE claim | Restrict/close listeners; never ship an open shell |
| R7 | Legal / support | DJI warranty excludes unauthorized modification; AGPL obligations for receiver code | Owner informed; keep licences and NOTICE |
| R8 | Environment | *Resolved in B002/B001-A:* tools installed; driver bound by Assistant | — |
| R9 | Topology | Goggles behind a USB 2.0 hub port | Prefer a direct root port for later tests |
| R10 | Hardware | DJI Assistant (now installed, online) opens the N3 page on firmware **Upgrade**; an upgrade to 1100+ would move to encrypted payloads and invalidate offline analysis | Owner does not upgrade; keep Assistant closed when not needed |
| R11 | Environment | Assistant installed a driver on MI_03–07 and runs `DJIService.exe`, which can hold the interface | Record driver state per session; close Assistant before any approved test |
| R12 | Hardware | DJI Assistant sends `00/4a` with the PC's date/time on connect (2 of 2 captures; that it *sets the clock* is a Hypothesis from the payload); running it is not side-effect free | Launch only for captures; never click firmware/log/data functions |
| B1 | Resolved | Firmware verified `01.00.0900` from the device manifest; OTG menu setting still unrecorded (non-blocking) | — |
| B2 | Resolved | Wireshark/USBPcap installed by the owner; captures done | — |

## 10. Acceptance criteria checklist

| Criterion | Status | Note |
|---|---|---|
| Repository and active branch verified | Complete | §2 |
| Permanent project instructions established | Complete, with caveat | Fork-local section in `CLAUDE.md` (D-001): upstream forbids it in upstream PRs |
| Project documentation created | Complete | `docs/n3/` set |
| Existing application architecture analysed | Complete | §2, ARCHITECTURE.md |
| Existing upstream N3 development investigated | Complete | §3; discussion #10 read partially (long page; hidden replies) |
| Local development environment inspected | Complete | §4 |
| Physical hardware discovery attempted and documented | Complete | §5 |
| USB identification and interface information collected | Complete | Firmware `01.00.0900` verified from the device manifest (passive capture, B001-A) |
| Hardware safety restrictions documented | Complete | HARDWARE.md §7, CLAUDE.md |
| Technical feasibility assessed | Complete | §7 |
| Proposed architecture documented | Complete | §8 |
| Recommended B002 outlined | Complete | §11 |
| Findings, uncertainties and blockers recorded | Complete | §9 |
| B001-A: DJI software research documented | Complete | [DJI_SOFTWARE_RESEARCH.md](../DJI_SOFTWARE_RESEARCH.md) |
| B001-A: passive capture of official software | Complete | S0 baseline, S2 discovery, S3 repeat + shutdown; N3-only capture (device 13) |
| Upstream gates for the commit | Partial at B001; complete in B002 | B001: G1, G6, LINKS. B002: G1–G6 + LINKS pass |

## 11. Recommended B002 scope

**B002 — Environment baseline, owner facts and route decision preparation (no new device commands).**

1. Owner: record firmware version (Settings → About) and USB/OTG mode; connect the N3 directly
   to a root port; re-run the passive descriptor tool to confirm speed/fingerprint.
2. With approval: create `.venv` with `pytest==8.3.5`, `ruff==0.17.6`, `pyusb==1.2.1` (CI
   pins); review G3/G4 isolation; with the N3 unplugged or after that review, run the full
   gate suite (G1, G3–G6, LINKS) as a baseline. Optionally install ffmpeg for G2.
3. With approval: install USBPcap + Wireshark; capture one re-plug passively and record what
   Windows sends during enumeration (baseline for later diffs).
4. Done in B001-A (passive captures). Follow-up for B002: offline analysis of the parameter
   tables seen on node 25/2 (incl. `headtrack_config_param`) and of the 1 Hz `00/82` status
   push, from the existing captures only.
5. Offline, pinned: review the current E420Z commit against the owner's firmware (0900) (access
   mechanism, every device-side write, rollback, listeners, recovery), extending upstream's
   [N3_ROOT_RISKS.md](../../research/n3/N3_ROOT_RISKS.md); compare with LAP87's per-build file
   tables for the owner's version. No execution of third-party code.
6. Build the fork-local diagnostic harness skeleton (TESTING.md §2) with fake-USB tests only.
7. Prepare, but do not execute, a written proposal for one bounded DUML identity read (needs a
   *superseded in B002: no WinUSB bind needed, the DJI `libusb0_device` driver is already bound*) for the owner/reviewer to approve or
   reject.
8. Deliver a route recommendation (stock vs temporary access vs stop) for the owner's decision.

## 12. Files created and modified

Modified:
- `CLAUDE.md` — appended fork-local N3 section (upstream lines unchanged).

Created:
- `docs/n3/PROJECT.md`, `docs/n3/ARCHITECTURE.md`, `docs/n3/RESEARCH.md`,
  `docs/n3/HARDWARE.md`, `docs/n3/TESTING.md`, `docs/n3/DECISIONS.md`, `docs/n3/PROGRESS.md`
- `docs/n3/work-orders/B001.md`, `docs/n3/reports/B001_REPORT.md`
- `docs/n3/tools/win_usb_descriptors.py` — read-only descriptor dump (fork-local tool)
- `docs/n3/evidence/b001-usb-descriptors-win.json` — redacted output of that tool

Added by B001-A (second and third commits):
- `docs/n3/tools/duml_capture_summary.py` — offline DUML decoder for USBPcap captures
- `docs/n3/evidence/b001a-assistant-discovery-summary.json` — redacted capture summary
- `CLAUDE.md` — owner-interaction rules (Norwegian with the owner)
- `docs/n3/DJI_SOFTWARE_RESEARCH.md`, `docs/n3/work-orders/B001-A.md`
- updated `docs/n3/HARDWARE.md`, `DECISIONS.md` (D-009–D-011), `PROGRESS.md`, `PROJECT.md`,
  `RESEARCH.md`, `ARCHITECTURE.md`, this report

Not committed (git-ignored): `work/n3/usb-descriptors-*.json` (raw tool output).

## 13. B001-A addendum — official DJI software research

Full document: [DJI_SOFTWARE_RESEARCH.md](../DJI_SOFTWARE_RESEARCH.md). Key results:

- **Installed software (Verified):** DJI Assistant 2 (Consumer Drones Series) `V2.1.42.0`,
  installer SHA-256 `95766b98…8c5d33` (= upstream's analysed copy), Authenticode valid (EV).
  Installed by the owner during B001; it bound `libusb0_device` 5.0.0.7 to N3 MI_03–07 and runs
  `DJIService.exe` (WebSocket `localhost:19870`) plus an Electron UI.
- **Identification:** official binaries name the N3 `zv300_gl` with modules `ZV300_E3T`
  (system) and `ZV300_GFSK` (radio) and a `ZV300ProductConfig`; Goggles 3 is `zv902_gl` /
  `ZV902_E3T` / `ZV902_GFSK`. Both use the same goggles plugin and the same bulk driver/IDs.
- **Observed:** Assistant identified the connected N3 within seconds and stored firmware
  **`01.00.0900`**; it used no RNDIS unicast traffic. Its logs are encrypted and were left
  unread.
- **Video:** no inbound video interface is established on stock N3. The goggles plugin
  registers only maintenance routes; the simulator command launches a local PC program; the
  firmware simulator stream mode is disabled (Reported); DJI's FAQ says no simulator support;
  N3 screen is up to 60 Hz; motion control needs the RC Motion 3.
- **OTG:** PC mode = goggles as USB device `2CA3:0020` (RNDIS/storage/5× bulk, DUML v1);
  mobile mode = goggles as host then role-swap, `2CA3:1002`, iAP + logiclink with an
  **outbound** raw H.264 port (Reported).
- **Passive capture (done after the owner installed Wireshark/USBPcap):** N3-only capture
  (USBPcap device 13). With Assistant closed there is no DUML traffic. On launch Assistant
  talks to the N3 only over **MI_04** (`0x04`/`0x85`): `00/01` version (`zv300 gl Ver.A`),
  `00/51`, `00/32`, `00/4f` ×14 (the `</dji>` manifest: `zv300`, **`01.00.0900`**), `00/4a`
  (PC date/time; clock setting is a Hypothesis), then identity and parameter tables on a second node 25/2
  (`NAVI dji aircraft 20220411`; table names include `headtrack_config_param.force_send_open`),
  then a 1 Hz `00/82` status push. Identical on repeat; no shutdown message; no RNDIS IP
  traffic; no video, simulator or ADB commands.
- **Key comparison:** upstream's Goggles 3 handshake (`duml.enable_plan()`, minus the `07/64`
  enable) is byte-identical (18 whole frames incl. seq and CRC) to Assistant's N3 discovery requests, and `duml.parse_version()`
  parses the N3 manifest correctly. Evidence only; no authorization to send.
- **New risks:** accidental firmware upgrade via Assistant (R10); host driver/exclusive access
  changes (R11); Assistant changes goggles state (clock) on connect (R12).
