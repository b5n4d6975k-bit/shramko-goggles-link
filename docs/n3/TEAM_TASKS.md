# Team task board (fork-local)

Active and recent assignments. File ownership is exclusive while a task is open. "Read-only"
means the agent reports and the technical lead writes the files.

## B002 (2026-12-03)

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B002-T1 | Video-path and E420Z public research | subagent web-fetch (inherited model) | read-only | — | sourced report | Done; integrated into VIDEO_PATHS.md |
| B002-T2 | N3 playback / interfaces public research | subagent web-fetch (inherited model) | read-only | — | sourced report | Done; integrated |
| B002-T3 | Security and hardware-safety review of hwguard, n3diag, proposed `n3.identify`, E420Z | subagent general-purpose (inherited model) | read-only | — | ranked findings with fixes | Done; all findings fixed or adopted (B002 §13) |
| B002-T4 | Independent technical/test review of claims, n3diag, capture tool | subagent general-purpose (inherited model) | read-only (may run n3diag tests + ruff) | — | confirmed/refuted claims, bugs | Done; fixed/documented (B002 §13) |
| B002-T5 | Head tracking and sensor architecture research | subagent general-purpose (inherited model) | read-only | — | feasibility with evidence | Done; integrated (B002 §6) |
| B002-T6 | Firmware compatibility 0600 vs 0900, public research update | subagent general-purpose (inherited model) | read-only; scratch in session scratchpad | — | sourced comparison | Done; integrated (VIDEO_PATHS V9) |
| B002-L | Environment, gates, USB backend analysis, capture analysis, n3diag skeleton, hwguard, documentation, integration | technical lead (Opus) | all `docs/n3/**`, `CLAUDE.md` fork section, `.claude/agents/**` | T1–T6 | B002 deliverables | Done (pending external review) |

Model note: T1–T6 were started before B002-A set the Sonnet preference and ran on the inherited
model. From B002-A on, specialised agents use `model: sonnet` unless the lead records a reason.

## Hardware access log (lead only)

| When | Activity | Holder | Notes |
|---|---|---|---|
| 2026-12-03 17:10–17:25 | B001 passive discovery | lead | read-only queries, standard descriptors |
| 2026-12-03 17:45–17:53 | B001-A passive captures with DJI Assistant | lead | USBPcap `--devices 13`; Assistant launched with owner authorization |
| B002 | none | — | no device communication in B002 |
| 2026-12-03 19:25:53–19:26 (local) | B003 Stage 1 attempt `B003-S1-001` (owner: "Ja, kjør trinn 1") | lead | aborted in `open()` before any bulk write: MI_04 node product string did not match; transport sent 0 frames; no state change; approval burned; the elevated USBPcapCMD child kept running and needs the owner to stop it |
| 2026-12-03 ~20:27 (local) | Passive capture self-test of the revised capture wrapper (no request sent) | lead | USBPcapCMD (manifest `asInvoker`) again ended up as an elevated process (PID 2932; UAC policy: consent prompt on secure desktop) and could not be stopped from the non-elevated session; owner asked to stop it and to say whether a UAC dialog appeared |
| 2026-12-03 (after 20:27) | Owner stopped PID 2932 via Task Manager | owner | Owner confirms a UAC consent dialog appeared and was answered **Yes** (the elevation was not announced in advance — process gap, now covered by the CLAUDE.md interaction rules) |

