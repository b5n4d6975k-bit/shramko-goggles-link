# DJI Goggles N3 — research summary (B001)

State of knowledge on 2026-12-03. Upstream's detailed pack
([docs/research/n3/](../research/n3/README.md), Zethrus, PR #20; version matrix by LAP87,
PR #70) is the primary source and is summarised, not copied. Labels as in
[PROJECT.md](PROJECT.md#evidence-labels-used-in-these-documents).

## 1. Why N3 support is unavailable today

1. **Policy (Verified, code).** `orchestrator/device_profiles.py:36-37` registers `zv300`
   with `path='refused'`, `service_mode_allowed=False`. `classify_usb()` maps any bus name
   containing `n3` to `zv300`/`not_zv902` (`device_profiles.py:81-109`), and
   `Goggles.open()` raises `NotGoggles3` before any packet (`goggles_usb.py:383-384`).
   Introduced in 1.3.0 (commits `4f28ca3`, `88de74d`, `3d65485`, `909acfa`, 2026-12-01).
2. **The Goggles 3 route does not apply (Reported, two firmware versions).** The product's
   Goggles 3 path enables ADB with DUML `cmd_set 0x07 cmd_id 0x64` on WMS target `0x1B`,
   then installs the natartos Eyepiece receiver under temporary root (see
   [docs/ARCHITECTURE.md](../ARCHITECTURE.md)). On N3 the same packet is accepted but does
   nothing: fw 0500 (issue #7, Timon-sys, also after a `0x60-0x6F` scan) and fw 1100
   (zoladkow's log, maintainer's reading). The N3 ADB-enable command is unknown.
3. **No stock PC-video input is known (Reported).** Upstream offline firmware analysis of
   0600 (and 0900/1000 comparisons): the Goggles 2-style simulator ("Virtual Flight") parser
   exists but simulator mode is disabled and its media library is a stub; the native network
   player is reachable only from the goggles' own UI via local queues/Binder; no examined
   PC-facing operation selects a source and starts it
   ([README](../research/n3/README.md), [N3_FIRMWARE_0600.md](../research/n3/N3_FIRMWARE_0600.md),
   [N3_UI_IPC.md](../research/n3/N3_UI_IPC.md)). DJI's FAQ does not list simulator or HDMI
   input for N3. DJI Fly's goggles capability map lists screen mirroring for Goggles 3, not
   N3 ([N3_FLY_RECOVERY.md](../research/n3/N3_FLY_RECOVERY.md)).
4. **No maintainer hardware (Reported).** The maintainer stated in discussion #10
   (2026-12-03) that they have no N3; N3 is community research with no date.

## 2. Earlier attempts to communicate with N3 and their outcome

| When | Who | What was sent | Outcome | Source |
|---|---|---|---|---|
| 2026-11-29 | MrPepon, others | App 1.2.0 (sent Goggles 3 handshake + enable, scan) | Refused / no change; triggered the 1.3.0 safety release | issues #2, #66 |
| 2026-11-30 | Timon-sys (fw 0500, Win11 de-DE) | WinUSB bound on MI_04; DUML handshake; enable `550e04662a1b112740076401349d`; later `0x60-0x6F` scan | Full identity reply (`zv300`, `01.00.0500`); enable is a no-op; scan changed nothing, "nothing bad happened" | issue #7 |
| 2026-11-30 | Zethrus (fw 0600, Ubuntu) | One approved heartbeat + identity on MI_04 | Reply `E3T ZV300 AC Oct 24 2025\|12:45:48`; interface released cleanly | [GOGGLES_N3.md](../research/n3/GOGGLES_N3.md) |
| 2026-11-30 | Zethrus | One approved ARP request on RNDIS | Reply from `192.168.60.2`; no service verified | [N3_USB_NETWORK.md](../research/n3/N3_USB_NETWORK.md) |
| 2026-12-01 | zoladkow (fw 1100) | App 1.2.0 | Handshake OK; service-mode command refused | issue #7 |
| 2026-12-01 | rabahyamak2013 (fw 0900) | App 1.2.0 | Refused; maintainer advised power-cycle check | issue #49 |
| 2026-12-02 | venglov (fw 0400, macOS) | `mac/goggles_link_mac.py --detect` | Identified `zv300` and refused (no traffic capture) | issue #7 |
| 2026-12-02 | hewagesureshchathuranga-ux | App 1.3.0 | Refused before any command (log) | issue #66 |

Documented risks from these: none caused damage as reported, but the maintainer considered
sending Goggles 3 commands to other models a safety defect (fixed in 1.3.0). Known N3
firmware versions in the field: 0112–1000 (plain OTA payload), 1100/1300 (`UFIE`-encrypted
payload, not statically analysable) — [N3_VERSION_MATRIX.md](../research/n3/N3_VERSION_MATRIX.md).

## 3. External projects (references; all Reported, none reproduced here)

| Project | Relevance | Status / notes |
|---|---|---|
| [E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP](https://github.com/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP) | Only public claim of **PC → N3 video** | Fw **0900 only**. Session root via a stock `dji_blackbox` log-export command-injection reached over RNDIS (TCP 4444, unauthenticated shell); ADB by switching USB composition; mods written to `/vendor` (remounted rw during push); PC Stream (JPEG) and an experimental H.264/H.265 hardware tunnel; optional persistent boot hook (not armed by default). MIT + AGPL parts. Upstream [N3_ROOT_RISKS.md](../research/n3/N3_ROOT_RISKS.md) found its loader offsets invalid for 0600 and lists display-takeover, USB-loss and network-exposure risks. Author claimed low-latency PC→N3 video in discussion #10 (2026-12-03); unverified. |
| [Ammaar-Alam/goggles-bridge](https://github.com/Ammaar-Alam/goggles-bridge) | Stock USB video for Goggles 2/Integra (Virtual Flight); DUML transport and interface layout identical to N3 | Rejects unknown identities; Goggles 3 experiment produced no picture. Pinned in [THIRD_PARTY.md](../../THIRD_PARTY.md). |
| [samuelsadok/dji_protocol](https://github.com/samuelsadok/dji_protocol) | DUML/MB protocol notes; demo receiving video **from** N3 ("mobile" USB mode) | Goggles → host only. |
| [brendan779/N3Live](https://github.com/brendan779/N3Live) | N3 → macOS live video over bulk endpoints | WIP, "no working build"; needs an unknown DUML enable command. |
| [YLabs-FPV/YStreamer](https://github.com/YLabs-FPV/YStreamer), [planktonwhc/dji-goggles-receiver](https://github.com/planktonwhc/dji-goggles-receiver) | Goggles → HDMI/network capture incl. N3 | Wrong direction for this project; may document N3 USB-out handshake. |
| [tinkerglass-org/eyepiece-pc](https://github.com/tinkerglass-org/eyepiece-pc), natartos Eyepiece | The Goggles 3 receiver/protocol this product uses | Goggles 3 only; requires root + `/vendor` install. |

## 4. N3 vs Goggles 3 — documented differences

| Aspect | Goggles 3 (`zv902`) | Goggles N3 (`zv300`) | Label |
|---|---|---|---|
| Display | Dual 0.49" micro-OLED, 1920×1080 per eye, up to 100 Hz, FOV 44° | Single 3.5" 1920×1080 LCD, **up to 60 Hz** (DJI specs), FOV 54° | Reported ([DJI](https://dji.com/hk/goggles-n3), [DroneXL](https://dronexl.co/vs/dji-goggles-3-vs-goggles-n3/)) |
| Refresh | 100 Hz option | One review says a 100 Hz feed is shown at 50 Hz on N3 | Reported ([Oscar Liang](https://oscarliang.com/dji-goggles-n3/)), unverified |
| Compatibility | Avata 2, O4 air units, etc. | Avata 2, Neo; RC Motion 3 / FPV RC 3 | Reported ([Heliguy](https://www.heliguy.com/blogs/knowledge-base/what-are-the-main-differences-of-dji-goggles-n3-compared-with-other-dji-goggles)) |
| USB composition (stock) | Varies by firmware: bulk MI_03..07 only, or RNDIS+storage+bulk | RNDIS + storage + bulk MI_03..07, no ADB | Verified (N3) / upstream code comment (G3) |
| ADB enable | DUML `0x64` works | `0x64` no-op (0500, 1100) | Reported |
| Identity | `E3T ZV902` | `E3T ZV300 AC <build date>` | Reported |
| SoC / chipset | — | No public spec found | Unknown |
| Head tracking | Goggles IMU (used by this product) | DJI: motion control "requires RC Motion 3"; goggles IMU access not established | Reported (DJI FAQ) / Unknown |

Do **not** assume N3 shares Goggles 3's chipset, firmware layout, `libew_gls.so` offsets,
SELinux/`/dev/mem` approach, decoder limits or encoder constraints.

## 5. Reuse assessment

| Component | Reusable for N3? | Basis |
|---|---|---|
| `device_profiles.py` registry, `winpnp.py` PnP classification, `--goggles` selection | **Yes, already works** (Verified on live PnP) | §5 of [HARDWARE.md](HARDWARE.md) |
| `goggles_usb.py` libusb0 transport (`_libusb0_backend`, `_libusb0_links`, `Libusb0Link`) on MI_04 | **Yes, with DJI's `libusb0_device`** — B003 Stage 1 exchanged `00/01` through it; caveat: `_product_of` on a per-interface node returns the interface string | Verified (B003) |
| `duml.py` framing/CRC, `parse_version()` | **Yes** — 570 captured N3 frames decode with valid CRCs; `parse_version()` returns `('zv300','01.00.0900')` from the captured manifest | Verified offline (B001-A captures) |
| `duml.enable_plan()` handshake (`00/01`, `00/51`, `00/32`, `00/4f`) | Same bytes as DJI Assistant's N3 discovery; N3 answers all | Observed (official software traffic); sending it ourselves still needs approval |
| `duml.enable_plan()` / ADB enable, `deploy_goggles3.py` | **No** — `0x64` no-op; G3-specific SELinux `/dev/mem` patch must never be ported | Reported + upstream rule |
| `eyepiece-pc/` sender (capture → NVENC → Annex-B, EP protocol, opentrack) | Likely, *if* an N3 receiver speaking the EP protocol (or a thin adapter) exists | Hypothesis |
| Encoder constraints (1080p exact, 1 ref, no B, AUD) | Unknown for N3's decoder; must be re-measured | Hypothesis |
| goggles-bridge (Virtual Flight) path | Unlikely: simulator disabled/stubbed on 0600/0900/1000 | Reported |
| `goggles-mods/` natartos receiver | Would need an N3 port (different UI library, offsets) | Reported (offset mismatch for 0600 in E420Z loader) |
