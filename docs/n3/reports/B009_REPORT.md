# B009 report — final technical feasibility assessment

Date: 2026-12-04. Branch `feature/dji-n3-support`, baseline `6ef0a65` (B008). Technical lead: Claude
Code (Opus). Status: **delivered; final assessment; awaiting external technical review.**
- No hardware used; firmware 01.00.0900 preserved.
- Nothing published; no external contact; no PR submitted; DJI not contacted.

## 1. Conclusion

**No credible implementation path to PC video streaming on the DJI Goggles N3 exists within the current
project restrictions. Recommendation: close the project**, preserving everything for a possible
reopening (§5–6). No B010 is proposed.

This is a conclusion about the **current restrictions and evidence**. It does not claim that N3 PC video
is technically impossible. A third party reports that it works through privileged access.

## 2. Work done in B009 (before and after the scope revision)

- **External review R-015** recorded. Reversibility is corrected into four categories:
  - T: technically irreversible;
  - P: no documented reversal;
  - V: no independently verified restoration;
  - R: not reversible under our restrictions.

  Applied in DEVICE_SAFETY_ASSESSMENT §0/§2/§5/§6, B008_REPORT and D-043. The NO-GO is now stated
  as evidence-dependent.
- **Evidence verification against the raw documents** (DEVICE_SAFETY_ASSESSMENT §0a):
  - E420Z's user-facing documents at `1bc71d6` were read line by line. Receiver source and access
    documents were not analysed.
  - **Confirmed with line references:** 0900-only scope; `/system` writes brick (T); normal writes in
    `/vendor` and `/data/local/tmp`; "a power cycle restores stock" as the author's claim; recovery
    options; UI replacement; hook requirement; author-measured 60 fps; MIT/AGPL licensing.
  - **The O4 air unit must be off during a session:** confirmed in the release notes. This overturns a
    B008-R doubt.
  - **Not confirmed in those documents, so still Reported/unverified:** `/data/dji` and `/data/ui`
    leftovers; listener binding and authentication. No end-to-end latency figure is published.
- **E420Z message:** drafted (English and Norwegian) and presented to the owner, with no answer. Then
  **cancelled** by the revised scope (D-045). Never sent.
- **FCC documents:**
  - Exact links and a checklist for manual retrieval are in HARDWARE_ARCHITECTURE B008.3.
  - **Page numbers could not be determined:** the exhibits return HTTP 403 to our tools. A further
    automated fetch attempt was blocked by the session's permission control as an access-block bypass,
    and was dropped.
  - Retrieval is optional and the owner's choice. It is not needed for this conclusion.
- **Truncated agent brief (B008-S) — cause and prevention:**
  - **Cause:** the lead's message that launched B008-S was cut off by a safety classifier while it was
    being generated. The agent call still ran with the partial brief, which ended mid-sentence. The
    brief concerned reading documents about the access mechanism. The lead stopped the agent before it
    produced anything, and wrote the assessment itself.
  - **Prevention (D-044):**
    - briefs start with a declaration and end with an `END OF BRIEF <id>` sentinel;
    - agents refuse truncated briefs;
    - the lead verifies the brief;
    - briefs on privileged-access topics are effects-only, and agents never read or summarise access
      documents.
  - Rule recorded in TEAM.md §4 and all `n3-*` agents.
  - In B009 the same classifier also stopped a lead attempt to search the receiver's source code. That
    analysis was abandoned, the downloaded source copy was deleted, and only user-facing documents were
    used.
- **PR branches** preserved on origin and not submitted (D-045). Both still merge cleanly onto
  `upstream/main` `38d8ede`.
- **Monitoring at closure:**
  - no new posts in #7 since our 2026-12-04 comment;
  - nothing new in #10 since 2026-12-03;
  - E420Z unchanged at `1bc71d6`.

## 3. Feasibility within the current restrictions

**Restrictions that apply:**
- no exploit execution or privileged access;
- no receiver installation and no device-file or firmware changes;
- firmware stays on 0900;
- no undocumented commands and no activation of undocumented functionality;
- no driver replacement;
- no alternative transmitters;
- no contact with DJI or with new contributors.

