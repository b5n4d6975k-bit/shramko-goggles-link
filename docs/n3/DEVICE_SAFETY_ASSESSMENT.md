# Device safety and reversibility assessment — privileged N3 receiver (B008)

Scope: the publicly documented N3 tool and receiver of E420Z (github.com/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP,
pinned at `1bc71d6`, 2026-11-28; no newer commit as of 2026-12-04, checked with `gh api
repos/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP/commits`). This is an **offline assessment** under
D-042: nothing was executed, and our goggles were not touched.
- The access mechanism is described by **class only**.
- This document gives no instructions for obtaining privileged access.

**Headline (B008-R M4, corrected in B009 after R-015):**
- Verifying the restoration of **our** unit would need the same privileged access that D-042 forbids.
- D-041 also forbids recovery and reflash.
- So, **under our current restrictions**, a persistent change on our goggles could be neither reversed
  nor verified by us (category **R** in §0). That is a statement about our restrictions and the
  current evidence. It is **not** a claim that such changes are technically irreversible (category
  **T** applies only to a few specific changes).

Evidence labels (mapping: D ≈ Reported (summary) of the author's own documentation; R = Reported;
H = Hypothesis; U = Unknown):
- **D**: documented by the author (their docs at `1bc71d6`, read through WebFetch **summaries** by our
  reviews B006-E and B008-M; not line-verified);
- **R**: reported elsewhere (issue trackers, upstream);
- **H**: our hypothesis;
- **U**: unknown.

Nothing here is **M** (measured on a device by us).

Privileged access is the only **known, reported working** route to live PC video on the N3. It is not
established as the only possible one (R-013).

## 0. Reversibility categories (B009, after external review R-015)

Persistent changes are **not** treated as inherently irreversible. Each change is classified separately:

| Category | Meaning | Example in this assessment |
|---|---|---|
| **T: technically irreversible** | No known way back for anyone, e.g. a write to a verified partition with a locked bootloader | `/system` write, per the author's own docs (D) |
| **P: no documented reversal procedure** | A way back may exist, but none is published | files in `/vendor`, `/data/dji`, `/data/ui` |
| **V: no independently verified restoration** | A reversal may be documented, but no third party has shown that it restores the stock state | the main app's "full revert" / power cycle |
| **R: not reversible under our current restrictions** | Possibly reversible in general, but not by us: D-041 forbids recovery and reflash, and D-042 forbids privileged access to our goggles, which would be needed to remove or verify files | any persistent change on **our** unit |

The NO-GO (§6) is **evidence-dependent**. It is not a permanent technical conclusion. New evidence
(published reversal procedures, independent restoration results, sources) can change P and V, and only
the owner can change R.

## 0a. Evidence verification against the raw documents (B009)

- The raw text files at `1bc71d6` were downloaded to git-ignored `work/n3/e420z-1bc71d6/` and read
  line by line.
- **Only user-facing documents were used:** README, LICENSE, THIRD-PARTY-NOTICES, docs/SAFETY.md,
  docs/PC-TO-GOGGLES.md, docs/RELEASE-v1.4.0.md, docs/APP.md, sdk/README.md.
- Receiver source code and access documents were **not** analysed.
- "Verified (doc)" means the author's document states it at the given line. It is not independent
  verification of the behaviour.

