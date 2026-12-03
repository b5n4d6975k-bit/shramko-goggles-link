# Draft message to the upstream maintainer (updated in B005) — NOT SENT

Status: **draft only.** Not published, posted or sent without the owner's explicit approval.
Suggested channel: discussion #10 (N3 lane) or issue #7, as the owner prefers. English, for the
maintainer. The owner checks the wording and the account it goes out from.

---

**Subject:** DJI Goggles N3 (fw 01.00.0900): verified read-only USB/DUML findings and a question about 0900 media files

Hi Andrii,

I'm working on N3 support in a fork (`b5n4d6975k-bit/shramko-goggles-link`, branch
`feature/dji-n3-support`). Everything so far is read-only: the product's model guard is unchanged and
nothing is written to the goggles. Here is what we verified on one N3 with firmware **01.00.0900**
(confirmed in the goggles' menu and from the device's own manifest) on Windows 11.

1. **USB composition:** `2CA3:0020`, RNDIS + mass storage + vendor bulk `ff/43/01` on MI_03–07, no
   ADB. The 231-byte descriptor set is byte-identical to the 0600 record in the N3 research pack.
   1.3.2 classifies it as `zv300`/`not_zv902` and refuses it before any packet.
2. **DJI driver:** with DJI Assistant 2 (2.1.42) installed, DJI's `libusb0_device` 5.0.0.7 is bound to
   MI_03–07, and your `goggles_usb` libusb0 path works with it (no WinUSB needed).
3. **Independent read-only exchange** from a fork-local tool, owner-approved, with a USBPcap capture
   and before/after checks each time:
   - `00/01` to 31/0 returned `zv300 gl Ver.A`.
   - 14 × `00/4f` to 28/5 returned **14 matched replies** with the full `</dji>` manifest:
     `zv300`, `01.00.0900`, `ZV300_E3T` 10.00.59.41, `ZV300_GFSK` 48.00.07.47.
   - Assistant's preceding `00/51` and `00/32` were **not needed**.
   - The captures show only the approved frames, and the device state was unchanged.
4. **Assistant's discovery sequence** (passive capture): the first 18 frames are byte-identical to
   `duml.enable_plan()[:18]`. Assistant also sends `00/4a` with the PC date/time and acknowledges a
   1 Hz `00/82` status push.
5. **Head tracking:** a passive capture with Assistant open, while the goggles were held still, turned
   and tilted, showed only `00/82` at 1.0/s with an identical payload throughout. No orientation data
   reaches the PC link in normal operation.
6. **Small code findings** (fixes prepared on separate branches in our fork, not opened as PRs):
   - Windows reports the N3 bus name as `Goggles_N3 -<serial>`, with a space before the dash, so
     `--goggles Goggles_N3` doesn't match in `winpnp._chosen` and `goggles_name()` keeps a trailing
     space.
   - `duml.parse_version()` keeps DUML and chunk headers inside the reassembled manifest, so a value
     that straddles a 256-byte chunk can be corrupted. Its `version="` fallback also matches
     `<?xml version="1.0"`.
   - With DJI's `libusb0_device`, each interface is its own libusb0 node, and its iProduct points at
     the interface string (`BULK Interface`). Name matching in `_libusb0_links` may therefore skip the
     node when `bus_name`/`strict` is set. We could only observe this on the N3; could you check
     Goggles 3 with the same driver?

**Video status:** no stock PC video input has been demonstrated on 0900, but it isn't ruled out:
- The simulator mode is a stub.
- DLNA is real code but switched off in the config.
- The network player is reached only from the goggles' own UI.
- 0900 adds an enabled `remote_playback` mode that looks like aircraft playback over the radio link.

We could not obtain the 0900 archive ourselves (DJI doesn't publish it, and the mirror page your
research used is no longer findable), so we have not read the 0900 files first-hand.

**Our questions:**
- The N3 pack describes 0900's `latency_first_lvpipe.json` (WL input, `extra_blending` sink, a
  declared USB `2ca3:1020` interface 3). Does anyone in the N3 lane (Zethrus, LAP87) have the 0900
  `secondary_liveview_pipe.json`, `products.json` and raw `dji_media_service.json`, or notes on whether
  any code actually uses that `1020`/interface-3 entry? A few KB of text, or a short summary, would
  settle whether `remote_playback` has any non-radio source.
- Do you know of any supported media input on the N3 that we may have missed (developer mode,
  DJI-documented casting, Exhibit mode)?

If useful, we'd be glad to open small PRs for the name normalisation and the manifest parsing, with
fake-based tests and no change to what is sent to goggles.

Thanks for the project, and for keeping the N3 safe in 1.3.x.

---

*Notes for the owner (not part of the message):*
- No serial numbers, MAC addresses or personal data are included.
- Sending it publishes the fork name and these findings.
- Choose the account and the channel before posting.

---

## Second draft: enquiry to DJI Support (NOT SENT)

Channel: DJI support form or forum, chosen by the owner, in English, from the owner's own account.

> Hello, I own DJI Goggles N3 (firmware 01.00.0900). Is there any official way to show video from a
> Windows PC in the N3, for example for flight simulators (like "Virtual Flight" on DJI Goggles 2), as
> a wired USB display, or through casting? Is a PC/simulator input or a developer mode planned for the
> N3? Thank you.

*Notes for the owner:* no serial number or account data is included. DJI's FAQ currently states that
the N3 does not support flight simulators, so a "no" is the expected answer. A "yes" or "planned"
would change the project direction.

