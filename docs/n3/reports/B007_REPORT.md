# B007 report — upstream collaboration and N3 technical readiness

Date: 2026-12-03/04. Branch `feature/dji-n3-support`, baseline `8b0a76f` (B006). Technical lead: Claude
Code (Opus); agents: Sonnet. Status: **delivered, awaiting external technical review.**
- One owner-approved, write-nothing hardware session (§4).
- One owner-approved comment published in issue #7 during B007 (§2); the first (B006 reply) was published in B006. *(Corrected after the external review, B008.)*
- No PR opened; nothing merged.
- DJI not contacted.

## 1. Summary

- **Maintainer-requested evidence delivered.** Upstream 1.4.0 (from source, tag verified) was started
  against our N3 (0900).
  - It **refused** the N3 as designed.
  - A passive capture proves that **nothing reached the vendor interfaces MI_03–07**, and there was no
    configuration change.
  - The PnP state was unchanged, and the owner confirmed the menu was normal.
  - The redacted result is published in #7.
- **Stock path effectively closed.** @alkeridrorto-ops published the raw 0900
  `dji_media_service.json`. Every external, network and USB video input is disabled: `simulator`,
  `virtual_liveview`, `uvc_only`, `hdmi_dp_in`, `wifi_*`, `dmp`, `vst`.
  - With the `remote_playback` analysis, no stock (no-root) PC video input exists on 0900 (Reported,
    independent; D-040 proposed).
- **The only known, reported working software route to live N3 video** (not necessarily the only possible one; corrected after the external review) is privileged access (E420Z's root receiver,
  category c). It is excluded by our rules. The key decision for B008 is therefore a **policy** decision
  for the owner and the architect (§9).
- **PR branches:** compatible with current `upstream/main` (`38d8ede`) and green under the hardened
  guard. Not submitted: Andrii has not yet answered, and DCO/per-PR approval is pending (§5).
- **Guard hardened:**
  - `WinUsbLink.open` (class level), the pyusb backends and the hub-descriptor tool are now stubbed;
  - the guard refuses to run that tool as a script;
  - independently reviewed (safe with notes), with the remaining limits documented (§6).
- **Collaboration policy** recorded permanently (D-039).
- **Device-change inventory template** written
  ([DEVICE_CHANGE_INVENTORY_TEMPLATE.md](../DEVICE_CHANGE_INVENTORY_TEMPLATE.md)).

## 2. Upstream collaboration (§4)

| Time (UTC) | Where | Who | What | Our action |
|---|---|---|---|---|
| 12-03 22:37 | #7 | us | Verified N3 results, PR offer, coordinated-check offer, file question (B006) | — |
| 12-03 22:53 | #7 | @alkeridrorto-ops | Raw 0900 `dji_media_service.json` and media/OMX/USB/Wi-Fi config check: all external inputs disabled; `usb_bulk_raw` is a FunctionFS initialiser; ftpd disabled | Integrated (MEDIA_ARCHITECTURE B007 update, V9, D-040); thanked in our reply |
| 12-04 00:20 | #7 | us (owner-approved) | The 1.4.0 data point (§4) | **Published:** <https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7395157838> (verified identical to the approved text) |
| — | #10 | — | No new comments since 2026-12-03 22:05 UTC (checked several times) | — |
| — | #7 | Andrii, E420Z, Zethrus | No reply yet | Not waiting: B007 continued |

**Other developments (read-only via `gh`):**
- E420Z's repo has no commits since `1bc71d6` (2026-11-28).
- A new issue there reports that the root shell does not bind on firmware **1300**. LAP87's matrix (#70)
  reports payload encryption from **1100**.
- Both strengthen the standing advice not to update our N3 beyond 0900. That advice is not a commitment
  to keep it there.
- Upstream merged venglov's N3 guard for `mac/debug_usb.py` (#100/#106) through an intake branch with
  adversary tests. This is the review path our PRs would also take.