| Claim | Result | Evidence level | Source (file:line at `1bc71d6`) |
|---|---|---|---|
| Tested on firmware 0900 only; addresses, USB composition and OMX components are build-specific | Confirmed | Verified (doc) | docs/SAFETY.md:6–8; RELEASE-v1.4.0.md:7 |
| `/system` writes brick the device; no known unbrick path | Confirmed (category T for that change) | Verified (doc) | docs/SAFETY.md:12–18 |
| Normal writes: `/vendor` (module push) and `/data/local/tmp` (runtime) | Confirmed | Verified (doc) | docs/SAFETY.md:19–20; RELEASE-v1.4.0.md:66 |
| Files in `/data/dji` and `/data/ui` left by the app | **Not in these documents** | Reported (summary of another file); unverified | — |
| Boot-persistent design under `/data` and `/blackbox` (opt-in, separate) with a kill switch and a removal command | Confirmed as documented design; working removal not verified | Verified (doc) | docs/SAFETY.md:35–36, 46–49, 51–65 |
| "The shipped app has no boot persistence; a power cycle restores stock" | Confirmed as the author's statement; not independently verified (V) | Verified (doc) / Reported (behaviour) | docs/SAFETY.md:46; RELEASE-v1.4.0.md:65 |
| Recovery: "Recover stock UI", power cycle, a host command | Confirmed | Verified (doc) | docs/SAFETY.md:74–79 |
| O4 air unit must be off during a session ("shares the display sink") | **Confirmed**: listed as a known limit; the guide says "should be off" | Verified (doc) | RELEASE-v1.4.0.md:56–57; PC-TO-GOGGLES.md:202–203 |
| The receiver replaces the stock UI for the session and restores it afterwards | Confirmed | Verified (doc) | PC-TO-GOGGLES.md:131–151; RELEASE-v1.4.0.md:35–36, 51 |
| A hook library is required (otherwise the renderer open can stall) | Confirmed | Verified (doc) | PC-TO-GOGGLES.md:141–143; RELEASE-v1.4.0.md:55 |
| Decoder and renderer names, tunnel, 1080p60 results (60.0 fps at ~30 Mbit/s; H.265 60.1 fps) | Confirmed as author measurements on one unit | Verified (doc) / Reported (result) | PC-TO-GOGGLES.md:3–4, 17–36, 41–42; RELEASE-v1.4.0.md:18–21, 47–50 |
| End-to-end latency | **No figure published** (only ~7.4 ms NVENC encode time) | Verified (absence in these documents) | PC-TO-GOGGLES.md:35 |
| Listener bound to all interfaces, no authentication | **Not stated in these documents** | Reported (summary of source); unverified. Asked as a question to E420Z | — |
| Licence: MIT ("N3 ROOT contributors"); natartos-derived files AGPL-3.0; DJI binaries excluded via `.gitignore` | Confirmed | Verified (doc) | LICENSE:1–3, 23–24; THIRD-PARTY-NOTICES.md:13–16, 20–24 |

## 1. Device-change inventory (template sections, filled from public evidence)

