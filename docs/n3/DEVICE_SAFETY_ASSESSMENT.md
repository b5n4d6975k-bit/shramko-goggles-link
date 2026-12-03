# Device safety and reversibility assessment — privileged N3 receiver (B008)

Scope: the publicly documented N3 tool and receiver of E420Z (github.com/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP,
pinned at `1bc71d6`, 2026-11-28; no newer commit as of 2026-12-04, checked with `gh api
repos/E420Z/DJI-GOGGLE-N3-ADB-ROOT-SHELL-APP/commits`). This is an **offline assessment** under
D-042: nothing was executed, and our goggles were not touched.
- The access mechanism is described by **class only**.
- This document gives no instructions for obtaining privileged access.

**Headline (B008-R, M4):**
- The restoration of **our** unit could never be verified. Reading the touched paths needs the same
  privileged access.
- Under D-041 we also do no recovery or reflash.
- **So any persistent change would be permanent and unverifiable for our goggles.** This is the main
  reason for the NO-GO in §6.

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
| Compatibility with DJI O4 Air Units | **During a session:** their PC-to-goggles doc says the air unit should be off for the cleanest test (D); the "shared display sink" reason is B008-M's reading of another file (unconfirmed); whether it is required: U. **After a session:** U. The `/data/dji` patches could still affect stock processes at their next start | D (summary), H, U |
| Impact on goggles functions | During a session the UI is replaced. Afterwards, stock is claimed after a power cycle, contradicted by the persistent files. Recording, OTG modes and updates: U | D, U |
| Recovery options | Power cycle; in-app revert; no documented removal of all persistent files; nothing for boot failures. **For our unit a power cycle is the only recovery we may attempt** (D-041 excludes recovery and reflash). If a failure needs more, the goggles stay in that state | D, policy |
| Full rollback feasibility | **Not demonstrated.** `/vendor` is not a user partition, so **a factory reset must not be assumed to clear it** (D-042, B008 §5). Whether a DJI firmware reflash would restore `/vendor` is U, and reflash is excluded for us anyway (D-041) | H, U |
| Ability to verify restoration | Needs before/after hashes of every touched path, plus partition mount state, SELinux mode, USB composition, stock behaviour and firmware manifest. Reading most of those **requires the same privileged access**, so verification is circular. **For our unit, restoration can never be shown**; only the externally visible part (USB composition, firmware manifest) can be checked | H; our B003/B004/B007 tools |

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

- **Today: not reversible to a verified state.**
  - Persistent changes exist outside user data.
  - Their removal is incomplete or undocumented.
  - No third party has demonstrated restoration.
- **Reversibility cannot be established for a given unit** by anyone without the same privileged
  access. A third-party test is evidence about one unit and one build only. Treat "reversible" as
  **Unknown, possibly unknowable**.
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

**Main reason:** any persistent change would be permanent and unverifiable on our unit (headline at
the top; D-041).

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
