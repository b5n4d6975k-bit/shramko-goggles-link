# Device-change and rollback inventory — template (B007)

A neutral template for anyone who has run, or proposes, an N3 tool that changes the goggles. It is meant
for the maintainer's device-safety review (issue #7: what is written where, what survives a power cycle,
how to remove it, which firmware). It asks for facts and evidence. It is not an endorsement of any
method.

- Fill one inventory per tool version (commit or tag) and per firmware.
- Every answer carries an **evidence level**:
  - **M**: measured on a device (say how);
  - **D**: documented by the author but not measured;
  - **U**: unknown.
- "U" is an acceptable answer. A guess is not.
- Keep serial numbers, MAC addresses, account names and personal paths out of the inventory.

## 0. Identification

| Field | Value |
|---|---|
| Tool, repository, exact commit/tag | |
| Licence of every component (SPDX), including bundled binaries | |
| Goggles model and firmware (menu, About), plus the manifest version if read | |
| Host OS and the USB driver used on the goggles' interfaces (and whether it was changed) | |
| Date of the run, and who ran it | |
| Was this a first run on a stock device? (yes / no: what ran before) | |

## 1. Licensing and provenance

| Item | Answer | Evidence |
|---|---|---|
| Licence file and per-file exceptions (e.g. AGPL-derived files) | | |
| Prebuilt binaries shipped: name, size, SHA-256, source location, build command | | |
| Binaries without source in the repository | | |
| Third-party or vendor code included (and its licence) | | |
| Compatible with AGPL-3.0-or-later inbound? | | |

## 2. Access method

| Item | Answer | Evidence |
|---|---|---|
| How privileged access is obtained (stock interface, documented service mode, or vulnerability) | | |
| Driver change on the host required? Which, and how it is reverted | | |
| Firmware versions where access works / fails (list each) | | |
| Fail-closed firmware gate: does the tool refuse unknown firmware before changing anything? How? | | |

## 3. Persistent changes

One row per path or setting the tool creates, modifies or deletes.

| Path / setting | Partition | Created / modified / deleted | Size, SHA-256 | Survives power cycle? | Survives firmware update? | How to remove | Evidence |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Also answer:
- Is any partition remounted read-write (which, when, and is it set back)?
- Are SELinux mode, verity, boot properties or init services changed?
- Is anything started automatically at boot? With what kill switch?
- Is `/system` (or any verified partition) ever written?

## 4. Runtime changes (during a session)

| Item | Answer | Evidence |
|---|---|---|
| Processes started, stopped or replaced (stock UI, services) | | |
| Stock functions unavailable while running (USB, video, menus) | | |
| What happens if the PC disconnects mid-session (watchdog? timeout?) | | |

## 5. Network exposure

| Listener / service | Port | Interface (RNDIS, Wi-Fi, …) | Authentication | Lifetime (session / persistent) | Evidence |
|---|---|---|---|---|---|
| | | | | | |

Who else on that link could reach it, and what could they do?

## 6. Firmware compatibility

| Firmware | Tested? | Result | Build-specific offsets or hooks? | Evidence |
|---|---|---|---|---|
| | | | | |

What happens when DJI updates the firmware with the tool's changes present? Does the update fail,
overwrite them, or keep them?

## 7. Rollback verification

The test for "back to stock". Each step should be reproducible by a third party.

| Check | Before tool | After removal + power cycle | Same? | Method |
|---|---|---|---|---|
| File inventory of every path in §3 (hashes) | | | | |
| Partition mount state, SELinux mode | | | | |
| USB composition and descriptors seen by the PC (`2CA3:0020`, interfaces) | | | | |
| Stock behaviour (menus, live view, recording, OTG modes) | | | | |
| Firmware version (menu and manifest) | | | | |
| Official update path still works (only if the owner chooses to test it) | | | | |

## 8. Failure recovery

| Failure | What the user sees | Recovery procedure | Verified? |
|---|---|---|---|
| Tool crashes mid-change | | | |
| Power loss mid-change | | | |
| Goggles do not boot / boot loop | | | |
| USB composition lost | | | |
| Stock UI does not return | | | |

Is there a known unrecoverable state (e.g. a write to a verified partition with a locked bootloader)?

## 9. Remaining security risks

| Risk | Severity (high / medium / low) | Mitigation in the tool | Residual |
|---|---|---|---|
| Unauthenticated root listeners | | | |
| Persistent root mechanism | | | |
| Undisclosed vulnerability that the vendor may patch (path disappears) | | | |
| Host-side driver change left installed | | | |
| Other | | | |

## 9a. Receiver-specific items (added in B008)

| Item | Answer | Evidence |
|---|---|---|
| Where the receiver code lives during a session (process it runs in; file on flash vs tmpfs/memory) | | |
| Control channel (files on the device vs in-band over the stream) | | |
| Stock processes stopped or replaced during a session (UI, liveview pipeline), and how they are restored on every exit path, including a crash | | |
| Listener bind address (all interfaces vs USB-link address only), client limit, authentication | | |
| Air-unit / radio state required during a session (e.g. O4 air unit must be off) and behaviour if it is on | | |
| Normal FPV flight after the session and after a power cycle (tested? how?) | | |
| Device-side idle timeout when the PC disappears | | |
| Fail-closed firmware gate (exact build) before anything is started | | |
| What a factory reset is known to clear and not clear (do not assume it clears `/vendor` or other non-user partitions) | | |

A filled example for one public tool is in [DEVICE_SAFETY_ASSESSMENT.md](DEVICE_SAFETY_ASSESSMENT.md) §1.

## 10. Summary for the reviewer

- **Category:**
  - (a) supported mechanism;
  - (b) unsupported access, but fully inventoried and reversible (M-level evidence in §3 and §7);
  - (c) unsupported access with persistent or undocumented changes.
- **Open "U" items that block review:**
- **What evidence would move it to the next category:**

*Fork-local template (b5n4d6975k-bit/shramko-goggles-link, B007). Our project does not run, reproduce or
deploy such tools (D-034, D-039). The template is offered for the maintainer's review process if it is
useful, and it creates no commitment for anyone.*
