# B002 report — technical baseline, N3 architecture and video path investigation

Date: 2026-12-03. Branch `feature/dji-n3-support`, baseline `bf26a12` (= upstream `ae539e7` + fork
docs). Includes B002-A (permanent governance). Technical lead: Claude Code (Opus). Status:
**delivered, awaiting technical review.** No application source changed; **no communication with
the goggles in B002**; nothing installed system-wide.

## 1. Corrected B001 findings

Reconciled per review R-001 ([REVIEW_LOG.md](../REVIEW_LOG.md)):

- [B001_REPORT.md → Corrections after review](B001_REPORT.md#corrections-after-review-b002-2026-12-03):
  table of historical (B001 discovery) vs current state for tools, driver, firmware, captures,
  observed Assistant communication, state changes by official software, gates and scope of evidence.
- [PROJECT.md → Current state](../PROJECT.md#current-state-b002-2026-12-03): single authoritative
  current-state table. HARDWARE.md §§1–6 now marked historical; outdated rows in
  ARCHITECTURE.md, TESTING.md, DJI_SOFTWARE_RESEARCH.md, DECISIONS.md (D-006 superseded) fixed.
- Scope statement adopted: evidence shows identification, USB transport and DUML compatibility
  **during DJI Assistant communication** only — not independent app communication, inbound
  video, ADB access or head tracking.
- **Upstream exclusion:** `docs/n3/**`, the fork-local `CLAUDE.md` section and `.claude/agents/n3-*.md`
  (D-016, D-017). Check: `git diff upstream/main -- . ':(exclude)docs/n3' ':(exclude)CLAUDE.md' ':(exclude).claude'`
  must show only intended product changes (today: none).

## 2. Actual offline test results

Environment (D-015): Windows 11 Pro 26200; `.venv` Python **3.14.2** (CI uses 3.13) with upstream CI
pins **pytest 8.3.5, ruff 0.17.6, pyusb 1.2.1**; **FFmpeg 9.1 essentials** (gyan.dev, SHA-256
`b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd` matched the published value),
unpacked in git-ignored `work/tools/`, used via `SHRAMKO_FFMPEG`; tshark 5.0.0, USBPcap 1.5.4.0.

Test safety: tests were read for hardware access first (`tests/conftest.py` states tests never open
USB; `scripts/simulate_waiting.py` fakes the USB stack but calls the real read-only PnP
enumeration). Defence in depth: fork-local [hwguard.py](../tools/hwguard.py) hides DJI nodes from
PnP enumeration and stubs real libusb0/WinUSB links, `usb.core.find`, WinUSB binding, elevation,
WM_CLOSE and process termination during G3/G4 (D-014).

Final run (after the review fixes), one command: `python -X utf8 docs/n3/tools/gates_guarded.py
--base upstream/main` with FFmpeg on PATH and `SHRAMKO_FFMPEG` set. Logs in git-ignored
`work/n3/gates/`.

| Gate | Command | Result |
|---|---|---|
| G1 DUML self-check | `gates.py` → `orchestrator/duml.py` | PASS (`enable packet 550e04662a1b112740076401349d`) |
| G2 sender self-test | `gates.py` → `eyepiece-pc/selftest.py --source test --frames 300` | PASS ("no B-frames") |
| G3 waiting simulation | `hwguard.py scripts/simulate_waiting.py` | PASS, all scenes (incl. `n3_refused`); **hwguard: 13 guards, 0 blocked hits** |
| G4 unit tests | `pytest -q -p hwguard tests` | **702 passed, 1 skipped** (POSIX-only lock test); **0 blocked hits** |
| G5 ruff | `ruff check .` | PASS (incl. fork tools) |
| G6 injection scan | `scan_injection --diff upstream/main...HEAD` + full-file scan of new files before commit | PASS (0 hard; 1 expected notice: `CLAUDE.md`) |
| LINKS | relative links | PASS |
| n3diag | `pytest -q docs/n3/tools/n3diag/tests` | **26 passed** |

History of this work order's runs: the first guarded G4 run had 1 failure caused by the first guard
version (it stubbed `close_dji_assistant`, the function under test), fixed by narrowing the guard;
an intermediate run without FFmpeg on PATH had 699 passed / 4 skipped (3 `test_idle_dim` cases need
`ffmpeg` on PATH). The final run above is the result of record.

## 3. USB driver recommendation

**Reuse the installed DJI `libusb0_device` driver; do not install WinUSB.**

- Installed state (Verified): `libusb0_device.sys` 1.2.6.0 (WHQL-signed, service running),
  `DEVICE_BULK.inf` 5.0.0.7 bound to `VID_2CA3&PID_0020&MI_03…07`; `libusb0_device.dll` 1.2.6.0 in
  System32 and SysWOW64. Put there by the owner's DJI Assistant 2 installation.
- Application support (Verified by code reading): `goggles_usb.Goggles._open_windows`
  (`orchestrator/goggles_usb.py:396-431`) reads the MI_04 node's service, loads
  `System32\<service>.dll` first, detects DJI vs stock libusb0 device layout (`_libusb0_backend`,
  `:94-146`), maps nodes by product string (`_libusb0_links`, `:221-257`); the header lists
  `libusb0_device` (DJI Assistant ≥ Aug 2023) as supported. WinUSB is only bound by the app for
  zv902/unknown devices and never for a device known as another model.
- Coexistence: replacing the driver with WinUSB (Zadig or the app's bind) would break DJI Assistant
  on this PC and is unnecessary. DJI Assistant's `DJIService.exe` must be closed before any other
  program claims MI_04 (the app already handles `UsbBusy` and can close Assistant).
- Not verified: an actual open/claim of N3 MI_04 through this path (prohibited without approval),
  and which device layout DJI's `libusb0_device.dll` uses (detected at runtime). Status of the
  whole path: **Hypothesis, supported by code reading**.
- Bus-name detail (Verified, B002): Windows reports `Goggles_N3 -<serial>` with a **space** before
  `-`. `_libusb0_links` compares the PnP bus name with the USB product string (same descriptor), so
  those still match. But `winpnp._chosen`/`goggles_name` keep a trailing space, so
  `--goggles Goggles_N3` would not select the N3. That's a low-severity upstream issue, harmless while
  N3 is refused; fix: normalise spaces before `-`. Noted for a future PR.
- Guard unchanged: `Goggles.open()` raises `NotGoggles3` for the N3 before opening anything
  (`goggles_usb.py:383-384`).

### Proposed minimal read-only communication test (not executed; revised after the safety review)

Two separately approved stages, fork-local tool only, product guard unchanged.

| Item | Stage 1 `n3.version` | Stage 2 `n3.manifest` |
|---|---|---|
| Requests | `00/01` → 31/0, empty payload, attr `0x40`, src 10/1 | 14 × `00/4f` → 28/5, payload `01 00 <i> 00 00 e8 03 00 00`, attr `0x40` |
| Basis | First request DJI Assistant sends on connect (2/2 captures) | Sent by Assistant on connect, **but always after `00/51` and `00/32`**; whether the N3 answers `00/4f` without them is unobserved |
| Expected reply | 31 B `zv300 gl Ver.A…` | binary `IM*H` container then `</dji>` XML; `parse_version()` = `('zv300','01.00.0900')` |

Common conditions:

- **Deviation stated openly:** upstream device-safety rule 2 allows at most `00/ff` to a device not
  known as zv902, and its tools are bound by rules 7–8 (lock file, product path). This test would be
  a fork-local exception, run only with an owner approval that names this deviation, never in the
  product, and with the lock file `C:/dev/.goggles-lock` (or a fork-local equivalent) taken.
- **Preconditions:** owner confirms firmware `01.00.09.00` in the menu **the same day** (the
  descriptor hash identifies the model, not the firmware); DJI Assistant has not run since and no
  `DJIService.exe`/DJI process runs (checked before and during); Shramko app closed; PnP shows one
  `Goggles_N3 -…` with descriptor SHA-256 `467f73ed…9ee0`; MI_04 service `libusb0_device`.
- **Transport limits:** MI_04 only, endpoints `0x04`/`0x85` only (the `enable_plan()` port list
  also matches `0x01`/`0x81`, which on N3 is the RNDIS data interface — excluded); no
  set_configuration, reset or clear_halt; release the interface and dispose of the handle in
  `finally`.
- **Bounds:** one attempt per request, 300 ms per read (to be checked against capture latencies),
  2 s / 8 s total; replies reassembled from the stream and matched on seq + source + reply bit;
  unsolicited `00/82` ignored and counted; stop on the first error or any re-enumeration; never retry.
- **Evidence:** USBPcap on the N3's current address from before open to after release;
  `duml_capture_summary.py` must show exactly 1 (stage 1) or 14 (stage 2) OUT frames of the
  approved kind; JSONL log; before/after PnP list, descriptor hash, Kernel-PnP event count, RNDIS
  state; owner watches the goggles' screen and confirms the normal menu afterwards.
- **Approval record:** test id, level, work order, approval id, SHA-256 of the exact frames,
  device fingerprint, firmware, issue and expiry (≤ 2 h), single use — enforced by `n3diag.auth`.
- **Rollback:** nothing is written by these requests (Hypothesis based on the request kinds;
  Assistant's own sequence additionally writes the clock, which is excluded). If the UI is not
  normal: owner power-cycles the goggles.

## 4. Capture analysis (offline, B001-A captures)

Detail: [DJI_SOFTWARE_RESEARCH.md §11](../DJI_SOFTWARE_RESEARCH.md#11-passive-capture-results-2026-12-03-17451753).

- **Model and firmware negotiation:** `00/01` version (`zv300 gl Ver.A`), `00/51`, `00/32` (serial
  inside, withheld), `00/4f` ×14 chunked `</dji>` manifest (`zv300`, formal `01.00.0900`, modules
  `ZV300_E3T` 10.00.59.41 at `0x1c01`, `ZV300_GFSK` 48.00.07.47 at `0x0e03`), then `00/4a` with the
  PC's date/time (2 of 2 runs; that it sets the clock is a Hypothesis).
- **Parameter tables (node 25/2, cmd_set 0x03):** `03/e0` table 0 → status OK, table hash
  `0x3888b35d`, **15 items**; table 1 → error `0x0009`; `03/e5` → `0x0009`; `03/e9 ffff` → same hash,
  0 command entries; `03/e1` item attributes for 0…14 → only **item 0** `i2c2_recovery_count`
  (4-byte value) and **item 3** `headtrack_config_param.force_send_open` (1-byte, range 0–1) return
  attributes, the rest error `0x000e`; `03/e2` reads both values: **0** and **0**. Interpretation
  (Hypothesis): a flag forcing the head-tracking data stream "open"; read-only observation, no write.
- **Periodic status:** goggles 28/5 → PC `00/82`, 64 bytes starting `ZV300`, identical every
  0.999 s (min 0.892, max 1.001) with the goggles' own sequence +2. The first push arrived *before*
  any PC frame, so the goggles push it themselves while a host reads MI_04; the PC acks each with
  `00/82` attr `0x80` payload `00`. Presence/keep-alive (Hypothesis on meaning).
- **Node identities (Reported mapping):** in the public DUML dissector (o-gs/dji-firmware-tools)
  device type 25 = **IMU** and command set 0x15 = **Glass**; node 25/2 is therefore the goggles'
  IMU/MCU (natartos `imu:2`), answering `NAVI dji aircraft 20220411` / `bsp001`.
- **Differences from the existing Goggles 3 implementation:** the 18 discovery requests are
  **byte-identical whole frames** to `duml.enable_plan()[:18]` in both captures (incl. seq
  `0x2710–0x2721` and CRCs; re-verified by the lead). Assistant reads 14 manifest chunks; the app may
  send up to 24 and first drains MI_04. The app's identity request `00/ff` goes to 28/1 with payload
  `00`; Assistant sends `00/ff` to 25/2 from 10/0 with an empty payload. Assistant also sends
  the clock (`00/4a`), the node-25/2 identity and parameter tables and acks `00/82`; Assistant never
  sends `00/ff` to 28/1 (the only request the app allows for unknown devices) or `07/64`.
- **Reusable unchanged:** `duml.py` framing/CRC and `parse_version()` (verified offline on 570
  frames), `device_profiles` classification, `winpnp` PnP enumeration/selection, `goggles_usb`
  libusb0 transport classes (by design; live use not verified). Not reusable: `enable_plan()`'s
  `07/64` step, `deploy_goggles3.py` (Goggles 3 only), Eyepiece receiver deployment.

## 5. Video pathway comparison

See [VIDEO_PATHS.md](../VIDEO_PATHS.md). Summary: **no live inbound path on stock 0900.**
Simulator (V1) and DLNA (V3) work modes are disabled in the shipped configuration (simulator library
is a stub); the native network player (V2) has no legitimate PC trigger; control channels (V5) carry
no media; mobile OTG (V6) is outbound-only; file playback from microSD (V7) works by design but is
not live; the rooted E420Z route (V8) is unverified and high-risk.

## 6. Head tracking findings

| Finding | Evidence | Label |
|---|---|---|
| Goggles 3 path in this product: the natartos bridge (`mods/eyepiece/bridge/headtrack.c`, pinned `f51ba1de`) joins the DUSS bus via `libduml_frwk.so`, sends Glass `0x15/0x31` `{1,0,0,0,0}` to `imu:2` to start, receives `0x15/0x32` quaternion + timestamp (26 B) at ~100 Hz, and forwards yaw/pitch/roll in Eyepiece `POSE` (0x81) → `eyepiece_pc.py` → opentrack UDP 4242 | `eyepiece-pc/ep_protocol.py:22,41,98`, `eyepiece-pc/eyepiece_pc.py:725-755`, natartos source at the pinned commit | Verified (code) |
| N3 head tracking is a product feature: head movement controls aircraft yaw and gimbal tilt (Avata 2 / Neo); FAQ: "requires RC Motion 3"; specs quote runtime with head tracking off | N3 user manual §5.7, DJI FAQ/specs, product page | Reported (DJI) |
| The N3 therefore senses head motion (an IMU); whether the RC Motion 3 or the goggles' IMU drives it is not documented | Inference | Hypothesis |
| Node 25/2 (= IMU per the public dissector mapping) holds `headtrack_config_param.force_send_open` (0–1, value 0), read by DJI Assistant | B001-A capture + dissector mapping | Observed / Reported mapping |
| No head-tracking, IMU or gyro file names in the 0600/0900 system images; no head-tracking code in E420Z; upstream pack defers head tracking | LAP87 tables, E420Z text search, upstream docs | Reported |

**Feasibility:**
- **Stock N3, PC-driven: Unknown, leaning Potentially blocked.** The IMU node is addressable over
  USB (Assistant talks to it). But on Goggles 3 the attitude stream goes to an endpoint inside the
  goggles, not back to a USB host, and enabling it would need writes or undocumented DUML commands
  (not authorized).
- **Receiver-based** (code on the goggles, natartos-style DUSS client): **likely feasible
  technically, unverified**. It needs the same unsupported access as V8.

Next safe step: offline study of 0900 firmware material for the Glass `0x15/0x31`/`0x32` handlers,
`headtrack_config_param` and `imu:2` routing. No device access needed.

## 7. Alternative receiver architecture assessment

Details: [VIDEO_PATHS.md §4](../VIDEO_PATHS.md#4-e420z-n3-implementation--architecture-and-safety-assessment-v8).
The independent safety review rates it **critical security risk, high hardware risk, not acceptable
upstream**:
- It depends on exploiting a command injection in a stock service.
- It leaves an unauthenticated root shell and an unauthenticated decoder listener on the RNDIS link.
- It writes outside `/vendor/natartos` (upstream rule 1) and runs foreign binaries.
- Rollback is partial, and there is no firmware version gate.

The receiver layering (length-prefixed Annex-B → OMX `vc8000d` → DJI renderer) is technically sound
and close to this project's Goggles 3 receiver, but the N3 offers no supported way to run it. A public
0600 derivative (plisek98) reports that using 0900 offsets on 0600 crashed the goggles, which shows
how build-specific the risk is.

Recommendation: research only. Whether to report the `dji_blackbox` issue to DJI is the owner's
decision; it is noted, not acted on.

## 8. Diagnostic framework

[docs/n3/tools/n3diag/](../tools/n3diag/__init__.py): mock-only skeleton — `auth` (levels MOCK,
PASSIVE, ACTIVE_READONLY, ACTIVE_STATEFUL; active needs build switch + approval record matching
test/level/fingerprint/firmware/work order/expiry + env var + CLI flag; build switch is **off**),
`transport` (DUML via product `duml.py`; `MockTransport`; real transport raises), `runner`
(per-step timeout, overall deadline, model/firmware gate with allow-list `01.00.0900`), `log`
(JSONL, serial/MAC redaction), `mockdev` (synthetic N3, no captured bytes), CLI
(`python -m n3diag mock|real`). Hardened after both independent reviews (§13):
- sending tests must be ACTIVE_*, and only an exact `MockTransport` counts as simulated;
- fingerprint and firmware come from the device side and must be non-empty;
- the approval is bound to the SHA-256 of the exact frames, lasts at most 2 h and is single-use;
- identification is split into `n3.version` and `n3.manifest`;
- replies are reassembled from the stream and matched on seq, source and reply bit; unsolicited
  `00/82` frames are ignored and counted;
- the mock mimics the binary manifest prefix, the countdown chunk header and the status push.

**26 tests pass**; `real` refuses ("real hardware is disabled …").

## 9. Security and hardware risks

| # | Risk | Severity | Status / mitigation |
|---|---|---|---|
| S1 | Accidental real-device access from tests | High → mitigated | `hwguard` v2 blocks USB links, `usb.core.find`, driver binding, elevation, window close/kill, sockets to `192.168.60.0/24`/`169.254.0.0/16`, and `adb`/`pnputil`/`devcon`/`USBPcapCMD` subprocesses. A hit counter fails the run. `gates_guarded.py` runs every gate through the guard. Not covered: child Python processes and direct ctypes DLL loads (documented). |
| S2 | n3diag authorization bypass | High → fixed in skeleton | §8. It still only stops accidents, not a determined operator; there is no real transport and the flag is off |
| S3 | Proposed identification deviates from upstream rule 2 | High (process) | Deviation stated explicitly; owner approval naming it; two stages; lock file; capture as evidence (§3) |
| S4 | `00/4f` without `00/51`/`00/32` is untested | Medium | Stage 2 needs a separate approval; stop on the first unexpected reply |
| S5 | DJI Assistant side effects (sends PC date/time; online; opens on the upgrade view) | Medium | Close Assistant when not capturing; no firmware actions |
| S6 | E420Z-style route | Critical security / high hardware | Not adopted (§7) |
| S7 | Firmware drift (owner updates to 1100+) | Medium | Firmware allow-list; owner confirms firmware per session |
| S8 | No live Goggles 3 for regression | Medium | Product unchanged in B002; future product PRs rely on fakes plus the maintainer's live G8 |
| S9 | Overstated evidence in docs | Medium → corrected | Wording fixed per §13: clock is a Hypothesis; `00/82` is pushed by the goggles; "sent nothing" rests on code reading; the libusb0 path is a Hypothesis |
| S10 | Evidence privacy | Low | Raw captures git-ignored; summary has no serials; redaction widened to underscore-adjacent serials, MACs and GUIDs |

## 10. Recommended implementation route

1. **Product:** keep `zv300` refused. No upstream PR yet.
2. **Next (fork-local):** once approved, run the two-stage read-only identification (§3). It would
   show that an independent PC program can identify the N3 and its firmware over the existing
   `libusb0_device` transport. Use n3diag with a reviewed real transport.
3. **Then (upstream-relevant, small):** an **identification-only** N3 path in the product, showing
   "DJI Goggles N3, firmware X, video not supported". It would use the same read-only requests,
   fakes-based tests and the bus-name space fix. It needs the maintainer's goggles-safety review
   because it changes what is sent to a non-zv902 device.
4. **Video:** blocked on stock 0900 ([VIDEO_PATHS.md](../VIDEO_PATHS.md)). Continue offline research
   on V2 (native player trigger), V9 (`remote_playback`) and the head-tracking DUSS path on 0900
   material. Do not adopt V8.
5. Watch official DJI channels for a PC/simulator mode or a developer mode on N3.

## 11. Remaining blockers

| # | Blocker | Owner of the next step |
|---|---|---|
| B1 | No legitimate live inbound video path on stock 0900 | Offline research; DJI |
| B2 | Owner's menu confirmation of firmware and OTG setting | **Resolved after delivery:** owner confirmed `01.00.0900` and "Wired connection to computer" |
| B3 | Any active communication, even read-only, needs explicit owner approval naming the rule-2 deviation | Owner / reviewer |
| B4 | No Goggles 3 for regression testing in this fork | Upstream maintainer (G8) |
| B5 | Real n3diag transport not implemented (by design) | B003, if approved |

## 12. Proposed B003 scope

**B003: approved read-only identification and offline 0900 research** (pending review):

1. The owner confirms firmware/OTG in the menu (if not already done) and approves stage 1
   (`n3.version`). Stage 2 (`n3.manifest`) gets a separate approval after stage 1 has been reviewed.
2. Implement the n3diag real transport over `goggles_usb.Libusb0Link` (MI_04, `0x04`/`0x85` only),
   with pre/post state checks, the lock, a capture wrapper and the approval record. An independent
   n3-qa-safety review happens before first use. The lead executes; the owner watches the goggles.
3. Offline, with parallel Sonnet agents: 0900 analysis of the player trigger (V2), `remote_playback`
   (V9) and the head-tracking DUSS handlers. This needs 0900 system-image material from a
   hash-verified source; the download requires owner approval.
4. Draft, but do not open, an upstream issue/PR outline: identification-only N3 path plus bus-name
   normalisation, with tests.

## 13. Subagents, findings and disagreements

Per the permanent delegation rules (CLAUDE.md) and B002-A. All subagents were read-only, with no
hardware access and no repository writes. The technical lead checked their key claims.

| Agent (kind, model) | Scope | Key findings | Lead's disposition |
|---|---|---|---|
| web-fetch ×2 (inherited model) | E420Z architecture; N3 playback and interfaces | Root via a `dji_blackbox` injection, 0900 only; TCP 4444/5572; writes to `/vendor` and `/data/dji`. N3 plays MP4/MOV H.264/H.265 up to 4K60 from microSD; no video input; no goggles SDK | Integrated in VIDEO_PATHS.md |
| general-purpose: firmware compatibility | 0600 vs 0900 | Simulator stub, linker and DLNA library unchanged. `remote_playback` enabled in 0900 (new V9, fed by `2ca3:1020`). `libew_gls.so` grew 11.2 MB, so 0600 addresses don't apply. No new public stock input | Integrated (V9, firmware facts) |
| general-purpose: head tracking | Sensors | Goggles 3 pose comes via DUSS Glass `0x15/0x31`/`0x32` with `imu:2`. Type 25 = IMU per the dissector. N3 head tracking is a product feature | Integrated (§6) |
| general-purpose: security/hardware safety | hwguard, n3diag, test proposal, E420Z, docs | `gates.py` ran G3/G4 unguarded. Stub hits were swallowed. No socket/subprocess guards. n3diag compared firmware/fingerprint with the approval itself, trusted a self-declared level and real-device flag, and had a loose approval. The proposal conflicted with rule 2, relied on `00/4f` without its prerequisites, checked firmware only after sending, and matched replies naively. E420Z rated critical. Several overstatements | **All fixed or adopted:** hwguard v2 + `gates_guarded.py`, n3diag hardening, two-stage proposal, wording |
| general-purpose: technical/test review | Claims, n3diag, capture tool | libusb0 path confirmed by code reading. Handshake byte-identical against raw frames. `parse_version` works on the real reply only because of where the chunks fall. The space in the bus name breaks `--goggles` selection. "Already supports" too strong. Evidence JSON `tool` field and truncated payload list. Same auth/runner bugs as the safety review. Mock unrealistic; redaction gaps; `frames()` drops bytes silently | All fixed or documented; the `parse_version` fragility is recorded for the future identification PR |

**Disagreement (resolved):** the safety reviewer said "byte-identical" can't hold because seq,
source and CRC differ. The technical reviewer compared raw frames and found them identical. The lead
re-checked: **18/18 whole frames are identical in both captures** (`duml.enable_plan()` uses the same
seq `0x2710…` and source `0x2A`). The technical reviewer is upheld. No disagreements remain open.

**Tooling limits recorded:**
- `send_later` is not available.
- The parallel subagents ran on the inherited model, because they started before B002-A set the
  Sonnet preference.
- No separate development session was needed for the rest of B002: it was documentation and
  integration work for the lead.

## 14. Governance changes (B002-A)

New permanent framework:
- [TEAM.md](../TEAM.md): roles, session/model policy, coordination, hardware access, QA and review.
- [TEAM_TASKS.md](../TEAM_TASKS.md), [DEVELOPMENT_LOG.md](../DEVELOPMENT_LOG.md),
  [REVIEW_LOG.md](../REVIEW_LOG.md).
- Five role definitions in `.claude/agents/n3-*.md` (model `sonnet`, safety rules embedded).
- CLAUDE.md: fork-local pointers plus the delegation and owner-interaction rules.
- D-017 adds `.claude/agents/` to the upstream exclusion list.

Verified tools: `start_session` (local, plus three hosted cloud environments), `send_message`,
`archive_session`, `list_start_targets`, and subagents with a model override. `send_later` is not
available.

## 15. Acceptance criteria checklist

| Criterion | Status | Note |
|---|---|---|
| B001 documentation corrected; historical vs current separated | Complete | §1 |
| Fork-specific material excludable; maintainer-owned files respected | Complete | D-016/D-017; no product files changed |
| Project-local venv, upstream-pinned dependencies, trusted FFmpeg | Complete | Python 3.14 instead of CI's 3.13 (documented) |
| Tests inspected before execution; offline tests, lint and gates run; results documented | Complete | §2 |
| `libusb0_device` compatibility investigated; reuse without WinUSB; minimal read-only test proposed, not executed | Complete | §3 (code reading; live path a Hypothesis) |
| Capture analysis: tables, headtrack parameter, status push, model/firmware negotiation, differences, reusable components | Complete | §4 |
| Native video path investigated; parser vs pipeline distinguished | Complete | §5, VIDEO_PATHS.md |
| E420Z assessed at architecture/safety level, without execution | Complete | §7, VIDEO_PATHS.md §4 |
| Diagnostic framework skeleton: mocks, logging, authorization, timeouts, verification, reporting, protection | Complete | §8 (26 tests) |
| Owner asked to confirm firmware and OTG via the menu (in Norwegian) | Complete (answered after delivery) | `01.00.0900`, wired connection to computer |
| Deliverables B002.md, B002_REPORT.md, VIDEO_PATHS.md; docs and progress updated | Complete | — |
| Governance framework (B002-A) | Complete | §14 |
| Committed and pushed; no PR | See commit | — |