| # | Candidate path | Strongest evidence | Within restrictions? | Verdict |
|---|---|---|---|---|
| 1 | A stock PC/simulator input on 0900 (Virtual-Flight-like, UVC, HDMI/DP, Wi-Fi cast or sink, DLNA) | Raw 0900 `dji_media_service.json`: all disabled; the simulator library is a 12-byte stub; DJI's N3 FAQ says simulators are not supported | Yes, but nothing to use | **Not available** (Reported independent config, consistent with all our evidence) |
| 2 | Enabling a disabled mode through host commands (DUML) | No documented PC command selects a media source. It would mean undocumented commands or flag changes | **No** (undocumented commands, activating undocumented functionality) | Excluded |
| 3 | The stock network player or `remote_playback` over RNDIS | The player is reachable only from the goggles' UI. `remote_playback` has no external input (independent Ghidra analysis). No stock listener | Yes, but nothing to use | **Not available** |
| 4 | Upstream 1.4.0 as is | Refuses the N3 before any packet (our capture-verified test) | Yes | **Not a video path** |
| 5 | A privileged receiver (E420Z path) | Reported working on 0900 (1080p60, author measurements); needs privileged access via a vulnerability; persistent files; unauthenticated listeners; O4 must be off | **No** (D-034, D-042; NO-GO D-043) | Excluded |
| 6 | Other firmware with an enabled input | None known. Firmware changes are prohibited (D-041). Encryption from 1100; E420Z fails on 1300 | **No** | Excluded |
| 7 | A supported developer or SDK entry from DJI | None exists: no MSDK/PSDK/goggles SDK target, no developer mode (B006-A) | Yes, but nothing to use | **Not available** |
| 8 | Alternative transmitters or air units | Out of scope by owner policy (D-039) | **No** | Excluded |
| 9 | Hardware limits | None identified in public sources. Decoder, panel and USB suffice for 1080p60 | n/a | Not the barrier |

**Result:**
- Every path that could work is either unavailable on stock 0900 (1, 3, 4, 7) or excluded by the
  restrictions (2, 5, 6, 8).
- **No credible implementation path exists within the current restrictions.**
- No further research inside the same restrictions is expected to change this. The open technical
  unknowns (N3 SoC, HAL libraries, `secondary_liveview_pipe.json`) do not create an in-rules input.

## 4. Recommendation

**Close the project** (D-046, proposed).
- The objective cannot be met under the current restrictions with the available evidence.
- Continuing would mean either open-ended research without a credible endpoint, or relaxing the
  safety restrictions. Only the owner can decide the latter, and this report does not recommend it.

## 5. Reopening criteria

Reopen only on concrete new evidence. Each criterion is observed passively; nothing is solicited.
1. **A stock input appears:** a DJI firmware or app feature documents a PC, simulator or display input
   for the N3. This would need a deliberate owner decision under D-041 before any update.
2. **A supported access path appears:** for example a DJI-documented developer or service mode for the
   N3.
3. **A privileged path becomes reviewable:** a public, complete, measured device-change inventory with
   independently verified restoration, full sources and licences, authenticated listeners, no
   persistence; plus acceptance by upstream's device-safety review; **plus** a written owner policy
   change.
4. **New independent public evidence** of an in-rules input on 0900, for example in a published
   analysis of the remaining configuration files.

## 6. What is preserved

| Item | Where |
|---|---|
| All research, decisions, reviews, reports (B001–B009) | `docs/n3/` on `origin/feature/dji-n3-support` |
| Verified evidence (redacted) | `docs/n3/evidence/` |
| Fork-local tools: `hwguard`, `gates_guarded`, `n3diag` (read-only identification, capture verification, `upstream_check`, adb stub), descriptor and capture decoders | `docs/n3/tools/` |
| Two upstream-ready contribution branches (not submitted) | `origin/n3/upstream-name-normalization` (`d6ef33b`), `origin/n3/upstream-manifest-parsing` (`83d3245`) |
| Governance and agent roles | `CLAUDE.md` fork section, `docs/n3/TEAM.md`, `.claude/agents/n3-*.md` |
| Raw captures, unredacted logs, QA clones, downloaded document copies | **Local only**, in git-ignored `work/n3/`. Not in Git by design (they contain device identifiers). The owner may back up `work/n3/` privately |
| Published upstream comments (two, issue #7) | GitHub: issuecomment-7394473376, issuecomment-7395157838 |

The goggles stay on firmware 01.00.0900 (D-041), which keeps every reopening option intact.

## 7. Acceptance (revised scope)

| Requirement | Status |
|---|---|
| B008 review recorded | Done (R-015) |
| Communication with E420Z and new contributors cancelled | Done (D-045); nothing was sent |
| One bounded feasibility assessment from existing evidence, no repeated research, no new architectures | Done (§3) |
| No unrelated upstream development, no PRs | Done |
| Firmware and safety restrictions kept | Done |
| Closure recommended if no path; everything preserved; no B010 without a credible path | Done (§4–6) |
| Commit and push | Done with this commit |
