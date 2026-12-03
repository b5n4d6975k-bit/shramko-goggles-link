# Testing and diagnostics strategy (design; nothing active implemented in B001)

Goal: let Claude Code run tests, collect results, analyse failures and iterate on N3 work
with the physical goggles attached, without ever sending an unapproved command.

## 1. Test tiers

| Tier | What | Needs goggles | Who runs | Status |
|---|---|---|---|---|
| T0 Offline unit | pytest with fakes (`tests/`), upstream gates G1–G6, LINKS; n3diag tests | No | Claude, CI | **B002: all gates pass** via `gates_guarded.py` (G4 702 passed / 1 skipped, 0 guard hits); n3diag 26 tests pass |
| T1 Passive inventory | PnP/SetupAPI, descriptor dump via hub IOCTL, NDIS/disk state, event log | Yes (connected) | Claude | **Done in B001** ([tools/win_usb_descriptors.py](tools/win_usb_descriptors.py)) |
| T2 Passive capture | USBPcap capture restricted to the N3 (`--devices <addr>`); tshark + `duml_capture_summary.py` offline | Yes | Claude | **Done in B001-A** (S0, S2, S3) |
| T3 Bounded active probe | Single owner-approved request with deadline, one attempt, before/after state check, capture | Yes | Lead after per-action approval | **B003 Stage 1 done** (`00/01`; attempt 1 aborted safely, attempt 2 PASS). **Stage 2 prepared in B004** (14 × `00/4f`, chunk validation, dry run OK, two reviews GO-with-fixes applied); runs only after owner approval |
| T4 Functional | Video/picture tests with visual confirmation | Yes | Claude + owner eyes | Not authorized; no path exists |
| T5 Regression | Goggles 3 gates + live G8 | Goggles 3 | Upstream maintainer | No Goggles 3 in this fork |

## 2. Harness design (Proposal)

- **Single runner** — implemented as a skeleton in B002: `docs/n3/tools/n3diag/` (fork-local; mock transport only) with sub-commands
  `inventory`, `descriptors`, `capture-summary`, and later approved `probe <name>`.
  Each run writes one JSON record to `work/n3/runs/<utc>-<cmd>.json`: tool version, git
  commit, host, device fingerprint (descriptor SHA-256, bus name without serial, port path),
  driver state per interface, every request sent (bytes), every reply, timings, errors,
  and a pre/post state diff. Redaction happens in the writer, not by hand.
- **Device-state verification** before and after every T3+ step: same descriptor hash,
  same interface/driver set, no new problem codes, RNDIS still up, no re-enumeration
  (Kernel-PnP event count unchanged). A mismatch stops the session and prints the
  recovery note (power-cycle, check normal UI).
- **Allow-list, not deny-list.** Active probes are data (`probes.json`: name, interface,
  exact bytes, expected reply pattern, timeout, max attempts, approval reference). The runner
  refuses anything not in that file and refuses if the device fingerprint or firmware does
  not match the approval.
- **Timeouts everywhere**: per transfer (≤3 s), per session; no retries unless the approval
  says so.
- **One live session at a time**: reuse upstream's lock convention (`00-common.md` rule 7),
  adapted to a local path.
- **Fakes first**: every probe gets a fake-USB unit test (pattern: `tests/fake_*`,
  `scripts/simulate_waiting.py`) replaying recorded replies, before it touches hardware.
- **Manual visual confirmation**: when a step needs the owner's eyes, the runner prints one
  explicit question, waits for a typed answer, and stores it in the run record.
- **Regression**: the N3 suite runs together with upstream gates; any change to shared files
  (`device_profiles.py`, `goggles_usb.py`, `winpnp.py`, launcher) must keep all Goggles 3
  tests green and add tests proving zv902 behaviour is unchanged.

## 3. Local tools (state after B002; B001 gaps listed for history)

**Now available:** `.venv` (Python 3.14.2; pytest 8.3.5, ruff 0.17.6, pyusb 1.2.1), FFmpeg 9.1
(`work/tools/`, via `SHRAMKO_FFMPEG`), Wireshark/tshark 5.0.0 + USBPcap 1.5.4.0 (owner-installed).
*At B001 time* these were missing: `pytest`, `pyusb`, `ruff` (gates); `ffmpeg` (G2 sender self-test,
later video tests); USBPcap + Wireshark/tshark (passive capture). Still missing: Android platform-tools
`adb` (only if a route ever exposes ADB); Android NDK r26+ and bash (only for receiver
builds). Installation needs owner approval; a project-local virtual environment
(`.venv/`, already git-ignored) is the least invasive option for the Python packages.