## 3. Collaboration without duplication (§8)

| Opportunity | Status |
|---|---|
| The maintainer's question on device changes (E420Z, plisek98) | Template ready (§7); not yet posted. It can be offered in a later, owner-approved comment |
| Fail-closed firmware gate for N3 candidates | Our read-only identification (Stage 1/2) is available as a design. Not implemented upstream without a request |
| Verification method | `n3diag.upstream_check` (capture-verified, non-elevated program run, interface-aware verdict) is reusable for checking any candidate's "sends nothing" claim |
| E420Z's receiver | Not run, reproduced or deployed (D-034). No duplication |

## 4. Maintainer-requested hardware evidence (§6)

**Preparation:**
- **Source:** tag `v1.4.0`. Tag object `9ff5078` → commit `79be78b`, identical to GitHub's refs, tagged
  by Andrii Shramko on 2026-12-03 20:52 UTC. The tag is **not** GPG-signed. Run from source, not the
  installer.
- **Independent review of the refusal path** (agent B007-R): **yes with conditions.**
  - The N3 is refused in `Goggles.open()` on PnP data alone, before any USB library or DUML code is
    reached. This holds with DJI's `libusb0_device` bound.
  - Conditions:
    1. a selfcheck pre-flight must show "DJI Goggles N3";
    2. no `--goggles`, and `SHRAMKO_GOGGLES` unset;
    3. no adb server, because the program would otherwise start one;
    4. a non-elevated run;
    5. redaction.
  - All conditions were met. adb was replaced by a fork-local stub
    (`docs/n3/tools/n3diag/adbstub/adb.cmd`): `version` ok, `devices` empty, everything else refused.
- **Tooling:** `docs/n3/tools/n3diag/upstream_check.py`.
  - The owner starts the passive capture in an elevated PowerShell (D-020).
  - The lead runs the program **non-elevated**, so it can change no driver without a UAC prompt.
  - It takes PnP snapshots before and after, redacts logs, and gives a verdict per interface. Windows'
    own RNDIS and mass-storage traffic is expected and is told apart.
  - Six unit tests.
- **Owner protocol:**
  - battery confirmed ≥30 %, and explicit authorization;
  - Norwegian step-by-step instructions, with the UAC prompt announced;
  - a confirmation after each physical step: connect, start the capture, check the menu.

**Result** (Verified; [evidence/b007-upstream140-n3-summary.json](../evidence/b007-upstream140-n3-summary.json),
HARDWARE.md §10):

| Run | Program output | Capture verdict | PnP |
|---|---|---|---|
| `--selfcheck` | `-> DJI Goggles N3`; `USB link: … is not a Goggles 3` (FAIL only for FFmpeg) | nothing to MI_03–07 | unchanged |
| normal start `--no-update-check` | "DJI Goggles N3 found on USB … leaves it as it is"; exit 1 after 0.4 s | nothing to MI_03–07 | unchanged |

- The run windows contained only Windows' own RNDIS (iface 0/1) and mass-storage (EP 0x02/0x83) traffic,
  in the same pattern as outside the windows.
- The SET_CONFIGURATION and GET_DESCRIPTOR records at capture start are USBPcap's injected descriptors:
  one timestamp, 28 s before the first run.
- No USBPcapCMD process remained afterwards.
- The serial number (15 characters) and the user name appear 0 times in the redacted outputs.
- **Side finding:** 1.4.0 prints `Goggles_N3 ` with a trailing space. This is real-world evidence for
  PR 1.

## 5. Pull-request readiness (§5)

| Branch | On origin | Locally verified on | Files | Content check | Gates (hardened guard) |
|---|---|---|---|---|---|
| `n3/upstream-name-normalization` | `d6ef33b` (on `2c59118`) | `af71dc4` = rebased onto `38d8ede` | `orchestrator/winpnp.py`, `tests/test_device_profiles.py` | No governance docs, captures, serials or proprietary material | see §10 |
| `n3/upstream-manifest-parsing` | `83d3245` (on `2c59118`) | `6acae9c` = rebased onto `38d8ede` | `orchestrator/duml.py`, `tests/test_duml_manifest.py` | same | see §10 |

