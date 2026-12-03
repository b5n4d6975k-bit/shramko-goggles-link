# B005 report — firmware media architecture and upstream contribution preparation

Date: 2026-12-03. Branch `feature/dji-n3-support`, baseline `dc47b07` (B004). Technical lead: Claude
Code (Opus); agents: Sonnet. Status: **delivered, awaiting technical review.**
- No hardware used; the goggles stayed off and charging.
- No firmware downloaded; nothing published or sent upstream.
- No production change on the development branch. Two isolated upstream branches were prepared and
  pushed to origin (the fork) only; nothing upstream, no PR.

## 1. Summary

- **Firmware 0900 acquisition: blocked, not by approval but by availability.**
  - DJI does not publish the file.
  - The third-party mirror upstream used is no longer findable.
  - No alternative source exists.
  - The extraction toolchain is reviewed and ready but unused.
  - The B005-D challenge found that upstream had already read the most important file
    (`latency_first_lvpipe.json`). The remaining gap is three small files and one code reference.
- **Media architecture consolidated** ([MEDIA_ARCHITECTURE_0900.md](../MEDIA_ARCHITECTURE_0900.md)):
  every component is classified, with corrected evidence labels.
- **Video feasibility** ([VIDEO_FEASIBILITY.md](../VIDEO_FEASIBILITY.md)): no credible legitimate
  real-time path on stock 0900.
  - V1 simulator: stub.
  - V2 network player: no trigger.
  - V3 DLNA: disabled.
  - V9 `remote_playback`: unknown, low prior.
  - Exhibit / SD card: not real time.
  - V8 rooted receiver: excluded.
- **Upstream branches prepared:** device-name normalisation, and manifest parsing (verified against
  real N3 replies).
- **Contact drafts updated:** to the maintainer (narrowed question), plus a short DJI support enquiry.
  Neither sent.
- **Decision gate (§7):** change direction. Pursue the small upstream contributions and the two
  enquiries. **Suspend** video research and hardware work until a defined trigger occurs.

## 2. Firmware 0900 acquisition (§3)

| Step | Result |
|---|---|
| Expected file | `V01.00.0900_zv300_dji_system.bin`, 222,156,800 B, SHA-256 `21e35292…59e0` |
| DJI-official source | None: the N3 download pages list release notes and manuals only. Firmware is delivered in-app, and old versions are reportedly withdrawn |
| Upstream's source | Third-party page on aerotab.ru (download host `dji.storage.yandexcloud.net`); upstream removed the exact URL; not indexed; not found |
| Other mirrors/trackers | dji-firmwares.pages.dev: release notes only. GitHub `dji_system.bin` archives: other products. No `zv300` 0900 file |
| Hash vs signature | A SHA-256 match would only prove identity with upstream's copy. DJI signatures cannot be authenticated (no keys); the payloads are plaintext IMaH |
| Toolchain review (B005-S, read, not run) | Python `tarfile` (`filter='data'`) → IMaH payload slice (`dji_imah_fwsig.py -u` @ `962a13c`, GPL-3.0, stdlib + pycryptodome, no exec/network; or a bounded hand parser) → ZIP → streaming Brotli with a cap → `sdat2img` @ `0eec6c2` (MIT, stdlib) → `ext4==1.4.1` (MIT) read-only, selected paths only; all in git-ignored `work/n3/firmware/0900/` |
| Owner approval | Not requested: there is nothing concrete to download. Recorded as a decision the owner may take if a source appears |

## 3. Media architecture (§4)

Agents A–C could not analyse actual 0900 files (no material), so the lead consolidated the existing
evidence instead of repeating B004 research. The challenge agent D reviewed it.

**Corrections adopted from D:**
- Upstream already read and described `latency_first_lvpipe.json` (WL input `wlvdec`,
  `extra_blending` sink, declared USB `2ca3:1020` interface 3).
- Several "Confirmed" labels were downgraded to Reported or Hypothesis.
- "No player listener" became "not observed".
- V9 is no longer called "probably real-time".
- Unsupported numbers were removed or recalculated: V1 overhead ≈ 4.6 % calculated.

**Rejected from D (with evidence):** "negotiated USB speed never shown". The B001 hub query recorded
speed code 2 = High Speed 480 Mbit/s for this N3 (`docs/n3/evidence/b001-usb-descriptors-win.json`).

**Classification:**

| Class | Components |
|---|---|
| Confirmed first-hand | USB composition; DUML read-only identity and manifest; no media or orientation data on the PC link in normal operation |
| Reported, present and enabled | live view, local playback, `remote_playback` (config) |
| Present but disabled (config, Reported) | DLNA renderer, Wi-Fi cast/sink/liveview, UVC-only |
| Incomplete | simulator work mode (stub, byte-identical 0600–1000) |
| Unsupported access | any goggles-side receiver (needs an exploit) |
| Hypothesis | `remote_playback` purpose; player reachability on 0900; mobile OTG direction; Exhibit as a near-live source |

## 4. Video feasibility (§5)

See [VIDEO_FEASIBILITY.md](../VIDEO_FEASIBILITY.md).

