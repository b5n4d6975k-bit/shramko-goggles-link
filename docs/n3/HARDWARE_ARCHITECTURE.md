# DJI Goggles N3 — physical hardware architecture (public sources)

Status: B007-H (agent `n3-firmware-research`), public sources only, 2026-12-04; edited and spot-checked by
the lead.
- Nothing was measured on the owner's unit except the USB facts marked "Verified (own)".
- Labels: Verified / Reported / Hypothesis / Assumption / Unknown.
- Confidence: high / medium / low.
- The B007 supplement (Goggles 3 comparison, component inventory, compatibility barrier) is in §13 and
  later sections.

## 1. Summary

- **Public information about N3 silicon is thin.**
  - No chip-by-chip teardown text was found. The one public teardown, a live stream, could not be read
    by our tools.
  - FCC block diagram, schematics and BOM are confidential.
- **Platform:** the firmware runs Android 9 with an aarch64 userland on the DJI "E3T" platform
  (`ZV300_E3T`, Android build `e3t_zv300`).
- **Decode/display chain** (VC8000D → blending renderer → 1080p panel, 60 fps) and the **USB link**
  (USB 2.0 High Speed, RNDIS) are both adequate for 1080p60 H.264/H.265 at 10–60 Mbit/s.
- **No hardware limit that blocks software PC streaming was found.** The blockers are access, policy and
  software: the stock firmware enables no PC-facing video input (§9).

## 2. What the public record says about the board

| # | Claim | Label | Conf. | Source |
|---|---|---|---|---|
| 2.1 | A community teardown has photos captioned "DJI N3 PCB", "DJI E3T Chipsets", "DJI S2 RF Chipset" and an unlabelled "IE2000"; the wiki page has no body text or part numbers | Reported | high (that the photos exist) | S1 |
| 2.2 | Teardown notes (Mads Tech, 17 Nov 2024): the RF chip looked smaller than the S2 in O4 devices, "possibly a revision"; checks were ongoing | Reported (speculative) | low | S4 |
| 2.3 | Same post: the E3T marking reads "E3TPB", "likely a revision" | Reported (speculative) | low | S4 |
| 2.4 | Same thread: antennas, a sealed optical module and a PCB with a new cooling design | Reported | low | S4 |
| 2.5 | "E3T" is the DJI platform/product-family name: firmware module `ZV300_E3T`, Android build `e3t_zv300` (Android 9), DUML text `E3T ZV300 AC …`. Whether it names a specific processor is **Unknown** (see the supplement). `ZV300_GFSK` is the separate control-link module | Verified as a platform label | high | L1, L3, L4 |
| 2.6 | "S2" is a DJI RF/transceiver chip (O4 radio front end). "IE2000": function unknown | Hypothesis | low | S1, S4 |
| 2.7 | E3T/S2/IE2000 are DJI designations; no vendor datasheet found | Hypothesis | low | — |
| 2.8 | SoC core type and count, process node, RAM and flash type and size: **not publicly identified** | Unknown | — | L4 |

## 3. Hardware video decoder and encoder

