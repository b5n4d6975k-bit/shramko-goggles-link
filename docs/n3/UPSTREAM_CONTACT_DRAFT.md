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

---

## Draft: questions to E420Z (B009) — CANCELLED, never sent

**Cancelled on 2026-12-04 by the owner's revised B009 scope (D-045):** no communication with E420Z or
other new external contributors. The text is kept only as a record.

- **Status:** presented to the owner on 2026-12-04 and not answered. Then **cancelled** (D-045). Nothing was published.
- **Exact text:** `work/n3/upstream/e420z-issue-body.md`, 1812 bytes, SHA-256 prefix
  `fd5539f2058890e2`.
- **Proposed channel:** a new issue in `E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP`, titled "Questions about
  the PC → goggles receiver (source, licence, device changes, restoration)". The alternative is a reply
  in discussion #10.
- **Scope:** it asks for documentation-level answers only, never access details (D-042). It makes no
  commitment for the owner (D-039).

**English (exact text):**

> Hi @E420Z, thank you for publishing the PC → goggles work and your 1080p60 results.
>
> I own the DJI Goggles N3 (firmware 01.00.0900) behind `b5n4d6975k-bit/shramko-goggles-link`. So far we have only done read-only N3 research; the results are in AndriiShramko/shramko-goggles-link#7. We don't run root tools on our goggles, but we would like to understand your receiver well enough to judge it, for example for a device-safety review in Andrii's project. Documentation-level answers are all we're after (no access details needed), and please answer only what you want to:
>
> 1. **Source:** is the complete source for every device-side binary in the repo (for example `n3h264live.so`, `hook_overlay.so`, the mod loader), and can each one be built from it?
> 2. **Licence:** which licence covers your own code (for example `mods/h264/h264live.c`)? Which files derive from natartos (AGPL-3.0)? Are there any other third-party dependencies?
> 3. **Persistent changes:** which files stay on the goggles after a session, and after a power cycle (exact paths)? Is there a documented way to remove all of them?
> 4. **Restoration:** have you or anyone else checked that the goggles are back to stock after removal (for example file hashes, USB composition, normal menus)?
> 5. **FPV afterwards:** have you flown normally with an O4 air unit after a PC session and a power cycle?
> 6. **Latency:** have you measured glass-to-glass latency for PC → goggles?
> 7. **Independent tests:** has anyone else reproduced the 1080p60 path, and on which firmware?
> 8. **Network:** which interfaces does the receiver listen on during a session, and is there any authentication?
> 9. **Collaboration:** would you be open to working with Andrii's project on this, for example notes in `docs/research/n3/` as he suggested in discussion #10?
>
> Thanks!

**Norwegian (translation for the owner; not published):**

> Hei @E420Z, takk for at du publiserte PC → briller-arbeidet og 1080p60-resultatene. Jeg eier DJI
> Goggles N3 (fastvare 01.00.0900) bak `b5n4d6975k-bit/shramko-goggles-link`. Så langt har vi bare gjort
> lesende N3-forskning (resultater i AndriiShramko/shramko-goggles-link#7). Vi kjører ikke root-verktøy
> på brillene våre, men vil forstå mottakeren din godt nok til å vurdere den, for eksempel til en
> sikkerhetsgjennomgang i Andriis prosjekt. Bare svar på dokumentasjonsnivå (ingen tilgangsdetaljer), og
> svar gjerne bare på det du vil:
> 1. Komplett kildekode for alle binærfiler på brillene, og om de kan bygges.
> 2. Lisens for din egen kode, natartos-avledede filer (AGPL-3.0) og andre avhengigheter.
> 3. Varige filer etter økt og etter omstart (stier), og om alt kan fjernes etter en dokumentert
>    framgangsmåte.
> 4. Om noen har kontrollert at brillene er tilbake til original tilstand etter fjerning.
> 5. Normal flyging med O4 air unit etter en PC-økt og omstart.
> 6. Målt total forsinkelse fra PC til bilde.
> 7. Uavhengige gjenskapinger av 1080p60, og på hvilken fastvare.
> 8. Hvilke grensesnitt mottakeren lytter på, og om det er autentisering.
> 9. Om han er åpen for samarbeid med Andriis prosjekt (notater i `docs/research/n3/`).

