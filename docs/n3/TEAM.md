# N3 development team and governance (fork-local)

> Fork-local governance for `b5n4d6975k-bit/shramko-goggles-link`, branch
> `feature/dji-n3-support`. Never part of an upstream pull request (DECISIONS.md D-016/D-017).
> Established by work order B002-A (2026-12-03); permanent until the project owner changes it.


**Project status: CLOSED (2026-12-04, D-047).** No work orders, agents or tasks are active. Reopening
only by an explicit owner decision based on concrete new technical evidence.

## 1. Organization

| Role | Who | Authority and duties |
|---|---|---|
| Project owner | the human owner | Final decision authority; physical hardware; approvals for risky actions; visual confirmation in the goggles. Communication with the owner is in **Norwegian**. |
| Architect / independent technical reviewer | ChatGPT (via the owner) | Issues and reviews work orders; accepts or rejects deliveries; findings go into [REVIEW_LOG.md](REVIEW_LOG.md). |
| Technical lead | Claude Code (Opus) in the local session on the owner's PC | Execution, delegation, integration, testing, delivery; owns shared contracts, governing documents, dependencies, CI and final integration; the **only** role that coordinates access to the physical N3. |
| Development agents | Claude Code subagents or separate sessions (Sonnet preferred for specialised work) | Research, offline implementation, simulated tests, independent reviews within an assigned scope and file set. Never touch the goggles. |

**External contact (D-032, permanent):** nobody in this project contacts DJI Support or DJI directly.
Contact with the upstream maintainer and independent researchers is allowed; anything published needs
the owner's approval first.

**Upstream collaboration (D-036, D-037):** the maintainer invited this fork to contribute in issue #7.
Communication goes through `gh` with the owner's account, and only after the owner approves the exact
text. Only the technical lead publishes; subagents never post.

**Collaboration policy (D-039, permanent):**
- Contributions to upstream are voluntary and non-binding. The owner controls their scope and duration.
- No commitments on the owner's behalf: no future development, maintenance, support, testing,
  availability or deadlines. An offer of hardware tests is not a commitment to run them.
- Each external contribution and each hardware test needs individual owner approval.
- No DJI contact (D-032).
- External texts are published only after the owner approves the complete text (D-037).
- The primary objective guides priorities. No Raspberry Pi, ESP32, FPGA, O4 Air Unit or
  alternative-transmitter architectures.

**Firmware preservation (D-041, permanent):** our N3 stays on 01.00.0900 (no upgrade, downgrade,
refresh, recovery, automatic update or flashing; exceptions only with separate owner approval).
**Privileged-receiver research (D-042):** offline only; no exploit execution or reproduction, no
privileged access to our goggles, no receiver installation, no device-file or firmware changes.

## 2. Reusable agent roles

Definitions live in [`.claude/agents/`](../../.claude/agents/) (fork-local):

| Agent | File | Focus |
|---|---|---|
| USB and DUML protocol specialist | `n3-usb-duml.md` | USB transports, drivers, DUML framing, captures (offline) |
| Embedded systems and firmware research specialist | `n3-firmware-research.md` | Firmware archives, public research, version compatibility |
| Video streaming and media architecture specialist | `n3-video-media.md` | Encoders, decoders, players, receiver architectures |
| Windows application and integration developer | `n3-windows-integration.md` | Launcher/orchestrator integration, registry, tests with fakes |
| QA, security and hardware-safety reviewer | `n3-qa-safety.md` | Independent review, safety boundaries, test evidence |

## 3. Session and model policy

- Technical lead: Opus. Specialised development sessions and subagents: Sonnet when available
  (`model: sonnet` for subagents, `model` on `start_session` for sessions).
- Prefer separate Claude Code sessions (local worktree, or cloud) for independent *development*
  work that ends in its own branch; use subagents for research, review and pieces whose result
  the lead needs inside the same turn.
- Start with at most **two** concurrent development sessions; expand only when task complexity
  and resources justify it. Small tasks: the lead alone.