| § | Item | Finding | Evidence |
|---|---|---|---|
| 0 | Tool / commit | E420Z N3 ROOT app, `1bc71d6` (v1.4.1 + encoder research) | D |
| 0 | Firmware tested | N3 **01.00.0900** only. Build strings are not reconciled in their docs; our device manifest pairs 0900 with `ZV300_E3T` 10.00.59.41 | D; our B004 evidence |
| 1 | Licence | MIT ("N3 ROOT contributors", no named holder); AGPL-3.0 for natartos-derived files; the per-file boundary is incomplete | D |
| 1 | Prebuilt binaries | Several aarch64 `.so` modules are shipped; for some, no source was found in the tree; no reproducible-build statement | D (tree), H (missing sources) |
| 2 | Access method | A command injection in a stock root service (CWE-78 class); not a DJI-provided mechanism | D |
| 2 | Host-side change | Driver swap on the PC (Zadig/libusb0) on a goggles interface. It conflicts with DJI Assistant's driver and is left installed on the PC | D |
| 2 | Fail-closed firmware gate | None documented; users are told to check the version manually | D |
| 3 | `/vendor` | Remounted read-write to push hook/receiver libraries, then set back read-only. **The libraries stay after a reboot**; documented removal: U | D |
| 3 | `/data/dji` | Switch script, patched binary, patched library, test binary remain; complete removal not documented | D |
| 3 | `/data/ui` | Earlier copies reportedly remain and could not be removed (paraphrase; re-check the raw file before any external use) | D (summary) |
| 3 | `/data/local/tmp` | Runtime statistics; planned captures | D |
| 3 | `/blackbox` | Planned captures. A boot-persistent design (`perma-root-exp/`, "not armed", never run) would place files under `/blackbox/system/sys_perf` | D |
| 3 | `/system`, verified partitions | Not written. Their docs describe a `/system` write as a brick with no known unbrick path (locked bootloader) | D |
| 3 | SELinux / verity | SELinux stays enforcing; verity not attempted | D |
| 3 | Boot autostart | The main app: none. `perma-root-exp/`: designed to run as root on every boot, with a kill switch, an auto-revert and a removal command, **all untested** | D |
| 4 | Runtime | The receiver is a module loaded into the stock UI process. It replaces the UI for the session (to free the video plane) and restores the stock UI on stop. A crash in the module takes the UI process down. USB-composite loss until a power cycle is reported in some failures | D (B008-M) |
| 5 | Network exposure | During a session: a root shell listener (TCP 4444), the video receiver (TCP 5572; reportedly bound to all interfaces, single client, no authentication; **not confirmed by B008-R's own fetch**) and the encoder stream (5571); ADB over TCP 5555 (auth U). Reachable from any software on the PC and from anything bridging the RNDIS adapter | D (summary); re-check before external use |
| 6 | Firmware compatibility | 0900 only. Issue #3 (2026-12-03): on **1300** the payload is accepted but nothing listens. LAP87's matrix reports payload encryption from **1100** | R |
| 6 | Behaviour across a DJI update | Not addressed. Hooks and offsets are build-specific | D (absence) |
| 7 | Rollback verification | No checksummed inventory and no third-party restoration test | D (absence) |
| 8 | Failure recovery | Power cycle; in-app "full revert"; restore stock UI. No documented recovery for boot failure | D |
| 9 | Security residuals | See §4 | — |
| 10 | Category | **(c) unsupported access with persistent, partly undocumented changes** | B006-E, confirmed here |

## 2. Specific questions (B008 §5)

| Question | Assessment | Evidence |
|---|---|---|
| Risk of rendering the goggles unusable | **Session path:** low to medium. UI/USB loss is reported as recoverable by a power cycle; patched UI binaries and `/vendor` libraries persist. **Boot-persistent design:** high and unproven, because any mistake runs as root at every boot. **A `/system` write:** brick, not recoverable per their docs | D, H |
| Persistent filesystem changes | Yes: `/vendor` libraries, `/data/dji`, `/data/ui`, `/data/local/tmp`. Not fully inventoried | D |
| Boot and startup dependencies | None for the main app (D). Persistent root only in the experimental design (D) | D |
| Network exposure and authentication | Unauthenticated root shell and receiver on the USB network link during sessions. Anyone on that link gets root | D, H |
| Normal drone operation | **U.** No documented test of flying normally with the tool's files present but inactive, or after a power cycle. The session replaces the UI process, so FPV during a session is not expected to work | U, H |
| Compatibility with DJI O4 Air Units | **During a session: the air unit must be off.** The release notes list it as a known limit because it shares the display sink (Verified (doc), §0a; B008-R's doubt is overturned). **After a session:** U (no documented test of normal FPV afterwards). The `/data/dji` items are unverified (§0a) | Verified (doc), U |
| Impact on goggles functions | During a session the UI is replaced. Afterwards, stock is claimed after a power cycle, contradicted by the persistent files. Recording, OTG modes and updates: U | D, U |
| Recovery options | Power cycle; in-app revert; no documented removal of all persistent files; nothing for boot failures. **For our unit a power cycle is the only recovery we may attempt** (D-041 excludes recovery and reflash). If a failure needs more, the goggles stay in that state | D, policy |
| Full rollback feasibility | **Not demonstrated.** `/vendor` is not a user partition, so **a factory reset must not be assumed to clear it** (D-042, B008 §5). Whether a DJI firmware reflash would restore `/vendor` is U, and reflash is excluded for us anyway (D-041) | H, U |
| Ability to verify restoration | Needs before/after hashes of every touched path, plus partition mount state, SELinux mode, USB composition, stock behaviour and firmware manifest. Reading most of those requires privileged access. **Under our restrictions (R) we cannot show restoration of our unit**; only the externally visible part (USB composition, firmware manifest) can be checked. Others with access could verify their own units (V) | H; our B003/B004/B007 tools |

## 3. Firmware dependency and our preservation policy

- The method is reported to work on 0900 only and to fail on 1300. Encryption is reported from 1100.
- Our N3 stays on 0900 permanently (D-041). This keeps **research options open**. It is not a decision
  to use them.
- Any future step would also need a fail-closed gate on the exact firmware. Our read-only
  identification (`00/01` + `00/4f` manifest, capture-verified) already provides model and exact
  version before anything else.

## 4. Risk matrix

Likelihood and impact are for a hypothetical use **on our goggles**, which is not authorized.

| # | Risk | Likelihood | Impact | Rating | Mitigation available today? |
|---|---|---|---|---|---|
| R1 | Permanent brick (verified-partition write, boot-persistent mistake) | Low (session path), Medium (boot-persistent design) | Critical | **High** | No (locked bootloader, no unbrick path) |
| R2 | Persistent files left in `/vendor`, `/data/dji`, `/data/ui` | High | Medium | **High** | No complete inventory or removal procedure |
| R3 | Unauthenticated root over the USB network link | High (during sessions) | High | **High** | No (by design) |
| R4 | Normal FPV or O4 operation affected after use | Unknown | High | **High (unknown)** | No evidence either way |
| R5 | Failure with a DJI firmware update present or future | Medium | High | **Medium–High** | D-041 is an owner instruction, **not a technical control**; DJI's apps or the goggles could still update |
| R5a | Accidental update on a *modified* unit: persistent files stay; build-specific hooks may mis-hook; the PC-side check stops the PC but cannot protect the device | Low–Medium | High | **High** | None |
| R6 | Host-side driver swap left on the PC, conflicting with DJI Assistant | High | Low–Medium | **Medium** | Reversible on the PC (driver rollback) |
| R7 | Licence or provenance problem (binaries without source) | Medium | Medium | **Medium** | Per-file licence map needed |
| R7a | **Unauditable code with root and a network listener:** prebuilt aarch64 modules without source running inside a stock root process | Medium–High | High | **High** | None without sources |
| R8 | Vulnerability patched or behaviour changed | n/a for 0900 | Path disappears | **Strategic** | Firmware preservation |
| R9 | Unverifiable rollback (circular verification) | High | High | **High** | Only partly (external USB/manifest checks) |

## 5. Reversibility assessment

- **Today:** P and V for the published tool (no documented full reversal, no independent restoration);
  R for our unit; T only for the specific changes the author names (e.g. a `/system` write).
  - Persistent changes exist outside user data.
  - Their removal is incomplete or undocumented.
  - No third party has demonstrated restoration.
- Verifying a given unit's restoration needs privileged reads on that unit. A third-party test is
  evidence about one unit and one build. For our unit, verification is blocked by our restrictions (R),
  not proven impossible.
- **Design properties that would reduce irreversibility (target; not a guarantee):**
  - session-only execution from RAM or tmpfs, with no writes outside a scratch directory that is
    removed at stop;
  - no `/vendor` or `/data/ui` modifications;
  - no patched stock binaries;
  - an authenticated, loopback- or link-restricted listener;
  - a published per-path inventory with hashes;
  - a third-party clean-device restoration test (evidence about that unit only).
  - Whether a receiver can work without persistent files is analysed in
    [RECEIVER_ARCHITECTURE.md](RECEIVER_ARCHITECTURE.md).

## 6. Go/no-go for physical testing on our goggles

**NO-GO** for any physical test of a privileged receiver on our N3 under current evidence. This
includes installation, access, running it, recovery and rollback.

**Main reason:** under our current restrictions (D-041, D-042), any persistent change on our unit
could be neither reversed nor verified by us (category R, §0). The published tool also lacks a
documented full reversal (P) and independent restoration evidence (V). **This NO-GO is
evidence-dependent, not a permanent technical conclusion.**

This document does **not** recommend changing the policy. D-041 and D-042 stand. The preconditions
below are necessary conditions, not a plan.

These preconditions are all necessary, and together they are still **not** sufficient:
1. The owner changes the hardware-safety policy in writing.
2. A complete measured (M-level) inventory, and an independent clean-device restoration test. It
   would be evidence about another unit only (§5).

3. No persistent root and no boot autostart. Session-only execution with no `/vendor` or `/data/ui`
   writes.
4. Authenticated listeners limited to the USB link.
5. A fail-closed firmware gate for exactly 0900.
6. A licence map and buildable sources for every device-side binary.
7. Upstream's device-safety review accepts the design.
8. A written test plan with capture verification and abort criteria, reviewed independently.

**GO** remains only for what is already authorized: write-nothing, read-only checks with capture,
each approved separately (as in B003, B004 and B007). GO is **not a standing permission**.
