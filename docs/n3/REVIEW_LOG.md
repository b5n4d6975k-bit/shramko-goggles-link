# Review log (fork-local)

Newest first. Read the latest entry before starting a work order.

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
