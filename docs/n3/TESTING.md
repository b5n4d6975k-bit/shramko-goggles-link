# Testing and diagnostics strategy (design; nothing active implemented in B001)

Goal: let Claude Code run tests, collect results, analyse failures and iterate on N3 work
with the physical goggles attached, without ever sending an unapproved command.

## 1. Test tiers

| Tier | What | Needs goggles | Who runs | Status |
|---|---|---|---|---|
| T0 Offline unit | pytest with fakes (`tests/`), upstream gates G1, G3–G6, LINKS | No | Claude, CI | G1 run in B001; G3/G4/G5 need `pytest`/`pyusb`/`ruff` installed (approval) |
| T1 Passive inventory | PnP/SetupAPI, descriptor dump via hub IOCTL, NDIS/disk state, event log | Yes (connected) | Claude | **Done in B001** ([tools/win_usb_descriptors.py](tools/win_usb_descriptors.py)) |
| T2 Passive capture | USBPcap/Wireshark capture of enumeration and of whatever the OS does; no traffic of ours | Yes | Claude (tool install approval) | Not available: USBPcap/tshark not installed |
| T3 Bounded active probe | Single owner-approved request (e.g. DUML identity `00/ff`) with deadline, one attempt, before/after state check | Yes | Claude after per-action approval | Not authorized |
| T4 Functional | Video/picture tests with visual confirmation | Yes | Claude + owner eyes | Not authorized; no path exists |
| T5 Regression | Goggles 3 gates + live G8 | Goggles 3 | Upstream maintainer | No Goggles 3 in this fork |

## 2. Harness design (Proposal)

- **Single runner** `docs/n3/tools/n3diag.py` (fork-local) with sub-commands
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

## 3. Local tool gaps (see report §4)

Missing and relevant: `pytest`, `pyusb`, `ruff` (gates); `ffmpeg` (G2 sender self-test,
later video tests); USBPcap + Wireshark/tshark (passive capture); Android platform-tools
`adb` (only if a route ever exposes ADB); Android NDK r26+ and bash (only for receiver
builds). Installation needs owner approval; a project-local virtual environment
(`.venv/`, already git-ignored) is the least invasive option for the Python packages.
