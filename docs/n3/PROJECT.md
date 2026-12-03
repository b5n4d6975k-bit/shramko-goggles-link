# DJI Goggles N3 support — project overview (fork-local)

> Fork-local development documentation for `b5n4d6975k-bit/shramko-goggles-link`,
> branch `feature/dji-n3-support`. Not intended for the upstream pull request as-is
> (see [DECISIONS.md](DECISIONS.md) D-001/D-002). Upstream's own N3 research lives in
> [docs/research/n3/](../research/n3/README.md) and is not duplicated here.

## Status: **CLOSED** (2026-12-04) – technical objective not achieved within current restrictions

**Final assessment (B009):** no credible implementation path to PC video on the N3 exists within the
current project restrictions. The owner approved closure (D-046, D-047; R-016). The project may be
reopened only by an explicit owner decision based on concrete new technical evidence.
- Everything is preserved for a possible reopening on concrete new evidence: research, evidence, tools
  and the two unsubmitted upstream branches. See [B009_REPORT.md](reports/B009_REPORT.md) §5–6.
- The goggles stay on firmware 01.00.0900 (D-041).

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

## Current state (B002, 2026-12-03)

This section is authoritative for the *current* state; HARDWARE.md §§1–6 and the B001 report
§§4–5 describe the state at B001 discovery time.

