# DJI Goggles N3 firmware 01.00.0900 — evidence, provenance and gaps (B004)

The owner's goggles run **01.00.0900**. This was verified from the device's own manifest (B001-A
capture) and the goggles' menu (owner). This file records what is known about 0900, where it comes
from, how trustworthy it is, and what is still missing. **No firmware archive was downloaded in
B004.** No proprietary material is in Git.

## 1. Facts about the owner's device (first-hand)

| Fact | Source | Label |
|---|---|---|
| Firmware formal `01.00.0900`; release from 2026/03/26 | `</dji>` manifest in the 00/4f replies (B001-A capture), parsed with `n3diag.manifest` | Verified |
| Modules: `ZV300_E3T` id 2805 v10.00.59.41 (build 2026-03-25, address `0x1c01`); `ZV300_GFSK` id 1403 v48.00.07.47 (build 2026-01-13, `0x0e03`) | same | Verified |
| Identity reply `zv300 gl Ver.A` (31/0) / `Ver.02` (28/5) | B001-A capture; B003 Stage 1 (own tool) | Verified |
| USB composition (231-byte descriptor set, SHA-256 `467f73ed…9ee0`) | hub IOCTL dump | Verified |

## 2. Third-party material about 0900 (not from the device)

| Material | Origin | Trust | What it gives |
|---|---|---|---|
| Upstream N3 research pack (`docs/research/n3/`, esp. `N3_STOCK_FOLLOWUP.md`, `n3-stock-followup-evidence.json`) | Zethrus, from the archive below | Static analysis with hashes. Archive signature **not** authenticated by DJI | Parsed `dji_media_service.json` mode flags; hashes and sizes of selected libraries; a `remote_playback` trace (prose) |
| `V01.00.0900_zv300_dji_system.bin`: **222,156,800 B**, SHA-256 `21e352920cecd774b3cf4d7cb9d62e9c6b3148b8613e76a0ba6d71eacd3d59e0` | Third-party mirror (aerotab.ru → `dji.storage.yandexcloud.net`); upstream maintainers removed the link | Low–medium: outer IMaH digests reported to match; no DJI signature check | Full system image (not held here) |
| LAP87 per-build file tables (`path,size,sha256`) | Public gist `LAP87/6ecf885774d443a606fb3ea6c30c56f7` | Community data, unverified. 29 entries cross-checked against upstream hashes, all matched | File-level diff 0600→0900 |
| DJI release notes (0900: "Added support for DJI Avata 360") | dl.djicdn.com PDF (seen via search snippets) | DJI-official | Feature context |
| DJI official firmware download | Not found. Firmware is delivered through DJI Fly / Assistant; old N3 versions were reportedly removed from the upgrade list | — | Probably not obtainable officially (Assumption until DJI's page is checked) |

## 3. 0600 → 0900 differences relevant to video (LAP87 tables; unverified)

| File | 0600 → 0900 | Relevance |
|---|---|---|
| `libWorkModeRemotePlayback.so` | absent → 189,512 B | new `remote_playback` mode (enabled) |
| `etc/latency_first_lvpipe.json` | 4,967 → 6,272 B | pipeline that upstream says remote_playback uses |
| `etc/secondary_liveview_pipe.json` | absent → 1,539 B | new; untraced |
| `etc/products.json` | absent → 8,987 B | new; may map aircraft to modes |
| `etc/dji_media_service.json` | 2,172 → 2,171 B | `remote_playback` false → true (parsed); raw text not held |
| `libOmxPlayer.so` | 605,432 → 605,200 B | network-URI player; change untraced |
| `libWorkModeDmp.so` (DLNA) | 31,760 B, bytes changed | untraced on 0900 |
| `dji_media_server` | 153,296 → 157,200 B | work-mode manager / media events; untraced |
| `libapp_util.so` | 3,157,208 → 3,543,024 B | UI-side player manager; untraced |
| `libew_gls.so` | +11.2 MB | UI; third-party offsets build-specific |
| unchanged | `libWorkModeSimulator.so` (stub), `libMediaSimulatorLinker.so`, `libdlna_cast.so`, `libDjiMediaPlayer`, `libmedia_player_remote`, ffmpeg libs, `player_cfg.json` | |

## 4. Gaps and the minimal material that closes them

| Gap | Minimal material (small text unless noted) |
|---|---|
| What feeds `remote_playback`; is the `2ca3:1020`/iface 3 claim real | `latency_first_lvpipe.json`, `secondary_liveview_pipe.json`, `products.json`, raw `dji_media_service.json` |
| What handles the trigger | `libWorkModeRemotePlayback.so`, `libOmxWlVdecSource.so` (100 KB binary) |
| Is DLNA / the work-mode gate unchanged | `libWorkModeDmp.so`, `dji_media_server`, `libMediaServerCommon.so` (binaries) |
| Are `wifi_broadcast` / `uvc_only` stubs | `libWorkModeWifiBroadcast.so` (6.8 KB), `libWorkModeUvcOnly.so` (7.1 KB) |
| Can a host trigger the network player | 0900 `dji_media_server` `_on_event_*` table, `libapp_util.so` PlayerManager, `libOmxPlayer.so` |
| Exhibit-mode marker format (new lead, B004-D) | `libapp_util.so` (`checkExhibitMode`, `fetchNextExhibitFile`) |

## 5. Acquisition options (decision for the owner)

| Option | Size | Integrity | Risk / cost | Recommendation |
|---|---|---|---|---|
| A. Ask upstream researchers / the maintainer for the specific files and their SHA-256 | KB | Compare with LAP87 and upstream hashes | Slow or no answer; they may hold only summaries | **Do first** ([UPSTREAM_CONTACT_DRAFT.md](UPSTREAM_CONTACT_DRAFT.md), needs owner approval to send) |
| B. Download the 0900 archive from the third-party mirror | 222,156,800 B | SHA-256 = `21e35292…59e0` (anchors to upstream's copy only); IMaH outer digests | Third-party host; copyrighted DJI material; needs offline extraction with third-party tools (o-gs/dji-firmware-tools, GPL-3.0, pinned commit; `sdat2img`; ext4 reader), which must be reviewed before running | Only with explicit owner approval; extract in an isolated folder under `work/` (git-ignored); never execute firmware content |
| C. Do nothing | — | — | Gaps stay open | Not recommended for the video objective |

Handling rules in all cases: proprietary files stay in git-ignored `work/n3/firmware/`; only names,
sizes, hashes and short findings go into Git; nothing from the firmware is executed; no file is sent
to the goggles.
