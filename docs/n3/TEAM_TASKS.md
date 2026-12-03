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

## B003 (2026-12-03)

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B003-T1 | `remote_playback` deep-dive (§5) | `n3-firmware-research` (Sonnet) | read-only; scratch only | — | sourced answers to all §5 questions | Assigned |
| B003-T2 | Firmware media architecture + alternative receivers (§6, §9) | `n3-video-media` (Sonnet) | read-only; scratch only | — | sourced report; parser vs pipeline | Assigned |
| B003-T3 | Head tracking / IMU (§7) | `n3-usb-duml` (Sonnet) | read-only; may read git-ignored captures | — | evidence-labelled feasibility | Assigned |
| B003-T4 | Independent challenge of "no stock live video" (§8) | `n3-qa-safety` (Sonnet) | read-only | — | assumptions, gaps, justified experiments | Assigned |
| B003-T5 | Independent security review of the real transport + Stage 1 executor | `n3-qa-safety` (Sonnet) | read-only; may run n3diag tests | L1 | ranked findings | After L1 |
| B003-T6 | Independent technical/USB review of the real transport + Stage 1 executor | `n3-usb-duml` (Sonnet) | read-only; may run n3diag tests | L1 | ranked findings | After L1 |
| B003-L1 | Real libusb0 transport, pre/post state checks, capture wrapper, Stage 1 executor | technical lead (Opus) | `docs/n3/tools/n3diag/**` | — | mock tests; reviews T5/T6 | In progress |
| B003-L2 | Whitespace issue + identification-only proposal (§10) | technical lead | `docs/n3/**` | — | proposal doc | Pending |
| B003-L3 | Hardware Stage 1 run (only with owner approval) | technical lead + owner | hardware | L1, T5, T6 | capture-verified result | Pending |
| B003-L4 | Integration, REMOTE_PLAYBACK.md, B003 report | technical lead | `docs/n3/**` | all | deliverables | Pending |
