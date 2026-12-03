# Architecture — upstream as it bears on N3, and the proposed N3 integration

Upstream's own architecture document is [docs/ARCHITECTURE.md](../ARCHITECTURE.md) (Russian)
and the module map is in [AGENTS.md](../../AGENTS.md); this file does not repeat them.

## 1. Upstream architecture (analysed at `ae539e7`, release 1.3.2)

**Languages / build.** Python 3.11+ (CI 3.13; this host has 3.14.2) for the PC side; C for
the goggles-side receiver cross-compiled with Android NDK r26+ (`goggles-mods/build.sh`,
committed `goggles-mods/dist/` with SHA-256 list); PyInstaller single-file Windows build
(`packaging/`, `scripts/build_onefile.ps1`); Swift helper for macOS (`macos-native/`).
Runtime deps: `pyusb`, Google platform-tools `adb`, `ffmpeg` (bundled in the release),
opentrack (optional, UDP 4242). Tests: pytest with fakes (`tests/`), CI gates G1–G6 + links
(`.github/workflows/ci.yml`, `scripts/gates.py`); G7 build and G8 live goggles are manual.

**Flow (Windows).** `shramko_goggles_link.py` →
1. `winpnp.usb_nodes()` (SetupAPI) → `dji_devices()` groups `2CA3:0020` nodes per physical
   device and classifies them with `device_profiles.classify_usb(bus_name, layout)`
   **before any packet**; `pick_device()` chooses (Goggles 3 > unknown > refused).
2. `reach_service_mode()` (`shramko_goggles_link.py:643`): stock mode → `goggles_usb.Goggles.open()`
   (WinUSB / libusb0 variants / libusb1) on MI_04 → `detect()` (DUML identity) →
   `refuse_service_mode()` → `enable()` (DUML `0x64` ADB-enable, Goggles 3 only).
   Missing driver → elevated WinUSB bind (`winpnp.bind_winusb`) for zv902/unknown only.
3. `adb` finds `e3t_zv902`; `deploy_goggles3.py` sets SELinux permissive via `/dev/mem`
   (guarded), remounts `/vendor` rw, pushes/injects the natartos receiver (checksummed),
   remounts ro, starts the bridge, `adb forward tcp:42420`.
4. `eyepiece-pc/eyepiece_pc.py`: desktop capture → H.264 (NVENC/AMF/QSV/x264; strict
   constraints) → Eyepiece protocol over the forwarded TCP; POSE packets → opentrack.
5. Shutdown/recovery: `deadman.py`, watchdog on goggles, `--uninstall`, stock restore;
   root and injection end at goggles power-off, files persist until `--uninstall`.

**Error handling.** Typed exceptions (`NotConnected`, `NoDriver`, `NotGoggles3`, `UsbBusy`,
`UsbGone`, `Fatal`), waiting loops with user-facing hints, instance guard, health pause,
log under `%LOCALAPPDATA%\ShramkoGogglesLink\logs`.

**Conventions.** One registry for models (`device_profiles.py`, "contract 5"); each file has
one owner lane per train; device-safety rules 1–7 (`docs/wip/train-plan/00-common.md`);
agent-steering files maintainer-only; AGPL headers; ruff E9/F only; plain-language user texts.

**Model restrictions relevant to N3.** `zv300` → `refused`; `classify_usb` treats any
`n3` bus name and any RNDIS/storage layout without a Goggles 3 name as `not_zv902`;
experimental bridge path exists for `zv900/zv901` only (`--experimental-bridge`).

## 2. Feasibility (end of B001)