- The four upstream commits after `2c59118` touch only README and one unrelated test. `merge-tree` is
  clean.
- The final rebase is made at submission time.
- **Not submitted.** The work order requires Andrii's response first. **Explicit DCO certification by
  the owner and separate approval of each PR are still needed.** Earlier approvals do not count.

## 6. Guard hardening (§7)

**Changes** (`docs/n3/tools/hwguard.py`):
- class-level stub of `goggles_usb.WinUsbLink.open`: upstream's only real-class test overrides it on the
  instance;
- stubs of `usb.backend.libusb0/libusb1/openusb.get_backend`;
- a stub of `win_usb_descriptors.dump`;
- `hwguard.py <script>` now refuses `win_usb_descriptors.py`;
- an updated limitations list.

**Checks:**
- Upstream `tests/test_libusb0_device.py`: 18/18 under the new guard.
- Negative check: all 10 entry points raise, including `WinUsbLink(<literal device path>).open()`, which
  closes B006 residual R1. 0 DJI nodes visible.
- **Independent review (B007-G): safe with notes.**
  - No over-blocking: every stub raises and records a hit, and the run exits with 3.
  - Notes adopted: the docstring limits, and the refusal of the descriptor tool as a script.

**Remaining limitations (documented in the guard):**
- child Python processes;
- direct `CreateFileW`/`DeviceIoControl` on device paths outside `WinUsbLink.open` (no such caller in
  upstream at review time);
- private pyusb internals, and names captured before `install()`;
- the descriptor tool's other functions;
- modules loaded by path.

## 7. Device-change inventory template (§8)

[DEVICE_CHANGE_INVENTORY_TEMPLATE.md](../DEVICE_CHANGE_INVENTORY_TEMPLATE.md) covers:
- identification;
- licensing and provenance;
- access method and the fail-closed firmware gate;
- persistent changes, per path, with hashes, survival across power cycles and updates, and removal;
- runtime changes;
- network exposure;
- firmware compatibility;
- rollback verification;
- failure recovery;
- remaining security risks;
- a reviewer summary using categories a/b/c.

Every answer carries an evidence level (measured, documented or unknown). The template endorses nothing
and commits nobody.

## 8. Firmware evidence (§9)

- We hold no 0900 files, so no first-hand offline analysis was possible.
- The independent raw-config report (§2) answers the main question. `secondary_liveview_pipe.json`,
  `products.json` and the `2ca3:1020` field stay open, but they are now of minor importance.
- No archive was downloaded, and no searches were repeated.

## 8a. Hardware architecture (owner's supplementary tasks)

Details: [HARDWARE_ARCHITECTURE.md](../HARDWARE_ARCHITECTURE.md). Agents B007-H (base) and B007-H2
(supplement), with independent review B007-HR. Public sources only; no image could be read (the FCC
internal photos returned HTTP 403 on every route).

**What the evidence shows:**
- **E3T is a DJI platform/board-family codename, not a single chip.** Upstream's identity table maps
  `E3T ZV900` to Goggles 2, `E3T ZV901` to Integra and `E3T ZV902` to Goggles 3; our N3 answers
  `E3T ZV300` (Verified for the strings). The teardown's "E3TPB" marking is a board or revision label.
- **Not identified for the N3:**
  - SoC vendor and cores, RAM and flash, the USB controller IP, any display bridge;
  - IE2000 (caption only);
  - two "E3T"/"S2" captions sit on photos with 2021 dates and may not show an N3.
  - Goggles 3 data (Unisoc, 4× Cortex-A55, Pixelworks Iris6, ~8 GB eMMC, NV12/ARGB planes,
    `dji_display` HAL) comes from one third-party engineering unit and is **not transferred** to the N3.
