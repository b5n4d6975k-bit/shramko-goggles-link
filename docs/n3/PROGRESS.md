# Progress log

| Work order | Date | Status | Summary | Report |
|---|---|---|---|---|
| B001 | 2026-12-03 | Delivered, awaiting technical review | Repo/branch verified; upstream architecture and N3 history analysed; local tools inventoried; passive hardware discovery of the N3 (descriptors byte-identical to upstream's 0600 record; app refuses it from PnP data); feasibility and architecture proposal; B002 outlined. No source code changed; nothing sent to the goggles by this work. | [B001_REPORT.md](reports/B001_REPORT.md) |
| B001-A | 2026-12-03 | Delivered, awaiting technical review | Official DJI software research: owner-installed DJI Assistant 2.1.42 (same installer hash as upstream's analysis) inspected statically; N3 = `zv300_gl` / `ZV300_E3T` / `ZV300_GFSK`; `libusb0_device` 5.0.0.7 now bound to MI_03–07; firmware **01.00.0900** verified from the device manifest; PC vs mobile OTG compared; passive N3-only captures of Assistant discovery (MI_04 DUML sequence identical to upstream's Goggles 3 handshake); no inbound video interface established. | [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md), [B001_REPORT.md §13](reports/B001_REPORT.md#13-b001-a-addendum--official-dji-software-research) |
| B002 + B002-A | 2026-12-03 | Delivered, awaiting technical review | B001 docs reconciled; venv + FFmpeg; all gates pass under the fork-local hardware guard; `libusb0_device` reuse recommended (no WinUSB); two-stage read-only identification proposed (not executed); capture analysis (IMU node 25/2, headtrack parameter, `00/82` push, byte-identical handshake); video paths compared (no live stock path; E420Z not acceptable); head-tracking findings; n3diag mock framework (26 tests); permanent governance framework | [B002_REPORT.md](reports/B002_REPORT.md), [VIDEO_PATHS.md](VIDEO_PATHS.md) |
| B003 | 2026-12-03 | Delivered, awaiting technical review | **Stage 1 PASS** (one read-only `00/01` over DJI `libusb0_device`, reply `zv300 gl Ver.A`, capture-verified, no state change; attempt 1 aborted safely); remote_playback (aircraft/WL playback, not PC input on current evidence); media architecture; head tracking; independent challenge (video "not demonstrated"); upstream proposal | [B003_REPORT.md](reports/B003_REPORT.md), [REMOTE_PLAYBACK.md](REMOTE_PLAYBACK.md) |
| B004 | 2026-12-03 | Delivered, awaiting technical review | **Stage 2 PASS** (14 × `00/4f`, manifest `zv300` / 01.00.0900, capture-verified, no state change); passive head-tracking capture: no orientation data on the PC link (only constant `00/82`); media research (all "not demonstrated"; new Exhibit-mode lead); FIRMWARE_0900.md; upstream draft (not sent) | [B004_REPORT.md](reports/B004_REPORT.md), [FIRMWARE_0900.md](FIRMWARE_0900.md) |
| B005 | 2026-12-03 | Delivered, awaiting technical review | 0900 archive **not obtainable** (no source; toolchain reviewed, unused); media architecture consolidated; video feasibility: no credible legitimate real-time path on stock 0900; upstream branches `n3/upstream-name-normalization` (`3c4cbd1`) and `n3/upstream-manifest-parsing` (`55a403c`) on origin, no PR; contact drafts updated (maintainer + DJI support); decision gate: change direction, suspend video behind triggers T1–T4 (proposed); no hardware | [B005_REPORT.md](reports/B005_REPORT.md), [MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md), [VIDEO_FEASIBILITY.md](VIDEO_FEASIBILITY.md) |

## Open owner actions

1. Approve, adapt or hold the maintainer message ([UPSTREAM_CONTACT_DRAFT.md](UPSTREAM_CONTACT_DRAFT.md)),
   and choose its channel (discussion #10 or issue #7) and account.
2. Approve, adapt or hold the short DJI support enquiry (same file, second draft).
3. Approve opening the two upstream PRs (name normalisation, manifest parsing), or hold them until the
   maintainer has replied.
4. Decide on the decision gate: suspend video research and hardware work behind triggers T1–T4
   (B005 report §7, D-030 proposed).
5. The 0900 firmware archive: no source found; nothing to decide unless one appears (T4).
6. **Do not run a firmware update** in DJI Assistant; keep it closed when not needed.
