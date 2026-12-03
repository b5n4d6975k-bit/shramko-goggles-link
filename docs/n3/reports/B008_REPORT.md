# B008 report — privileged receiver feasibility and device safety review

Date: 2026-12-04. Branch `feature/dji-n3-support`, baseline `1f7e450` (B007). Technical lead: Claude
Code (Opus); agents: Sonnet. Status: **delivered, awaiting external technical review.**
- **Offline only (D-042):** no hardware, no exploit execution or reproduction, no receiver installation,
  no firmware change (D-041).
- Nothing published; DJI not contacted.

## 1. Summary

- **Corrections from the external review (R-013):**
  - The B007 comment count is fixed.
  - Privileged access is described throughout as the only **known, reported working** route, not
    necessarily the only possible one (B007_REPORT, D-040, HARDWARE_ARCHITECTURE §16, and the new
    documents).
- **Permanent decisions:**
  - Firmware preservation on 01.00.0900 (D-041): no upgrade, downgrade, refresh, recovery, automatic
    update or flash.
  - Offline-only research authorization (D-042).
  - Both are in CLAUDE.md, TEAM.md, HARDWARE.md, PROJECT.md and all `n3-*` agent instructions.
- **Receiver architecture** ([RECEIVER_ARCHITECTURE.md](../RECEIVER_ARCHITECTURE.md)): E420Z's reported
  path is:
  1. NVENC H.264 from the PC;
  2. a length-framed TCP stream over RNDIS;
  3. a module inside the stock UI process;
  4. DJI's hardware decoder `vc8000d`, tunnelled into the `extra_blending` renderer;
  5. video plane 4 on the 1080p panel.

  The receiver logic is generic OMX client code (Hypothesis). Its permissions, its display plane and
  its loading all come from running inside a DJI process, so **for any go/no-go the receiver and the
  access are one risk**.
