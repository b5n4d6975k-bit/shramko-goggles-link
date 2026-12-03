# Video feasibility for DJI Goggles N3 (B005)

Goal: **real-time PC video into the N3** (FPV simulator / desktop), comparable to what Shramko
Goggles Link does on Goggles 3: 1080p H.264 at 50–100 fps, tens of milliseconds latency, head pose back
to the PC. This file assesses each candidate path against that goal. Path ids follow
[VIDEO_PATHS.md](VIDEO_PATHS.md). Firmware findings are in [MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md).

**N3 display and decoder envelope (shared by all paths):**
- Single 1920×1080 LCD, refresh up to 60 Hz (DJI specs). A 100 Hz feed shown at 50 Hz is an anecdote
  from one review (Oscar Liang), not verified.
- VeriSilicon `vc8000d` decodes H.264/H.265 (Reported). The 60 fps display cap is upstream's parse of
  the media-service config (Reported).
- The N3 decoder's input constraints (reference frames, B-frames, slices) are **unknown**. The
  Goggles 3 encoder constraints below must not be assumed for the N3.
- So any path tops out at **1080p60**, versus 1080p100 on Goggles 3 dual micro-OLED.

**Shramko Goggles Link sender:** `eyepiece-pc` captures, encodes with NVENC/AMF/QSV/x264 to Annex-B
H.264, and sends length-framed access units over TCP. Its constraints are 1080p exact, 1 reference
frame, no B-frames and AUD. In principle it is reusable for a receiver accepting Annex-B H.264 over a byte
stream (Assumption until an N3 receiver's constraints are known).

## Assessment

Measured reference (Goggles 3 with this product): 1080p, 50–100 fps target, 89 fps sent on average at
the 100 target (docs/STATUS.md); latency not yet published upstream (T2-C planned).

| Path | Real-time? | Latency (expected) | Frame rate / resolution | Transport overhead | Decoder compatibility | Integration with Shramko Goggles Link | Risk | Upstream suitability | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| V1 DUML simulator stream (`0b/53` on MI_04) | Would be, as on Goggles 2 | Not measured (goggles-bridge publishes no latency figure) | ≤1080p60 on N3 | Calculated: 13 B DUML + 32 B metadata per ≤978 B H.264 fragment ≈ 4.6 %; 20–30 Mbit/s against a **verified** 480 Mbit/s link (B001 hub query) | H.264 via the same decoder (Hypothesis) | Very good: goggles-bridge path exists upstream (`--experimental-bridge`) | Needs the disabled simulator mode; library is a stub → would require firmware change | Only if DJI enables it | **Not available** on 0900 (stub) |
| V2 native network player via RNDIS URI (`rtsp/udp/tcp/http`) | Possibly, as a stream player | Player/demuxer buffering likely 200 ms to several s (Hypothesis; not measured) | ≤1080p60 | IP over RNDIS, plenty of bandwidth | Yes (H.264/H.265 hardware) | Good on the sender side (ffmpeg can serve RTSP/UDP); needs a stock trigger | No legitimate trigger known; reaching the Binder needs local code = unsupported access | Only with a documented trigger | **Blocked by missing trigger** |
| V3 DLNA renderer (push URI) | Possibly near-live (DLNA players buffer) | Typically seconds (Hypothesis) | ≤1080p60 | IP | Yes | Moderate (UPnP controller on the PC) | Disabled in config; enabling would need a flag change | Only if DJI enables it | **Not available** (disabled) |
| V9 `remote_playback` | **No PC input** (B006; B007: raw `dji_media_service.json` disables every external/network/USB input mode, per @alkeridrorto-ops): an independent Ghidra analysis of 0900 (@alkeridrorto-ops, issue #7) finds `_processMessage()` a no-op and a hard-coded `latency_first_lvpipe.json` main stream, with no runtime URL, USB or network input (Reported, third party). Consistent with our earlier Hypothesis | Unknown | ≤1080p60 | DUSS WL channel (upstream reading) | Same decoder (Hypothesis) | Only if a non-radio source exists | Unknown; `secondary_liveview_pipe.json`, `products.json` and code use of the 1020 field are missing | Unknown | **Unknown; low prior** |
| V7/Exhibit: SD-card files via card reader | **No** (file playback) | Seconds to minutes (card swap) | ≤4K60 files | none | Yes | Poor: not FPV, no head-tracking loop | Low | Not a "PC streaming" feature | **Not a real-time path** (short assessment only) |
| V6 mobile OTG | No (outbound only) | — | — | — | — | — | — | — | **Not applicable** |
| V8 root + receiver (E420Z-style) | Yes (claimed ~60 fps, 20–30 Mbit/s) | Not stated: no end-to-end figure in their docs (only ~7.4 ms encode); "low latency" claimed in #10 (B006) | 1080p60 | TCP over RNDIS | Yes (claimed) | Technically close to the Eyepiece model | Exploit, `/vendor` + `/data` writes, unauthenticated root listeners, build-specific | **No** (maintainer rules) | **Excluded** |

**Bottom line:** no credible legitimate real-time path exists on stock 0900 with current evidence.
The only open technical unknown that could change this is V9 / the 0900 pipeline files (and, less
likely, an undecompiled media-event handler able to set a network source for V2). The decoder and
display envelope (≤1080p60) would allow good FPV quality *if* a legitimate input existed.

## Integration with the existing architecture

- **Sender:** `eyepiece-pc` capture and encode would be reusable for an Annex-B H.264 byte-stream
  receiver once the N3 decoder's constraints are known (Assumption today). RTSP/UDP serving for V2/V3 would use ffmpeg, which is already bundled.
- **Model registry and launcher:** a new `zv300` path value (identify-only now, video later) fits the
  planned `profile.path` dispatch (upstream lane t4-b).
- **Transport:** the DUML/libusb0 layer is verified for read-only identification (B003/B004).
- **Head tracking:** no stock source observed **on the PC link** in normal operation (B004); other
  modes are not excluded. A goggles-side component would probably be needed.
