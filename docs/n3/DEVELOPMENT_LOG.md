# Development log (fork-local)

Chronological record of what was actually done, by whom, with results. Newest last.

## 2026-12-03

| Time (local) | Work order | Who | What | Result |
|---|---|---|---|---|
| 17:05–17:35 | B001 | lead | Repo/upstream analysis; tool inventory; passive PnP + hub-IOCTL descriptor discovery; app classifier on live PnP | N3 identified; descriptors = upstream 0600 record; app refuses N3; commit `8e3b793` |
| 17:28–17:40 | B001-A | lead (+2 web-fetch subagents) | Static inspection of owner-installed DJI Assistant 2.1.42; DJI pages; public protocol research | `zv300_gl`/`ZV300_E3T`; firmware 0900 in Assistant storage; commit `528ef65` |
| 17:45–17:55 | B001-A | lead | USBPcap captures (device 13 only) S0/S2/S3; offline DUML decode | 570 CRC-valid frames on MI_04; manifest `01.00.0900`; handshake = `duml.enable_plan()`; commit `bf26a12` |
| ~18:00 | B002 | lead | `.venv` (Py 3.14.2; pytest 8.3.5, ruff 0.17.6, pyusb 1.2.1); FFmpeg 9.1 essentials (gyan.dev, SHA-256 `b9bbbb3a…58fd` matched) in `work/tools/` | Installed project-locally; no system-wide change |
| ~18:05 | B002 | lead | Fork-local `hwguard.py`; gates G1–G6 + LINKS (G3/G4 guarded) | All pass; G4 699 passed / 4 skipped (3 ffmpeg-on-PATH, 1 POSIX-only); first guarded run exposed 1 guard-induced failure, guard narrowed |
| ~18:15 | B002 | lead | Static review of `libusb0_device` support; capture analysis (parameter tables, 00/82) | See B002 report §3, §5 |
| ~18:20 | B002 | 2 web-fetch subagents | E420Z architecture; N3 playback/interfaces | Integrated into VIDEO_PATHS.md |
| ~18:25 | B002 | lead | `n3diag` mock-only framework + 17 tests | 17 passed; ruff clean; real-device run refused |
| ~18:35 | B002 | 4 general-purpose subagents (parallel, read-only) | Safety review; technical/test review; head tracking; firmware 0600↔0900 | See B002 report §13 |
| ~18:40 | B002-A | lead | Governance framework: TEAM, TEAM_TASKS, DEVELOPMENT_LOG, REVIEW_LOG, `.claude/agents/`, CLAUDE.md pointers; session-tool verification | `send_later` unavailable; others available |
| ~18:50 | B002 | lead | Applied review findings: hwguard v2 (sockets, subprocess, hit counter) + `gates_guarded.py`; n3diag hardening (26 tests); capture tool drop counter + redaction; evidence JSON provenance note; doc wording; bus-name space verified (`Goggles_N3 -`) | n3diag 26 passed; ruff clean |
| ~18:55 | B002 | lead | Resolved reviewer disagreement: 18/18 discovery frames byte-identical to `enable_plan()[:18]` in S2 and S3 | Technical reviewer upheld |
| ~19:00 | B002 | lead | Full guarded gate run (`gates_guarded.py`); B002 report, VIDEO_PATHS, governance docs | See B002 report §2 |
| ~19:10 | B003 | 4 Sonnet agents (parallel) | remote_playback; media architecture; head tracking; independent challenge | Integrated (REMOTE_PLAYBACK.md, VIDEO_PATHS.md revision, B003 report) |
| ~19:15 | B003 | lead | Real libusb0 transport, host checks, lock, capture wrapper, Stage 1 executor; dry run on host | Dry run OK |
| ~19:20 | B003 | 2 Sonnet reviewers | Safety + USB review of Stage 1 | GO-with-fixes; all fixes applied; 39 tests |
| 19:25 | B003 | lead (owner approved) | Stage 1 attempt 1 | Aborted in open() before any write (libusb0 node name check); capture: 0 MI_04 bulk data, only 5×GET_CONFIGURATION + 2×GET_DESCRIPTOR(string); no state change; USBPcapCMD ended elevated (owner's UAC Yes) and had to be stopped by the owner |
| ~20:25 | B003 | lead | Name check replaced by PnP identity + exact libusb0 node picture; capture wrapper rewritten; 40 tests; passive capture self-test | Self-test again produced an elevated USBPcapCMD (owner's UAC Yes); stopped by the owner |
| 20:49 | B003 | owner + lead | Stage 1 attempt 2 from owner's elevated PowerShell | **PASS**; capture-verified; no state change |
| ~20:56 | B003 | lead | Full guarded gates; B003 report and docs | all gates pass (G4 702/1 skipped, 0 guard hits); n3diag 40 |
| ~21:00 | B004 | 4 Sonnet agents (A/C, B, E) + later D, F, G | Media research, firmware sources, challenge, Stage 2 reviews | Integrated; one agent used Playwright for a Google search (visible window; owner noticed) → closed, artifacts deleted, rule D-027 |
| ~21:15 | B004 | lead | `n3diag.manifest` (robust parser + chunk validation), Stage 2 literals (Assistant-identical), per-reply abort, capture checks, head-tracking capture tool, FIRMWARE_0900.md, upstream draft | 58 tests; Stage 2 dry run OK |
| ~21:33 | B004 | owner + lead | Stage 2 in owner's elevated PowerShell (`n3.manifest` enabled after approval) | **PASS**; capture-verified |
| ~21:37 | B004 | owner | Passive head-tracking capture with DJI Assistant | 00/82 only, constant payload, 1.0/s in all phases |
| ~21:45 | B004 | lead | Evidence summaries, B004 report, full guarded gates | see report §9 |
| ~21:50 | B004 | owner | Goggles battery at 5 % after the sessions; owner advised to switch off and charge; battery check added to hardware-session preconditions (TEAM.md) | no hardware work pending |
| ~22:10 | B005 | 3 Sonnet agents (S, U1, U2; U1/U2 in worktrees) | Firmware source + tool review; two upstream branches | No source found; branches `3c4cbd1`, `55a403c` |
| ~22:20 | B005 | lead + D (Sonnet) | MEDIA_ARCHITECTURE_0900, VIDEO_FEASIBILITY, decision gate; challenge | Corrections applied; one point rejected with evidence |
| ~22:30 | B005 | lead | Verified both branches (real-reply parse; worktree tests with fixed guard); contact drafts; full gates | see B005 report §9 |
| note | B005 | U1 agent | One unguarded pytest attempt was blocked by the permission classifier and rerun under the guard | recorded; no hardware contact |
| ~22:40 | B005 | lead | Final guarded gates: G1–G6 + LINKS PASS (G4 702/1); n3diag 1 clock-dependent test failure fixed (relative expiry), 58 passed | B005 report §9 |
| ~22:35 | B006 | lead | Work order recorded; found the 0900 mirror URL in upstream history (`013810b`), which corrects B005; Zethrus identified as the pack source | FIRMWARE_ACQUISITION |
| ~22:40 | B006 | 4 Sonnet agents (F, R, A, Q) in parallel | Assistant acquisition; sources; legitimate deployment; branch review | none / not public / C / ready after fixes |
| ~22:45 | B006 | owner | Approved posting the maintainer message (rev. 2) in #10 themselves; DJI enquiry "wait"; then permanent decision: no DJI contact (D-032) | DJI draft removed; rules added to CLAUDE.md, TEAM, agents |
| ~22:50 | B006 | lead | Discussion #10 read via public API/HTML: our message not posted; E420Z reports PC video into N3 on 0900; maintainer asks licence/change/undo | contact draft rev. 3 (needs new approval) |
| ~22:55 | B006 | `n3-qa-safety` (Sonnet) | E420Z repo review (read-only) | category (c) |
| ~23:00 | B006 | lead | Branches rebased onto upstream 1.4.0 with sign-off; QA fixes and 13 tests; isolated clones; scan_injection artefact proven; full guarded gates | UPSTREAM_READINESS §4 |
| ~23:15 | B006 | lead | Issue #7 read: Andrii invites this fork (D-036); alkeridrorto-ops' 0900 analysis (`remote_playback`: no external input); LAP87 exists (#70). Reply revision 4 for #7 | UPSTREAM_CONTACT_DRAFT |
| ~23:20 | B006 | owner + lead | `gh` 2.106.0 installed via winget (owner instruction; official package, verified hash); not yet authenticated. Permanent `gh` workflow (D-037) | CLAUDE.md, TEAM.md |
| ~23:25 | B006 | lead | v2 gates: 15 G4 failures in upstream's new `test_libusb0_device.py`, caused by our guard's class stubs (reproduced on pure upstream); guard narrowed (D-038), negative check OK; rebased onto `2c59118`; full gates rerun | UPSTREAM_READINESS §1 |
| ~23:35 | B006 | owner + lead | Owner authenticated `gh` (scopes gist, read:org, repo, workflow); owner approved the revision-4 text; v2 branches green; owner approved force-with-lease for our two fork branches (`3c4cbd1`→`d6ef33b`, `55a403c`→`83d3245`) after the auto-mode classifier blocked the first attempt | branches on origin |
| 23:37 | B006 | lead | **Published** the approved reply in issue #7 via `gh`: https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7394473376 (body verified identical to the approved text) | D-036, D-037 |
| ~23:52 | B007 | lead | B006 review recorded (R-011); collaboration policy (D-039) in CLAUDE.md, TEAM.md and the agents; #7/#10 checked: no new replies | — |
| ~23:55 | B007 | 2 Sonnet agents (R, G) | R: v1.4.0 N3 refusal path (yes with conditions: adb server); G: hwguard hardening review (safe with notes) | conditions met (adb stub, selfcheck pre-flight, no `--goggles`) |
| ~23:58 | B007 | lead | hwguard hardened (`WinUsbLink.open`, pyusb backends, `win_usb_descriptors.dump`; refusal of that tool as a script); `n3diag.upstream_check` + adb stub + 6 tests | n3diag 64 passed |
| 00:03–00:05 | B007 | owner + lead | **Hardware:** upstream 1.4.0 write-nothing check on the N3 (0900), capture-verified | refused; nothing to MI_03..07; menu normal |
| 00:20 | B007 | lead | #7: @alkeridrorto-ops posted the raw 0900 `dji_media_service.json` (all external inputs disabled). Owner approved the 1.4.0 result text; **published** via `gh`: https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7395157838 (verified identical) | D-037 |
| ~00:15 | B007 | 3 Sonnet agents (H, H2, HR) | N3 hardware architecture: base pass, Goggles 3 comparison and compatibility barrier, independent review | HARDWARE_ARCHITECTURE.md; barrier = disabled functionality + access (Hypothesis, medium) |
| ~00:30 | B007 | lead | Full gates with the hardened guard: both branches on `38d8ede` and the dev branch green (LINKS re-run after HARDWARE_ARCHITECTURE.md existed) | report §10 |
| ~00:45 | B008 | lead | R-013 recorded; B007 comment count and "only known, reported" wording corrected; firmware preservation (D-041) and research authorization (D-042) in CLAUDE.md, TEAM.md, HARDWARE.md, PROJECT.md and all agents | — |
| ~00:50 | B008 | 4 Sonnet agents (M, S, I, H) | M media architecture; S safety; I integration; H hardware follow-up | S stopped: its brief was cut off; the lead wrote the safety assessment from existing evidence |
| ~00:55 | B008 | lead | Monitoring: #7/#10 no new posts; E420Z unchanged since `1bc71d6` (issue #3: fails on 1300); upstream `38d8ede`, both PR branches merge cleanly | — |
| ~01:10 | B008 | lead | RECEIVER_ARCHITECTURE and DEVICE_SAFETY_ASSESSMENT written from M and I plus existing evidence; HARDWARE_ARCHITECTURE B008 follow-up; template §9a | — |
| ~01:20 | B008 | `n3-qa-safety` (R) + lead | Challenge review: accept after fixes; all fixes applied; report, D-043 (proposed), R-014 | — |
| ~01:40 | B009 | lead | R-015; reversibility categories; D-044 brief safeguard in TEAM.md and agents | — |
| ~01:50 | B009 | lead | E420Z user-facing documents at `1bc71d6` verified line by line (DEVICE_SAFETY_ASSESSMENT §0a). A source-code search was stopped by the safety classifier and abandoned; the downloaded source copy was deleted. An FCC fetch was blocked by the permission control and dropped | — |
| ~02:00 | B009 | lead + owner | E420Z message presented for approval (no answer), then cancelled by the owner's revised scope (D-045) | not sent |
| ~02:10 | B009 | lead | Final feasibility assessment: no credible path within the restrictions; closure recommended (D-046); monitoring at closure: nothing new | B009_REPORT |
| ~02:30 | Closure | owner + lead | R-016 recorded; D-046 approved; project CLOSED (D-047); status documents updated; nothing deleted | final commit |