- **Device safety** ([DEVICE_SAFETY_ASSESSMENT.md](../DEVICE_SAFETY_ASSESSMENT.md)):
  - The reported tool leaves persistent files in `/vendor`, `/data/dji` and `/data/ui`.
  - It opens unauthenticated listeners during sessions.
  - It works only on 0900 and reportedly fails on 1300.
  - Under our current restrictions (D-041, D-042), restoration of our own unit could be neither
    performed nor verified by us. *(Corrected in B009 after R-015: this is category R "not reversible
    under our restrictions", not "technically irreversible"; see DEVICE_SAFETY_ASSESSMENT §0.)*
- **Go/no-go: NO-GO** for any physical test of a privileged receiver on our N3 (§7).
- **Hardware follow-up:**
  - New platform evidence: `dji,e3t`, kernel 5.4.123-rt, `/dev/dji_display`, and the same plane model
    as Goggles 3. N3 and Goggles 3 look like the same software-platform generation (Hypothesis,
    medium).
  - SoC vendor, RAM total and flash are still Unknown.
  - An optional owner checklist for the FCC documents is in HARDWARE_ARCHITECTURE B008.3.
- **Upstream:**
  - No new posts in #7 or #10.
  - E420Z's repo is unchanged since `1bc71d6`; its issue #3 reports failure on 1300.
  - Both PR branches merge cleanly onto `upstream/main` `38d8ede`.

## 2. Evidence-based architectural assessment (§4, §6)

| Question (B008 §4) | Answer | Label |
|---|---|---|
| How does the receiver integrate? | A module loaded per session into `dji_glasses`. It replaces the UI for the session to free the video plane and restores it on stop | Reported (summary) |
| Decoder and rendering interfaces | `OMX.dji.video_decoder.avc/hevc.vc8000d` tunnelled into `OMX.dji.iv_renderer.yuv.extra_blending` (main 1920×1080, sub 640×360). NV12, stride 2048 | Reported (summary); corroborated by plisek98 (0600) |
| Required components | Code in a process that may open the OMX/display components; a hook library (purpose unknown); listener; framing; decoder, sink and tunnel; plane release; teardown and restore | Reported (summary) |
| Temporary vs persistent | The module is stored in `/vendor`; arm and stat files in `/data/local/tmp`; other files in `/data/dji` and `/data/ui`. No uninstall procedure | Reported (summary) |
| Is persistence essential? | Not inherent to receiving video. It comes from the loading method and file-based control (Hypothesis). Loading from memory under SELinux: Unknown | Hypothesis / Unknown |
| Temporary receiver feasible? | Unproven | Unknown |
| Separable from the access mechanism? | In code, probably (Hypothesis). In practice no: OMX permission, display plane and reachability come from the host process. One risk for the go/no-go | Hypothesis |
| PC-sender reuse | Capture, encode and pacing are device-independent (Hypothesis). The receiver protocol, reverse channel and handshake are new work. The earlier percentage was removed after review | Hypothesis |
| Upstream integration | Possible only as (a) device-independent hardening (useful regardless), plus (b) N3 parts that depend on an accepted device component that does not exist. Blockers: device code from reviewed source, AGPL, DCO, goggles-safety review, maintainer sign-off for any N3 packet | Verified (CONTRIBUTING.md) / Proposal |

**Principles (§6):**
- E420Z's design meets "reuse the hardware decoder and display pipeline".
- It fails "minimal persistence", "network exposure", "preserve FPV" and "temporary/reversible".
- Whether an improved design can meet them is **Unknown** for every key item. The target
  (RECEIVER_ARCHITECTURE §7) excludes persistence outright.

## 3. Risk matrix (summary; full table in DEVICE_SAFETY_ASSESSMENT §4)

| Risk | Rating |
|---|---|
| R1 Permanent brick (verified partition, boot-persistent mistake) | High |
| R2 Persistent files in `/vendor`, `/data/dji`, `/data/ui` | High |
| R3 Unauthenticated root over the USB link, reachable from any PC software | High |
| R4 Normal FPV/O4 operation affected after use | High (unknown) |
| R5 Firmware update (D-041 is an instruction, not a technical control) | Medium–High |
| R5a Accidental update on a modified unit | High |
| R6 Host driver swap left on the PC | Medium |
| R7 Licence or provenance | Medium |
| R7a Unauditable root code with a network listener | High |
| R8 Vulnerability patched (path disappears) | Strategic |
| R9 Unverifiable rollback | High |

## 4. Reversibility assessment

- *(Corrected in B009 after R-015; categories in DEVICE_SAFETY_ASSESSMENT §0.)*
- Published tool: no documented full reversal (P) and no independent restoration evidence (V).
- Our unit: not reversible or verifiable **under our current restrictions** (R).
- Technically irreversible (T): only specific changes such as a `/system` write.
- A third-party restoration test would be evidence about that unit and build only.
- A factory reset is **not** assumed to clear `/vendor` or other non-user partitions.

## 5. Remaining technical blockers

1. No supported, unprivileged entry point to the OMX/display components on the N3 (Unknown, not
   disproven).
2. Loading without persistence and coexisting with the stock UI are both Unknown.
3. No complete, measured inventory and no independent restoration evidence.
4. Unauthenticated listeners and prebuilt binaries without full sources.
5. Single-firmware evidence (0900); reported failure on 1300; encryption from 1100.
6. No published end-to-end latency for the reported path.
7. N3 SoC, HAL libraries and display processor are still Unknown.

## 6. Recommended receiver architecture (target, not a capability)

See RECEIVER_ARCHITECTURE §7.
- The upstream EP sender feeds an RNDIS TCP connection into one self-contained receiver unit:
  `vc8000d` tunnelled into `extra_blending`.
- In-band control with version, token and capabilities. The token is anti-confusion only, not
  authentication.
- Bound to the USB link only, one client.
- Teardown on every exit path, a device-side idle timeout, and the PC deadman.
- A fail-closed **plausibility** check for `zv300` + `01.00.0900` (a lying device can pass it).
- **No persistence.** A launcher that needs persistence makes the architecture unacceptable.

**On stock-only terms this does not advance the primary objective.** It defines the conditions under
which a privileged path could be judged.

## 7. Go/no-go for future physical testing

- **NO-GO** for any physical test of a privileged receiver on our N3: installation, access, running,
  recovery or rollback.
  - **Main reason:** under our restrictions, a persistent change on our unit could be neither reversed
    nor verified by us (category R). The NO-GO is evidence-dependent, not a permanent technical
    conclusion (corrected in B009).
  - Further reasons: the risks R1–R3, R7a and R9.
- The necessary (not sufficient) preconditions are listed in DEVICE_SAFETY_ASSESSMENT §6.
  - This report does **not** recommend changing the policy. D-041 and D-042 stand.
- **GO** remains only for write-nothing, read-only checks with capture, each approved separately (as
  in B003, B004 and B007). That is not a standing permission.

## 8. Upstream collaboration (§8)

- **Monitoring** via `gh` (several checks):
  - #7: no new comments since 2026-12-04 00:20 (our post).
  - #10: none since 2026-12-03 22:05.
  - E420Z: no commits since `1bc71d6`; issue #3 (1300) open.
- **Questions for E420Z:** drafted in RECEIVER_ARCHITECTURE §8.
  - Eleven questions about documented behaviour only. One was removed under D-042.
  - **Not sent**; this needs owner approval of the exact text.
  - The most uncertainty-reducing ones:
    - Q1, the transport path;
    - Q2, the hook's purpose;
    - Q4, whether the UI replacement is necessary;
    - Q5, latency;
    - Q7, the licence of their own code;
    - Q9, the crash state.
- **PR branches:** both merge cleanly onto `38d8ede`, with no upstream change to our files. Submission
  waits for Andrii's response, DCO certification and per-PR approval.
- Participation stays voluntary (D-039).

## 9. Agents, reviews, disagreements

| Agent (Sonnet) | Task | Result | Disposition |
|---|---|---|---|
| `n3-video-media` (M) | E420Z receiver media architecture, pinned `1bc71d6` | Data path, components, separation, temporary feasibility, sender comparison, 12 questions | Integrated into RECEIVER_ARCHITECTURE |
| `n3-qa-safety` (S) | Device safety and reversibility | **Stopped by the lead:** its brief was cut off before completion. Nothing it produced was used | The lead wrote DEVICE_SAFETY_ASSESSMENT from existing B006-E/B008-M evidence (effects only) |
| `n3-windows-integration` (I) | Upstream integration architecture | PC-side modules, device contract, safety properties, test plan | Integrated (RECEIVER_ARCHITECTURE §5) |
| `n3-firmware-research` (H) | Hardware follow-up, FCC documents | New platform evidence; owner checklist | Integrated (HARDWARE_ARCHITECTURE B008). The lead corrected the 10.00.59.41 doubt and noted the `acm` conflict |
| `n3-qa-safety` (R) | Independent challenge review | Accept after fixes: summary-based "Verified" labels; O4 requirement overstated; separability; reversibility possibly unknowable; token = anti-confusion; lying device; the 80–90 % figure; risks R5a and R7a; the in-rules alternative | **All adopted.** The reviewer's six expected disagreements were accepted rather than contested |

**Remote sessions:** not used. Each task needed local documents together with web reading, and all
results had to be integrated here.

**Remaining uncertainty:** recorded in RECEIVER_ARCHITECTURE §3, §7 and §8, DEVICE_SAFETY_ASSESSMENT
§2 and §4, and HARDWARE_ARCHITECTURE B008.2.

## 10. Proposed B009 scope (bounded; no open-ended research)

1. **Upstream PRs:** once Andrii responds, submit the two prepared PRs, after a final rebase, the
   owner's DCO confirmation and per-PR approval.
2. **In-rules hardening proposals (RECEIVER_ARCHITECTURE §5a):** offer them to the maintainer as a
   short, owner-approved note. Implement only on interest, as small fake-tested PRs with no N3 packets:
   - the transport seam;
   - a golden-bytes EP test;
   - a redaction test;
   - a command allow-list test.
3. **Questions to E420Z** (RECEIVER_ARCHITECTURE §8): only if the owner approves the exact text. Update
   the inventory if answers arrive.
4. **Optional FCC-document check by the owner** (HARDWARE_ARCHITECTURE B008.3). If markings arrive,
   do a bounded hardware-doc update.
5. **Privileged receiver:** remains NO-GO. No further research unless new external evidence changes a
   precondition (an E420Z inventory or answers, a new public analysis, or a supported entry point).
6. **Monitoring** of #7, #10 and E420Z, without waiting indefinitely.

## 11. Acceptance checklist

| WO § | Requirement | Status |
|---|---|---|
| 1 | Comment count fixed; R-013 recorded; "known, reported working" distinction | Done |
| 2 | Firmware preservation in all governing documents and agents | Done (D-041) |
| 3 | Offline-only research authorization respected | Done (D-042); nothing executed |
| 4 | E420Z architecture assessment by Sonnet agents | Done (M, I; RECEIVER_ARCHITECTURE) |
| 5 | Inventory completed; safety aspects; no factory-reset assumption; no rollback on our goggles | Done (DEVICE_SAFETY_ASSESSMENT; template extended §9a) |
| 6 | Principles evaluated | Done (RECEIVER_ARCHITECTURE §6) |
| 7 | Hardware follow-up with new evidence only; FCC documents for manual retrieval | Done (HARDWARE_ARCHITECTURE B008) |
| 8 | Monitoring; questions prepared; PR readiness; no submission | Done |
| 9 | Independent review; disagreements resolved; uncertainty documented | Done (R; §9) |
| 10 | Deliverables and updates | Done with this commit |
| 11 | Restrictions | Respected |
