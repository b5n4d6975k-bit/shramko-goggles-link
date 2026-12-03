# DJI Goggles N3 media architecture, firmware 01.00.0900 (B005)

**Material limitation (B005 blocker):** the 0900 firmware archive could **not** be obtained in B005.
- DJI does not publish it.
- The third-party mirror page used by upstream was removed from upstream's docs and is not findable;
  no alternative source was found (see §6).
- So the four configuration files named in the work order and the 0900 media libraries were **not**
  analysed first-hand here.
- Correction from the B005-D challenge: upstream **did** read `latency_first_lvpipe.json` from 0900 and
  described it (`docs/research/n3/N3_STOCK_FOLLOWUP.md:135-152`). It says the input is
  `OMX.dji.video_reader.wlvdec` (`wl_port_id 0`), then a splitter, then the `extra_blending` sink,
  with a declared USB `2ca3:1020` interface 3. The file is byte-identical in 1000.
- What is genuinely missing: `secondary_liveview_pipe.json`, `products.json`, the raw
  `dji_media_service.json`, and whether any code uses the `1020`/interface-3 fields.

This document consolidates what *is* known, with each item's evidence level, and names exactly what
is missing.

**B007 update (issue #7, @alkeridrorto-ops, 2026-12-03 22:53 UTC; Reported, independent analysis of the
unpacked 0900 `system.img`):**
- **Raw `/system/etc/dji_media_service.json`:**
  - Enabled: `liveview` (`app_liveview`, `max_display_fps` 60), `local_playback`, `remote_playback`.
  - **Disabled:** `hdmi_dp_in`, `dp_sink`, `uvc_only`, `wifi_cast`, `wifi_sink`, `wifi_liveview`,
    `wifi_share`, `virtual_liveview`, `vst`, `simulator`, `dmp`.
- **Other configs:**
  - `app_liveview_pipe.json` is the outbound USB liveview (1080p YUV → `vc8000e` H.264 10 Mbit/s).
  - `player_cfg.json` (MediaPlayer, H.264 ≤4K60 / HEVC ≤4K120 to `lcdc0_dsi`).
  - The RTP, Wi-Fi-share and LCDC-WB pipes are outbound or inactive templates.
- `omx_config.json` has no UVC or HDMI/DP input plugin. `libOmxFFNetDemuxer.so` exists but is
  unreachable with the network modes disabled.
- `usb_bulk_raw` only initialises FunctionFS descriptors and sleeps.
- `dji_ftpd` is disabled by default (`dji.ftpd_service=1` gate).
- `wms_feature.json`: Wi-Fi does not start, there is no HTTP server, and OSDK protocol support is 0.
- Together with the `remote_playback` analysis (B006 §4.1), this **closes the stock-config question:**
  0900 ships no enabled PC, network or USB video input. Still open but now minor:
  `secondary_liveview_pipe.json`, `products.json` and the `2ca3:1020` field.

Labels:
- **Confirmed**: verified first-hand on the owner's device or in code we ran.
- **Present-disabled**: the component exists, but the shipped configuration switches it off.
- **Incomplete**: the implementation is a stub.
- **Unsupported access**: the component works only through access DJI does not provide.
- **Hypothesis**: inferred, not shown.

## 1. Layers (0600 trace by upstream, 0900 by hashes and parsed config only)

```
 sources                              pipeline / control                        sink
 ───────                              ──────────────────                        ────
 aircraft O4 radio ─(DUSS WL)→ WlVdecSource ─┐
 microSD files ─→ OmxPlayer (local) ─────────┼→ vc8000d H.264/H.265 decoder → extra_blending → 1080p LCD (≤60 fps)
 network URI (http/rtsp/rtmp/udp/tcp) ─→ OmxPlayer + net demuxer ─┘
                 ▲ only via Binder `dji.media.player`, called by the UI (libapp_util PlayerManager)
 work modes (dji_media_server WorkModeManager): liveview ✔, local_playback ✔, remote_playback ✔ (0900),
   simulator ✘ (stub), dmp/DLNA ✘, wifi_cast/sink/liveview ✘, uvc_only ✘, hdmi/dp ✘
 PC link (USB, 480 Mbit/s verified): DUML on MI_04 (control only; no media command observed) · RNDIS 192.168.60.2 (FTP staging per 0600 static analysis; no player listener *observed* — never scanned) · mass storage
```

## 2. Components and classification