| Capability | Classification | Evidence / remaining uncertainty |
|---|---|---|
| N3 device detection | **Verified** | Live PnP classification `zv300/not_zv902` on Windows 11 (this fork); detect/refuse on macOS reported (issue #7, fw 0400). Firmware version still needs the DUML identity (active) or the owner's menu reading. |
| USB communication (DUML on MI_04) | **Likely feasible** | Identity replies with valid CRC on 0500 (WinUSB, Windows) and 0600 (libusb, Linux) — Reported. At B001 discovery MI_04 had no driver (Code 28); since the owner installed DJI Assistant 2 (B001-A) the DJI `libusb0_device` driver is bound and is the transport the app is *designed* to support (B002 §3; not exercised with this device — Hypothesis). Traffic observed only from DJI Assistant so far. |
| PC screen mirroring / video to N3 — stock firmware | **Potentially blocked** | No stock input path found in 0600/0900/1000 offline analysis; simulator disabled/stubbed; DJI FAQ: no simulator input. Not proven impossible. |
| PC screen mirroring / video to N3 — temporary-root route | **Unknown** | Single unverified third-party claim (E420Z) on fw 0900 only — the owner's N3 reports 0900 (B001-A); root via a stock-service command injection; writes `/vendor`; documented USB-loss and display-takeover risks; offsets invalid for 0600; 1100+ payload encrypted. Requires explicit owner approval and a separate risk review before any device step. |
| Head tracking | **Unknown** | Depends entirely on a goggles-side receiver exposing IMU pose. DJI documents N3 motion control only with the RC Motion 3; no goggles-IMU path found in official software (B001-A). Upstream defers it for N3. |
| Windows compatibility | **Likely feasible** (enumeration **Verified**) | In-box RNDIS + USBSTOR bind; vendor interfaces now carry DJI's `libusb0_device` (from DJI Assistant); no WinUSB needed (B002). |
| Cross-platform (macOS/Linux) | **Likely feasible** for detection | Reported detect on macOS (0400) and Linux (0600); video path unknown as above. |

No capability is **Confirmed unsupported**.

## 3. Proposed approach (Proposal — no implementation authorized in B001)

Principles: reuse upstream modules; keep every N3 code path behind the registry; change
nothing on the Goggles 3 path; fail closed; smallest upstream diff; match the maintainer's
lane/intake process.

**Layer 0 — keep the refusal (now).** `zv300` stays `refused` until a video path is proven
on real N3 hardware with an owner-approved procedure. No product change is useful before that.

**Layer 1 — research tooling outside the product (fork-local, B002+).** Read-only diagnostics
under `docs/n3/tools/` (not shipped): descriptor/PnP inventory (done), optional passive
USBPcap capture analysis, and — only if approved — a single bounded DUML identity reader that
mirrors upstream's allowed `00/ff` request, to read the firmware version. Upstream explicitly
does not want probe scripts in the product.

**Layer 2 — route decision gate (owner + reviewer).** Choose between:
- *A. Stock route*: continue offline firmware analysis for a PC-facing source operation
  (no device risk; uncertain outcome).
- *B. Temporary-access route*: firmware-matched access + minimal receiver, with the five
  conditions of [N3_ROOT_RISKS.md](../research/n3/N3_ROOT_RISKS.md#what-a-future-approval-would-need-to-cover)
  (fail-closed build/hash gate, full write list and rollback, no `/system`/boot/verity,
  no `/dev/mem` SELinux patch, timeouts + restricted listeners + recovery procedure).

**Layer 3 — product integration once a path is proven (upstream PR).**
- `orchestrator/device_profiles.py`: change the `zv300` profile from `refused` to a new
  `path` value (e.g. `'n3'`) gated by an experimental flag and an exact firmware allow-list,
  mirroring how `zv900/zv901` use `--experimental-bridge`. Unknown N3 firmware stays refused.
- New `orchestrator/deploy_n3.py` (or `n3_stock.py` for route A) with the N3-specific
  access, install/cleanup and verification — isolated from `deploy_goggles3.py`.
- `shramko_goggles_link.py`: dispatch by `profile.path` (planned upstream as lane
  `t4-b-registry-ui`); the Goggles 3 branch untouched.
- `eyepiece-pc/`: reuse unchanged if the N3 receiver speaks the Eyepiece protocol; add an
  N3 encoder profile only if N3 decoder limits differ (measured, not assumed).
- Tests: registry/dispatch tests with fakes; fake-ADB/fake-USB scenarios for N3 install,
  failure and cleanup; existing Goggles 3 tests must stay green.
- Research docs for upstream go to `docs/research/n3/`, not `docs/n3/`.

Avoided on purpose: a generic "device driver" abstraction layer, or refactoring
`deploy_goggles3.py`, before a second working path exists.
