# Reply to the upstream maintainer in issue #7 (revision 4, B006) — PUBLISHED

Status: **published 2026-12-03 22:37:46 UTC** after the owner approved the exact text (SHA-256 prefix
`12ac3f122e27ebf2`; posted body verified identical): <https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7394473376>. It was posted via `gh` from the owner's
account (D-037). The text below is the wrapped source; the posted version has the same words, unwrapped.
Channel: issue #7, where Andrii asked us directly. English, for the
maintainer. The owner checks the wording and the account it goes out from.

---

**Revision 4 (B006): a direct reply to Andrii in issue #7.** Andrii's comment of 2026-12-03 21:59 UTC
asks `@b5n4d6975k-bit` what works on a real N3 and on which firmware.
- This replaces revisions 2 and 3, which were meant for discussion #10. **None of them was ever posted**
  (checked 2026-12-03 ~22:15 UTC).
- Needs owner approval. The owner posts it from their own GitHub account.

---

Hi Andrii, thanks for the invitation. Here is what is behind `feature/dji-n3-support`, all on **one N3,
firmware 01.00.0900** (goggles menu, and the device's own manifest), Windows 11, OTG set to the computer.
Everything we did is read-only. Nothing was written to the goggles, no driver was changed by us, and
the program's N3 refusal is untouched.

**Verified on the real N3**
1. **USB:** `2CA3:0020`, RNDIS + mass storage + vendor bulk `ff/43/01` on MI_03–07, no ADB, High Speed.
   Same as venglov's 0400 and the 0600 record in the N3 pack. Bus name `Goggles_N3 -<serial>`, with a
   space before the dash.
2. **Driver:** with DJI Assistant 2 installed, DJI's own `libusb0_device` is on MI_03–07, and your
   `goggles_usb` libusb0 path opens MI_04 with it (no WinUSB, no Zadig). Each interface's iProduct is
   `BULK Interface`, so name matching in `_libusb0_links` would skip it when `bus_name`/`strict` is set.
   Could you check that on a Goggles 3 with the same driver?
3. **Read-only DUML from a separate fork-local tool**, owner-approved per run, each run checked with a
   USBPcap capture and before/after device checks:
   - `00/01` to 31/0 → `zv300 gl Ver.A`;
   - 14 × `00/4f` to 28/5 → 14 matched replies, the full manifest: `zv300`, `01.00.0900`,
     `ZV300_E3T` 10.00.59.41, `ZV300_GFSK` 48.00.07.47;
   - the capture shows only the approved frames, and nothing changed on the device.
4. **DJI Assistant's own discovery** (passive capture): its first 18 frames are byte-identical to your
   `duml.enable_plan()[:18]`.
5. **Head tracking:** with the goggles held still, then turned and tilted, the PC link only carries the
   1 Hz `00/82` status push. No orientation data.
6. **Video:** nothing from us. No stock (no-root) PC input found on 0900. @alkeridrorto-ops's notes
   above match our reading: `remote_playback` is the aircraft link's pipeline.

**Ready as small PRs** (on 1.4.0, signed off, fake-based tests, nothing sent to goggles changes). I'll
open them if you want them:
- `n3/upstream-name-normalization`: strips the space in `Goggles_N3 -<serial>` (`--goggles Goggles_N3`
  didn't match). The N3 is still refused.
- `n3/upstream-manifest-parsing`: `parse_version()` drops DUML and chunk headers of multi-frame `00/4f`
  replies, and ignores `<?xml version="1.0"`. It reads our real 0900 replies correctly.

**What we can offer**
- **The N3 (0900) and this Windows setup for coordinated checks**, under your device-safety rules.
  Read-only and logging runs first: for example your point 3 (one 1.4.0 start with the log, serial
  removed), or a candidate's identification step. Each run is decided by the owner and checked with a
  capture. Nothing that writes to the goggles until it has passed your review.
- **A firmware gate:** the read-only identification above reports model and exact firmware before
  anything else runs. It could become the fail-closed pre-flight that any N3 candidate needs.
- **For the review of the E420Z / plisek98 route:** a change/undo inventory template matching your four
  questions (what is written where, what survives a power cycle, how to remove it, which firmware), plus
  a read-only review of their published docs. We won't run their tools.

**A question for @Zethrus or @alkeridrorto-ops:** since you have 0900 unpacked, could you check
`secondary_liveview_pipe.json`, `products.json` and `dji_media_service.json` (a few KB of text), and
whether any code uses the `2ca3:1020` / interface 3 entry of `latency_first_lvpipe.json`? That would
settle whether any stock, no-root input exists.

*Notes for the owner (not part of the message):*
- No serial numbers, MAC addresses or personal data are included.
- Sending it publishes the fork name and these findings.
- Choose the account and the channel before posting.

*The former DJI Support enquiry draft was removed: the project does not contact DJI (D-032).*
