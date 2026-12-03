# Upstream contribution proposal: N3 bus-name normalisation + identification-only path (B003)

**Status: proposal only.** No production code was changed in B003 and no PR was opened. For the
maintainer's process (fork → PR to `main`, goggles-safety review for anything that changes what is
sent to goggles) see CONTRIBUTING.md and discussion #10.

## Part A — Windows device-name whitespace (small, low risk, safe to submit first)

**Finding (Verified, B002/B003):** Windows reports the N3's `DEVPKEY_Device_BusReportedDeviceDesc`
as `Goggles_N3 -<serial>`: there is a space (0x20) before the dash. Goggles 3 names seen upstream
have no space (`Goggles3-<serial>`).

**Effects in upstream code (code reading, `ae539e7`):**

| Site | Code | Effect with `Goggles_N3 -<serial>` |
|---|---|---|
| `orchestrator/winpnp.py:324` `_chosen` | `want in (bus.lower(), bus.split('-')[0].lower())` | `--goggles Goggles_N3` → `'goggles_n3'` vs `'goggles_n3 '`: no match; the N3 cannot be selected by name |
| `orchestrator/winpnp.py:370` `goggles_name` | `bus.split('-')[0]` | returns `'Goggles_N3 '` (trailing space) into user messages and logs |
| `orchestrator/winpnp.py:397`, `:418` | `bus.split('-')[0]` | same trailing space in labels / known-goggles list |
| `orchestrator/device_profiles.py:83` `_name_code` | removes spaces and underscores | already correct (`zv300`) |
| `orchestrator/goggles_usb.py:237-238` `_libusb0_links` | full-string compare, both sides from the same iProduct string | unaffected |

**Proposed change (sketch, ~10 lines):**

```python
# winpnp.py
def short_name(bus_name):
    """Bus name without the serial suffix and surrounding spaces ('Goggles_N3 -X' -> 'Goggles_N3')."""
    return (bus_name or '').split('-')[0].strip()

# _chosen: compare against short_name(dev['bus_name']).lower() as well as the full name
# goggles_name / usb_label / known_goggles: use short_name(...)
```

**Tests (fakes only):** `_dev(..., 'Goggles_N3 -SERIAL', N3_LAYOUT)` →
`pick_device(nodes, bus_name='Goggles_N3')` returns it; `goggles_name(nodes) == 'Goggles_N3'`;
existing Goggles 3 tests unchanged. No packet behaviour changes (the N3 stays refused), so this part
should not need the goggles-safety review beyond the normal one.

### A2 — libusb0 per-interface product string (new, B003)

**Finding (Verified on N3 with DJI's `libusb0_device`, B003 Stage 1 attempt 1 capture):** each
interface is a separate libusb0 node; pyusb's `dev.iProduct` on the MI_04 node is string index 12,
the interface string `BULK Interface`, not the device name. `goggles_usb._libusb0_links` compares
that string with the PnP bus name when `bus_name` is given or `strict` is set, so such nodes are
skipped (`goggles_usb.py:236-240`). **Hypothesis for Goggles 3:** the same driver may make
`--goggles <name>` or the two-device strict mode fail to find the link there too; this fork has no
Goggles 3 to confirm. Worth a maintainer check before Part A is merged.

## Part B — Identification-only N3 path (later, needs the goggles-safety review)

**Goal:** when an N3 is connected, the app can say "DJI Goggles N3, firmware 01.00.0900, PC video not
supported yet" instead of only "not supported", using the same read-only requests DJI Assistant sends
on every connect.

**Prerequisites before proposing it upstream:**
1. Fork evidence: B003 Stage 1 (`00/01` → 31/0) and B004 Stage 2 (14 × `00/4f`, without the
   `00/51`/`00/32` prefix) **passed** with capture verification (2026-12-03).
2. A fakes-based test suite (reuse `docs/n3/tools/n3diag` mocks as fixtures, rewritten to upstream
   conventions under `tests/`).
3. The maintainer's agreement to relax device-safety rule 2 for **exactly** these requests to a device
   PnP already classifies as `zv300`.

**Sketch:**
- `device_profiles.py`: `zv300` profile gets `path='identify'` (new value): still no service mode,
  no driver change, no deploy.
- `goggles_usb.py`: a `Goggles.identify_only()` path reusing `_libusb0_links` on MI_04
  (`0x04`/`0x85` only), sending `00/01` to 31/0 and, if approved, the `00/4f` manifest requests;
  `duml.parse_version()` already parses the reply (verified offline). Harden `parse_version` first:
  attributes can straddle 256-byte chunk boundaries (B002 technical review).
- `shramko_goggles_link.py`: for `path == 'identify'`, print model + firmware and exit cleanly.
- Exclusions: never `00/4a` (sends the PC clock), `00/51`, `00/32`, `07/64`, `0b/xx`, `03/xx`.

**Not included:** anything video-related; no N3 video path exists yet.