- **Decode, display and USB are adequate for 1080p60:**
  - VC8000D (firmware OMX), a 1080p 60 Hz panel, USB 2.0 HS RNDIS;
  - 10–60 Mbit/s uses about 3–20 % of a practical HS pipe;
  - this agrees with E420Z's reported 1080p60 on 0900.
- **Compatibility barrier (primary question; Hypothesis, medium, after independent review):**
  - no physical or processor limit was found;
  - the barrier is **disabled stock functionality** together with **access restrictions**;
  - display-stack differences are a secondary engineering cost.
  - The strongest datum: Goggles 2 and Integra (same `E3T` identity prefix; silicon not established)
    ship a stock PC input (*DJI Virtual Flight*, vendor USB protocol, no root), while N3 0900 ships
    `simulator` and `virtual_liveview` disabled and the simulator library as a stub.
  - This makes a product decision plausible. It does not prove that the N3 hardware could run that
    path.
- **Reuse:** upstream's PC sender (`eyepiece-pc`, `ep_protocol.py`) is reusable in principle.
  - The Goggles 3 receiver is bound to the G3 HAL (`libduml_hal`, `/dev/vdec0`, `/dev/dji_display`)
    and is not reusable as-is.
  - Whether the N3 ships those libraries is **Unknown**.
- **Cheapest next facts:**
  - the owner can open the FCC internal photos in a normal browser and read the chip markings;
  - a read-only listing of an N3 system image would settle the HAL question.

## 9. Strategic assessment and recommended B008 scope

**What the evidence now says:**
1. **Stock 0900 has no PC video input.** Config flags disable all external, network and USB inputs.
   `remote_playback` is the aircraft link, and the simulator is a stub (Reported, independent;
   consistent with all of B002–B007).
2. **Live PC video into the N3 is technically possible:** E420Z reports 1080p60 on 0900 through their
   own receiver feeding DJI's decoder and renderer. It requires privileged access through an
   undisclosed vulnerability, leaves persistent artefacts, and is reported broken on 1300.