| Component | 0900 evidence | Classification |
|---|---|---|
| Live view from the aircraft (WL → decoder → display) | Product function; config `liveview` true | Reported (DJI); not a PC path |
| Local microSD playback (MP4/MOV, H.264/H.265, ≤4K60) | DJI FAQ; config `local_playback` true | Reported (DJI); files only |
| `remote_playback` (`libWorkModeRemotePlayback.so`, new 189,512 B) | Config true (upstream parse); pipeline `latency_first_lvpipe.json` read by upstream: WL input `wlvdec`, `extra_blending` sink, declared USB `2ca3:1020` iface 3 | Present, config-enabled (Reported); purpose "aircraft playback" = Hypothesis; use of the 1020 field by code unknown |
| `secondary_liveview_pipe.json` (new, 1,539 B) | Name and size only | Hypothesis / unread |
| `products.json` (new, 8,987 B) | Name and size only | Hypothesis / unread |
| Network player (`libOmxPlayer.so` −232 B vs 0600) | URI schemes and Binder path from the 0600 trace; player server, wrappers, ffmpeg and `player_cfg.json` unchanged | Present (Reported); reachable only from the UI on 0900 = Hypothesis (0600 trace; `libOmxPlayer`, `libapp_util` and `dji_media_server` changed) |
| DLNA renderer (`libWorkModeDmp.so`, `libdlna_cast.so`) | `dmp.supportable=false` in 0600/0900/1000; 0900 DMP bytes changed and are untraced; DJI documents DLNA only for Goggles 2 | Present-disabled (config flag, Reported); 0900 code untraced |
| Simulator (`libWorkModeSimulator.so`, 3,848 B, byte-identical 0600/0900/1000) | 12-byte `.text`, no factory export; `MediaSimulatorLinker` parser present | Incomplete (stub) + disabled (Reported, third-party archive) |
| Wi-Fi cast/sink/liveview, UVC-only | Config false; small libraries (6.8 KB / 7.1 KB) unchecked | Config-disabled (Reported); code state Hypothesis |
| HDMI/DP in | No port | Not available |
| Exhibit playback | `StorageManager::checkExhibitMode` / `fetchNextExhibitFile`: SD marker, then a DCIM file list | Reported (0600 static analysis); marker format unknown; file playback, **not real time** |
| Mobile OTG logiclink (`2CA3:1002`) | One public write-up (Apple MFi): outbound H.264 to phone | Hypothesis (outbound only); Android undocumented |
| Goggle-side receiver (Eyepiece-style / E420Z) | Needs root via an exploit | Unsupported access |

## 3. Transport direction summary

- **Into the display:** aircraft radio (live view, and probably `remote_playback`); microSD files.
  Network URIs are a capability inside the player but are reached only by the UI.
- **Out of the goggles:** USB to a phone (mobile OTG) and recordings; USB to the PC carries DUML control
  and status only (all captures in B001-A, B003 and B004).
- **From the PC, demonstrated:** read-only DUML requests (identity, manifest). No media path.

## 4. Differences 0600 → 0900 that matter (community file tables, unverified)

- New `remote_playback` mode, plus `secondary_liveview_pipe.json` and `products.json`.
- Changed: `latency_first_lvpipe.json` (+1.3 KB), `dji_media_service.json` (−1 B, consistent with
  `remote_playback` false → true), `libOmxPlayer.so`, `libWorkModeDmp.so`, `dji_media_server`
  (+3.9 KB), `libapp_util.so` (+386 KB), `libew_gls.so` (+11.2 MB).
- Unchanged: simulator stub and linker, DLNA cast library, player server, ffmpeg, `player_cfg.json`.

## 5. What is missing, and what each piece would decide

| Missing material | Decides |
|---|---|
| `secondary_liveview_pipe.json`, and the code references to the `1020`/interface-3 fields of `latency_first_lvpipe.json` (already read by upstream) | Whether `remote_playback` (or a second pipeline) has any non-radio source, e.g. a USB "vision" device or a network endpoint |
| `products.json` | Which products/sources each mode serves |
| raw `dji_media_service.json` | Exact mode flags and parameters (not just upstream's parse) |
| `dji_media_server` media-event handlers (26+ never decompiled) | Whether any host-reachable DUML command sets a media source |
| `libapp_util.so` PlayerManager / Exhibit / DLNA manager on 0900 | Whether a host can reach the player or the playlist |

## 6. Acquisition attempts in B005

| Source | Result |
|---|---|
| DJI download pages (N3) | Release notes and manuals only; no firmware files |
| Upstream mirror (aerotab.ru → yandexcloud) | Page URL removed upstream; not indexed; not found. **B006 correction:** the URL is in upstream git history (`013810b`) and the page is live; not downloaded ([FIRMWARE_ACQUISITION.md](FIRMWARE_ACQUISITION.md)) |
| Community trackers / archives (dji-firmwares.pages.dev, GitHub dji_system.bin archives) | Release notes only, or other products; no `zv300` 0900 file |
| Upstream researchers (Zethrus, LAP87) | Not yet asked (message draft awaits owner approval) |

The extraction toolchain was reviewed and is ready (§7), but no file was downloaded.

## 7. Prepared extraction plan (from the B005-S review; not executed)

1. Verify the exact size (222,156,800 B) and SHA-256 (`21e35292…59e0`). The hash shows the bytes
   equal upstream's copy; it is **not** DJI signature authentication.
2. Python `tarfile` with `filter='data'`, three expected members only.
3. Slice the plaintext payload of the IMaH module `zv300_2805_v10.00.59.41_20260325.ar0.pro.fw.sig`,
   either with a bounded hand parser or `dji_imah_fwsig.py -u` at pinned commit `962a13c` (GPL-3.0;
   stdlib + pycryptodome; no exec/network).
4. ZIP: `system.transfer.list` + `system.new.dat.br`; streaming Brotli with a size cap; bounded
   `sdat2img` (MIT, `0eec6c2`), into a new file.
5. Read-only ext4 extraction (`ext4==1.4.1`, MIT) of the listed paths only. No symlink following, no
   execution.
6. Everything stays in git-ignored `work/n3/firmware/0900/`.
