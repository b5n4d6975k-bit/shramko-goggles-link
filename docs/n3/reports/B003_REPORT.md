# B003 report — controlled N3 communication and firmware media research

Date: 2026-12-03. Branch `feature/dji-n3-support`, baseline `d52e459` (B002), interim commit
`5d93947`. Technical lead: Claude Code (Opus). Status: **delivered, awaiting technical review.**
No production code changed; no upstream PR; no driver, firmware or persistent device change.

Labels: **Verified** (reproduced here with recorded evidence) · **Code analysis** · **Observed
protocol behaviour** · **External claim** (reported by others) · **Hypothesis** · **Blocker**.

## 1. Summary

- **First independent PC → N3 exchange:** Stage 1 **PASSED** on the second, owner-approved attempt.
  The fork-local tool sent exactly one read-only DUML request (`00/01` → 31/0, byte-identical to DJI
  Assistant's) over DJI's `libusb0_device` driver. The goggles answered `zv300 gl Ver.A` after about
  11 ms. A passive capture proves that this was the only frame sent; state before and after was
  identical; the owner confirmed the normal menu. (Verified)
- **Attempt 1 aborted safely** before any write: on DJI's per-interface libusb0 nodes the "product"
  string is the interface name (`BULK Interface`). Its capture shows 0 bytes of MI_04 bulk data.
  (Verified)
- **Process incident:** USBPcapCMD re-launched itself with administrator rights after UAC prompts the
  owner accepted without advance notice, leaving captures that could not be stopped from the session.
  Fixed by running hardware sessions from an owner-started elevated PowerShell, and by announcing UAC
  prompts in advance (D-020).
- **`remote_playback` (0900):** most plausibly playback of aircraft content (Avata 360, added in
  0900) arriving over the DJI wireless link. It is not a PC input on current evidence. (External claim
  + Hypothesis)
- **Video conclusion revised** after an independent challenge: live PC video on stock 0900 is **not
  demonstrated**, which is weaker than "blocked". The limits are documented in
  [VIDEO_PATHS.md](../VIDEO_PATHS.md).
- **Head tracking:** no orientation data reached the PC in any capture. `force_send_open` is a 1-byte
  0/1 flag (default 0) on the IMU node. Its effect is undocumented, so it stays untouched.
  (Observed + Hypothesis)
- **Upstream:** a whitespace bug, plus a related libusb0 name-matching issue, documented with a small
  proposal ([UPSTREAM_PROPOSAL.md](../UPSTREAM_PROPOSAL.md)).

## 2. Controlled communication (§4)

### 2.1 Implementation (fork-local `docs/n3/tools/n3diag/`)

| Part | Function |
|---|---|
| `transport_real.py` | `Libusb0RealTransport` over the product's `goggles_usb._libusb0_links`/`Libusb0Link` with DJI's `libusb0_device.dll`. Accepts only MI_04 with exactly 0x04/0x85, and only when there are 5 DJI libusb0 nodes. Exact single-use frame allow-list. No set_configuration, reset or clear_halt; release and dispose on close; no string-descriptor reads |
| `auth.py` | Real hardware only for test ids in `ENABLED_REAL_TESTS = {'n3.version'}`. Requires flag, env var, and an approval record matching test, level, work order, id format, frames SHA-256, device fingerprint and owner-attested firmware, with a lifetime of 2 h or less. Single use, burned **before** open |
| `runner.py` | Deadline starts after open; open is inside try/finally; replies are matched on seq, source and reply bit; unsolicited frames are counted |
| `hostcheck.py` | Read-only before/after snapshot (PnP nodes, descriptor hash, speed, Kernel-PnP event count, RNDIS, processes, instance hash), exclusive lock |
| `usbcapture.py` | USBPcap on the N3 address only. Refuses if a capture already runs or if the capture process is not inspectable (elevated); verifies the stop |
| `stage1.py` | Preconditions, last-moment re-check (processes, instance, address), capture, run, post-state diff, capture verification (MI_04 frames, control-request audit), redacted report |

Mock tests: **40 passed**. Two independent Sonnet reviews ran before the first run (§9). Read-only dry
runs on this PC passed.

### 2.2 Scope presented to and approved by the owner

- Exactly one frame, `550d04332a1f1027400001c24a`: DUML v1, 13 B, 10/1 → 31/0, seq 0x2710, attr
  0x40, `00/01`, no payload.
- Implicit standard requests listed in advance. Upstream rule-2 deviation stated (fork-local tool,
  product guard untouched).
- Expected reply `zv300 gl Ver.A`; no retries; passive capture; before/after checks.
- Owner approvals, quoted: "Ja, kjør trinn 1" (attempt 1); "Ja, forsøk 2" (attempt 2).

### 2.3 Results

| | Attempt 1 (`B003-S1-001`) | Attempt 2 (`B003-S1-002`) |
|---|---|---|
| Context | Agent session (non-elevated) | Owner-started elevated PowerShell |
| Outcome | ERROR in `open()`, before any claim or write | **PASS** |
| MI_04 bulk OUT | 0 bytes | 1 frame, 13 B = approved frame (t = 0.906 s) |
| MI_04 bulk IN | 0 bytes | 1 frame, 44 B: 31/0 → 10/1, `00/01`, attr 0xC0, seq 0x2710 echoed, payload 31 B `zv300 gl Ver.A…` (t = 0.917 s) |
| Other requests to the device | 5 × GET_CONFIGURATION, 2 × GET_DESCRIPTOR (string 0, string 12 → `BULK Interface`) | 5 × GET_CONFIGURATION; claim/release of interface 4 (host-side) |
| Risky control requests (SET_*/CLEAR_FEATURE/vendor) | none | none |
| State before/after | identical | identical |
| Owner check | menu normal | menu normal |
| Capture process | elevated after the owner's UAC "Yes"; owner stopped it | same level as the tool; stopped by the tool |

Evidence: [evidence/b003-stage1-summary.json](../evidence/b003-stage1-summary.json) (redacted). Raw
reports and pcaps are in git-ignored `work/n3/runs/`.

**Meaning (Verified):** a program independent of DJI software can exchange a read-only DUML request
with the N3 over the already installed DJI driver, without WinUSB and without changing anything. This
is the identification milestone; it says nothing about video.

### 2.4 Stage 2

Not authorized and not run. `n3.manifest` (14 × `00/4f`) remains disabled in `auth.ENABLED_REAL_TESTS`.
Open question from the reviews: does the N3 answer `00/4f` without the preceding `00/51`/`00/32` that
Assistant sends?

## 3. `remote_playback` (§5)

See [REMOTE_PLAYBACK.md](../REMOTE_PLAYBACK.md).
- 0900 adds `RemotePlaybackWorkMode`: a liveview pipeline fed by a DUSS wireless-link channel into the
  `extra_blending` sink, with no URI setter.
- It coincides with "Added support for DJI Avata 360" in the 0900 release notes.
- `2ca3:1020` appears in DJI's own driver package as an older "vision" composite. The claim that the
  pipeline declares it rests only on upstream prose.
- Verdict: not a PC input on current evidence. Deciding evidence is the content of the 0900 pipeline
  JSONs. Reading them needs 0900 material (download approval) or help from upstream.

## 4. Firmware media architecture (§6)

From B003-T2 and the upstream pack.
- `libew_gls.so` is the stock UI/GUI middleware (+11.2 MB in 0900; offsets are build-specific).
- The network player is reached only via the UI's queue and Binder. Its components are present; no
  operational host pipeline is known. 0900 changed `libOmxPlayer.so` and that change is untraced.
- Decoding is VeriSilicon `vc8000d` OMX (H.264/HEVC), rendering goes through `extra_blending`, and the
  media service caps output at 60 fps.
- Simulator is a stub plus a config-off flag. DLNA is real code plus a config-off flag.
- Wi-Fi broadcast and UVC-only libraries exist but are config-off (their stub status was not checked).
- External media sources: microSD files and aircraft live view. FTP (port 21) stages into
  `/blackbox/upgrade/` and is not a media interface (untouched).
- No legitimate development or interoperability interface (developer mode, signed plugins, SDK) is
  known.

## 5. Head tracking (§7)

From B003-T3, offline.
- Node 25/2 (IMU) table 0 holds 15 entries; only items 0 and 3 are registered.
  - Item 0, `i2c2_recovery_count`: u32, default/min 0, max `0xffffffff`.
  - Item 3, `headtrack_config_param.force_send_open`: u8, default 0, range 0–1, current value 0.
- No `0x15` (Glass) frames appear in any capture, so there is no quaternion stream. The `00/82` push is
  constant in 138 of 138 frames; whether the goggles were moved during capture is not recorded.
- Goggles 3 gets pose inside the goggles (natartos DUSS `0x15/0x31`/`0x32` with `imu:2`). Nothing
  shows N3 routing pose to a USB host.
- Classification: stock PC head tracking is **Unknown, leaning potentially blocked**. Head tracking
  with a receiver on the goggles is technically likely but needs unsupported access.
- A next step is justified only as a *passive* capture while the owner moves the goggles, to see
  whether any IN message varies. No parameter writes.

## 6. Independent challenge (§8)

From B003-T4, accepted with minor edits.
- **Unsupported assumptions:**
  - The archives' DJI signatures were never authenticated.
  - The player chain, work-mode manager and service map were traced on 0600 only.
  - It is untested whether `supportable` flags can change at runtime.
  - 84 of 213 ledger rows are unresolved, including `simulator 0x1a/0x52`, `wlm 0x04`, `extend 0x73`,
    `special 0x02`, `hdvt 0x3f` and `glass 0x34`.
  - "Mobile OTG is outbound-only" rests on one Apple-MFi write-up.
  - Hosts other than Fly-Android and Assistant were not examined.
- **Justified next experiments, ranked:**
  1. Offline 0900 trace of `supportSimulator()`, the work-mode loader and the unresolved ledger rows.
  2. DJI release notes and Fly iOS tables.
  3. A passive capture of DJI Fly on a phone in mobile OTG, if the owner has a phone and agrees.
  4. Only Assistant-identical read-only requests.
- **Not justified under current rules:** sending `0b/1a`, `0b/53`, `0x34` or any ledger command;
  parameter writes; RNDIS probes or port scans; impersonating `2ca3:1020` or a mobile host; mode
  toggles; exploits.

## 7. Alternative receivers (§9)

No legitimate deployment mechanism for code on the N3 is known: no developer mode, no signed plugin,
no documented service mode.
- The Goggles 3 Eyepiece precedent relies on a firmware-accepted DUML service command (`07/64`) that
  does not work on N3.
- E420Z relies on an exploit and remains research-only.
- The receiver design itself (length-prefixed Annex-B → `vc8000d` → `extra_blending`) is portable; the
  missing piece is the legitimate deployment.

## 8. Upstream compatibility (§10)

See [UPSTREAM_PROPOSAL.md](../UPSTREAM_PROPOSAL.md).
- **A:** the space before `-` breaks `--goggles Goggles_N3` and leaves trailing spaces in names. The
  fix is a `short_name()` helper with fake-based tests; no packet behaviour changes.
- **A2 (new):** on DJI `libusb0_device` per-interface nodes, iProduct is the interface string, so
  `_libusb0_links` name matching can skip nodes. Goggles 3 impact is a Hypothesis.
- **B:** an identification-only N3 path, after Stage 2 and the maintainer's agreement on rule 2.

No production code changed and no PR was opened.

## 9. Agents, findings, disagreements, integration

| Agent (role, model) | Task | Key findings | Integration |
|---|---|---|---|
| `n3-firmware-research` (Sonnet) | T1 `remote_playback` | Avata 360 timing; WL-fed; `1020` unattributed; JSON contents decisive | REMOTE_PLAYBACK.md |
| `n3-video-media` (Sonnet) | T2 media architecture + receivers | Component vs pipeline per item; FTP staging; no legitimate deployment | §4, §7, VIDEO_PATHS.md |
| `n3-usb-duml` (Sonnet) | T3 head tracking | Exact 03/e0–e2 decode; no 0x15 frames; conditions for a PC path | §5 |
| `n3-qa-safety` (Sonnet) | T4 challenge | "Not demonstrated" not "blocked"; assumptions; ranked experiments | VIDEO_PATHS.md revision (D-022) |
| `n3-qa-safety` (Sonnet) | T5 safety review | GO-with-fixes: burn approval on attempt, validate id, last-moment re-checks, open in try, name-match risk, firmware is owner-attested, listing of implicit requests | All applied |
| `n3-usb-duml` (Sonnet) | T6 USB review | GO-with-fixes: deadline after open, MI_04-only verification, control audit, capture readiness, seq 0x2710 | All applied |

**Disagreements:** none open. T5 predicted the name-match failure as a Hypothesis; attempt 1
confirmed it in a different form (the interface string instead of a whitespace mismatch). The fix
follows D-019.
**Lead's own errors, recorded:** UAC prompts were not announced before attempt 1 and the self-test.
The capture wrapper was not validated for elevation before first use.

## 10. Quality assurance and test results

| Check | Result |
|---|---|
| n3diag mock tests | 40 passed |
| ruff (repo) | clean |
| Upstream gates via `gates_guarded.py` (final run) | G1, G2, G5, G6 (0 hard; 6 expected agent-steering notices), LINKS: PASS; G3 PASS; G4 **702 passed, 1 skipped**; hwguard 13 guards, **0 blocked hits** |
| Independent reviews before hardware | 2 × GO-with-fixes, all fixes applied |
| Hardware run evidence | capture + before/after diff + owner visual check |

## 11. Remaining blockers and risks

| # | Item | Type |
|---|---|---|
| 1 | No live stock video path demonstrated; deciding offline evidence needs 0900 material (download approval) | Blocker (research) |
| 2 | Stage 2 needs a separate approval; `00/4f` without `00/51`/`00/32` untested | Blocker (approval) |
| 3 | Hardware sessions need an owner-started elevated PowerShell (USBPcap behaviour) | Process constraint |
| 4 | Firmware value in approvals is owner-attested until Stage 2 reads the manifest | Risk (low) |
| 5 | No Goggles 3 for regression; A2 impact on Goggles 3 unknown | Risk |

## 12. Recommended next work order (B004, proposal)

1. Stage 2 (`n3.manifest`), with separate approval, run the same way. First add an offline test that
   checks `parse_version` against chunk-boundary splits.
2. Get the 0900 pipeline JSONs and `products.json` (from upstream researchers, or by an approved
   download). Then an offline trace of `remote_playback`, `supportSimulator()` and the unresolved
   ledger rows.
3. A passive capture while the owner moves the goggles (head-tracking variance check), and if the owner
   has a phone, a passive capture of DJI Fly in mobile OTG.
4. Draft upstream issue text for Part A and A2.

## 13. Acceptance checklist

| Criterion | Status |
|---|---|
| Fork-local diagnostic transport over `libusb0_device`; product guards preserved | Complete |
| Stage 1 implemented and independently reviewed; owner approval with scope, deviation and expected behaviour | Complete |
| Model/firmware verification, exclusive access, exact allow-list, timeouts, capture, before/after checks, no retries, no driver/firmware/persistent changes | Complete (firmware owner-attested) |
| Stage 2 only after separate approval | Respected (not run) |
| `remote_playback` research with references | Complete (REMOTE_PLAYBACK.md) |
| Firmware media architecture research | Complete (§4; 0900 binary tracing pending material) |
| Head tracking research, no parameter changes | Complete (§5) |
| Independent technical challenge | Complete (§6) |
| Alternative receiver assessment | Complete (§7) |
| Whitespace issue + identification-only proposal; no production change, no PR | Complete (§8) |
| Independent reviews before hardware; offline tests and gates; actual results | Complete |
| Deliverables B003.md, B003_REPORT.md, REMOTE_PLAYBACK.md; docs updated; agents recorded | Complete |
| Commit and push; no merge, no PR | See commit |