3. **Upstream will accept device-changing N3 code** only after a full device-safety review and checks
   on real goggles across firmware versions (Andrii, #7).

**Consequence for the primary objective:**
- The only known, reported working route to software-based live video on the N3 uses privileged
  access. It is not established that this is the only possible route.
- That route is excluded by this project's rules (CLAUDE.md hardware safety; D-034).
- *Wording corrected after the external review (B008).*

**Recommendation for B008:**
- **Decision first (owner and architect):** does the project stay strictly non-invasive, or may it take
  part, under upstream's device-safety review, in evaluating a reversible privileged-access receiver
  path? Only the owner can change this policy, in writing.
- **If it stays non-invasive (default):**
  1. Submit the two PRs after Andrii's response, with DCO certification and per-PR approval.
  2. Offer the inventory template in #7 (owner-approved text).
  3. Keep a low-effort watch on #7/#10, without waiting on it.
  4. Mark the video objective **C for the stock path**, with reopening criteria: DJI enables an input in
     a firmware; or the policy decision changes.
- **If the policy changes:** B008 should be a **bounded, review-only** work order.
  - Fill the inventory for E420Z's path from their documents, with their cooperation.
  - Define the safety gates (fail-closed firmware gate, capture verification, rollback test) and a
    written test plan.
  - Get it reviewed independently and by the maintainer.
  - Nothing runs on the goggles until each step is separately approved. The rooted receiver must not be
    duplicated.

## 10. Tests

**Hardened guard, full guarded gates** (`gates_guarded.py --root/--label`, 2026-12-03/04):

| Checkout | G1/G2/G5/G6/LINKS | G3 | G4 | Other | Guard hits |
|---|---|---|---|---|---|
| name branch `af71dc4` (rebased onto `38d8ede`, ordinary clone) | PASS (G6 0 hard, 0 notice) | PASS | **1108 passed, 9 skipped** | — | 0 |
| manifest branch `6acae9c` (rebased onto `38d8ede`) | PASS | PASS | **1121 passed, 9 skipped** | — | 0 |
| dev branch `feature/dji-n3-support` | PASS except LINKS: 1 missing link at 00:13 (PROJECT.md pointed to HARDWARE_ARCHITECTURE.md before it was written); re-run after writing: **PASS** | PASS | **702 passed, 1 skipped** | n3diag **64 passed** (incl. 6 new `upstream_check` tests) | 0 |

**Other checks:**
- Upstream `tests/test_libusb0_device.py`: 18/18 under the hardened guard (pure upstream clone).
- Negative check: 10/10 entry points blocked, 0 DJI nodes visible.
- `hwguard.py win_usb_descriptors.py` is refused.
- ruff clean on `docs/n3/tools`; G6 and LINKS re-run after the last edits.

**Hardware run:** §4 (capture verdict "NOTHING sent to the vendor interfaces MI_03..07 and no
configuration change").

## 11. Agents, reviews, disagreements

| Agent (Sonnet) | Task | Result | Disposition |
|---|---|---|---|
| `n3-qa-safety` (R) | v1.4.0 N3 refusal path, static | Yes with conditions (adb server; selfcheck pre-flight; no `--goggles`; redaction) | All conditions met. adb stub instead of platform-tools |
| `n3-qa-safety` (G) | hwguard hardening review | Safe with notes (M1 descriptor tool as script, M2 limits list) | Both adopted |
| `n3-firmware-research` (H) | N3 hardware architecture, base pass | Thin public silicon data; no hardware limit to 1080p60 PC streaming | Written by the lead after spot checks (§1–12) |
| `n3-firmware-research` (H2) | Supplement: Goggles 3 (ggurov repo), inventory, compatibility barrier | E3T = platform family; barrier = disabled functionality + access; G3 receiver HAL-bound | Adopted; the lead added the Virtual Flight evidence from upstream's `docs/ARCHITECTURE.md` |
| `n3-qa-safety` (HR) | Independent review of HARDWARE_ARCHITECTURE.md | Accept after fixes: overreach on "same E3T family" (silicon not established), G3 values used as N3 evidence, a G3 `/dev/vdec0` label, the §2.5 "application processor", an unsourced "LCD"; alternative explanations missing (product decision, different SoC/SKU, secure-boot posture) | All must-fix and should-fix items applied: verdict lowered to Hypothesis, medium; §16 row 5 Primary barrier (M); alternatives added; the image-listing suggestion marked as needing an owner decision |

- **Remote sessions:** not used. The test needed this PC's hardware, capture and guard, and the rest was
  small and local.
- **Disagreements:** none.

## 12. Acceptance checklist

| WO § | Requirement | Status |
|---|---|---|
| 1–2 | B006 review recorded; governance kept | Done (R-011, TEAM_TASKS B007, DEVELOPMENT_LOG) |
| 3 | Collaboration policy in governing documents and agent instructions | Done (D-039; CLAUDE.md, TEAM.md, all `n3-*` agents) |
| 4 | Monitor #7/#10; responses prepared, approved, published via `gh`, URL reported | Done (§2); one comment published, nothing unapproved |
| 5 | Branches compatible with upstream, content checked, guards intact; wait for Andrii; DCO and per-PR approval | Done up to submission; **pending** Andrii and the owner |
| 6 | Version and source verified; refusal path reviewed; owner protocol; capture verified; redacted; prepared and published after approval | Done (§4) |
| 7 | Guard hardening, independent review, regression gates, limits documented | Done (§6, §10) |
| 8 | Inventory template; no execution or duplication; no commitments | Done (§7) |
| 9 | Bounded firmware analysis if files arrive | No files; the raw-config report was integrated (§8) |
| 10–11 | Priorities; deliverables; commit and push; no merge; stop | Done with this commit |
