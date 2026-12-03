# Review log (fork-local)

Newest first. Read the latest entry before starting a work order.

## R-016 — Final external technical review (B009) and project closure, 2026-12-04

- **Work order:** B009. **Commit reviewed:** `0ce1986`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Findings:** B009 approved; the recommendation to close the project is supported.
- **Owner decision:** **D-046 approved. The project is CLOSED: technical objective not achieved within
  the current restrictions.**
- **Closing instructions:**
  - preserve all code, research, evidence, documentation and contribution branches;
  - preserve firmware 01.00.0900;
  - no external contact, no PRs, no further research or monitoring, no B010;
  - do not delete local research material or captures.
- **Reopening:** only by an explicit owner decision based on concrete new technical evidence.

## R-015 — External technical review of B008, 2026-12-04

- **Work order:** B008. **Commit reviewed:** `6ef0a65`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Accepted:**
  - B008 as a completed research delivery;
  - the NO-GO for installing or executing E420Z's existing solution on our N3.
- **Not accepted:** that persistent changes are inherently irreversible. Four categories are now
  distinguished:
  - technically irreversible;
  - no documented reversal;
  - no independently verified restoration;
  - not reversible under our restrictions.
  - The NO-GO is evidence-dependent, not a permanent technical conclusion. Fixed in
    DEVICE_SAFETY_ASSESSMENT §0/§2/§5/§6, B008_REPORT and D-043.
- **Approval status:** **Accepted.** B009 authorized (bounded):
  - a message to E420Z for owner approval;
  - verification of summary-based evidence against raw sources;
  - FCC links, pages and checklist for the owner;
  - PR branches maintained;
  - investigation of the truncated brief;
  - no broad research and no unrelated upstream work.

## R-014 — B008 internal reviews (Sonnet subagents), 2026-12-04

- **Scope:** independent challenge (agent R) of RECEIVER_ARCHITECTURE.md and
  DEVICE_SAFETY_ASSESSMENT.md.
- **Findings:**
  - "Verified" labels rested on WebFetch summaries.
  - The O4 requirement was overstated.
  - Receiver separability is irrelevant without a supported entry point.
  - Reversibility may be unknowable, and for our unit it cannot be shown.
  - The token is anti-confusion only; a lying device can forge capabilities.
  - The 80–90 % reuse figure was unsupported.
  - Missing risks: an accidental update on a modified unit, and unauditable root code with a listener.
  - An in-rules alternative was under-explored: upstream hardening useful regardless.
- **Disposition:** all adopted. Six anticipated disagreements were accepted rather than contested.
- **Process note:** agent S's brief was cut off at launch, so the lead stopped it unused and wrote the
  safety assessment from existing evidence.
- **Approval status:** internal; external review of B008 pending.

## R-013 — External technical review of B007, 2026-12-04

- **Work order:** B007. **Commit reviewed:** `1f7e450`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Accepted:**
  - the verified upstream 1.4.0 N3 refusal test;
  - the guard improvements;
  - the collaboration policy;
  - the comparative hardware research;
  - the regression results;
  - the inventory template.
- **Corrections requested:**
  - (1) The number of published comments in B007_REPORT: fixed. One in B007, one in B006.
  - (2) Privileged access is the only **known, reported working** route, not necessarily the only
    possible one. Fixed in B007_REPORT, D-040 and HARDWARE_ARCHITECTURE §16, and kept throughout.
- **Approval status:** **Accepted.** B008 authorized:
  - permanent firmware preservation on 0900 (D-041);
  - controlled offline-only research of a reversible privileged-access receiver (D-042);
  - E420Z architecture assessment;
  - device safety and reversibility;
  - hardware follow-up;
  - upstream monitoring;
  - an independent review.

## R-012 — B007 internal reviews (Sonnet subagents), 2026-12-04

- **Scope:**
  - R: v1.4.0 N3 refusal path (static);
  - G: hwguard hardening;
  - HR: HARDWARE_ARCHITECTURE.md.
- **Findings:**
  - R: yes with conditions (selfcheck pre-flight; no `--goggles`; no adb server; non-elevated;
    redaction).
  - G: safe with notes (the descriptor tool run as a script; the limitations list).
  - HR: accept after fixes (overreach on the shared E3T family, G3 values used as N3 evidence,
    contradictions between base pass and supplement, missing alternative explanations).
- **Disposition:** all conditions were met in the hardware run. All G notes and all HR must-fix and
  should-fix items were applied.
