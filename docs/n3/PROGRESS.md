# Progress log

| Work order | Date | Status | Summary | Report |
|---|---|---|---|---|
| B001 | 2026-12-03 | Delivered, awaiting technical review | Repo/branch verified; upstream architecture and N3 history analysed; local tools inventoried; passive hardware discovery of the N3 (descriptors byte-identical to upstream's 0600 record; app refuses it from PnP data); feasibility and architecture proposal; B002 outlined. No source code changed; nothing sent to the goggles by this work. | [B001_REPORT.md](reports/B001_REPORT.md) |
| B001-A | 2026-12-03 | Delivered, awaiting technical review | Official DJI software research: owner-installed DJI Assistant 2.1.42 (same installer hash as upstream's analysis) inspected statically; N3 = `zv300_gl` / `ZV300_E3T` / `ZV300_GFSK`; `libusb0_device` 5.0.0.7 now bound to MI_03–07; firmware **01.00.0900** verified from the device manifest; PC vs mobile OTG compared; passive N3-only captures of Assistant discovery (MI_04 DUML sequence identical to upstream's Goggles 3 handshake); no inbound video interface established. | [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md), [B001_REPORT.md §13](reports/B001_REPORT.md#13-b001-a-addendum--official-dji-software-research) |
| B002 + B002-A | 2026-12-03 | Delivered, awaiting technical review | B001 docs reconciled; venv + FFmpeg; all gates pass under the fork-local hardware guard; `libusb0_device` reuse recommended (no WinUSB); two-stage read-only identification proposed (not executed); capture analysis (IMU node 25/2, headtrack parameter, `00/82` push, byte-identical handshake); video paths compared (no live stock path; E420Z not acceptable); head-tracking findings; n3diag mock framework (26 tests); permanent governance framework | [B002_REPORT.md](reports/B002_REPORT.md), [VIDEO_PATHS.md](VIDEO_PATHS.md) |
| B003 | — | Not authorized | Proposed in B002 report §12 | — |

## Open owner actions

1. Confirm in the goggles' menu (Settings → About): firmware version and OTG setting (requested
   in Norwegian in B002; answer pending).
2. **Do not run a firmware update** in DJI Assistant (its N3 page opens on Upgrade); keep
   Assistant closed when it is not needed.
3. Decide on B003: approval of stage 1 (`n3.version`) of the read-only identification, and of
   obtaining 0900 firmware material for offline analysis.
