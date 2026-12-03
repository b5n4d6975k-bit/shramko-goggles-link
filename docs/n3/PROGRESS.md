# Progress log

| Work order | Date | Status | Summary | Report |
|---|---|---|---|---|
| B001 | 2026-12-03 | Delivered, awaiting technical review | Repo/branch verified; upstream architecture and N3 history analysed; local tools inventoried; passive hardware discovery of the N3 (descriptors byte-identical to upstream's 0600 record; app refuses it from PnP data); feasibility and architecture proposal; B002 outlined. No source code changed; nothing sent to the goggles by this work. | [B001_REPORT.md](reports/B001_REPORT.md) |
| B001-A | 2026-12-03 | Delivered (capture step blocked on approval) | Official DJI software research: owner-installed DJI Assistant 2.1.42 (same installer hash as upstream's analysis) inspected statically; N3 = `zv300_gl` / `ZV300_E3T` / `ZV300_GFSK`; `libusb0_device` 5.0.0.7 now bound to MI_03–07; Assistant recorded the goggles' firmware as **01.00.0900**; PC vs mobile OTG compared; no inbound video interface established; capture procedure prepared. | [DJI_SOFTWARE_RESEARCH.md](DJI_SOFTWARE_RESEARCH.md), [B001_REPORT.md §13](reports/B001_REPORT.md#13-b001-a-addendum--official-dji-software-research) |
| B002 | — | Not authorized | Recommended scope in B001 report §11 | — |

## Open owner actions

1. Confirm the N3 firmware version `01.00.09.00` in the goggles menu (Settings → About) and
   note the OTG setting ("Wired Connection to Computer" expected).
2. **Do not run a firmware update** in DJI Assistant (its N3 page opens on Upgrade); keep
   Assistant closed when it is not needed.
3. Decide on installing Wireshark + USBPcap for the passive capture (DJI_SOFTWARE_RESEARCH.md §8).
4. Decide on tool installs for B002 (Python venv with `pytest`, `pyusb`, `ruff`; `ffmpeg`).
5. Decide whether any active step may be proposed in B002.
