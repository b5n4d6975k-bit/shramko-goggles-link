# Progress log

| Work order | Date | Status | Summary | Report |
|---|---|---|---|---|
| B001 | 2026-12-03 | Delivered, awaiting technical review | Repo/branch verified; upstream architecture and N3 history analysed; local tools inventoried; passive hardware discovery of the N3 (descriptors byte-identical to upstream's 0600 record; app refuses it from PnP data); feasibility and architecture proposal; B002 outlined. No source code changed; nothing sent to the goggles. | [B001_REPORT.md](reports/B001_REPORT.md) |
| B002 | — | Not authorized | Recommended scope in B001 report §11 | — |

## Open owner actions

1. Read the N3 firmware version from the goggles menu (Settings → About) and note it.
2. Note the goggles' current USB/OTG mode setting (e.g. "Wired Connection to Computer").
3. Decide on tool installs for B002 (Python venv with `pytest`, `pyusb`, `ruff`; `ffmpeg`;
   optionally USBPcap + Wireshark).
4. Decide whether any active step (e.g. one DUML identity read, which also needs a driver on
   MI_04) may be proposed in B002.
