# B006 report — targeted evidence acquisition and upstream readiness

Date: 2026-12-03. Branch `feature/dji-n3-support`, baseline `95fe954` (B005). Technical lead: Claude
Code (Opus); agents: Sonnet. Status: **delivered, awaiting technical review.**
- No hardware used; the goggles stayed off.
- No firmware downloaded; nothing published or sent.
- DJI not contacted (D-032).
- No PR opened; nothing merged.

## 1. Summary

- **Firmware 0900:** no legitimate acquisition route was found
  ([FIRMWARE_ACQUISITION.md](../FIRMWARE_ACQUISITION.md)).
  - DJI Assistant has no download-only function; its N3 function only flashes.
  - Correction to B005: the third-party mirror page is locatable through upstream's git history, and it
    is live. It was not downloaded, by choice (D-033).
  - The four 0900 files we need are **not public**. Zethrus, who compared 0900 and 1000, holds them.
- **New external fact (discussion #10, 2026-12-03):** E420Z reports working PC video into an N3 on
  **0900**, with their root app (§4).
  - Real-time PC → N3 video is therefore **not** impossible.
  - It is reported to work through **unsupported access**: an exploit, with persistent, partly
    undocumented changes.
- **Upstream branches:** ready.
  - Re-applied onto upstream 1.4.0 with a DCO sign-off, and all independent-review findings fixed.
  - 13 new tests; full guarded gates green in ordinary isolated clones (§5).
  - The `test_scan_injection` failures of B005 are proven to be a worktree-path artefact.
- **Upstream invitation (issue #7, 21:59 UTC):** Andrii named our fork and branch. He asks for verified
  real-N3 results with firmware, or a PR, and confirms he has no N3 (§4.1, D-036).
  - The same thread holds an independent offline 0900 analysis by @alkeridrorto-ops: `remote_playback`
    exposes no external input.
- **Contact:** nothing of ours had been published before (checked ~22:15 UTC).
  - The owner installed and authenticated `gh` and approved the exact text of revision 4.
  - **Published in issue #7 at 22:37 UTC:** <https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7394473376>. The posted body was verified identical to the
    approved text.
  - The DJI enquiry was removed by owner decision (D-032).
- **Decision gate:** **B — specific external evidence pending** for video, now combined with an
  **active upstream contribution stream** (§8). We contribute verified N3 data, PRs and coordinated
  read-only checks instead of duplicating E420Z's or plisek98's work.

## 2. Firmware acquisition (§3–4)

| Route | Result |
|---|---|
| DJI Assistant 2 (local, read-only, agent F) | No cached firmware anywhere. Logs are encrypted. Firmware Update is the only N3 firmware function (it flashes). No download-only, save or rollback function in the app's strings or DJI's release notes. **No legitimate method.** |
| Official DJI pages | Release notes and manuals only. No N3 firmware files or rollback guidance |
| Upstream history (lead) | Commit `013810b` removed the aerotab mirror links (0600, 0900, 1000) and the DJI CDN links |
| aerotab pages (agent R, HTML only) | Live. Name, size and SHA-256 match the expected archive. Unofficial; no DJI signature validation |
| Zethrus fork, web, E420Z, plisek98 | Target files not public. Zethrus holds 0900 and 1000 extracts (Reported) |

**Recommended legitimate route:** ask Zethrus for the four small text files (in revision 3). The mirror
download stays an explicit owner decision (T4) and is not recommended.

## 3. Upstream coordination (§5)

- **Owner decisions in this session:**
  - Maintainer message (revision 2) approved, to be posted by the owner in #10.
  - DJI enquiry: "wait".
  - Then the permanent decision **D-032**: no contact with DJI. Recorded in CLAUDE.md, TEAM.md,
    DECISIONS.md and all `n3-*` agent roles. The DJI draft was deleted.
- **Discussion #10 check** (public REST API and page HTML, 2026-12-03 ~21:51 UTC):
  - 49 top-level comments; none from our account.
  - The newest replies in every thread are visible, and none is ours.
  - **Our message is not published.**
- **Revision 3 of the maintainer message**
  ([UPSTREAM_CONTACT_DRAFT.md](../UPSTREAM_CONTACT_DRAFT.md)):
  - acknowledges E420Z's result and positions our work as the read-only, no-root lane;
  - offers concrete non-duplicating help (§7);
  - asks @Zethrus directly for the 0900 files;
  - drops LAP87 (not found in any reachable source).
  - **Not posted:** the owner was asked, and no answer has come yet.

## 4. Discussion #10, December 3, compared with our research

**What was said (Verified, public):**
- E420Z (02:24 UTC) invited the community to use their N3 root app repository. They reported "low
  latency video from pc into goggles N3 on firmware version 0900", with a demo video.
- The maintainer (03:43 UTC) welcomed it and asked for three things:
  1. a licence (the project is AGPL-3.0);
  2. what the app changes on the goggles: files written, what survives a power cycle, how to undo it;
  3. notes as a PR into `docs/research/n3/`, read as data and never run as binaries.
- The maintainer has no N3, treats N3 as community work, and promises no support.
- plisek98 (07:13 UTC) said their fork builds on E420Z's code.
- No E420Z reply was visible at the time of the check.

**Independent review of E420Z's repo (agent B006-E, read-only, HEAD `1bc71d6`):**

| Aspect | Finding | Label |
|---|---|---|
| Licence | MIT ("N3 ROOT contributors"), AGPL-3.0 for natartos-derived files; the per-file boundary is incomplete; some prebuilt `.so` files have no source in the tree | Verified (their tree) |
| Access | Command injection (CWE-78) in a stock root service, after a Zadig/libusb0 driver swap; the README calls it an RCE; tested on 0900 only | Verified (their docs) |
| Changes | Described as "session-only", but files remain in `/data/dji`, `/data/ui` and `/vendor`. A boot-persistent root design is in the tree ("not armed", never run). SELinux stays enforcing; `/system` is not written. There is no complete, checksummed undo inventory | Reported (their docs, partly contradictory) |
| Video | H.264/H.265 Annex-B over TCP on RNDIS, into their own receiver, then DJI's `vc8000d` decoder and `extra_blending` renderer. 1080p60 at about 30 Mbit/s, author-measured. **No end-to-end latency figure** in their docs | Reported |
| Security | Unauthenticated root shell and receiver listeners on the RNDIS link during a session | Reported (their docs) |
| Firmware updates | Behaviour across DJI updates not addressed; hooks are build-specific | Verified (absence) |

**Comparison with our earlier research:**
- **Consistent:** our B002/B003 assessment of this path (V8) and the media chain (WL/`vc8000d` →
  `extra_blending`, ≤1080p60).
- **Strengthened:** the display path can take PC video at 1080p60 (third-party report). The obstacle
  is access, not the decoder.
- **Corrected:**
  - Our V8 latency cell said "low (claimed)". Their docs state no figure, so it now reads "not stated".
  - Our pinned review (`f06f501`) under-weighted the persistent artefacts and the `perma-root-exp/`
    design. The pin is now `1bc71d6` (VIDEO_PATHS §4.1).
  - E420Z's "10.00.59.41" build string is firmware 0900. Our own device manifest pairs them (B004).
- **Unchanged:** no **stock, no-root** PC input is known on 0900 (agent A: class C for every supported
  mechanism; the simulator is unsupported per DJI's N3 FAQ).

### 4.1 Issue #7, December 3 (Verified, public; read via the REST API)

- **@alkeridrorto-ops (21:50 UTC), offline 0900 notes:**
  - Unpacked `V01.00.0900_zv300_dji_system.bin` and checked `system.img`.
  - `commands.json` grows from 213 to 225 entries in 0900 (12 new). The two traced, `glass 0x35` and
    `common 0x27`, are a cloud-control/GNSS push and a download acknowledgement, not video.
  - `RemotePlaybackWorkMode::_processMessage()` is a no-op. The constructor hard-codes
    `/system/etc/latency_first_lvpipe.json` with the main liveview stream at 1920×1080, and `start()`
    only starts the pre-built pipeline. No runtime URL, USB or network input.
  - **Effect on our research:** it closes most of the `remote_playback` question in favour of our
    hypothesis (aircraft-link pipeline). Our V9 is now "no PC input, Reported by an independent
    analysis".
- **Andrii (21:59 UTC), status summary:**
  - N3 is not supported in 1.4.0. The program recognises it, sends nothing and leaves it as it is.
  - Contributors are credited by firmware. LAP87 provided the firmware matrix (0112–1300, #70), which
    **corrects** agent R's "LAP87 not found".
  - The route that works for plisek98 changes the goggles (`/vendor`). Goggle-changing code enters only
    after a full device-safety review and checks on real goggles, on more than one firmware.
  - He asks for: (1) a change/undo inventory from anyone who ran an N3 tool; (2) from
    **@b5n4d6975k-bit**, "what works and on which firmware, or open a pull request"; (3) N3 owners
    ready to test, plus one write-nothing data point (a 1.4.0 start with the N3 connected, and the log
    with the serial removed).
- **Our message:** not in #7 and not in #10 (50 top-level comments).

**Strategic effect:** the maintainer wants exactly what this fork has:
- verified, capture-checked N3 results on a named firmware (0900, which was missing from his list
  except as log #49);
- small reviewed PRs;
- an owner with an N3 willing to run checks.

His device-safety policy matches ours. Our role moves from isolated research to upstream contributor
and N3 test site.

## 5. Upstream contribution QA (§6)

Details: [UPSTREAM_READINESS.md](../UPSTREAM_READINESS.md).

- **Branches:**
  - `n3/upstream-name-normalization` → `d6ef33b`
  - `n3/upstream-manifest-parsing` → `83d3245`
  - Both were re-applied with `-s` onto `upstream/main` `2c59118` (1.4.0 plus later merges).
- **Independent review (Q):** all findings fixed, or resolved on real data.
  - S5: all 28 real N3 chunk headers pass the check.
  - The DCO sign-off is in the fork identity's name. **The owner must confirm the certification**
    before any PR.
- **Real data:** on the real N3 replies, `parse_version` gives `('zv300', '01.00.0900')` and
  `parse_identity` gives `zv300`.
- **`test_scan_injection`:** the identical clean fixture gives a NOTICE only under a `/.claude/` path. In
  ordinary clones the test passes.
- **Gate results:** see §10.

## 6. Alternative architecture review (§7, agent A)

No supported mechanism lets a third-party receiver or PC video into the N3:
- **SDKs:** Mobile SDK v5, Payload SDK and Cloud API target enterprise aircraft and controllers, not
  consumer goggles.
- **No goggles SDK:** no developer mode and no goggles app store.
- **N3 sharing modes:** live feed sharing and HDMI via RC Pro both run goggles → phone/display.
- **Simulator:** "No" in DJI's N3 FAQ.
- **Transmitters:** O4 air units accept no external camera. No DJI HDMI-in transmitter lists N3 support.

What would change the answer: a DJI-published developer or receiver mode, an HDMI-in transmitter
documented for the N3, or DLNA/casting enabled by DJI on the N3. Under D-032 we do not ask DJI, we only
watch for these.

## 7. Collaboration instead of duplication

| Opportunity | Our contribution | Allowed under our rules? |
|---|---|---|
| Andrii's request 2 (issue #7) | Revision-4 reply with the verified 0900 results; the two PRs | Yes, after owner approval (via `gh`, D-037) |
| Andrii's request 3 (N3 test owners) | Our N3 (0900) and this Windows diagnostic setup for coordinated, owner-approved, capture-checked read-only runs. Example: the write-nothing 1.4.0 start with the log | Yes, as a future work order: running the launcher against an N3 needs explicit owner approval (CLAUDE.md), and B006 allows no hardware |
| The maintainer's question 2 to E420Z (change/undo inventory) | A template and a read-only review of E420Z's published docs. Their docs contradict each other (`/data/dji`, `/data/ui`, `/vendor`) | Yes: documentation only, if E420Z wants it |
| Firmware gate before any N3 tool | Our capture-verified read-only identification (`00/01` + 14 × `00/4f` → model and exact firmware) as a fail-closed pre-flight that tools could reuse | Yes, as code or docs upstream. We do not run it alongside a root tool |
| Upstream product | The two small PRs (name, manifest), which help every N3 user of the app, root or not | Yes, after owner approval |
| 0900 stock-path question | Ask Zethrus for the four files; offline analysis if they come | Yes (owner approval to post) |
| Latency evidence | Propose a measurement method (photodiode/camera, glass-to-glass) for E420Z's own setup | Proposal only; we do not run it on a rooted device |
| E420Z's receiver, hooks, exploit | — | **No**: run, clone, test, merge or reproduce are all prohibited (D-034) |

## 8. Strategic decision gate (§9)

**Classification: B — specific external evidence pending** for the video objective, combined with an
**active, bounded upstream contribution stream** (reassessed after issue #7). The pause applies to our
own independent video research, not to cooperation with upstream.

- **Why not C:** a working real-time PC → N3 0900 path is publicly reported. Saying "no credible
  pathway" would misstate the evidence. Live video is technically possible on this hardware; the
  remaining questions are access and acceptability.
- **Why not A:** that path depends on an undisclosed exploit with persistent, partly undocumented
  changes. Our rules exclude it (category c, D-034). No supported mechanism exists (agent A), and no
  stock, no-root input has been shown.
- **Pending evidence, each with an owner:**
  1. **Zethrus:** the stock 0900 `secondary_liveview_pipe.json`, `products.json`, raw
     `dji_media_service.json`, and any code use of `2ca3:1020` / interface 3. This decides whether a
     stock, no-root input exists.
  2. **E420Z, via the maintainer's questions:** licence per file, a complete change/undo inventory, and
     a fail-closed firmware gate. Together these decide whether their path could ever become
     "documented and reversible" (category b).
  3. **Maintainer:** whether upstream wants an N3 path at all, and on what terms.
  4. **Owner and architect (policy):** whether this project may ever evaluate an unsupported-access
     path. The current answer under CLAUDE.md is no. Only the owner, in writing, can change that.
- **Paused:** our own independent video research, and hardware work beyond what a future work order
  authorizes.
- **Active:**
  - the #7 reply (after approval);
  - the two PRs (after approval);
  - offering our N3 as a coordinated test site under Andrii's device-safety rules;
  - the change/undo inventory template for the E420Z/plisek98 route, which would serve a device-safety
    review, if wanted.
- **Proposed next work order (B007, bounded): upstream collaboration.**
  1. Publish the approved reply and PRs via `gh`, and follow the maintainer's review.
  2. One owner-approved, write-nothing hardware data point that Andrii asked for: a 1.4.0 start with
     the N3 (0900) connected and the log with the serial removed. Capture-checked, with the launcher's
     N3 refusal as the expected outcome.
  3. The inventory template.
  4. If the remaining 0900 files arrive, a bounded offline analysis.
- **Bounded next work orders, only on a trigger (no open-ended research):**
  - Zethrus supplies the files → one offline analysis work order (four text files plus the named code
    references), ending in A or C for the stock path.
  - The maintainer accepts the PRs or asks for changes → a small follow-up work order.
  - An owner/architect policy change, together with E420Z's inventory → a separate safety-review work
    order before anything touches the goggles.
- **Re-open triggers** T1–T4 from B005 stay in force, except that T2 is now observed only (no DJI
  contact).
- **New trigger T5:** E420Z publishes a licence-clean, inventoried, reversible version, and the owner
  changes policy.

## 9. Agents, findings, disagreements

| Agent (Sonnet) | Task | Result | Disposition |
|---|---|---|---|
| `n3-firmware-research` (F) | DJI Assistant acquisition, local read-only | No method; logs encrypted; Firmware Update only | Adopted. Its doubt that 0900 exists for the N3 was **rejected** (device manifest, menu) |
| `n3-firmware-research` (R) | Independent sources | Mirror pages live; targets not public; Zethrus holds them; LAP87 not found | Adopted |
| `n3-video-media` (A) | Legitimate deployment | Class C for every mechanism | Adopted |
| `n3-qa-safety` (Q) | Branch code review | Ready after fixes; 20 concrete test cases | Fixed; 13 tests added (the remaining cases are covered by them or by the existing sweep) |
| `n3-qa-safety` (G) | Review of the hwguard narrowing (D-038) | **Safe**: `WinUsbLink` paths come only from the stubbed `interface_path`; `Libusb0Link` devices only from the stubbed `usb.core.find`/`_libusb0_backend`; no other `CreateFileW`, `winusb` or libusb0 load. Residual: (R1) a test deliberately building a link on a literal real path or calling `usb.backend.*.get_backend()` directly (pre-existing); (R2) `win_usb_descriptors.py` does hub IOCTLs outside the guard (pre-existing, chapter-9 reads allowed by policy) | Adopted. Optional hardening (stub `WinUsbLink.open` at class level and `usb.backend.*.get_backend`) deferred to B007, so as not to invalidate the B006 gate run |
| `n3-qa-safety` (E) | E420Z repo review | Category (c); latency not stated; stale pin | Adopted |

- **Disagreements:** one, F's "0900 may not be an N3 version", resolved by device evidence.
- **Remote sessions:** not used (TEAM_TASKS B006 note).

## 10. Tests and quality

**Upstream branches (ordinary isolated clones, full guarded gates):**

| Run | Checkout | G1/G2/G5/G6/LINKS | G3 (guarded) | G4 (guarded) | Guard hits |
|---|---|---|---|---|---|
| Baseline, B005 name branch `3c4cbd1` (old guard) | ordinary clone | PASS (G6 0 hard, 0 notice) | PASS | **703 passed, 1 skipped** (`test_scan_injection` passes outside `.claude`) | 0 |
| Baseline, B005 manifest branch `55a403c` (old guard) | ordinary clone | PASS | PASS | **709 passed, 1 skipped** | 0 |
| v2 name `0560bf7` on `79be78b` (old guard) | ordinary clone | PASS | PASS | 15 failed / 1080 passed, all in upstream's new `test_libusb0_device.py`, a **guard artefact**, reproduced on pure upstream (15/18 fail with the old guard, 18/18 pass with the new) | 12 (by those tests) |
| **v2 name `d6ef33b` on `2c59118`** (narrowed guard) | ordinary clone | PASS | PASS | **1108 passed, 9 skipped** | 0 |
| **v2 manifest `83d3245` on `2c59118`** (narrowed guard) | ordinary clone | PASS | PASS | **1121 passed, 9 skipped** | 0 |

Branch-focused runs, guarded: name `tests/test_device_profiles.py` 20 passed; manifest
`tests/test_duml_manifest.py` 17 passed. Real-data parse: `('zv300', '01.00.0900')`. Logs are in
git-ignored `work/n3/gates/qa-*`.

**Guard:**
- Narrowed (D-038). Negative check: all six remaining entry points raise, and 0 DJI nodes are visible.
- Independent review B006-G: safe.

**Development branch** (`feature/dji-n3-support`, this commit; `gates_guarded.py --label dev-b006`):
G1, G2, G5, G6 (0 hard, 6 notice) and LINKS PASS; G3 PASS; G4 **702 passed, 1 skipped**; n3diag **58 passed**; 0 guard hits.

**Other:** ruff clean on `docs/n3/tools`; G6 and LINKS re-run after the last document edits.

## 11. Acceptance checklist

| WO § | Requirement | Status |
|---|---|---|
| 1–2 | B005 review recorded; TEAM, TEAM_TASKS, DEVELOPMENT_LOG kept; Sonnet agents, Opus lead | Done (R-009, R-010) |
| 3 | Official acquisition via DJI Assistant, read-only, with no update, bypass, tokens or goggles | Done: no legitimate method (agent F) |
| 4 | Independent sources, new angles, provenance, no unverified downloads | Done: not public; holder identified; nothing downloaded |
| 5 | Messages presented; approval requested; nothing published without approval | Done. Rev. 2 approved but overtaken; rev. 3 unanswered; **rev. 4 approved and published in #7** (https://github.com/AndriiShramko/shramko-goggles-link/issues/7#issuecomment-7394473376). DJI enquiry removed (D-032). `gh` workflow in place (D-037) |
| 6 | Branch QA in ordinary clones, scan_injection artefact, review areas, QA agent, PR texts, no PR | Done (§5, §10, UPSTREAM_READINESS) |
| 7 | Alternative architecture review, bounded | Done (§6), plus E420Z (§4) |
| 8 | No hardware | Done |
| 9 | A/B/C classification | **B** (§8) |
| 10 | Deliverables, commit, push, no merge, no PR, stop | Done with this commit |

## 12. Blockers and risks

- **External:** the remaining 0900 files (Zethrus or alkeridrorto-ops), E420Z's and plisek98's
  inventories and licences, the maintainer's device-safety review. None is in our control.
- **Owner pending:**
  - approve each PR and confirm the DCO (preferably after Andrii answers in #7).
- **Declared risk:** no live Goggles 3 available for either PR (both rely on fakes).
- **Risk:** the community E420Z path may encourage users to run an exploit on their goggles. Our public
  wording neither endorses nor runs it.