- **Display/decoder envelope:** ≤1080p60 (DJI spec plus upstream config parse); the N3 decoder's input
  constraints are unknown.
- **Paths:** none is credible and legitimate in real time.
  - V2/V3 would also bring player-style buffering (seconds; Hypothesis), unlike the Goggles 3 Eyepiece
    path.
  - SD-card / Exhibit playback is explicitly **not** treated as real-time FPV.

## 5. Upstream contribution branches (§6)

| Branch | Base | Commit | Change | Tests | Lead verification |
|---|---|---|---|---|---|
| `n3/upstream-name-normalization` | `upstream/main` `ae539e7` | `3c4cbd1` | `winpnp.short_name()`; `_chosen`, `goggles_name`, `usb_label` and `known_goggles` strip the space before `-`; N3 still refused | 1 new test in `tests/test_device_profiles.py`; full suite 699 passed / 4 skipped / 1 failed in the worktree (same `.claude/` path artifact) | Re-ran the touched test files under the fixed guard in the worktree: 35 passed, 0 guard hits; diff read (2 files, +30/−4) |
| `n3/upstream-manifest-parsing` | `upstream/main` `ae539e7` | `55a403c` | `duml.reassemble_payload()` (drops DUML and validated 00/4f chunk headers); `parse_version()` uses it first; `version=` fallback only after `<dji`; `reassemble()`/`parse_identity()` unchanged | 7 new synthetic tests; full suite 705 passed / 4 skipped / 1 failed in the worktree | Branch parser on the **real** N3 manifest replies (S2, S3) → `('zv300', '01.00.0900')`; `parse_identity` unchanged. The 1 failure is `test_scan_injection` flagging the worktree path segment `.claude/` (the same test passes in a normal checkout, G4) |

- **libusb0 product-string issue:** investigated separately, **not** changed. Evidence exists only for the
  N3 with DJI's `libusb0_device`; there is no Goggles 3 regression evidence. Raised as a question in the
  contact draft.
- Both branches keep the production N3 guard (`zv300` refused). Both are pushed to **origin (the fork)**
  only (D-029); nothing was pushed upstream and no PR was opened.
- Side finding: `hwguard.py` hard-coded its repository root, so guarded runs in another worktree tested
  the main checkout. It now guards the current repo root (or `HWGUARD_ROOT`).

## 6. Upstream communication (§7)

[UPSTREAM_CONTACT_DRAFT.md](../UPSTREAM_CONTACT_DRAFT.md):
- Updated with Stage 1/2 results (14 matched replies, prefix unnecessary), firmware 01.00.0900 verified
  in two ways, the passive head-tracking result, the code findings and the research status.
- The numbering is fixed and the question narrowed to the three missing 0900 files plus the 1020 code
  reference.
- A short **DJI support enquiry** draft is added.

Both drafts wait for the owner's approval.

## 7. Strategic decision gate (§9)

1. **Is a legitimate stock-firmware live video pathway demonstrated?**
   **No.** It is also not refuted: the 0900 binaries were never traced first-hand.
2. **Is there sufficient evidence to justify further investigation?**
   **Only narrowly.** The remaining unknowns are specific and small:
   - `secondary_liveview_pipe.json`, `products.json` and the raw `dji_media_service.json`;
   - whether any 0900 code uses the `2ca3:1020`/interface-3 entry of the `remote_playback` pipeline;
   - the undecompiled `dji_media_server` media-event handlers (could one set a network source?).

   The prior for a PC input is low. This does **not** justify further open-ended research or hardware
   work.
3. **What specific evidence is still missing?**
   - The items in 2.
   - Any DJI statement of a PC/simulator input or developer mode for the N3.
   - Whether host-reachable mode requests (`dm368_start_live_streaming` → mode 4) are gated by the
     `supportable` flags (not to be tested by sending).
   - The N3 decoder's input constraints.
   - The 84 unresolved command-ledger rows.
   - Authenticated provenance of all third-party firmware data.
4. **Can the existing application architecture support the N3?**
   - **Identify-only: yes**, verified on one device and one firmware (USB/DUML via DJI's libusb0
     driver, manifest parsing).
   - **Video: no.** There is no receiver path. The sender side would fit only once a legitimate input
     and its decoder constraints exist (Assumption).
   - **Head tracking: no stock source.**
5. **What would be required from DJI or the upstream maintainer?**
   - **DJI:** a documented PC/simulator input (Virtual-Flight-like), a wired display mode, or a
     developer mode for the N3. DJI's FAQ currently says simulators are not supported.
   - **Maintainer / N3 researchers:**
     - the three small 0900 files, or notes on the `1020` reference;
     - review of the two small PRs (when approved);
     - a decision whether an identify-only N3 path is wanted in the product;
     - a check of the libusb0 product-string behaviour on Goggles 3.