| Item | Current state | Evidence |
|---|---|---|
| OTG setting | "Wired connection to computer" | Owner, goggles menu (2026-12-03) |
| Device | DJI Goggles N3 (`zv300`), bus name `Goggles_N3 -<serial>`, `2CA3:0020`, bcdDevice `0504`, High Speed, behind an ASM107x USB 2.0 hub port | Verified (B001, re-checked B001-A) |
| Firmware | **`01.00.0900`, preserved permanently (D-041: no upgrade, downgrade, refresh, recovery or flash)** (`ZV300_E3T` 10.00.59.41, `ZV300_GFSK` 48.00.07.47) | Verified from the device manifest in a passive capture (B001-A) **and confirmed by the owner in the goggles' menu** (2026-12-03) |
| Vendor-interface driver | DJI `libusb0_device` 5.0.0.7 (`libusb0_device.sys` 1.2.6.0, WHQL) on MI_03–MI_07; `libusb0_device.dll` in System32/SysWOW64 | Verified; installed by the owner's DJI Assistant 2 install, not by this work |
| DJI software | DJI Assistant 2 (Consumer Drones Series) 2.1.42 installed; closed when not capturing | Verified |
| State changes by official software | Driver binding (install, Verified). Assistant sends `00/4a` with the PC's date/time on connect (2 of 2 captures; that it *sets the clock* is a Hypothesis from the payload); the goggles push `00/82` about once per second while a host reads MI_04 (first push arrived before any PC reply) and the PC acknowledges each | Observed (B001-A captures) |
| Upstream app vs N3 | Refuses N3 from PnP data before any packet (`zv300`/`not_zv902`); no N3 packet path in the code after that refusal | Classification verified on live PnP; "nothing sent" from code reading (launcher not run, no capture of it) |
| Diagnostic tools | `.venv` (Py 3.14.2, pytest 8.3.5, ruff 0.17.6, pyusb 1.2.1); FFmpeg 9.1 in `work/tools/`; Wireshark/tshark 5.0.0 + USBPcap 1.5.4.0 | Verified (B002) |
| Upstream gates | G1–G6 + LINKS pass locally via `gates_guarded.py` (G4 702 passed / 1 skipped; 0 guard hits) | Verified (B002 final run) |
| Independent PC → N3 communication | **Stage 1 PASS** (B003, 2026-12-03): one read-only DUML `00/01` over DJI's `libusb0_device` from the fork-local tool; reply `zv300 gl Ver.A`; capture shows exactly that one frame; no state change | Verified ([evidence](evidence/b003-stage1-summary.json)) |
| Firmware manifest read by our tool | **Stage 2 PASS** (B004): `zv300`, `01.00.0900` | Verified ([evidence](evidence/b004-stage2-summary.json)) |
| Head-pose data on the PC link | None observed in normal operation (B004 passive capture) | Verified for that setup |
| Inbound video | **Not demonstrated** on stock firmware (not proven impossible); no credible legitimate real-time path on 0900 (B005); own research paused, decision gate B (B006); a root-exploit path is reported by E420Z (not used here) | See [VIDEO_FEASIBILITY.md](VIDEO_FEASIBILITY.md), [MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md), [VIDEO_PATHS.md](VIDEO_PATHS.md), [REMOTE_PLAYBACK.md](REMOTE_PLAYBACK.md), [FIRMWARE_0900.md](FIRMWARE_0900.md) |
| Upstream contributions | Branches `n3/upstream-name-normalization` and `n3/upstream-manifest-parsing` on upstream 1.4.0, DCO, QA-fixed, gates green; on origin (fork); no PR opened | [UPSTREAM_READINESS.md](UPSTREAM_READINESS.md) |
| Community N3 video | E420Z reports PC video into N3 on 0900 via a root exploit (2026-12-03, #10); not adopted or run here (D-034) | [B006 report](reports/B006_REPORT.md) §4 |
| Stock 0900 video inputs | All external, network and USB inputs disabled in the shipped `dji_media_service.json` (Reported by @alkeridrorto-ops, #7); no stock PC input (D-040, proposed) | [MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md) |
| Upstream 1.4.0 vs our N3 | Refuses the N3; capture: nothing sent to MI_03..07 (B007) | [HARDWARE.md](HARDWARE.md) §10, [#7](https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7395157838) |

**Kept out of the upstream PR:** `docs/n3/**` and the fork-local `CLAUDE.md` section
([DECISIONS.md](DECISIONS.md) D-016).

## Document map

| File | Content |
|---|---|
| [PROJECT.md](PROJECT.md) | This overview |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Upstream architecture as it bears on N3; proposed N3 integration |
| [RESEARCH.md](RESEARCH.md) | Upstream and public N3 research, with references and evidence labels |
| [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md) | Official DJI software, drivers, OTG modes, capture procedure (B001-A) |
| [VIDEO_PATHS.md](VIDEO_PATHS.md) | Inbound video pathway comparison and E420Z assessment (B002) |
| [REMOTE_PLAYBACK.md](REMOTE_PLAYBACK.md), [FIRMWARE_0900.md](FIRMWARE_0900.md) | `remote_playback` assessment (B003); firmware 0900 research (B004) |
| [MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md), [VIDEO_FEASIBILITY.md](VIDEO_FEASIBILITY.md) | 0900 media architecture and per-path video feasibility (B005) |
| [UPSTREAM_CONTACT_DRAFT.md](UPSTREAM_CONTACT_DRAFT.md) | Draft message to the upstream maintainer (DJI is not contacted, D-032) |
| [FIRMWARE_ACQUISITION.md](FIRMWARE_ACQUISITION.md), [UPSTREAM_READINESS.md](UPSTREAM_READINESS.md) | 0900 acquisition routes; upstream PR readiness (B006) |
| [DEVICE_CHANGE_INVENTORY_TEMPLATE.md](DEVICE_CHANGE_INVENTORY_TEMPLATE.md), [HARDWARE_ARCHITECTURE.md](HARDWARE_ARCHITECTURE.md) | Device-change/rollback inventory template; N3 hardware architecture (B007, B008) |
| [RECEIVER_ARCHITECTURE.md](RECEIVER_ARCHITECTURE.md), [DEVICE_SAFETY_ASSESSMENT.md](DEVICE_SAFETY_ASSESSMENT.md) | Privileged-receiver assessment and target; device safety and reversibility (B008, offline) |
| [HARDWARE.md](HARDWARE.md) | Physical N3 discovery results and safety restrictions |
| [TESTING.md](TESTING.md) | Diagnostic and test framework design |
| [DECISIONS.md](DECISIONS.md) | Decision log |
| [PROGRESS.md](PROGRESS.md) | Work-order progress log |
| [work-orders/](work-orders/B001.md) | Work-order texts |
| [reports/](reports/B001_REPORT.md) | Work-order reports |
| [tools/](tools/win_usb_descriptors.py) | Fork-local read-only diagnostics, capture decoder, `hwguard`, `n3diag/` mock framework |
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
