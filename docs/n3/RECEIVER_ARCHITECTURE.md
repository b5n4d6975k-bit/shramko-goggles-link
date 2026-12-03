# N3 video receiver architecture — assessment and target (B008)

> **Read this first (B008-R, M5):**
> - This document describes the conditions under which a privileged receiver path *could* be judged.
>   It is **not a roadmap**.
> - Every key capability of the target is Unknown: loading without persistence, coexisting with the
>   UI, any supported entry point.
> - On stock-only terms the target does not advance the primary objective. Its in-rules value is the
>   upstream-side hardening in §5a.
> - The go/no-go is **NO-GO** (DEVICE_SAFETY_ASSESSMENT §6).

Offline architecture assessment under D-042. Nothing was executed, nothing was installed, and our
goggles were not touched.
- **Sources:**
  - E420Z's public repository pinned at `1bc71d6` (agent B008-M). Their files were read through
    WebFetch **summaries**, so there are no line numbers. Such claims are labelled **Reported (summary)**
    and must be checked against the raw file before any external use.
  - Upstream `upstream/main` (agent B008-I).
  - Our own evidence.
- **Labels:**
  - Verified: line-level evidence (upstream code, our own measurements);
  - Reported (summary): a third-party document read through a summary;
  - Reported: a claim of results;
  - Hypothesis;
  - Unknown;
  - Proposal.
- **Scope rules:**
  - How privileged access is obtained is **out of scope** and not described.
  - Privileged access is the only **known, reported working** route to N3 PC video, not necessarily the
    only possible one (R-013).

## 1. Reported data path (E420Z, firmware 0900)

```
 PC: dxcam capture ──► PyAV ──► NVENC H.264 (CBR ~30 Mbit/s, no B-frames, AUD, headers repeated)
      │  [u32le length][Annex-B AU], TCP_NODELAY                                   [Reported (summary)]
      ▼
 USB 2.0 HS ──► RNDIS ──► TCP 5572 on the goggles (adb forward vs direct RNDIS: Unknown, Q1)
      ▼
 receiver module inside the stock UI process `dji_glasses` (loaded per session)   [Reported (summary)]
      │  replaces the stock UI for the session to free the video plane            [Reported (summary)]
      ▼
 OMX.dji.video_decoder.avc.vc8000d (hevc.vc8000d optional), 16 input buffers      [Reported (summary)]
      │  OMX_SetupTunnel(decoder port 1 → sink port 0), NV12 stride 2048, no copy  [Reported (summary)]
      ▼
 OMX.dji.iv_renderer.yuv.extra_blending: main 1920×1080 + sub 640×360 (fed black) [Reported (summary)]
      ▼
 lcdc video plane 4 ──► DSI ──► 1080p panel                                       [Reported (summary)]

 Reported: 59.6–60.0 fps at ~29 Mbit/s, 0 drops over 6 s; NVENC ~7.4 ms. Only on 0900, one unit.
 No glass-to-glass latency is published. Device timestamps are synthetic (+16.666 ms per access unit).
```

**Constraints the author documents:**
- The O4 air unit must be off during a session. The release notes list "Power off the O4 air unit:
  it shares the display sink" as a known limit (RELEASE-v1.4.0.md:56–57), and the guide says "should be
  off" (PC-TO-GOGGLES.md:202–203). Verified (doc), B009.
- The decoder callback must not feed the sink directly; a ring plus a sink thread is used.
- A hook library is needed, or `OMX_GetHandle` can stall. The reason is Unknown (Q2).

## 2. Components