| Claim | Label | Conf. | Source |
|---|---|---|---|
| The firmware has OMX components `OMX.dji.video_decoder.avc/hevc.vc8000d` (VeriSilicon VC8000D) and an encoder `vc8000e` | Reported (firmware) | high | L2, L5, S9 |
| `player_cfg.json` (0900): MediaPlayer H.264 ≤4K60 and HEVC ≤4K120 to `lcdc0_dsi` | Reported (independent analysis by alkeridrorto-ops, #7) | medium | L2 |
| VeriSilicon describes VC8000D as a multi-format decoder (H.264, H.265, VP9, AVS2, JPEG …), 4K60 10-bit-class configurations | Reported (vendor slide, search snippet; no datasheet) | medium | S6 |
| Limits of the N3's VC8000D instance (clock, level, latency) | Unknown: no public datasheet; they depend on SoC integration | — | S6, S7 |
| Outbound USB liveview: 1080p YUV → `vc8000e` H.264 at 10 Mbit/s (`app_liveview_pipe.json`) | Reported (independent analysis) | medium | L2 |

## 4. RAM and storage

- Internal RAM and flash are not identified (2.8).
- microSD up to 512 GB (Verified, vendor spec, high; S3).
- The mass-storage gadget ("Linux File-Stor Gadget") reported No Media on our unit (Verified own; L1).

## 5. USB controller and RNDIS

| Fact | Label | Conf. | Source |
|---|---|---|---|
| `2CA3:0020`, bcdUSB 2.10, High Speed 480 Mbit/s, 8 interfaces: RNDIS (IAD 0–1), mass storage (MI 2), 5 vendor bulk `ff/43/01` (MI 3–7, 512-byte bulk); BOS advertises a SuperSpeed capability | Verified (own) | high | L1 |
| Descriptor set byte-identical to the upstream Linux capture | Verified (own) | high | L1, L6 |
| Linux gadget stack (RNDIS, file-storage, `usb_bulk_raw` FunctionFS bulk0..4); controller IP (DWC2/DWC3?) not public | Verified (strings) / Hypothesis (controller) | medium / low | L1, L2 |
| Windows shows the RNDIS link at ~426 Mbit/s nominal (not a throughput measurement); stock address `192.168.60.2` | Observed | high | L1, L6 |
| Practical USB 2.0 HS bulk throughput is ~280–320 Mbit/s before RNDIS/TCP overhead | Assumption (general) | medium | — |

**Bandwidth check:** 1080p60 H.264/H.265 at 10–60 Mbit/s uses about 3–20 % of a practical HS pipe.
Uncompressed 1080p60 (~3 Gbit/s) would not fit; compressed video does.

## 6. Display

| Fact | Label | Conf. | Source |
|---|---|---|---|
| One 1920×1080 panel, 3.5" single screen, up to 60 Hz, 54° FOV | Verified (vendor spec) | high | S3, S1 |
| Panel technology: not stated by DJI, and not sourced elsewhere in this document | Unknown | — | S1, S3 |
| Firmware output `lcdc0_dsi` (MIPI DSI), `max_display_fps` 60 | Reported (firmware config) | high | L2 |
| DSI bridge or display-processor chip between SoC and panel | Unknown | — | — |
| Goggles 3 differs: two 0.49" micro-OLED panels, 1080p each, 100 Hz, 44° | Reported (retail/spec) | medium | S8 |

## 7. Radio and media pipeline

- **O4 link** (DJI spec): 2.4/5.1/5.8 GHz; up to 60 Mbit/s; minimum latency 31 ms with Avata 2
  (1080p/100) and 58 ms with Neo (1080p/60). Verified (vendor), high; S3.
- **FCC SS3-TKGSM24:** DTS 2402–2474 MHz, MIMO 2403.5–2469.5, 5157–5245 and 5727.5–5847.2 MHz; GFSK
  control link. Verified, high; S2.
- **Firmware pipeline:** radio → WL channel `wlvdec` → `vc8000d` → `extra_blending` renderer →
  `lcdc0_dsi`. Reported (firmware names), medium-high; L2.
- **Where a PC stream enters:** USB → RNDIS → Android network stack → receiver/player → `vc8000d` →
  `OMX.dji.iv_renderer.yuv.extra_blending` → panel. E420Z reports that this works on 0900 with their own
  receiver and privileged access through a vulnerability (S9). We have not verified it.
- The stock `OmxPlayer` accepts network URIs, but no PC-facing operation starts it, and the network
  modes are disabled in `dji_media_service.json` (L2, L4).

## 8. N3 vs Goggles 3 (first pass; superseded by §14)

| Aspect | N3 (`zv300`) | Goggles 3 (`zv902`) | Label |
|---|---|---|---|
| Display | single 3.5", 1080p, 60 Hz, 54° | two 0.49" micro-OLED, 1080p each, 100 Hz, 44° | Reported |
| Video link | O4, ≤60 Mbit/s | O4 family | Reported |
| USB ID | `2CA3:0020` | `2CA3:0020` | Verified |
| USB layout | RNDIS + mass storage + 5 vendor bulk | same family; ADB in service mode | Verified (N3) / Reported (G3) |
| Platform | Android 9, E3T | see supplement | Reported |
| ADB | none in stock mode | via the service-mode command upstream uses | Verified (N3) / Reported (G3) |

## 9. Hardware limits vs software, policy and access limits

**Hardware (public record):**
- **Decoder:** the VC8000D class covers H.264/H.265 1080p60 or better; the N3 player config states
  ≤4K60 H.264. No limit identified (low–medium; the instance limits are Unknown, §3).
- **Display:** 1080p at 60 Hz, so a 1080p60 source maps 1:1 (high).
- **USB 2.0 HS:** ample for compressed video (high).
- **Latency floor:** one 60 Hz frame is 16.7 ms. USB, decode and render add a few frames at most. O4
  aircraft paths quote 31–58 ms (low-medium).
- **No hardware limit preventing software PC streaming was found.** It agrees with E420Z's reported 1080p60
  on 0900.

**Software, policy and access (the actual blockers):**
- The shipped `dji_media_service.json` disables every external, network and USB input mode (L2).
- No stock listener receives video. E420Z's receiver needs privileged access, which is outside upstream's
  and our rules.
- Upstream's device registry refuses the N3. A Windows libusb0-class driver is needed for the vendor
  interfaces.

## 10. Functional block diagram (N3)

Confidence: [H] high, [M] medium, [L] low, [?] unknown.

```
 Aircraft / air unit (O4, 2.4/5.1/5.8 GHz, ≤60 Mbit/s) [H]
           │ radio
           ▼
 ┌─────────────────────────┐      ┌────────────────────────┐
 │ RF: "S2"-class          │      │ GFSK control radio     │
 │ transceiver + antennas  │      │ (ZV300_GFSK) [H]       │
 │ [L chip id, H function] │      └───────────┬────────────┘
 └───────────┬─────────────┘                  │
             │ baseband / data [M]             │
             ▼                                ▼
 ┌──────────────────────────────────────────────────────────┐
 │ Main application SoC: identity not public [?]            │
 │ (platform name "E3T", marking "E3TPB"; Android 9 aarch64)  │
 │  IE2000: function unknown [?]                            │
 │  RAM [?] · flash [?] · microSD slot ≤512 GB [H]           │
 │  WL channel `wlvdec` ──► VC8000D decoder [M]              │
 │  OMX player (network URIs, disabled modes) ──► VC8000D [M]│
 │  VC8000E encoder (outbound liveview) [M]                 │
 │  `extra_blending` renderer (OSD + video) [M]             │
 │  USB device controller (Linux gadget) [M]                │
 └──────┬──────────────────────┬────────────────────┬───────┘
        │ MIPI DSI `lcdc0_dsi`  │ USB 2.0 HS [H]     │ SD [H]
        ▼ [M]                  ▼                    ▼
 ┌──────────────────┐  ┌───────────────────────────┐ card
 │ Panel 1920×1080  │  │ USB-C: RNDIS 192.168.60.2 │
 │ 60 Hz, 3.5" [H]  │  │ + mass storage + 5 bulk   │
 │ bridge? [?]      │  │ [H]                       │
 └──────────────────┘  └─────────────┬─────────────┘
                                     ▼
          PC: a stream would enter as USB → RNDIS/TCP → receiver → VC8000D →
          extra_blending → DSI → panel (Reported by E420Z on 0900; not verified)
```

## 11. Public datasheets and FCC exhibits

- FCC ID SS3-TKGSM24 (SZ DJI Technology, granted 24 Oct 2024) has 35 exhibits.
  - **Public:** user manual, internal and external photos (after 22 Apr 2025), antenna datasheet, SAR
    and RF reports.
  - **Confidential (metadata only):** block diagram, circuit diagram, operational descriptions, BOM.
  - Verified (as a listing); S2.
- The internal-photos page returned HTTP 403 to the B007-H tooling. See the supplement for later
  attempts.
- No public VeriSilicon VC8000D datasheet (licensed IP).

## 12. Sources (base pass)

| ID | Source | Used for |
|---|---|---|
| S1 | https://fpvwiki.co.uk/dji-goggles-n3 | specs; teardown captions |
| S2 | https://fccid.io/SS3-TKGSM24 | grant, frequencies, exhibits, confidentiality |
| S3 | https://dji.com/goggles-n3/specs | display, link, latency, microSD |
| S4 | https://greyarro.ws/t/dji-goggles-n3-rumours-leaks-gossip-and-general-discussion/85405?page=3 | teardown notes |
| S5 | https://www.youtube.com/watch?v=81cF7TyaHGg | "DJI FPV Goggles N3 Teardown & Q&A – Live!" (content not extracted) |
| S6 | VeriSilicon 2019 slide (design-reuse-embedded.com, search snippet) | VC8000D formats |
| S7 | https://www.verisilicon.com/en/IPPortfolio/HantroVC9000D | later IP context only |
| S8 | https://dji.com/goggles-3/specs, retail listings | Goggles 3 display |
| S9 | https://github.com/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP | vc8000d/vc8000e, 1080p60 claim |
| L1 | [HARDWARE.md](HARDWARE.md) | own USB facts |
| L2 | [MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md) | media pipeline and config (incl. #7 raw config) |
| L3 | [FIRMWARE_0900.md](FIRMWARE_0900.md) | module versions |
| L4 | upstream `docs/research/n3/` (GOGGLES_N3, N3_FIRMWARE_0600, N3_STOCK_SERVICES, N3_0600_*) | Android 9, `e3t_zv300`, services |
| L5 | [VIDEO_PATHS.md](VIDEO_PATHS.md) | E420Z assessment |
| L6 | upstream `docs/research/n3/N3_USB_NETWORK.md` | `rndis0` address, descriptors |

**Not verified in the base pass:**
- the teardown video content;
- FCC photos (HTTP 403) and RF test reports;
- IE2000's function;
- SoC cores, RAM, flash, USB controller IP and display bridge;
- the VC8000D datasheet;
- Goggles 3 internals (see the supplement).

---

# B007 supplement (agent B007-H2, edited and spot-checked by the lead)

Public sources and read-only git only. **No image was viewed:** WebFetch returns text, and every FCC
route returned HTTP 403. So no part number was read from a photo, and none is invented here.

**Lead resolution of a base-pass disagreement (E3T):**
- §2.5 called "E3T" the application processor.
- Upstream's own identification table (`docs/ARCHITECTURE.md`) maps `E3T ZV900` to Goggles 2,
  `E3T ZV901` to Integra and `E3T ZV902` to Goggles 3. Our N3 answers `E3T ZV300` (Android build
  `e3t_zv300`).
- So **E3T is a DJI platform/board-family codename** shared by all four products (Verified for the
  identity strings; "same SoC" remains a Hypothesis, medium). The N3 marking "E3TPB" is then a board or
  revision label, not proof of a distinct chip.

## 13. Component inventory and annotated PCB references

### 13.1 N3 (the owner's preliminary items treated as claims)

| Component | Manufacturer | Part no. | Function | Datasheet | PCB location | Evidence | Conf. |
|---|---|---|---|---|---|---|---|
| "E3T" / "E3TPB" | DJI | not read from an image | Platform name (Android 9 `e3t_zv300`); marking "E3TPB" per the teardown | none public | not stated | Firmware (Verified, L3/L4); marking Reported (S4); caption (S1) | H as platform, L as chip identity |
| Main SoC | Unknown; Unisoc **not** established for N3 | Unknown | Runs Android | none | Unknown | The G3 sibling is reported Unisoc (§13.3); not transferred | Unknown |
| "IE2000" | Unknown | caption only, on image `Internal-RF1` | Unknown (RF or interface role = Hypothesis) | none | RF area (file name) | S1 | L |
| "S2" RF chipset | DJI (Reported) | none | O4-class RF transceiver (Hypothesis) | none | RF area | S1 caption; S4 "looks smaller", no usual label | L |
| NAND/eMMC | Unknown | Unknown | Storage | none | Unknown | fpvwiki file `DJI-Goggles-N3-Nand-scaled.jpg` (no caption) | Unknown |
| Antennas (4 OcuSync, 2 external omni + 2 internal) | DJI | Unknown | O4 link | FCC antenna exhibit (not read) | external/internal | S4 (one non-vendor post) | L |
| Display panel | Unknown | Unknown | 1920×1080, 60 Hz, 3.5" | DJI spec | behind the optics | S3; "LCD" is not sourced by DJI or S4 | M for resolution, Unknown for technology |
| VC8000D | VeriSilicon (IP block) | VC8000D | H.264/H.265 decode | none public | inside the main SoC (Hypothesis) | firmware OMX names (L2, S9) | H used, M location |

**Verdict on the owner's items:**
- "E3TPB processor": unverified; E3T is a platform name.
- "IE2000 chipset": caption only.
- "S2 RF chipset": caption plus a speculative post.
- "Four OcuSync antennas": one Reported post.
- "1920×1080 at 60 Hz": Verified. "LCD" is unsourced.

### 13.2 Annotated photo references (not embedded; none seen by us)

Base URL: `https://fpvwiki.co.uk/wp-content/uploads/2025/01/` (S1). Captions are Reported; the content
description is inferred from file names (Hypothesis).

| File | Caption | Probably shows |
|---|---|---|
| `DJI-Goggles-N3-PCB-Top-scaled.jpg`, `…-PCB-Bottom-scaled.jpg` | "DJI N3 PCB" | both PCB faces |
| `DJI-Goggles-N3-PCB-Chipsets-scaled.jpg` | — | chip close-up |
| `DJI-Goggles-N3-Nand-scaled.jpg` | — | storage chip |
| `DJI-Goggles-N3-RF-scaled.jpg`, `…-Internal-RF1-scaled.jpg` ("IE2000"), `…-Internal-RF2-scaled.jpg` | RF1 only | RF section |
| `DJI-Goggles-N3-Internal-Antenna-{1,3,4}` | — | antennas |
| `DJI-Goggles-N3-Internal{,-1..-4}-scaled.jpg`, `…-Internal-Mask-scaled.jpg` | — | enclosure, mask |
| `2021_0520_030052_016-scaled.jpg` | "DJI E3T Chipsets" | **caveat** below |
| `2021_0520_025716_011-scaled.jpg` | "DJI S2 RF Chipset" | **caveat** below |

**Caveat (Hypothesis, medium):** the last two carry a 2021 camera-style date, unlike the other 16. They
may be older photos of another DJI device. A human must inspect them before the captions are trusted
for the N3. FCC SS3-TKGSM24 internal photos returned 403 on every route tried. Optionally, and only if
the owner chooses, they can be opened in a normal browser to read the markings; that is the cheapest
source of real part numbers.

### 13.3 Goggles 3 (one third-party repository; provenance in §18)

| Component | Manufacturer | Part no. | Function | Evidence | Conf. |
|---|---|---|---|---|---|
| Application SoC | Unisoc/SPRD (Reported) | not given | 4× Cortex-A55, ARMv8.2, AArch64; kernel 5.4.123-rt | S10a; corroborated by Unisoc BROM `2ca3:0040` and LK `18d1:d00d` `eagle-fpga` (S10b) | M |
| Display processor | Pixelworks (Reported) | "Iris6" (`pxlw,iris6`) | display processing, I3C 0x26, `irisdbgd` | S10a, S10d | M |
| eMMC | Unknown | Unknown | storage; backup of 7,818,182,656 bytes, consistent with a nominal 8 GB (our inference) | S10a | M |
| Modem | DJI "Sparrow2" | `SPARROW2_ZV902` | radio baseband, a separate USB device on an internal bus | S10b | M |
| Panels | — | — | two 0.49" micro-OLED, 100 Hz | S8 | M |

Goggles 3 FCC ID **SS3-TKGS323** (Reported, low-medium; S12). Its "Internal Photos" exhibit was not
readable (403).

## 14. Comparative specification table

Values carry a label and confidence. "Not transferred" means we do not assume the other device's value.

| Aspect | N3 (`zv300`) | Goggles 3 (`zv902`; mostly a single third-party source, S10) |
|---|---|---|
| Platform codename | `E3T ZV300` / `e3t_zv300` (Verified, H) | `E3T ZV902`, board "TKGS3" (Verified identity string upstream; board Reported, M) |
| OS | Android 9, aarch64 userland (Verified from firmware, H) | Android-like Linux, version not stated (Unknown) |
| SoC vendor / CPU | Unknown (not transferred) | Unisoc/SPRD, 4× A55, ARMv8.2 (Reported, M) |
| Kernel | Unknown | 5.4.123-rt (Reported, M) |
| RAM | Unknown | Unknown |
| Flash | Unknown (a "Nand" photo exists) | eMMC ~8 GB nominal (Reported, M) |
| Decoder | VC8000D via OMX `OMX.dji.video_decoder.*.vc8000d` (Reported, H) | decoder device `/dev/vdec0` used by the third-party receiver source (S13); VC8000D naming per S10 (Reported, M) |
| Encoder | `vc8000e` (Reported, M) | Unknown |
| Display path | `lcdc0_dsi`, `extra_blending`, 60 fps (Reported config, H) | `/dev/dji_display` HAL; planes 4 NV12 video, 5/6 ARGB (Reported, M) |
| Display processor | Unknown | Pixelworks Iris6 (Reported, M) |
| Panels | 1× 1920×1080, 60 Hz, 54° (Verified spec, H) | 2× micro-OLED 1080p, 100 Hz, 44° (Reported spec, M) |
| USB IDs | `2CA3:0020` (Verified own, H) | `2CA3:0020`; also `0021` (UVC) and vendor bulk `2CA3:1020` (Reported, M) |
| Default gadget | RNDIS + mass storage + 5 bulk; no ADB/ACM (Verified own, H) | `rndis,mass_storage,bulk,acm,adb` (Reported, M) |
| RNDIS address | `192.168.60.2` (Observed, H) | `192.168.60.2` (Reported, M) |
| ADB | not in stock mode (Verified, H) | through the service-mode command upstream uses (Reported, M) |
| Media services | `dji_media_server`, OMX player, `wlvdec` (Reported, M–H) | `dji_media_server`; UVC work mode 7 gated by `uvc_only` = false (Reported, M) |
| Air link | O4, ≤60 Mbit/s (Verified vendor, H) | O4 family (Reported, M) |
| FCC ID | SS3-TKGSM24 (Verified, H) | SS3-TKGS323 (Reported, L–M) |

**Platform context (Reported, maintainer's architecture note `docs/ARCHITECTURE.md`; identity strings Verified):** Goggles 2 (`E3T ZV900`) and Integra
(`E3T ZV901`) have a **stock, no-root PC video path**: *DJI Virtual Flight*, with video over DJI's vendor
USB protocol. Goggles 3 needs upstream's own receiver. The N3 (`E3T ZV300`) ships `simulator` and
`virtual_liveview` **disabled**, and its simulator work-mode library is a stub (MEDIA_ARCHITECTURE_0900).

## 15. Comparative functional block diagrams

Legend:
- `===` / `---`: confirmed by firmware config, descriptors or measurement.
- `...`: inferred (the basis is written beside it).
- `[?]`: unknown.

### 15.1 N3

```
 Air unit (O4) ===radio=== [RF "S2"-class + 4 antennas]      [L chip id]
                                 ...baseband (inferred)...
                                        v
 +--------------------------------------------------------------------+
 | Main SoC under "E3T"/"E3TPB" [vendor ?], Android 9 aarch64          |
 |  ZV300_GFSK control link                                          |
 |  WL `wlvdec` reader ===> VC8000D                                  |
 |  OMX player (network URIs; modes disabled) ===> VC8000D           |
 |  VC8000E encoder (outbound liveview)                              |
 |  `extra_blending` renderer                                        |
 |  Linux USB gadget: RNDIS + MSC + 5 bulk (FunctionFS)              |
 |  IE2000 ......? role unknown, not placed                          |
 +-----+--------------------------+--------------------------+-------+
       | `lcdc0_dsi` (config)     | USB 2.0 HS (Verified)    | SD
       v                          v                          v
   [bridge chip? ?]        USB-C: RNDIS 192.168.60.2       microSD
       ...(inferred)...       + MSC + 5 bulk
       v
   Panel 1920x1080 60 Hz
```

### 15.2 Goggles 3 (as reported by S10; not verified by us)

```
 Air unit (O4) ===radio=== Sparrow2 modem (separate USB device, internal bus)
                                  |  DDS/UAV transport (Reported)
                                  v
 +--------------------------------------------------------------------+
 | AP: Unisoc/SPRD, 4x Cortex-A55, kernel 5.4.123-rt                   |
 |  `dji_media_server` (work modes) ===> VC8000D `/dev/vdec0`          |
 |  ION `/dev/ion0` buffers                                            |
 |  `dji_display` HAL ===> planes: 4 NV12 video, 5/6 ARGB UI           |
 |  USB gadget: rndis,mass_storage,bulk,acm,adb (PID 0020)             |
 +-----+---------------------------+----------------------------------+
       | HAL scan-out              | USB 2.0, rndis0 192.168.60.2
       v                           v
   Pixelworks Iris6 (I3C 0x26)   PC / adb
       ...DSI (inferred)...
       v
   2x micro-OLED 100 Hz
```

The stages to the left of the SoC rest on weaker evidence for the N3 than for Goggles 3. Goggles 3 has a
reported display processor (Iris6); none is identified for the N3.

## 16. Hardware and software compatibility assessment (primary question)

**Why does the stock N3 have no PC video?** Absence of public documentation is not treated as proof of
absence.

| # | Candidate cause | Evidence for | Evidence against | Verdict (conf.) |
|---|---|---|---|---|
| 1 | Physical hardware differences | Different panel (1× 60 Hz vs 2× micro-OLED 100 Hz); no Iris6 identified; N3 positioned as lower-spec (S11, low) | Same `E3T` identity-string prefix; same USB ID, a similar RNDIS/mass-storage/vendor-bulk gadget family and a VC8000D-named decoder on both (Reported). None of these shows equivalent compute or display hardware. The N3's own 1080p60 panel and decoder match a 1080p60 stream; E420Z reports 1080p60 on 0900 (S9) | **Not the barrier** for transport and decode (M); only display plumbing differs |
| 2 | Different processor architecture | N3 SoC vendor and cores unknown | N3 userland is aarch64 Android 9; G3 is aarch64; shared E3T family (Hypothesis) | **Probably not** (L–M); it matters only for binary compatibility of a receiver |
| 3 | Missing drivers | `libduml_hal`, `/dev/vdec0`, `/dev/dji_display` are not documented for the N3 | N3 decodes and renders video with VC8000D, so drivers exist; undocumented ≠ absent | **Open** (L); a read-only listing of an N3 system image would answer it. That needs an owner decision; obtaining an image is not covered by current rules (D-034, D-039) |
| 4 | Missing media services | simulator library is a stub | `dji_media_server`, the OMX player and the decoder are present | **Not the barrier** (M–H) |
| 5 | Disabled firmware functionality | Raw 0900 `dji_media_service.json`: `simulator`, `virtual_liveview`, `uvc_only`, `hdmi_dp_in`, `dp_sink`, `wifi_*`, `vst`, `dmp` all disabled (#7); simulator library is a stub; Goggles 2/Integra (same `E3T` prefix; silicon not established) ship *Virtual Flight* (Reported) | G3 also ships these off and needs a custom receiver; a 12-byte stub supports "not implemented" rather than "disabled" | **Primary barrier** (M): the N3 firmware ships the PC-facing modes disabled or stubbed (Verified from config and library size). That Goggles 2/Integra share silicon with the N3 is a Hypothesis |
| 6 | Different media pipeline configuration | N3 inbound sources are radio, SD and UI-initiated network URIs only | `player_cfg.json` shows a decode-to-DSI path; a receiver can use it (E420Z) | **Contributes** (M) |
| 7 | Software access restrictions | Stock N3: no ADB, no media listener, DUML control/status only. E420Z needs privileged access through a vulnerability. Upstream's G3 path relies on ADB + SELinux change + receiver upload | — | **Decisive** for any self-built receiver (H). It is access and policy, not silicon |
| 8 | Display architecture differences | G3: `dji_display` HAL + Iris6; N3: `lcdc0_dsi` + `extra_blending`, bridge unknown; upstream's `dispout` is G3 plane code | Video-plane resolution 1080p on both; N3 has a proven blend-to-DSI path | **Engineering cost, not a blocker** (M): an N3 receiver needs a different display backend (OMX `extra_blending` as E420Z, or an N3 HAL port) |

**Overall (Hypothesis, medium):**
- No physical or processor limit was identified in public sources. This is an absence-of-evidence
  statement: SoC, RAM, display bridge and drivers are Unknown.
- The barrier is **disabled stock functionality** (causes 5 and 6) plus **access restrictions** (cause 7),
  with display-stack differences as a secondary engineering cost (cause 8).
- The strongest single datum: Goggles 2 and Integra (same `E3T` identity-string prefix; silicon not
  established) ship *Virtual Flight* enabled, while the N3 ships it disabled or stubbed. That makes a
  product decision plausible. It does not show that the N3 hardware could run the same path.
- **Alternative explanations not excluded:**
  - (a) a deliberate product or licensing decision (consumer tier), with no hardware reason;
  - (b) the ZV300 may use a different SoC or SKU, so "disabled flag" and "never ported" cannot be told
    apart from configuration alone; the stub supports "not implemented";
  - (c) a different security or secure-boot posture on the N3, which here is folded into "access
    restrictions".

## 17. Implications for our software architecture (proposal level; no implementation or access steps)

| Layer | Needed for an N3 path | Reusable from upstream (Goggles 3) | Blocked by |
|---|---|---|---|
| PC sender | 1080p60 H.264/HEVC Annex-B, capture and GPU encode, 10–60 Mbit/s | `eyepiece-pc` capture, encoders, `ep_protocol.py` framing, autotune, health, latency tools | nothing hardware-side |
| Transport | TCP/UDP over USB RNDIS (`192.168.60.2`; HS ample per §5) | framing; G3 tunnels through `adb forward tcp:42420`. With no ADB on N3, a direct RNDIS socket would be needed (Hypothesis) | a listener on the N3; stock firmware has none |
| Receiver | accept stream → VC8000D → display | design (EP message flow, PTS/latency stats, keyframes). The G3 receiver is HAL-bound (`libduml_hal`, `libduml_vcodec`, `/dev/vdec0`, `/dev/ion0`, `/dev/dji_display`; S13) and is **not reusable as-is** | access/policy: no unprivileged way to run code on the N3 |
| Display interface | OMX `vc8000d` + `extra_blending` (E420Z reports it works on 0900) or an N3 HAL port | G3 `dispout`/`hwdec` are model-specific | whether the N3 ships the same HAL libraries (Unknown) |
| Stock alternative | enabling a DJI-provided input (Virtual Flight–like) | the Goggles 2/Integra vendor-USB path in upstream (Path A) shows the protocol shape | DJI firmware: disabled on N3; we do not contact DJI (D-032) |

**Licence:** upstream's bridge is AGPL-3.0 from natartos PR #5, and upstream uses its source and binaries under that licence. Any N3 code derived from it inherits AGPL-3.0 (awareness only; no commitment).

**Still blocked by access and policy:**
- any on-device receiver;
- ADB enablement;
- SELinux or `/vendor` changes;
- running upstream deploy code on an N3.

Each would need explicit owner approval, and they are currently outside the project's rules (D-034).

## 18. Evidence references (continuing from S9/L6)

| ID | Source | Used for |
|---|---|---|
| S10 | https://github.com/ggurov/dji-goggles3-display-unit (`master`; commit hash not read) | Goggles 3 platform and display claims |
| S10a | `…/AGENTS.md` | SoC, kernel, product id, Iris6, planes, eMMC size, modem, USB IDs |
| S10b | `…/MODEM_LOAD_CHAIN.md` | Sparrow2; Unisoc BROM `2ca3:0040`, LK `18d1:d00d`, `eagle-fpga` |
| S10c | `…/LIVEVIEW_CAPTURE.md` | planes 4/5, NV12, UVC mode, `uvc_only` (build 29020, one unit) |
| S10d | `…/NETWORK_ATTACK_SURFACE.md` | `rndis0`, Iris6 over I3C (platform facts only) |
| S11 | notebookcheck.net N3 leak article (search listing only) | N3 as lower-spec (low) |
| S12 | device.report `SS3TKGS323` (listing; page 403) | Goggles 3 FCC ID (low–medium) |
| S13 | grom-labs/natartos `f51ba1d` `mods/eyepiece/bridge/hwdec.c`, `dispout.c` (AGPL-3.0) | G3 receiver libraries, device nodes, planes |
| L7 | upstream `docs/ARCHITECTURE.md` (identity table, Path A Virtual Flight), `goggles-mods/README.md`, `eyepiece-pc/ep_protocol.py` | platform family, receiver design, EP protocol |

**S10 provenance and licence:**
- It is a research kit for a rooted Goggles 3 engineering ("display") unit, tested June 2026. It
  carries a non-affiliation and brick-risk disclaimer and includes no DJI firmware.
- Its facts come from on-device inspection (identity, USB descriptors, console logs, display dumps), not
  from teardown photos. The source of the "Cortex-A55/ARMv8.2" detail is not stated.
- There is **no LICENSE file**, so facts are cited with attribution and no code or text is copied. Its
  flashing and root procedures are not reproduced.

## 19. Remaining uncertainties

1. N3 SoC vendor, CPU, RAM, flash and kernel: Unknown. "E3T" is a platform label, not proof of silicon.
2. Whether the N3 ships `libduml_hal`, `libduml_vcodec`, `/dev/vdec0` and `/dev/dji_display`: Unknown
   (a read-only system-image listing would answer it; this needs an owner decision and is not covered
   by current rules, D-034/D-039; this document authorises nothing).
3. IE2000's function: Unknown (one caption).
4. All photo-based identification:
   - no marking was read;
   - the two "2021" images may not be the N3;
   - FCC internal photos (SS3-TKGSM24, SS3-TKGS323) need a human viewer.
5. N3 display bridge or processor: Unknown.
6. Goggles 3 data comes from one third-party engineering unit and one build (29020).
7. N3 panel technology ("LCD"): unsourced.
8. `secondary_liveview_pipe.json`, `products.json` and the N3 `2ca3:1020` field remain unread. Goggles 3
   also shows vendor bulk `2CA3:1020` (a possible shared mechanism; Hypothesis, low).