## B003 (2026-12-03)

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B003-T1 | `remote_playback` deep-dive (§5) | `n3-firmware-research` (Sonnet) | read-only; scratch only | — | sourced answers to all §5 questions | Done; REMOTE_PLAYBACK.md |
| B003-T2 | Firmware media architecture + alternative receivers (§6, §9) | `n3-video-media` (Sonnet) | read-only; scratch only | — | sourced report; parser vs pipeline | Done; B003 §4, §7 |
| B003-T3 | Head tracking / IMU (§7) | `n3-usb-duml` (Sonnet) | read-only; may read git-ignored captures | — | evidence-labelled feasibility | Done; B003 §5 |
| B003-T4 | Independent challenge of "no stock live video" (§8) | `n3-qa-safety` (Sonnet) | read-only | — | assumptions, gaps, justified experiments | Done; VIDEO_PATHS revised |
| B003-T5 | Independent security review of the real transport + Stage 1 executor | `n3-qa-safety` (Sonnet) | read-only; may run n3diag tests | L1 | ranked findings | Done; GO-with-fixes, applied |
| B003-T6 | Independent technical/USB review of the real transport + Stage 1 executor | `n3-usb-duml` (Sonnet) | read-only; may run n3diag tests | L1 | ranked findings | Done; GO-with-fixes, applied |
| B003-L1 | Real libusb0 transport, pre/post state checks, capture wrapper, Stage 1 executor | technical lead (Opus) | `docs/n3/tools/n3diag/**` | — | mock tests; reviews T5/T6 | Done (40 tests) |
| B003-L2 | Whitespace issue + identification-only proposal (§10) | technical lead | `docs/n3/**` | — | proposal doc | Done; UPSTREAM_PROPOSAL.md |
| B003-L3 | Hardware Stage 1 run (only with owner approval) | technical lead + owner | hardware | L1, T5, T6 | capture-verified result | Done; attempt 2 PASS |
| B003-L4 | Integration, REMOTE_PLAYBACK.md, B003 report | technical lead | `docs/n3/**` | all | deliverables | Done |
| 2026-12-03 20:49 (local) | B003 Stage 1 attempt 2 `B003-S1-002` (owner: "Ja, forsøk 2"), run by the owner in an elevated PowerShell | lead + owner | **PASS**: 1 frame out, reply `zv300 gl Ver.A`, capture-verified, no state change, capture stopped cleanly; owner: menu normal |

## B004 (2026-12-03)

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B004-A | DLNA functionality | `n3-firmware-research` (Sonnet) | read-only | — | purpose, completeness, activation, direction, PC path | Done (B004 report §3) |
| B004-B | Native player, `libOmxPlayer.so` 0600→0900 | `n3-video-media` (Sonnet) | read-only | — | source architecture, sources, external control | Done (B004 report §3) |
| B004-C | 0900 work modes incl. `remote_playback`, simulator | `n3-firmware-research` (Sonnet) | read-only | — | disabled vs missing, gaps | Done (B004 report §3) |
| B004-E | Firmware 0900 sources + DJI Fly/mobile OTG practicality | `n3-firmware-research` (Sonnet) | read-only | — | sources with size/hash/provenance; Fly capture options | Done (FIRMWARE_0900.md, §6) |
| B004-D | Independent challenge of A–C | `n3-qa-safety` (Sonnet) | read-only | A, B, C | gaps, unexplored legitimate interfaces | Done (softenings adopted; Exhibit-mode lead) |
| B004-F | Stage 2 USB review | `n3-usb-duml` (Sonnet) | read-only; n3diag tests | L1 | ranked findings | Done; GO-with-fixes, applied |
| B004-G | Stage 2 safety review | `n3-qa-safety` (Sonnet) | read-only; n3diag tests | L1 | ranked findings | Done; GO-with-fixes, applied |
| B004-L1 | Stage 2 preparation (chunk tests, manifest parser, request analysis) | lead | `docs/n3/tools/n3diag/**` | — | tests; reviews F/G | Done (58 tests, dry run OK) |
| B004-L2 | Passive head-tracking capture tool + session | lead + owner | `docs/n3/tools/n3diag/**`; hardware | — | phase-tagged capture, comparison | Pending |
| B004-L3 | FIRMWARE_0900.md, UPSTREAM_CONTACT_DRAFT.md, report | lead | `docs/n3/**` | all | deliverables | Pending |
| 2026-12-03 ~21:33 (local) | B004 Stage 2 `B004-S2-001` (owner: "Ja, begge"), owner's elevated PowerShell | lead + owner | **PASS**: 14 frames out, 14 replies, manifest zv300 / 01.00.0900, capture-verified, no state change |
| 2026-12-03 ~21:37 (local) | B004 passive head-tracking capture (DJI Assistant open, owner moved goggles) | owner | our tool sent nothing; only constant `00/82` at 1/s in all phases |
