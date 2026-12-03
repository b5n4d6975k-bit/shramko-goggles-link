# `remote_playback` in DJI Goggles N3 firmware 01.00.0900 (B003)

Priority research item from work order B003 §5. Offline only: no firmware was downloaded, nothing
was executed, the goggles were not contacted. Research agent B003-T1 (`n3-firmware-research`,
Sonnet) did the work; the media-architecture agent (B003-T2) and the independent challenger (B003-T4)
contributed. The technical lead integrated it. Labels: Verified / Reported / Hypothesis / Assumption.

**Do not read "remote playback" as "PC → goggles streaming".** Nothing below supports that reading.

## 1. Answers

| # | Question | Finding | Label |
|---|---|---|---|
| 1 | Intended purpose | DJI's 0900 release notes (2026-03-26) say only "Added support for DJI Avata 360" plus fixes; no note names remote playback. Avata 360 material describes playing its footage in the goggles with free-look. The best-supported reading is **playback of aircraft-originated (Avata 360) content in the goggles**, added in the same release. | Reported (DJI notes) + Hypothesis (purpose) |
| 2 | Components | `libWorkModeRemotePlayback.so` (new in 0900, 189,512 B) → `RemotePlaybackWorkMode` (`0x110f90`) builds a `LiveviewObjectMainStream` from `/system/etc/latency_first_lvpipe.json`: source `OMX.dji.video_reader.wlvdec` (`wl_port_id 0`) → splitter → `extra_blending` sink; `WlVdecSource::init` (`0x10cec0`) opens a **DUSS WL (wireless-link) channel**. Supporting: `libOmxWlVdecSource.so`, `libwlm.so`; separate `libWorkModeLocalPlayback.so` (microSD). No URI setter in the mode handler. | Reported (upstream static analysis of a third-party 0900 archive: [N3_STOCK_FOLLOWUP.md](../research/n3/N3_STOCK_FOLLOWUP.md), evidence JSON) |
| 3 | 0600 → 0900 | Added: `libWorkModeRemotePlayback.so`, `etc/secondary_liveview_pipe.json` (1,539 B), `etc/products.json`, `etc/cloud_ctrl_info.json`; removed `etc/glass.json`; changed: `latency_first_lvpipe.json` (4,967 → 6,272 B), `dji_media_service.json` (`remote_playback` false → true), `dji_media_server`, `dji_glasses`, `libOmxWlVdecSource.so` (+1.4 KB), `libOmxLiveDispSink.so` (+46 KB). Simulator stub, simulator linker and player server unchanged. | Reported (LAP87 per-build tables, unverified community data cross-checked against 29 upstream hashes) |
| 4 | `2ca3:1020` | DJI Assistant's own driver package (on this PC) lists `VID_2CA3&PID_1020` MI_00/MI_01 as "vision" and MI_02/MI_04 as VCOM interfaces (driver notes from 2019). No authoritative public product mapping found. **The claim that the 0900 pipeline declares `2ca3:1020` interface 3 rests only on upstream prose; it is not in the committed evidence JSON.** | Verified (local INF) / Reported (pipeline claim, unverified) / Hypothesis (older DJI vision-class composite) |
| 5 | Transport and direction | Receive side is a WL channel → aircraft/air-unit content over the DJI radio link **into** the goggles' display; not USB from a PC. Whether the `1020` declaration reflects a wired path or a leftover is unresolved. | Reported + Hypothesis |
| 6 | Formats / protocols | Not established. `wlvdec` is a hardware video-reader OMX component; codec undocumented (H.264/H.265 would be an assumption). | Gap |
| 7 | Local vs remote; host interface | Remote (wireless) source, distinct from `local_playback` (microSD). The PC-facing composition is `2ca3:0020` (goggles = USB device). No evidence that the goggles ever act as USB host to a `2ca3:1020` device in PC OTG mode; whether a PC could present as such a device is untested and would mean impersonating a DJI device. | Verified (our descriptors) / Assumption (not tested, not proposed) |
| 8 | Stock PC video input? | **Unlikely.** Most plausibly a wireless-link playback mode tied to Avata 360 with RC Motion 3 / FPV RC 3. A low-probability wired "vision" route remains open until the JSON contents are read. | Hypothesis |

## 2. What would decide it

1. The 0900 contents of `secondary_liveview_pipe.json` and `latency_first_lvpipe.json`: USB fields,
   `wl_port_id` values, codecs. They are small text files inside the system image.
2. What `dji_glasses`/`dji_media_server` do on the `remote_playback` trigger; whether `products.json`
   maps an aircraft (Avata 360) to it.
3. Whether the `1020`/interface-3 fields are referenced by 0900 code at all.

## 3. Legitimate next steps (none touches the goggles)

| Step | How | Needs |
|---|---|---|
| Read the two pipeline JSONs and `products.json` from 0900 | Ask upstream researchers who already hold the 0900 extract (preferred), or obtain `V01.00.0900_zv300_dji_system.bin` (SHA-256 `21e352920cecd774b3cf4d7cb9d62e9c6b3148b8613e76a0ba6d71eacd3d59e0`, third-party mirror) | **Owner approval for any download**; the archive is not DJI-authenticated |
| Static analysis of `libWorkModeRemotePlayback.so`, `libOmxWlVdecSource.so`, `libwlm.so` | Offline disassembly of extracted files, no execution | Same material |
| Read the Avata 360 manual and N3 0900 release-note PDFs | Local PDF text extraction | Download of DJI PDFs (public; small approval) |
| Passive capture of an official flow that uses remote playback | Only if the owner has an Avata 360 / compatible RC; USBPcap of DJI software in normal use | Owner hardware and approval |

## 4. Consequence for the project

`remote_playback` does **not** change the B002 conclusion that no live stock PC input is
*established*. Per the B003 review, this conclusion is "not demonstrated", not "impossible": the
pipeline JSONs and the 0900 player chain have never been read or traced. See
[VIDEO_PATHS.md](VIDEO_PATHS.md) and [reports/B003_REPORT.md](reports/B003_REPORT.md).