6. **Continue, change direction or suspend?**
   **Change direction and suspend video research behind explicit re-open triggers.**
   - Continue with bounded deliverables:
     - (a) the two upstream PRs, after owner approval;
     - (b) send the maintainer message and the DJI enquiry, after owner approval;
     - (c) optionally, the identify-only N3 path proposal if the maintainer wants it.
   - Suspend video research, hardware sessions and the 222 MB third-party download until one of these
     **re-open triggers** occurs:
     - (T1) upstream or a researcher supplies the missing 0900 files or a `remote_playback` summary;
     - (T2) DJI documents or ships a PC/simulator/display input or a developer mode for the N3;
     - (T3) new N3 firmware (including 1100/1300 release notes) mentions PC, simulator or casting
       input;
     - (T4) the owner explicitly decides to acquire 0900 material from a source that becomes
       available.

## 8. Agents, findings, disagreements

| Agent (Sonnet unless noted) | Task | Result | Disposition |
|---|---|---|---|
| `n3-firmware-research` | B005-S source + tool review | No locatable source; toolchain reviewed at pinned commits; extraction plan | Adopted (§2) |
| web-fetch (inherited model) | Firmware tracker check | JS-only page; its data holds release notes, no download links | Adopted |
| `n3-windows-integration` (worktree) | U1 name normalisation | Branch `3c4cbd1`; 1 test; ran one pytest unguarded attempt, blocked by the permission classifier, rerun guarded | Verified by the lead (tests + diff) |
| `n3-windows-integration` (worktree) | U2 manifest parsing | Branch `55a403c`; 7 tests; one worktree-path test artifact | Verified by the lead on real data |
| `n3-qa-safety` | D architectural challenge | Stale "missing" claim corrected; labels downgraded; overstatements removed; triggers for suspension | Adopted, except one point rejected with evidence (USB speed) |

**Agents A–C were not run** on firmware files because no material could be obtained. Repeating B004's
evidence-based research without new material would violate §9 ("no open-ended cycle").

**Remote sessions not used:** the branch work needed this PC's guard and environment, and the firmware
work needed local material.

**Disagreements:** one, resolved by evidence (USB speed, §3).

## 9. Tests and quality

**Development branch** (`gates_guarded.py --base upstream/main`, 2026-12-03 evening; logs in
git-ignored `work/n3/gates/`):

| Gate | Result |
|---|---|
| G1, G2, G5, G6, LINKS | PASS (G6: 0 hard, 6 notice; 0 missing links) |
| G3 (guarded) | PASS, 0 guard hits |
| G4 (guarded) | PASS: 702 passed, 1 skipped; 0 guard hits |
| n3diag | First run: 57 passed, **1 failed**. `test_approval_record_mismatches_are_named[longer than 2 h]` used a fixed expiry (`2026-12-03T23:00Z`) that stopped being "more than 2 h ahead" once the real clock passed 21:00 UTC. It was a test defect, not an `auth.py` defect. The "expired" and "longer than 2 h" cases are now relative to the clock. Rerun under the guard: **58 passed**, 0 guard hits; ruff clean |

After the last document edits, G6 and LINKS were run again and pass.

**Upstream branches** (worktrees, guarded with the fixed `hwguard` root):

| Branch | Agent run | Lead check |
|---|---|---|
| `n3/upstream-name-normalization` `3c4cbd1` | 699 passed / 4 skipped / 1 failed (worktree path artifact in `test_scan_injection`) | Touched test files: 35 passed, 0 guard hits; diff 2 files +30/−4 |
| `n3/upstream-manifest-parsing` `55a403c` | 705 passed / 4 skipped / 1 failed (same artifact) | 21 passed; the branch parser on the real S2/S3 replies gives `('zv300', '01.00.0900')`; diff 2 files +86/−2 |

**Limits:**
- No live Goggles 3 is available, which is the standing risk for both branches.
- `test_scan_injection` fails in any checkout whose path contains `.claude/`. It passes in the normal
  checkout (G4). The upstream CI result for each branch is therefore expected to be clean, but is not
  yet shown.

## 10. Acceptance checklist

| WO § | Requirement | Status |
|---|---|---|
| 1–2 | B004 review recorded; TEAM_TASKS, DEVELOPMENT_LOG, REVIEW_LOG kept; Sonnet agents, Opus lead | Done (R-007, R-008; B005 rows) |
| 3 | 0900 archive: source, integrity, tool review, isolated plan; owner approval before download | **Incomplete:** no source exists to approve; toolchain reviewed, plan ready (§2) |
| 4 | Media agents A–C on 0900 files; D challenge | **Partial:** A–C not run (no material), lead consolidation instead; D done (§3, §8) |
| 5 | Video feasibility per path; SD/Exhibit not real time | Done ([VIDEO_FEASIBILITY.md](../VIDEO_FEASIBILITY.md)) |
| 6 | Two independent upstream branches with tests, guards kept; libusb0 issue separate, unchanged; no merge/PR | Done (§5; D-029) |
| 7 | UPSTREAM_CONTACT_DRAFT updated; owner approval before publishing | Done; not sent (§6) |
| 8 | No hardware | Done: goggles not touched |
| 9 | Decision gate, six answers | Done (§7) |
| 10 | Deliverables, commit, push, no merge, no PR, stop | Done with this commit; stopping for review |
