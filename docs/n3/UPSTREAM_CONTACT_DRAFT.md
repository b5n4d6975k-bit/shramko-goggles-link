# Draft message to the upstream maintainer (B004) — NOT SENT

Status: **draft only.** It is not published, posted or sent without the owner's explicit approval.
Suggested channel: a comment in discussion #10 (N3 lane) or issue #7, whichever the owner prefers. It
is written in English for the maintainer. Before sending, the owner should check the wording and the
GitHub account it goes out from.

---

**Subject:** DJI Goggles N3 (fw 01.00.0900): read-only USB/DUML findings, a device-name detail, and a question about firmware media files

Hi Andrii,

I'm working on N3 support in a fork (`b5n4d6975k-bit/shramko-goggles-link`, branch
`feature/dji-n3-support`). The work so far is research only: no change to the product's model guard,
and nothing that writes to the goggles. Here is what we can share, and one question.

**What we verified on one N3 (firmware 01.00.0900, Windows 11):**

1. **USB composition:** `2CA3:0020`, RNDIS + mass storage + vendor bulk `ff/43/01` on MI_03–07,
   no ADB. The 231-byte descriptor set is byte-identical to the 0600 record in
   `docs/research/n3/evidence/n3_usb_cache.json`. 1.3.2 classifies it as `zv300`/`not_zv902` and
   refuses it before any packet, as intended.
2. **DJI driver:** after installing DJI Assistant 2 (2.1.42), DJI's `libusb0_device` 5.0.0.7 is bound
   to MI_03–07. Your `goggles_usb` libusb0 path works with it. A fork-local tool exchanged **one**
   read-only DUML request (`00/01` to 31/0, byte-identical to what DJI Assistant sends on connect)
   and got `zv300 gl Ver.A`. A USBPcap capture shows nothing else was sent; state before and after
   was identical.
3. **Assistant's own discovery traffic** (passive capture): `00/01`, `00/51`, `00/32`, then `00/4f`
   ×14, which returns the `</dji>` manifest (`formal="01.00.0900"`). These 18 frames are
   byte-identical to `duml.enable_plan()[:18]`. Assistant also sends `00/4a` with the PC date/time,
   reads parameter tables on node 25/2 (IMU), and gets a 1 Hz `00/82` status push.
4. **Two small findings for the code** (details in our fork's `docs/n3/UPSTREAM_PROPOSAL.md`):
   - Windows reports the N3's bus name as `Goggles_N3 -<serial>`, with a space before the dash, so
     `--goggles Goggles_N3` doesn't match in `winpnp._chosen` and `goggles_name()` keeps a trailing
     space.
   - With DJI's `libusb0_device`, each interface is its own libusb0 node, and its iProduct points
     at the interface string (`BULK Interface`). So `_libusb0_links` name matching (when `bus_name`
     or `strict` is set) may skip the node. We could only see this on the N3; could you check
     whether Goggles 3 with the same driver behaves the same way?
   - Also, `duml.parse_version()` can misread when an attribute straddles a 256-byte manifest
     chunk, and its `version="` fallback matches `<?xml version="1.0"`.

**Video:** no stock PC video input is demonstrated on 0900, but it isn't ruled out either. The
simulator mode is a stub, DLNA is real code but switched off in config, and the network player is only
reached from the UI. 0900 adds an enabled `remote_playback` mode (it looks like aircraft playback
over the radio link, tied to Avata 360). Our 0900 knowledge comes from the archived image used for the
N3 pack and from LAP87's file tables; the 0900 config files themselves were never read.

**Our question:** do you, Zethrus, LAP87 or anyone else in the N3 lane have (or could you share
SHA-256-checked copies of) these small 0900 text files from `/system/etc/`:
`latency_first_lvpipe.json`, `secondary_liveview_pipe.json`, `products.json` and
`dji_media_service.json`? Or do you know of any supported media interface on the N3 (developer mode,
DJI-documented casting, Exhibit mode format) that we may have missed? We would rather not download a
full third-party firmware archive if the files exist somewhere already.

If useful, we're happy to open small PRs for the name normalisation and the `parse_version`
hardening, with fake-based tests and nothing that changes what is sent to goggles.

Thanks for the project and for keeping the N3 safe in 1.3.x.

---

*Notes for the owner (not part of the message):* no serial numbers, MAC addresses or personal data
are included. Sending it publishes the fork name and these findings. Choose the account and channel.
