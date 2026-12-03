# DJI Goggles N3 support — project overview (fork-local)

> Fork-local development documentation for `b5n4d6975k-bit/shramko-goggles-link`,
> branch `feature/dji-n3-support`. Not intended for the upstream pull request as-is
> (see [DECISIONS.md](DECISIONS.md) D-001/D-002). Upstream's own N3 research lives in
> [docs/research/n3/](../research/n3/README.md) and is not duplicated here.

## Objective

Extend [Shramko Goggles Link](../../README.md) with native support for **DJI Goggles N3**
(model code `zv300`) and deliver a stable, tested, maintainable implementation back to the
original developer (AndriiShramko) through a GitHub pull request.

## Roles

| Role | Responsibility |
|---|---|
| Project owner | Physical N3 access, approvals for risky operations, visual confirmation inside the goggles |
| Claude Code (this session) | Research, diagnostics, documentation, implementation and testing within the authorized work order |
| External technical reviewer | Reviews architecture, decisions, findings and each completed work order |
| Upstream maintainer | Final review and merge; owns agent-steering files, the device registry policy and the goggles-safety review |

## Current state (end of B001 + B001-A, 2026-12-03)

- The connected N3 is identified passively on Windows 11 (bus name `Goggles_N3`, VID:PID
  `2CA3:0020`, bcdDevice `0504`, 8 interfaces, High Speed). Its descriptors are
  byte-identical to the upstream-recorded 0600 unit. See [HARDWARE.md](HARDWARE.md).
- The upstream application (1.3.2) classifies this device as `zv300` / `not_zv902` from
  PnP data and refuses it before any USB packet (verified with the app's own read-only
  classifier on live PnP data; the launcher itself was not run).
- DJI Assistant 2 (installed by the owner during B001) identified the goggles and recorded
  firmware **`01.00.0900`** (owner confirmation pending). See
  [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md).
- **No PC-to-N3 video path is known on stock firmware.** A rooted route is claimed by a
  third party on firmware 0900 only and is unverified. See [RESEARCH.md](RESEARCH.md).
- N3 support is therefore at the research stage. Feasibility and the proposed approach are in
  [ARCHITECTURE.md](ARCHITECTURE.md); the B001 report is
  [reports/B001_REPORT.md](reports/B001_REPORT.md).

## Document map

| File | Content |
|---|---|
| [PROJECT.md](PROJECT.md) | This overview |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Upstream architecture as it bears on N3; proposed N3 integration |
| [RESEARCH.md](RESEARCH.md) | Upstream and public N3 research, with references and evidence labels |
| [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md) | Official DJI software, drivers, OTG modes, capture procedure (B001-A) |
| [HARDWARE.md](HARDWARE.md) | Physical N3 discovery results and safety restrictions |
| [TESTING.md](TESTING.md) | Diagnostic and test framework design |
| [DECISIONS.md](DECISIONS.md) | Decision log |
| [PROGRESS.md](PROGRESS.md) | Work-order progress log |
| [work-orders/](work-orders/B001.md) | Work-order texts |
| [reports/](reports/B001_REPORT.md) | Work-order reports |
| [tools/](tools/win_usb_descriptors.py) | Fork-local read-only diagnostics |
| [evidence/](evidence/b001-usb-descriptors-win.json) | Redacted evidence files |

Permanent agent instructions for this work are in the fork-local section of
[CLAUDE.md](../../CLAUDE.md).

## Evidence labels used in these documents

- **Verified** — reproduced in this fork with a recorded command and output.
- **Observed (hardware)** — seen on the physical N3 here; may depend on mode/firmware.
- **Reported** — stated by upstream research or third parties; not reproduced here.
- **Hypothesis** — reasoned, not tested.
- **Assumption** — taken as given, unverified.
- **Proposal** — a suggested course of action.
