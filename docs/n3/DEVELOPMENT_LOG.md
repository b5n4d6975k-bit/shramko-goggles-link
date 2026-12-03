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
