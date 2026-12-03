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