- **Approval status:** internal; external review of B007 pending.

## R-011 — External technical review of B006, 2026-12-03

- **Work order:** B006. **Commit reviewed:** `8b0a76f`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Findings:**
  - Accepted as a research and QA delivery.
  - Classification accepted: specific external evidence pending, with active upstream collaboration.
  - Primary objective unchanged: real-time PC video to the N3 through a software-based solution.
  - Both contribution branches conditionally accepted on the reported review and test results.
- **Approval status:** **Accepted.** B007 authorized: collaboration policy, monitoring #7/#10 with
  `gh`, PR readiness (submission only after Andrii's response, DCO confirmation and per-PR approval),
  the maintainer-requested write-nothing 1.4.0 N3 test (with owner authorization), guard hardening,
  the device-change inventory template, bounded firmware analysis if files arrive.

## R-010 — B006 internal reviews (Sonnet subagents), 2026-12-03

- **Scope:**
  - F: DJI Assistant acquisition, local and read-only.
  - R: independent 0900 sources.
  - A: legitimate receiver deployment.
  - Q: independent code review of both upstream branches.
  - E: E420Z repository review after the 2026-12-03 post in #10.
- **Findings:**
  - F and R: no legitimate route to the 0900 archive. The mirror URL is in upstream history (corrects
    B005). Zethrus holds the 0900 extracts.
  - A: class C, no supported mechanism.
  - Q: both branches ready after fixes (DCO B1; tests S2; fallback S3; style S4; real-stream S5).
  - E: E420Z's path is unsupported access with persistent, partly undocumented changes. Its docs state
    no latency figure.
- **Disposition:**
  - All Q findings fixed, or resolved on real data (S5).
  - F's doubt that 0900 is a real N3 version was rejected with device evidence (B004 manifest).
  - E's corrections were adopted (V8 latency wording; re-pin to `1bc71d6`).
- **Approval status:** internal; external review of B006 pending.

## R-009 — External technical review of B005, 2026-12-03

- **Work order:** B005. **Commit reviewed:** `95fe954`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Findings:**
  - Accepted as a research delivery with documented blockers.
  - Firmware acquisition and first-hand 0900 analysis remain incomplete.
  - The suspension recommendation was **not** accepted as final: one bounded investigation of the
    remaining gaps comes first.
- **Approval status:** **Accepted with blockers.** B006 authorized (official and independent
  acquisition investigation, upstream coordination, branch QA, alternative architecture review,
  decision gate A/B/C; no hardware).
- **Owner decision during B006:** no contact with DJI (D-032).

## R-008 — B005 internal reviews (Sonnet subagents), 2026-12-03

- **Scope:** architectural challenge (D) of MEDIA_ARCHITECTURE_0900, VIDEO_FEASIBILITY and the draft
  decision gate; the lead verified the two upstream branches (U1, U2) independently.
- **Findings:** D: `latency_first_lvpipe.json` had already been read upstream (the claim that it was
  missing was stale); evidence labels overstated; unsupported numbers; triggers needed for a
  suspension. U1/U2: guard root pitfall in worktrees; a worktree-path artifact in
  `test_scan_injection`.
- **Disposition:** all adopted except D's "USB speed never shown" (rejected: verified 480 Mbit/s in
  B001). Guard fixed (D-031).
- **Approval status:** internal; external review of B005 pending.

## R-007 — External technical review of B004, 2026-12-03

- **Work order:** B004. **Commits reviewed:** `b16c81c`, `dc47b07`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Findings:** identification and manifest retrieval demonstrated; communication layer sufficient for
  this phase; the primary objective (real-time PC video) must drive priorities; avoid open-ended research
  without specific justification; SD-card playback is not real-time FPV.
- **Approval status:** **Accepted.** B005 authorized (firmware 0900 acquisition with final owner approval,
  media architecture research, video feasibility, upstream contribution branches, contact draft update,
  strategic decision gate; no hardware testing).

## R-006 — B004 internal reviews (Sonnet subagents), 2026-12-03

- **Scope:** Stage 2 USB/DUML (F), Stage 2 safety (G), challenge of media research (D).
- **Findings:** F GO-with-fixes (required: abort on reply status/header anomaly; recommended: length
  and remaining consistency); G GO-with-fixes (exact ordered OUT match, reply count check, docstring,
  test updates); D: soften "no PC pathway" to "not demonstrated", keep wired remote_playback route
  open, new Exhibit-mode lead, ask upstream and put the archive decision to the owner.
