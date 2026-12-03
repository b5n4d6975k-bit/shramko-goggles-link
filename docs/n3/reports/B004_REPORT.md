# B004 report — firmware evidence, media pipeline research and extended diagnostics

Date: 2026-12-03. Branch `feature/dji-n3-support`; baseline `2f99238` (B003), interim `b16c81c`.
Technical lead: Claude Code (Opus); specialised agents: Sonnet. Status: **delivered, awaiting technical
review.** No production code changed, no upstream PR, no firmware downloaded, no driver/firmware/
persistent device change, nothing published.

Labels: **Verified** · **Code analysis** · **Observed protocol behaviour** · **External claim** ·
**Hypothesis** · **Blocker**.

## 1. Summary

- **Stage 2 passed:** 14 read-only `00/4f` requests (byte-identical to DJI Assistant's) returned the
  full firmware manifest (`zv300`, **01.00.0900**, `ZV300_E3T` 10.00.59.41, `ZV300_GFSK` 48.00.07.47).
  - The N3 answered **without** Assistant's preceding `00/51`/`00/32`.
  - Capture: exactly the 14 approved frames in order and 14 matched replies, no risky requests, no
    state change. (Verified)
- **Passive head-tracking capture:** with DJI Assistant reading MI_04, the only traffic across all four
  phases (still, yaw, pitch, still) was `00/82` at exactly 1.0/s with **one identical payload in every
  phase**. No orientation-like data reaches the PC in normal operation. (Verified for this setup)
- **Media research:**
  - No legitimate live PC input is demonstrated on 0900. DLNA is real but config-off; the network
    player is reachable only from the UI; `remote_playback` is most plausibly aircraft content over the
    radio link.
  - The independent challenge kept every conclusion at **"not demonstrated"** and opened a new
    legitimate lead: **Exhibit mode**, a stock SD-card-driven playlist that could give near-live clip
    playback with no writes to the goggles.
- **Firmware 0900 material:** no DJI-official source found. The full archive is 222 MB on a third-party
  mirror. Recommendation: ask upstream for the specific small files first; the download decision stays
  with the owner.
- **DJI Fly:** passive observation is not possible with the tools installed here; it needs a hardware
  USB analyzer.
- **Upstream contact draft** prepared; not sent.

## 2. Actual hardware results

### 2.1 Stage 2 — firmware manifest (owner approval "Ja, begge"; approval `B004-S2-001`)

| Item | Result |
|---|---|
| Context | Owner-started elevated PowerShell; DJI Assistant closed |
| Frames | 14 × `00/4f` → 28/5, payload `01 00 <i> 00 00 e8 03 00 00`, seq 0x2714–0x2721, attr 0x40 (literals, byte-identical to Assistant's S2/S3 requests) |
| Replies | 14/14 matched (seq, source 28/5, reply bit); every chunk header valid (`00 \| len u16 \| 00 00 \| remaining u32`), remaining counted down to 0 |
| Manifest | `device id="zv300"`, `firmware formal="01.00.0900"`, modules `ZV300_E3T` 10.00.59.41 and `ZV300_GFSK` 48.00.07.47 |
| Capture | OUT frames exactly the approved 14 in order; 14 replies; no SET_*/CLEAR_FEATURE/vendor requests |
| State | before/after identical; owner: menu normal |
| Prefix | Assistant's `00/51` (Get Serial Number) and `00/32` ("Activate Config") were **not** sent and were not needed |

Evidence: [evidence/b004-stage2-summary.json](../evidence/b004-stage2-summary.json).

### 2.2 Passive head-tracking capture (approval "Ja, begge")

| Phase (30 s each) | MI_04 traffic |
|---|---|
| still_1 | IN `00/82` 30 (1.0/s), 1 distinct payload; OUT `00/82` ack 30 |
| yaw | same, **same single payload** |
| pitch | same, **same single payload** |
| still_2 | same, **same single payload** |

- No message kind or payload appeared only while moving. No other MI_04 frames; no dropped bytes.
- Our tool sent nothing. Assistant was on its home screen, not clicked, and had started before the
  capture (so its discovery exchange is not in this file).
- **Conclusion:** in normal official operation the PC link carries no orientation data. That does not
  exclude a stream that has to be explicitly enabled (Goggles 3 uses `0x15/0x31` inside the goggles).

Evidence: [evidence/b004-headtrack-summary.json](../evidence/b004-headtrack-summary.json).

## 3. Media architecture findings (agents A–C, challenged by D)

| Topic | Finding | Label |
|---|---|---|
| DLNA (A) | Renderer code real (0600 trace); `dmp.supportable=false` in 0600/0900/1000; DJI documents DLNA casting only for Goggles 2 (Wi-Fi, phone → goggles); 0900 `libWorkModeDmp.so` changed and is untraced; no SSDP/HTTP listener search was ever done | Code analysis (0600) + External claim; PC pathway **not demonstrated** |
| Native player (B) | `libOmxPlayer.so` −232 B; player server, Binder wrappers, ffmpeg and `player_cfg.json` unchanged. URI schemes `http/rtsp/rtmp/udp/tcp`; Binder `dji.media.player` reached from `libapp_util` PlayerManager; only 6 media-event handlers ever decompiled | Code analysis (0600) / External claim (tables) |
| Work modes (C) | 0900: liveview, local_playback and remote_playback true; simulator (stub, byte-identical), dmp, wifi_*, uvc_only and dp/hdmi false. The `remote_playback` pipeline file is `latency_first_lvpipe.json` (contents never read); `wifi_broadcast` and `uvc_only` libraries unchecked for stubs | External claim |
| Challenge (D) | "No PC pathway" → "not demonstrated". Keep the wired `remote_playback` route open. New leads: Exhibit mode (SD marker playlist); host commands that request mode 4 (gating unknown, not to be tested by sending). Ask upstream, and put the archive decision on record | Adopted (D-022/D-026) |

Media pathway feasibility (updated [VIDEO_PATHS.md](../VIDEO_PATHS.md)):
- **Live PC video on stock 0900: not demonstrated.**
- Most promising legitimate leads:
  1. 0900 config/handler material (pipelines, `products.json`, media-event handlers).
  2. Exhibit mode with a PC card reader (near-live clips, not live).
- Rooted routes stay excluded.

## 4. Firmware 0900 evidence and provenance

See [FIRMWARE_0900.md](../FIRMWARE_0900.md).
- First-hand: the manifest. It was read twice, passively from Assistant (B001-A) and by our own tool
  (Stage 2), with identical results.
- Third-party: the upstream pack, LAP87's tables, and an archive on a mirror (222,156,800 B,
  SHA-256 `21e35292…59e0`, not DJI-authenticated).
- Minimal closing set: 4 small JSONs plus a few libraries.
- Acquisition options A/B/C are laid out there for the owner. **Not downloaded.**

## 5. Stage 2 preparation details

- `n3diag/manifest.py`: strips the DUML (11 B) and chunk (9 B) headers, orders by request index, and
  validates each header.
- Tests document two upstream bugs: `duml.parse_version` fails when values straddle chunk boundaries,
  and its `version=` fallback reads `<?xml version="1.0"` as the firmware.
- The runner stops on the first invalid reply or when the document is complete; no expansion and no
  retries. Capture verification requires the exact ordered frames and a reply for each.
- **58 tests pass.** Two independent reviews (USB F, safety G) were GO-with-fixes, and all applicable
  fixes were applied before approval.
- `ENABLED_REAL_TESTS` gained `n3.manifest` only after the owner's approval.

## 6. DJI Fly / mobile OTG

- DJI documents a wired live feed to a phone via "OTG Wired Connection to Mobile Device".
- A passive capture of a phone ↔ goggles session is **not possible** with USBPcap, because that link
  never touches the PC. Options:
  - a hardware USB analyzer (Cynthion ~USD 150–300, Beagle 480 ~USD 1.5–2k; prices unverified),
    which would be a new tool needing approval;
  - Android usbmon, which needs root (not acceptable).
- No owner action was requested.

## 7. Upstream coordination

[UPSTREAM_CONTACT_DRAFT.md](../UPSTREAM_CONTACT_DRAFT.md) is ready and **not sent**. It summarises the
verified USB/DUML compatibility, DJI driver compatibility, the device-name and libusb0 product-string
findings, the `parse_version` issues and the 0900 media research, and asks for the small 0900 files and
any knowledge of supported media interfaces. Updated
[UPSTREAM_PROPOSAL.md](../UPSTREAM_PROPOSAL.md) Part B: Stage 2 evidence now exists.

## 8. Agents, findings, disagreements

| Agent (Sonnet) | Task | Disposition |
|---|---|---|
| `n3-firmware-research` | A DLNA + C work modes | Integrated; flagged a V9 file-name error (fixed). **Used Playwright for one Google search (visible window)**: browser closed, artifacts deleted, rule D-027 added |
| `n3-video-media` | B native player | Integrated |
| `n3-firmware-research` | E firmware sources + DJI Fly | Integrated (FIRMWARE_0900.md, §6) |
| `n3-qa-safety` | D challenge | Softening adopted; Exhibit-mode lead added |
| `n3-usb-duml` | F Stage 2 USB review | GO-with-fixes; chunk-header layout decoded; required abort-on-anomaly applied |
| `n3-qa-safety` | G Stage 2 safety review | GO-with-fixes; ordered-frame and reply-count checks applied; one suggestion (index in header) not applicable |

**Unresolved disagreements:** none.

**Small discrepancy:** D called the DJI Fly capture "not possible with installed tools" rather than
"impractical". Both wordings are now used precisely (§6).

## 9. Quality assurance

| Check | Result |
|---|---|
| n3diag tests | 58 passed |
| ruff | clean |
| Upstream gates via `gates_guarded.py` (final run) | G1, G2, G5, G6 (0 hard; 6 expected agent-steering notices), LINKS PASS; G3 PASS; G4 **702 passed, 1 skipped**; hwguard 13 guards, **0 blocked hits**; n3diag 58 passed |
| Reviews before hardware | F and G GO-with-fixes, all applied |
| Hardware evidence | captures, before/after diffs, owner visual checks |

## 10. Remaining blockers and risks

| # | Item | Type |
|---|---|---|
| 1 | No live stock video path demonstrated; deciding material (0900 configs and handlers) not held | Blocker (research) |
| 2 | Upstream reply pending (draft not yet sent, owner decision) | Blocker (owner) |
| 3 | Archive download needs explicit approval and reviewed third-party extraction tools | Blocker (approval) |
| 4 | Head tracking: no stock PC data path observed; enabling a stream would need undocumented commands (not allowed) | Risk / likely blocked |
| 5 | No Goggles 3 for regression of upstream findings (libusb0 product string, parse_version) | Risk |

## 11. Recommended B005

1. **Owner decisions:** send the upstream message (or adapt it); decide on the 0900 archive if upstream
   cannot supply the files within an agreed time.
2. **Exhibit-mode study** (offline, 0600 evidence first): marker format and playlist behaviour. If it
   is plausible, a separately approved owner test with a microSD card prepared in a PC card reader (no
   goggles USB writes).
3. **With 0900 material:** read the pipeline JSONs and `products.json`; trace `remote_playback`'s
   trigger, the `dji_media_server` media-event handlers and the `libapp_util` PlayerManager and
   Exhibit paths, all offline.
4. **Upstream PR preparation** (fork branch only): `short_name()` normalisation and `parse_version`
   hardening, with fake-based tests. Opened only with approval.

## 12. Acceptance checklist

| Requirement | Status |
|---|---|
| B003 review recorded; governance followed; parallel Sonnet agents; lead-only hardware; Norwegian with the owner | Complete |
| Firmware 0900 sources identified; proposal with size, integrity and purpose presented; nothing downloaded; proprietary material outside Git | Complete (owner decision pending) |
| Media agents A, B, C and independent challenge D | Complete |
| Stage 2: chunk-boundary tests, parse_version review, missing-prefix investigation, scope and expected responses, two reviews, guard preserved, explicit approval, no automatic expansion | Complete; **run PASS** |
| Passive head-tracking capture with Norwegian phase instructions; comparison of frequency, payloads, unsolicited messages | Complete |
| DJI Fly practicality assessed; setup presented; no mode change | Complete |
| Upstream draft in English, not published | Complete |
| Deliverables B004.md, B004_REPORT.md, FIRMWARE_0900.md, UPSTREAM_CONTACT_DRAFT.md; docs updated | Complete |
| Commit and push; no merge, no PR | See commit |
