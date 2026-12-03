# Inbound video paths for DJI Goggles N3 (B002)

Question: is there a usable path for **PC → N3 live video**, preferably without modifying the
firmware? Target firmware: **01.00.0900** (verified). Labels: Verified / Observed / Reported /
Hypothesis / Proposal. Sources: upstream pack [docs/research/n3/](../research/n3/README.md), DJI
pages, our captures ([DJI_SOFTWARE_RESEARCH.md §11](DJI_SOFTWARE_RESEARCH.md#11-passive-capture-results-2026-12-03-17451753)),
and B002 subagent research (see [reports/B002_REPORT.md](reports/B002_REPORT.md) §13).

## 1. Component vs pipeline

A **component** (parser, decoder, player library, protocol handler) existing in the firmware is not
an **operational inbound pipeline**. A pipeline needs, end to end: a host-reachable transport → a
stock handler that accepts external media → a work mode that is enabled → a decoder instance →
the display path → a start/stop control the host can legitimately invoke. Every path below is
judged against that chain.

## 2. What the N3 can do natively (documented)

| Capability | Evidence | Label |
|---|---|---|
| Hardware decode H.264 and H.265 (VeriSilicon `vc8000d`, OMX `OMX.dji.video_decoder.avc/hevc.vc8000d`) | Firmware component names (upstream pack); third-party receiver uses them | Reported |
| Local playback from microSD: MP4/MOV, H.264/H.265, AAC/PCM; spherical 2D up to 4K/60 | [DJI FAQ](https://www.dji.com/goggles-n3/faq), [specs](https://www.dji.com/goggles-n3/specs) | Reported (DJI) |
| Display: single 1920×1080 LCD, up to 60 Hz | DJI specs | Reported (DJI) |
| Recording: 1080p up to 60 fps, MOV H.264, screen with OSD | DJI specs/FAQ | Reported (DJI) |
| Live view from an aircraft (O4); live feed **out** to a phone (mobile OTG) | DJI FAQ; samuelsadok dji_protocol | Reported |
| Flight simulators, HDMI in/out, analog, Real View | **Not supported** (DJI FAQ/specs) | Reported (DJI) |
| Official SDK targeting goggles as a video sink | None (Mobile/Payload/Onboard/Edge/Windows SDK list no goggles) — [developer.dji.com](https://developer.dji.com) | Reported |
| Supported development/debug interface (ADB etc.) | None documented; stock PC mode exposes no ADB (Verified descriptors) | Verified/Reported |

## 3. Path comparison

| # | Path | Firmware change? | Transport | Components present | Pipeline status | Classification |
|---|---|---|---|---|---|---|
| V1 | DUML simulator stream `0b/1a` + `0b/53` on MI_04 (Goggles 2 "Virtual Flight") | No | USB bulk MI_04 (driver available: `libusb0_device`) | Parser `libMediaSimulatorLinker.so` (`0b/53`) | `simulator` work mode `supportable=false`; `libWorkModeSimulator.so` is a 3,848-byte stub without the factory export, identical in 0600/0900/1000; DJI: simulators not supported | **Potentially blocked** (enabling would need firmware/config change) |
| V2 | Native network player (`OmxPlayer` accepts `http/rtsp/rtmp/udp/tcp` URIs) fed from the PC over RNDIS (`192.168.60.2`) | No | USB RNDIS IP | Player + decoders | Only reachable from the goggles' own UI via local queues/Binder; no PC-facing operation found that sets a source and starts it; no listener observed | **Unknown** (no legitimate trigger known) |
| V3 | DLNA renderer (`libWorkModeDmp.so`, `libdlna_cast.so`) | No | RNDIS / Wi-Fi | Substantive DLNA code | `dmp` mode `supportable=false` in shipped config | **Potentially blocked** |
| V4 | Wi-Fi cast / sink, HDMI/DP-in, UVC-only modes | No | — | Mode names exist | All `supportable=false`; no HDMI port | **Confirmed unsupported** in shipped config / hardware |
| V5 | Assistant / Fly control channels (parameter tables, goggles plugin routes, Fly screen-mirroring) | No | USB DUML | Maintenance routes, parameter tables (node 25/2), Fly capability map | No media operation; Fly lists screen mirroring for Goggles 3, not N3; Assistant capture shows no media commands | **No evidence** of a path |
| V6 | Mobile-OTG logiclink ports (22345/22346/30000) | No | USB, goggles as host (`2CA3:1002`, iAP/logiclink) | Port multiplexer | Documented ports carry DUML and **outbound** H.264 only | **Confirmed outbound-only** (as documented) |
| V7 | File-based: H.264/H.265 MP4 on the microSD, played in the Album | No | microSD (card reader), or USB mass storage when a card is present | Native player (documented) | Works by design for *files*; not live, no head-tracking loop; writing via the goggles' USB storage interface is a write to device storage (needs approval) — a PC card reader avoids touching the goggles | **Likely feasible for recorded clips; not a live path** |
| V8 | Temporary root + goggles-side receiver (E420Z) | Yes: runtime privilege + `/vendor` and `/data/dji` writes | RNDIS TCP (shell 4444, video 5572) after a stock-service command injection over a libusb0-bound USB interface | Third-party receiver → OMX `vc8000d` → DJI renderer | Claimed working on **0900** (author's bench: 1080p ~60 fps H.264 30 Mbit/s, H.265 20 Mbit/s); unverified here | **Unknown, high risk**; not acceptable upstream as-is (§4) |

| V9 | `remote_playback` work mode (new in 0900: `libWorkModeRemotePlayback.so`; its traced pipeline is `latency_first_lvpipe.json` (4,967 → 6,272 B); `secondary_liveview_pipe.json` is also new in 0900 but untraced; `remote_playback` enabled in 0900's `dji_media_service.json`) | No | Declares USB `2ca3:1020` interface 3 — another DJI product's composition, not the PC-facing `2ca3:0020` | Liveview pipeline (`OMX.dji.video_reader.wlvdec`, DUSS WL channel → `extra_blending` sink); no URI setter | Enabled, but fed by a DJI device link, not a PC; a PC cannot present itself as that DJI device with the goggles in PC OTG mode | **Unknown → potentially blocked**; worth offline study on 0900 material |

**0600 → 0900 firmware facts relevant here** (LAP87's per-build file tables — unverified community
data, 29 entries cross-checked against upstream's own hashes; B002 subagent comparison):
`libWorkModeSimulator.so`, `libMediaSimulatorLinker.so`, `libdlna_cast.so` **unchanged**;
`libWorkModeDmp.so`, `libOmxPlayer.so`, `dji_media_service.json` (1 byte shorter: consistent with one
`false`→`true`), `dji_sys`, `dji_blackbox`, `dji_glasses`, `libapp_util.so` (+386 KB) and
`libew_gls.so` (+11.2 MB) **changed**; USB init scripts unchanged. Consequence: upstream's 0600
function addresses for the player, OTG and UI libraries do **not** carry over to 0900.

**Conclusion (revised in B003 after the independent challenge):** a usable **live** inbound video
path on stock 0900 is **not demonstrated** — which is not the same as proven impossible. Every live
candidate examined so far either has its work mode disabled in the shipped configuration (V1, V3,
V4), lacks a known legitimate PC-side trigger (V2), carries no media (V5), is documented as
outbound-only (V6) or appears to be fed by the wireless link (V9). The only working-live claim (V8)
depends on exploiting a stock service and modifying device storage. V7 is legitimate but not live.

**Limits of this conclusion** (B003-T4 challenge, accepted by the lead):
- The firmware facts come from **third-party archives whose DJI signatures were never
  authenticated**, plus community file tables; the device may not run exactly those images.
- The player chain (UI → queue → Binder → player), the service/listener map and the work-mode
  manager (`supportSimulator()` and friends) were traced on **0600 only**; for 0900 only configs and
  file hashes were compared. `libOmxPlayer.so`, `libWorkModeDmp.so`, `dji_glasses`, `libapp_util.so`
  and `libew_gls.so` changed in 0900.
- Whether `supportable` flags can change at runtime from a stock host command is **untested**; the
  reports show the flags are false, not that they are immutable.
- 84 of 213 command-ledger rows are unresolved, including `simulator 0x1a/0x52`, `wlm 0x04`,
  `extend 0x73`, `special 0x02`, `hdvt 0x3f` and `glass 0x34`.
- "Mobile OTG is outbound-only" rests on one public write-up (Apple MFi); Android behaviour is
  undocumented and no N3 mobile-mode capture exists.
- Hosts other than DJI Fly 1.21.18 (Android, partly obfuscated) and Assistant 2.1.42 were not examined.

**Disabled vs unavailable (0900 as far as known):**

| Component | Code | Config | Known stock host command that changes it |
|---|---|---|---|
| simulator | parser present; work-mode library a 3,848 B stub (no factory) | `false` | none known (`0b/1a`, `0x52` unresolved; stub makes the flag moot) |
| dmp (DLNA) | substantive (`libWorkModeDmp`, `libdlna_cast`); `libWorkModeDmp` bytes changed in 0900 (untraced); SSDP/HTTP listener never searched; DJI documents DLNA casting only for Goggles 2 | `false` | none known — PC pathway **not demonstrated** (B004) |
| wifi_cast / wifi_sink / wifi_liveview / dp_sink | libraries for UVC-only and Wi-Fi broadcast exist (7,096 B / 6,800 B; not checked for stubs); others not seen | `false` | none known |
| uvc_only | library exists; no UVC sink class in the PC-mode descriptors | `false` | none known |
| hdmi_dp_in | no hardware port | `false` | n/a |
| remote_playback | real (189 KB), WL-fed liveview pipeline | **`true`** | unknown trigger ([REMOTE_PLAYBACK.md](REMOTE_PLAYBACK.md)) |
| OmxPlayer network URIs | present | effectively enabled | reached only via the UI's local queue/Binder (0600 trace) |

## 4. E420Z N3 implementation — architecture and safety assessment (V8)

Read-only review of [E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP](https://github.com/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP)
(release v1.4.1, tag commit `f06f501`, 2026-11-28) plus upstream's earlier review at a pinned
commit ([N3_ROOT_RISKS.md](../research/n3/N3_ROOT_RISKS.md)). Nothing was executed.

| Criterion | Finding | Assessment |
|---|---|---|
| Firmware compatibility | Every release note: tested on N3 **0900 only**; README calls payload, vtable addresses, USB composition and OMX components build-specific; no firmware/build gate seen in the code read (one control module unread) | Matches the owner's firmware by version *claim*; no fail-closed gate → unsafe on other builds |
| Receiver architecture | Native aarch64 module on the goggles; TCP 5572, `[u32 LE length][Annex-B AU]`; OMX `vc8000d` hardware decode (ffmpeg fallback); output tunnelled into `OMX.dji.iv_renderer.yuv.extra_blending`; starts a patched UI (`dji_glasses_patched`) with hook libraries pushed to `/vendor`; stop restores stock UI | Technically plausible design; similar layering to this project's Goggles 3 Eyepiece receiver (natartos-derived header) |
| Evidence | Author bench numbers and screenshots; 0 open issues, closed issues not checked; no independent reproduction; upstream discussion #10 claim | **Unverified** |
| Dependencies | PC: Python 3.12, pywebview, Pillow, customtkinter, WebView2, libusb0 (Zadig), adb, ffmpeg; device: C built with zig cc, runtime use of stock DJI libraries | Several PC deps foreign to this project; Zadig driver swap conflicts with DJI Assistant's driver |
| Licensing | MIT for the app; natartos-derived device code AGPL-3.0 (project's own note) | Compatible with this AGPL project in principle; mixed licensing must be tracked file by file |
| Required privileges | uid 0 shell via **command injection in the stock `dji_blackbox` log-export handler**; optional root `adbd` by switching USB composition | Access-control bypass — outside this project's rules and B002 scope |
| Device modification | `/vendor` remount rw during push; hook/receiver libraries persist in `/vendor`; persistent files in `/data/dji` per its ADB doc (contradicting its own "only /vendor and /data/local/tmp" claim); optional boot hook in `/blackbox/system/sys_perf` | Persistent changes; reboot is not an uninstall |
| Security | Unauthenticated root shell on TCP 4444 over RNDIS; unauthenticated receiver on 5572; encoder stream on 5571; adb TCP 5555 property | High: any peer on the USB network link gets root while listeners run |
| Recovery / rollback | "Full revert" / restore stock UI / power cycle; no documented removal of `/data/dji` files; USB composite loss until power cycle reported; dm-verity `restart_on_corruption`, "no known unbrick path" for `/system` mistakes | Partial; not verified on the owner's device |
| Upstream suitability | Maintainer rules: no unknown commands, research read-only, explicit write list and undo, goggles-safety review; device guard refuses N3 | **Not suitable** as-is; would need an authorized access mechanism, fail-closed version gate, minimal writes with verified rollback, authenticated/loopback-only listeners |

**Reuse through a supported access mechanism:** the *receiver layering* (length-prefixed Annex-B →
OMX `vc8000d` → DJI renderer) is the part worth learning from, and it is close to how the
project's Eyepiece receiver works on Goggles 3. But N3 offers **no supported mechanism** to run code
on the goggles (no ADB in stock PC mode, no developer mode, no SDK), so the receiver cannot be
reused without the access bypass. If DJI ever exposes an official developer/ADB mode, or a
documented service-mode command like Goggles 3's `07/64` is published for N3, the architecture
could be re-evaluated under the project's existing deploy discipline (checksums, `/vendor`
remount ro, never `/system`).

### 4.1 B006 update (re-review at HEAD `1bc71d6`, 2026-11-28; agent B006-E, read-only)

- **New public statement (2026-12-03, discussion #10):** E420Z reports low-latency PC video into an N3 on
  0900 and offers the work. The maintainer replied asking for a licence, a change/undo inventory and a
  notes PR.
- **Licence:** MIT ("N3 ROOT contributors"), with AGPL-3.0 carve-outs for natartos-derived files.
  Compatible with AGPL inbound, but the per-file boundary is incomplete. Some prebuilt `.so` files have
  no source in the tree.
- **Access:** a command injection in a stock root service (CWE-78), reached after a Zadig/libusb0 driver
  swap. The README itself calls it an RCE. No DJI mechanism is involved. Tested on 0900 only.
- **Persistence:**
  - The main app is "session-only" by its own words, yet files remain in `/data/dji`, `/data/ui` and
    `/vendor`.
  - A boot-persistent root design (`perma-root-exp/`, "not armed", never run) is in the tree.
  - There is no complete, checksummed change/undo inventory.
  - SELinux stays enforcing, and `/system` is not written.
- **Latency:** no end-to-end figure in their docs (only encoder time). 1080p60 at about 30 Mbit/s is
  author-measured.
- **Classification:** unsupported access with persistent, partly undocumented changes. Still excluded
  under this project's rules. Pinned review now `1bc71d6` (previously `f06f501`).

## 5. Recommendation

1. Treat live PC → N3 video on stock firmware as **not demonstrated** and keep researching within
   the rules (offline 0900 analysis, passive captures of official software, approved read-only
   requests); do not activate disabled work modes or send undocumented commands.
2. Keep the product's N3 refusal. Next product-safe value: an **identification-only** N3 profile
   path (read firmware with the same read-only requests DJI Assistant sends), after an approved
   bounded test (B002 report §4).
3. Keep researching **V2** (native player trigger) offline on 0900 firmware material, and monitor
   official channels (DJI firmware release notes, Fly/Assistant updates) for a PC/simulator mode.
4. Do not adopt V8. If the owner wants to pursue a modification route, it needs a separate
   decision record, a risk review per [N3_ROOT_RISKS.md](../research/n3/N3_ROOT_RISKS.md), and
   it would stay outside the upstream contribution unless the maintainer explicitly accepts it.

## 6. B004 additions

- **Exhibit mode (new lead, B004-D):** the stock UI has an SD-card-marker-driven "exhibit" playlist
  (`checkExhibitMode` / `fetchNextExhibitFile`, upstream N3_UI_IPC.md, 0600). With clips written by a
  PC **card reader** (no goggles write), this could give near-live file playback (V7 refinement). The
  marker format is unknown; static analysis of `libapp_util.so` needed.
- **Mode request reachability:** `dm368_start_live_streaming` / `set_mode_profile` request work mode 4
  (Wi-Fi broadcast) from a host command (upstream N3_STOCK_SERVICES.md, 0600); whether a disabled
  `supportable` flag gates such requests is unknown. Not to be tested by sending commands.
- **Player (B004-B):** player service, Binder wrappers, ffmpeg and `player_cfg.json` unchanged in 0900;
  `libOmxPlayer.so` −232 B and `dji_media_server` +3.9 KB, `libapp_util.so` +386 KB untraced; only 6 of
  the media-event handlers were ever decompiled. "No external control" = **not demonstrated**.
- **remote_playback:** the traced pipeline file is `latency_first_lvpipe.json`; its contents were never
  read; the wired "vision" route stays open until they are. See [FIRMWARE_0900.md](FIRMWARE_0900.md).

