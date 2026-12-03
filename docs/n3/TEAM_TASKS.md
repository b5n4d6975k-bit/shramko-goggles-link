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
| 2026-12-04 ~00:03 (local) | B007 upstream 1.4.0 write-nothing check (owner: "Minst 30 %, godkjent"); capture from the owner's elevated PowerShell, program run non-elevated by the lead | lead + owner | 1.4.0 refused the N3 (`--selfcheck` → "DJI Goggles N3"; normal start → "leaves it as it is"); capture: nothing to MI_03..07, no configuration change; PnP unchanged; owner: menu normal |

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

## B005 (2026-12-03) — no hardware

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B005-S | Firmware source URL + extraction-tool review (read, never run) | `n3-firmware-research` (Sonnet) | read-only | — | exact URL, provenance, tool review, extraction plan | Done: no locatable source; tools reviewed |
| B005-U1 | Upstream branch: device-name whitespace normalisation | `n3-windows-integration` (Sonnet), own worktree | branch `n3/upstream-name-normalization` from `upstream/main`: `orchestrator/winpnp.py`, `tests/test_device_profiles.py` or new test file | — | minimal diff, tests, guards intact, gates | Done: `3c4cbd1`; lead-verified |
| B005-U2 | Upstream branch: manifest parsing improvements | `n3-windows-integration` (Sonnet), own worktree | branch `n3/upstream-manifest-parsing` from `upstream/main`: `orchestrator/duml.py`, new test file | — | minimal diff, tests, guards intact, gates | Done: `55a403c`; lead-verified on real replies |
| B005-L1 | Contact draft update, acquisition request, download/verify/extract after approval | lead | `docs/n3/**`, `work/n3/firmware/` | S | integrity verified, extracted read-only | Blocked: no source; drafts updated |
| B005-A | 0900 pipeline configs | `n3-firmware-research` (Sonnet, local) | read-only on `work/n3/firmware/` | L1 | sources/sinks/direction/modes | Not run: no material (lead consolidated existing evidence) |
| B005-B | 0900 native network player | `n3-video-media` (Sonnet, local) | read-only | L1 | PC-accessible input? | Not run: no material |
| B005-C | DLNA + other stock input paths | `n3-firmware-research` (Sonnet, local) | read-only | L1 | completeness, activation | Not run: no material |
| B005-D | Independent architectural challenge | `n3-qa-safety` (Sonnet) | read-only | A–C | classification of findings | Done (on the lead's consolidation) |
| B005-L2 | MEDIA_ARCHITECTURE_0900, VIDEO_FEASIBILITY, decision gate, report | lead | `docs/n3/**` | all | deliverables | Done |

Remote-session note: the upstream branches are small and need this PC's hardware guard and test
environment, and the firmware work needs local material, so local subagents (with worktree isolation
for code) are used instead of cloud sessions.

## B006 (2026-12-03) — no hardware

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B006-F | DJI Assistant firmware acquisition, local read-only | `n3-firmware-research` (Sonnet) | read-only | — | legitimate method or "none", with evidence | Done: none |
| B006-R | Independent 0900 sources (new angles) | `n3-firmware-research` (Sonnet) | read-only, web | — | targets found or not, provenance | Done: not public; Zethrus holds them |
| B006-A | Legitimate receiver deployment review | `n3-video-media` (Sonnet) | read-only, web | — | mechanism table, A/B/C | Done: C |
| B006-Q | Independent code review of both upstream branches | `n3-qa-safety` (Sonnet) | read-only (git refs) | — | ranked findings, verdicts | Done: ready after fixes |
| B006-E | E420Z repository review (after the #10 post) | `n3-qa-safety` (Sonnet) | read-only, web | — | licence, access, changes, video path, reuse map | Done: category (c) |
| B006-G | Independent review of the hwguard narrowing (D-038) | `n3-qa-safety` (Sonnet) | read-only | L1 | safe/unsafe with paths | Done: safe; optional hardening proposed |
| B006-L1 | Branch fixes, rebase onto 1.4.0, DCO, isolated full gates | lead | clones in `work/n3/qa/`; branches `n3/upstream-*` | Q | gates green, real-data check | Done (see report §5) |
| B006-L2 | #10 and #7 checks; reply revision 4 for issue #7; `gh` set-up; publish after approval | lead + owner | `docs/n3/UPSTREAM_CONTACT_DRAFT.md` | E | owner approval; published URL | Done: published in #7 (22:37 UTC) |
| B006-L3 | FIRMWARE_ACQUISITION, UPSTREAM_READINESS, report, decision gate | lead | `docs/n3/**` | all | deliverables | Done |

Remote-session note (B006): not used. F needs this PC's DJI install, L1 needs the local guard and the
captures, and the web research is short and has to be checked here by the lead anyway.

## B007 (2026-12-03/04) — one owner-approved hardware session

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B007-R | Independent review of the v1.4.0 N3 refusal path | `n3-qa-safety` (Sonnet) | read-only (`git show v1.4.0`) | — | trace, verdict, conditions, expected traffic | Done: yes with conditions |
| B007-G | Review of the hwguard hardening | `n3-qa-safety` (Sonnet) | read-only | L2 | safe/unsafe, residuals | Done: safe with notes |
| B007-H | N3 hardware architecture (public sources) | `n3-firmware-research` (Sonnet) | read-only, web | — | draft HARDWARE_ARCHITECTURE.md, block diagram | Done: base pass written by the lead (§1–12) |
| B007-H2 | Supplement: Goggles 3 comparison (ggurov repo), component inventory, compatibility barrier | `n3-firmware-research` (Sonnet) | read-only, web + `git show upstream/main` | H | §13–19 draft | Done: adopted with lead additions |
| B007-HR | Independent technical review of the hardware architecture document | `n3-qa-safety` (Sonnet) | read-only | H2 | claims vs sources, labels, overreach | Done: accept after fixes; fixes applied |
| B007-L1 | Collaboration policy, governance, #7/#10 monitoring, replies via `gh` | lead + owner | `CLAUDE.md` fork section, `docs/n3/**`, agents | — | approved texts published | Done: 1 comment published |
| B007-L2 | hwguard hardening, `upstream_check`, adb stub, tests, regression gates | lead | `docs/n3/tools/**` | G | gates green | Done (report §10) |
| B007-L3 | 1.4.0 write-nothing N3 check (hardware) | lead + owner | hardware; `work/n3/runs/` | R | capture verdict, redacted log | Done: refused, nothing sent |
| B007-L4 | PR readiness on current upstream | lead | clones in `work/n3/qa/` | — | compatible, clean | Done; submission pending Andrii and the owner |
| B007-L5 | Inventory template, report, B008 scope | lead | `docs/n3/**` | all | deliverables | Done |

Remote-session note (B007): not used. Everything needed this PC's hardware, capture or guard, or was
small local documentation.

## B008 (2026-12-04) — offline only (D-042); no hardware

| ID | Task | Assignee (kind, model) | Files owned | Depends on | Acceptance | Status |
|---|---|---|---|---|---|---|
| B008-M | E420Z receiver media architecture (pinned `1bc71d6`) | `n3-video-media` (Sonnet) | read-only, web | — | data path, required/optional/privileged/persistent components, separation, temporary feasibility, sender reuse | Done |
| B008-S | Device safety and reversibility | `n3-qa-safety` (Sonnet) | read-only | — | filled inventory, risk matrix | **Stopped by the lead:** its brief was cut off; the lead wrote DEVICE_SAFETY_ASSESSMENT.md from the existing B006-E evidence (effects only, no access details) |
| B008-I | Upstream integration architecture | `n3-windows-integration` (Sonnet) | read-only (`git show upstream/main`) | — | PC-side modules, device contract, safety properties, tests | Done |
| B008-H | Hardware follow-up; FCC documents for manual retrieval | `n3-firmware-research` (Sonnet) | read-only, web | — | new evidence only; owner checklist | Done |
| B008-R | Independent challenge review | `n3-qa-safety` (Sonnet) | read-only | M, I, H, lead docs | challenges resolved | Done: accept after fixes; all adopted |
| B008-L | Governance (R-013, D-041, D-042), corrections, monitoring, deliverables | lead | `CLAUDE.md` fork section, `docs/n3/**`, agents | all | deliverables | Done |

Remote-session note (B008): not used. Each task needed the local repo documents together with web
research, and the results had to be integrated here by the lead in one pass.

## B009 (2026-12-04) — revised scope: final assessment; no hardware

| ID | Task | Assignee | Status |
|---|---|---|---|
| B009-L1 | R-015, reversibility categories, D-043 wording | lead | Done |
| B009-L2 | Truncated-brief cause analysis and safeguard (D-044) | lead | Done |
| B009-L3 | Verify E420Z user-facing documents line by line | lead | Done (source and access documents deliberately not analysed) |
| B009-L4 | FCC retrieval links and checklist | lead | Done (HARDWARE_ARCHITECTURE B008.3); page numbers not determinable (403) |
| B009-L5 | E420Z message | lead + owner | Drafted, then **cancelled** (D-045); never sent |
| B009-L6 | Final feasibility assessment and closure recommendation | lead | Done (B009_REPORT) |

No subagents were used in B009. After the scope revision the work was a bounded lead assessment from
existing evidence.

## Project closed (2026-12-04, D-047)

No open tasks. All assignments are closed.