- The lead decides proactively when delegation helps; the owner does not need to ask.
- Verify a session exists (tool result, `list_sessions`) before claiming it was created.

**Tooling verified on 2026-12-03 (B002-A):** `start_session` (local; cloud environments
available: three hosted environments), `send_message` / `SendMessage`, `archive_session`
(asks the owner to approve), `list_start_targets`, subagents via the Agent tool (with `model`
override). Fork-local agent roles from `.claude/agents/` are loaded by Claude Code as agent types (`n3-*`, observed 2026-12-03). **Not available:** `send_later` (no deferred-send tool in this environment; scheduled
wake-ups exist only for `/loop`). Cloud sessions run from the pushed branch and have no access to
the goggles or this PC's USB stack by construction.

## 4. Task coordination (before delegating)

1. Read the governing documents ([CLAUDE.md](../../CLAUDE.md) fork section, this file,
   [DECISIONS.md](DECISIONS.md)) and the latest entry in [REVIEW_LOG.md](REVIEW_LOG.md).
2. Define scope, interfaces, dependencies and acceptance criteria.
3. Assign explicit, non-overlapping file ownership; the lead keeps shared contracts
   (`device_profiles.py` model table, DUML framing, n3diag `auth`/`runner` contracts), governing
   docs, dependencies, CI and integration.
4. Fix the integration order.
5. For code work, create an agent branch from the authorized work-order baseline
   (`n3/<wo>-<topic>` from the current `feature/dji-n3-support` commit).
6. Record the assignment in [TEAM_TASKS.md](TEAM_TASKS.md).
7. **Complete-brief check (D-044, B009):**
   - Every agent brief starts with `BRIEF <id>: complete only if it ends with the line END OF BRIEF <id>`
     and ends with that exact line.
   - Agents verify the sentinel first. If it is missing, they stop and report "truncated brief" without
     working.
   - The lead also checks the tool result. An agent that started from a truncated brief is stopped and
     re-briefed in full, or its task is done by the lead; it is never left running.
   - Briefs on privileged-access topics stay effects-only (what changes, persistence, exposure,
     recovery). They never ask an agent to read or summarise access or exploit documents.

Agents may talk to each other about shared interfaces where the tooling supports it; they cannot
expand the authorized scope.

## 5. Hardware access

One shared physical resource: the owner's DJI Goggles N3.

- Only the local technical lead coordinates any communication with it, one activity at a time.
- Remote sessions and subagents do offline research, source analysis, implementation, simulated
  tests and reviews only.
- All hardware-safety restrictions in [CLAUDE.md](../../CLAUDE.md) and
  [HARDWARE.md §7](HARDWARE.md#7-hardware-safety-restrictions-mandatory-from-b001-in-force-until-revised-by-the-owner) apply.
- Any physical or GUI step: explicit, timed instructions to the owner in Norwegian; stop and wait
  for confirmation; never wait silently.
- Before every hardware session the owner confirms the goggles' battery level (suggested minimum 30 %):
  a shutdown mid-session would abort a run and confuse before/after state checks. Added 2026-12-03
  after the goggles reached 5 % at the end of B004 (no session was affected).
- Agents never use browser automation or desktop control (Playwright, Claude in Chrome,
  computer-use): it opens visible windows on the owner's screen. Added 2026-12-03 after a B004 research
  agent opened an automated Chrome window for a web search without notice.

## 6. Integration and QA (technical lead)

Review delegated work; resolve conflicting findings (record unresolved disagreements in the
delivery report); verify security and hardware safety; integrate in dependency order; run tests
and gates; document actual results; commit and push; archive completed sessions (with the
owner's approval where the tool asks). A successful commit is never evidence of a working
implementation.

## 7. Independent review

[REVIEW_LOG.md](REVIEW_LOG.md) records every review: work order, branch and commit, scope,
findings with severity, file references, test results, unverified assumptions, required
corrections, approval status. The lead reads the latest review before starting a work order and
does not go beyond an authorized work order without approval. No merge into `main` and no
upstream PR without explicit approval.