- **Disposition:** all applied (D-023…D-026). One G suggestion (check chunk index in the reply header)
  not applicable: the header carries remaining bytes, not an index (F's decode); seq matching covers it.
- **Approval status:** internal; external review of B004 pending.

## R-005 — External technical review of B003, 2026-12-03

- **Work order:** B003. **Commits reviewed:** `5d93947`, `2f99238`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Findings:** independent PC→N3 DUML communication through the existing DJI driver is demonstrated;
  the primary objective remains live PC video; identification work must not displace it.
- **Approval status:** **Accepted.** B004 authorized (firmware evidence, media pipeline research,
  Stage 2 preparation with separate approval, passive head-tracking capture, DJI Fly assessment,
  upstream contact draft).

## R-004 — B003 internal reviews (Sonnet subagents), 2026-12-03

- **Work order:** B003. **Scope:** real transport, Stage 1 executor, hardware-safety boundary (T5);
  USB/libusb0 behaviour, frame, reply matching, capture verification (T6); independent challenge of
  the video conclusion (T4).
- **Findings:** T5 and T6 GO-with-fixes (burn-on-attempt, approval id validation, last-moment
  re-checks, open in try/finally, deadline after open, MI_04-only verification, control audit, capture
  readiness, seq 0x2710). T4: conclusion must read "not demonstrated", with stated limits.
- **Disposition:** all applied before the first hardware run; T4 adopted (D-022). Attempt 1 then
  exposed a libusb0 naming behaviour that neither review had settled (D-019).
- **Approval status:** internal; external review of B003 pending.

## R-003 — External technical review of B002 and B002-A, 2026-12-03

- **Work order:** B002, B002-A. **Commits reviewed:** `199df7d`, `1f977fe`, `d52e459`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Findings:** (scope) the absence of a discovered stock video input is not proof that none exists;
  (priority) live PC→N3 video remains the primary objective, identification is an intermediate
  milestone; (research) `remote_playback` in 0900 is the priority lead.
- **Owner-confirmed facts:** firmware `01.00.0900`, OTG "Wired connection to computer" (menu).
- **Approval status:** **Accepted.** B003 authorized (controlled Stage 1 communication subject to the
  owner's explicit approval; Stage 2 separately).

## R-002 — B002 internal reviews (subagents), 2026-12-03

- **Work order:** B002. **Branch/commit reviewed:** `feature/dji-n3-support`; findings applied
  before commits `199df7d` (B002-A) and `1f977fe` (B002).
- **Reviewers:** independent subagents (security/hardware safety; technical/test review), see
  [reports/B002_REPORT.md](reports/B002_REPORT.md) §13 for findings, severity and the lead's
  disposition.
- **Approval status:** internal only; the external technical review of B002 is pending.

## R-001 — External technical review of B001 and B001-A, 2026-12-03

- **Work order:** B001, B001-A. **Branch/commits reviewed:** `feature/dji-n3-support` at
  `8e3b793`, `528ef65`, `bf26a12`.
- **Reviewer:** project architect / independent technical reviewer (ChatGPT), via the owner.
- **Scope:** research and hardware discovery, official DJI software research, passive captures.
- **Findings:**
  - (major, documentation) Outdated and contradictory statements about installed tools, driver
    availability, verified firmware, completed captures, observed Assistant communication,
    device state changes by official software, remaining acceptance criteria and blockers.
  - (scope) Evidence establishes N3 identification, USB transport and DUML compatibility
    *during official DJI Assistant communication* only — not independent application
    communication, inbound video, ADB access or head tracking.
  - (process) Fork-specific agent instructions, research tools and project-management documents
    must be excludable from the upstream PR; maintainer-owned files must be respected.
- **Test results reviewed:** B001 G1/G6/LINKS; B001-A capture decode (570 frames, CRC-valid).
- **Unverified assumptions noted:** firmware via menu (requested again in B002), OTG setting.
- **Required corrections:** reconcile B001 docs (done in B002: corrections table in
  [B001_REPORT.md](reports/B001_REPORT.md#corrections-after-review-b002-2026-12-03),
  [PROJECT.md current state](PROJECT.md#current-state-b002-2026-12-03), D-016 exclusion list).
- **Approval status:** **Accepted** as completed research and hardware discovery, subject to the
  documentation corrections above. B002 authorized.