| Component | Needed for video | Privileged today | Persistent today | Notes |
|---|---|---|---|---|
| Code running in a process allowed to open `OMX.dji.*` and the display (inside `dji_glasses`) | Yes | Yes (injection requires privilege) | Module stored in `/vendor` | The OMX/display permission comes from being inside a DJI process (Hypothesis) |
| Hook library | Yes (per docs) | Yes | `/vendor` | Purpose unexplained (Q2) |
| TCP listener 5572, single client | Yes | runs with the host process | no | Bound to all interfaces, no authentication (Reported (summary) of the source; **not confirmed** by B008-R's own fetch; re-check before external use) |
| Length-prefixed Annex-B framing + codec-config AU | Yes | no | no | Generic |
| Decoder session (vc8000d) + tunnel + sink session (extra_blending) + sub-port feeder | Yes | via the host process | no | Generic OMX client code (Hypothesis) |
| Release of the UI's graphics plane (replace UI for the session) | Yes, in their design | Yes | no | Tied to the plane problem, not to access (Q4) |
| Teardown and restore of the stock UI | Yes | Yes | no | A crash takes the UI process down |
| Arm and stat files in `/data/local/tmp` | Control/diagnostics only | U (unknown) | Yes | Could be replaced by in-band control |
| Web/desktop UI, other mods, H.265, encoder probes, goggles→PC streams | No | — | varies | Product extras |

## 3. Can the receiver be separated from the privileged-access mechanism?

- **In code: probably yes (Hypothesis).** The receiver is a self-contained C unit (listener, framing,
  OMX decoder/sink setup, tunnel) plus a small header. It does not depend on how it was started.
- **In practice: not today.** Three capabilities come only from running inside a DJI process:
  1. permission to open `OMX.dji.*` handles;
  2. a display plane, or the release of the UI's plane;
  3. network reachability.
- No supported, unprivileged entry that provides these is known (Unknown, not disproven).
- **Consequence (B008-R, M3):** code separability is a Hypothesis, and it is irrelevant to
  feasibility unless a supported way to run the receiver exists. None is known. **For the go/no-go,
  the receiver and the access are one risk.**

**Temporary-receiver feasibility (Hypothesis):**
- Their persistence comes from the loading method (a module file in `/vendor`) and from file-based
  control. Neither is inherent to receiving video.
- A minimal-persistence variant would need:
  - (a) code loaded from tmpfs or memory;
  - (b) arming over the stream socket;
  - (c) no diagnostic files;
  - (d) a restore of the stock UI on every exit path, plus a device-side timeout.
- Whether SELinux allows loading from tmpfs in that process is **Unknown** (Q8).
- **"Temporary" is therefore unproven.** No uninstall procedure is documented.

## 4. Reuse of upstream's PC sender (`eyepiece-pc`)

| | Upstream (Goggles 3) | E420Z (N3) |
|---|---|---|
| Framing | EP: 8-byte header (`'E''P'`, type, flags, u32 len), `EP_STREAM` before `EP_VIDEO`, reverse channel (pose, pong, stats, info) | `[u32le len][AU]`, no handshake, no reverse channel |
| Encoder | ffmpeg nvenc/amf/qsv/x264, `-bf 0 -refs 1 -aud 1`, CBR, small VBV | PyAV + NVENC p1, CBR 30 Mbit/s, AUD, repeated headers |
| Transport | `adb forward tcp:42420` → 127.0.0.1 | TCP 5572 (path Unknown, Q1) |

- **Encoder profiles are nearly identical** (Verified from both). Upstream's capture, encoder selection,
  pacing, autotune and statistics are device-independent.
- **The PC-side capture, encode and pacing code is device-independent (Hypothesis).** Everything that
  touches the receiver protocol is new work: handshake, reverse channel (pose, pong, statistics) and
  per-model decoder constraints. E420Z's receiver has no reverse channel, so upstream's head-pose and
  statistics features would need a receiver that speaks EP. *(An earlier percentage estimate was
  removed after review B008-R.)*

## 5. Upstream integration architecture (B008-I; Proposal unless marked)

### 5a. Useful regardless of any N3 receiver (no N3 packet; candidate in-rules work)

These items harden upstream for Goggles 3 and any future model. They are proposals only: they need
maintainer interest and commit nobody.
- A `Transport` seam (upstream already has `--host`, `eyepiece_pc.py:2074`).
- A golden-bytes test pinning the Goggles 3 EP framing.
- A redaction test (serial, MAC, token).
- A transport-level command allow-list tested over all command IDs.

### 5b. N3-specific (depends on an accepted device component that does not exist)

**PC side, by module:**
- **`device_profiles`**
  - `zv300` stays `refused`, with `service_mode_allowed=False` (Verified upstream).
  - New, additive pure-data gate: `N3_RECEIVER_FIRMWARE = {'01.00.0900': …}`, plus
    `n3_receiver_verdict()`.
  - Fail-closed: allowed only for exactly `zv300` + `01.00.0900`, with the USB name and the DUML
    manifest agreeing. Anything else refuses with a one-line reason.
  - The N3 never touches the Goggles 3 service-mode path or `deploy_goggles3`.
- **Identification**
  - Reuse our read-only identification (`00/01`, `00/4f`). It was capture-verified **on our own unit
    under owner-approved B003, B004 and B007 conditions**, which does not generalise to other firmware.
    A successful transfer is not evidence that a command is safe (CLAUDE.md).
  - It needs a command allow-list inside the transport layer, tested over all command IDs.
  - It is behind an opt-in flag, off by default. Today the N3 gets **no** packet, so even this step
    needs the maintainer's explicit acceptance.
  - No driver change and no elevation.
- **Transport**
  - A `Transport` seam: `AdbForwardTransport` (the default, unchanged) and `RndisTcpTransport` (N3).
  - Before connecting, check that exactly one local 192.168.60.x interface exists and that it appears
    with the identified USB device. This **detects mistakes, not impersonation**: any USB gadget or VM
    bridge can present that address.
  - EP framing unchanged; a golden-bytes test pins the Goggles 3 bytes.
  - New, additive messages: `EP_HELLO` (PC) and `EP_CAPS` (device).
- **Lifecycle**
  - Sequence: instance guard → identification and firmware gate → interface check → `EP_HELLO` with a
    per-session random token → wait for `EP_CAPS` → only then `EP_STREAM`.
  - Stop: `EP_CTRL QUIT` and close. `deadman` is reused with a socket-based stop.
  - If the PC disappears, the **device** must end the session by itself (a session timer, like
    upstream's 20 s watchdog).
- **Logging:** redact serial, MAC and container ID, and the token (hash prefix only), with a golden
  redaction test.
- **Text:** a separate N3 notice that says what changes on the goggles, based only on a verified
  inventory.

**Device-side contract (interface only; placement on the goggles is out of scope and owned by a
separately reviewed component):**
- **Handshake:** `EP_HELLO{version, token, nonce}` → `EP_CAPS{version, receiver_build_id (hash
  published in the repo), model, firmware, decoder limits, fb size, max payload, MAC over the nonces}`.
- **Health:** states `{ok, warn, stop, unknown}`, never `ok` on an unreadable value.
- **Stop:** `QUIT` → idle within about 2 s. An idle timeout of about 20 s without a PC. One session per
  token.
- **Never on the device:**
  - a persistent listener, or anything started at boot;
  - a root shell or debug port;
  - a listener on any interface except the USB link;
  - a second session;
  - executing files or commands sent by the PC;
  - a stored token;
  - fetching code;
  - any interference with stock FPV after the session.

**Safety properties the PC side can prove:**
- refusal before any packet, beyond the two read-only identification commands;
- no driver change or elevation;
- "sends nothing but `EP_HELLO` until the device answers", which can be checked by capture;
- the interface binding.
- The token is **anti-confusion only** (cross-session or cross-instance mix-ups).
  - It is sent in clear text, and a MAC keyed with the same token proves nothing. It gives no
    authentication against an active attacker on the link and no device authentication.
  - A **lying device** can forge `EP_CAPS`, including `receiver_build_id` and the firmware string. The
    PC cannot check those independently, because the same device reports them.
  - The firmware check is therefore a **plausibility check**, not a gate.
- Principles 1, 3, 4, 6 and 8 (§6) rest mainly on the device side. The PC can detect and refuse, not
  guarantee.

**Upstream acceptance blockers:**
- (A) The device component must be built from reviewed source, with no prebuilt binaries, AGPL, DCO,
  and a separate goggles-safety review (Verified, CONTRIBUTING/AGENTS).
- (B) The PC half must ship as a standalone PR with unchanged default behaviour (the N3 still refused).
- (C) Identifying the N3 is itself a new device contact, which needs maintainer sign-off.
- (D) No live Goggles 3 in the fork, so the `zv902` paths are pinned by tests.
- Also expected: adversary tests in the style of upstream #106 (a lying device, a wrong token, replay,
  two adapters, a half handshake, no answer).

## 6. Architectural principles (B008 §6)

| Principle | E420Z today (Verified/Reported) | Target design (not an established capability) |
|---|---|---|
| Reuse the DJI hardware decoder | Yes: `vc8000d`, tunnelled | Same |
| Reuse the display pipeline | Yes, but only after replacing the stock UI | A sanctioned way to use the sink without killing the UI (Unknown) |
| Minimal device-side software | One C unit + loader + hook | One receiver unit with the contract in §5. No web UI or SDK on the device |
| Minimal persistence | Module in `/vendor`; files in `/data/local/tmp` | Memory/tmpfs only; in-band control; no files (feasibility Unknown) |
| PC/device separation | The receiver is fused to injection into the UI process | A receiver independent of its launcher; the PC speaks only the contract |
| Avoid unnecessary privilege | Root shell + `/vendor` remount | Only what OMX and display need, ideally granted by a supported entry (none known) |
| Avoid network exposure | All interfaces, no authentication | USB-link address only, one client, session token |
| Preserve normal FPV | No: UI replaced, O4 air unit must be off, restore needed | Activate only for a sim session; restore on every exit path; FPV unaffected afterwards (to be proven) |
| Temporary / reversible | Claimed per session; no uninstall documented | A verifiable return to stock (inventory + third-party restoration test) |

## 7. Recommended receiver architecture (target)

1. **Data path:** keep the only path with reported evidence. Upstream sender (EP) → RNDIS TCP →
   receiver unit → `vc8000d` tunnelled into `extra_blending`.
2. **One self-contained receiver unit** with an explicit lifecycle (init, handshake, serve, teardown).
   It does not know how it was launched. The launcher/entry is a separate, separately reviewed
   component.
   - **Persistence is not part of the recommended target.** If any launcher needs it, the architecture
     is not accepted.
3. **In-band control:** an EP handshake with version, token and capabilities. No arm files.
4. **Network:** bind to the RNDIS address only, one client, close on disconnect.
5. **Lifecycle safety:** teardown on every exit path; a device-side idle timeout; the PC deadman; the
   stock UI restored.
6. **Fail-closed plausibility check:** exactly `zv300` + `01.00.0900` from the manifest (our
   identification), and nothing for any other firmware. The manifest comes from the device itself, so a
   lying or modified device can pass it.
7. **Preserve FPV:** coexist with the stock pipeline rather than replacing the UI, if possible.
   "Simulation only, air unit off" is a **limitation**, not a mitigation, and it conflicts with
   preserving FPV.

The architecture is a target. Whether a receiver can run **without persistence** and **without
replacing the UI** is not established. **On stock-only terms it does not advance the primary
objective.** It defines the conditions under which a privileged path could be judged.

**In-rules lever for the primary objective:** Goggles 2 and Integra ship a stock PC input (*Virtual
Flight*; HARDWARE_ARCHITECTURE §16 cause 5), and its absence on the N3 is plausibly a product decision.
Only new public evidence on that point changes the stock picture: further independent analyses, or the
optional FCC-document check (HARDWARE_ARCHITECTURE B008.3).

## 8. Open questions only E420Z can answer (draft; not sent)

Not to be sent without the owner's approval of the exact text (D-037). These questions ask only about
documented behaviour.

1. Is TCP 5572 reached through `adb forward` or directly over RNDIS? Does the PC sender need adb for
   anything beyond installing and arming?
2. What does the hook library provide, and why does `OMX_GetHandle` stall without it?
3. Does the stock `dji_media_server` keep running during a session, and does it conflict with your
   decoder instance?
4. Is replacing the UI process required for plane 4, or only to remove the UI's graphics plane? Could
   that plane be hidden instead?
5. Have you measured glass-to-glass latency for PC → goggles?
6. Is `libOmxLiveDispSink.so` needed in the tunnelled path, or only in the ffmpeg fallback?
7. Is `h264live.c` / `n3_hw_tunnel.h` derived from `natartos_common.h`, and under which licence is your
   own code?
8. *(Removed after review B008-R: it would ask how to run a receiver, which is outside D-042.)*
9. What state is left if the module crashes mid-session? Is a power cycle always sufficient?
10. Does it work with the O4 air unit on, or on firmware other than 0900?
11. Is the `qdrop=0` in the statistics intentional? How are real queue drops measured?
12. The docs differ on NVENC tune (`ll` vs `ull`). Which is current?
