# Firmware 01.00.0900 acquisition (B006)

Question: can the DJI Goggles N3 (`zv300`) firmware 01.00.0900 archive, or the four 0900 media files we
need from it, be obtained **legitimately**? Target archive: `V01.00.0900_zv300_dji_system.bin`,
222,156,800 B, SHA-256 `21e352920cecd774b3cf4d7cb9d62e9c6b3148b8613e76a0ba6d71eacd3d59e0`.

**Answer: no legitimate route was found.** Nothing was downloaded. The files we need are held by an
upstream researcher (Zethrus), and the cheapest legitimate route is to ask for them
(see [UPSTREAM_CONTACT_DRAFT.md](UPSTREAM_CONTACT_DRAFT.md), awaiting owner approval).

Constraints:
- No firmware update, refresh or downgrade.
- No bypass of access controls, no extraction of credentials.
- No connection to the goggles.
- **No contact with DJI** (owner decision D-032).

## 1. Official DJI software (agent B006-F, local, read-only)

| Checked | Result | Label |
|---|---|---|
| DJI Assistant 2 install dir (`app.asar` 192 MB, `DJIEngine`, drivers) | No firmware package; no file > 50 MB | Verified |
| `%APPDATA%`, `%LOCALAPPDATA%`, `%PROGRAMDATA%`, `%TEMP%`, Documents, Downloads, Desktop | No `*zv300*`, `*dji_system*`, `V01.00.0900*` or DJI `.bin/.tar/.sig` | Verified |
| Assistant logs (`Consumer\log\*.log`, `ui_ass2.log`) | Encrypted/obfuscated; no hostnames or versions readable; not decoded | Observed |
| Chromium cache of the app | No firmware list ever fetched (no `zv300`, `01.00.0900`, `firmware` hits) | Observed |
| Cookies, Local Storage | Deliberately not read | Policy |
| `app.asar` strings (not executed) | Knows the N3 (`zv300_gl`, own upgrade-fail string, entry flag `upgradable:!1`, route `#/upgrade`). Has a generic "Downgrade" UI string and an anti-rollback message. No "download/save firmware" string found | Verified (strings); meaning of the flags = Hypothesis |
| Assistant 2.1.42 release notes (DJI PDF) | N3 added in 2.1.30 (2024-11-06): activation, Firmware Update, Log Export. No download-only, save, rollback or downgrade feature for any device | Verified |
| DJI N3 download page and FAQ | Release notes and manuals only; no firmware files; nothing on rollback | Verified |
| Community reports | N3 cannot be rolled back after an upgrade (forum); DJI withdraws firmware files and refers downgrades to aftersales (undated, not N3-specific) | Reported |

**Conclusion (Verified for this PC):**
- Assistant's only N3 firmware function is **Firmware Update**, which flashes the goggles over USB to
  whatever version DJI's server offers.
- There is no documented download-only or save function.
- Running it to obtain a file would risk an unwanted flash. That is excluded.
- The version list comes from DJI's server at run time, so whether 0900 is offered cannot be known
  without running the app with the goggles connected. That is also excluded.

**Rejected from B006-F, with evidence:** the agent doubted that 01.00.0900 is a real N3 version, because
of a forum thread. It is real: the owner's N3 reports `zv300` / `01.00.0900` (with `ZV300_E3T`
10.00.59.41) in its own manifest (B004 Stage 2, `evidence/b004-stage2-summary.json`) and in the
goggles' menu. The firmware's release notes also say it adds DJI Avata 360 support.

## 2. Third-party sources (agent B006-R and lead; new angles only)

| Source | Result | Label |
|---|---|---|
| Upstream git history | Commit `013810b` (2026-12-01) removed three page links and three `/download` links to the third-party mirror `aerotab.ru/hackdji/firmware/ddd-6768-zv300-01-00-0900` (and 0600, 1000), plus DJI CDN links to DJI Fly and Assistant. Stated reasons: unofficial, signatures not authenticated, non-DJI host. **This corrects B005**, which called the page unfindable | Verified (local git) |
| aerotab pages (HTML only; no `/download` fetched) | Live. A "HackDJI research catalog" listing `V01.00.0900_zv300_dji_system.bin`: 222,156,800 B, the same SHA-256 as above, "DDD" date 2026-04-12, three members (cfg 01.00.09.00, 1403 v48.00.07.47, 2805 v10.00.59.41_20260325). Also lists 1000 and 0600. No DJI signature validation, no uploader or origin claim | Verified (page content); authenticity unknown |
| Zethrus's fork (pack source, `28df475`) | 20 `N3_*.md` with evidence JSON. No 0900 config extracts committed. Zethrus compared the 0900 and 1000 images, so they **hold** the extracted files | Verified (repo); holding = Reported |
| Exact-name web searches (`secondary_liveview_pipe`, `latency_first_lvpipe`, `dji_media_service.json`) | No public hits; GitHub code search needs auth | Verified (no hits) |
| E420Z, plisek98 docs | No target files; E420Z documents other 0900 media details (see B006 report §6) | Reported |
| LAP87 | Agent R found nothing; **corrected:** LAP87 supplied the N3 firmware matrix 0112–1300 (upstream #70, per Andrii in #7) | Reported (maintainer) |
| @alkeridrorto-ops (issue #7, 2026-12-03) | Unpacked the 0900 archive and checked `system.img`; Ghidra notes on `commands.json`, `libapp_util.so`, `libWorkModeRemotePlayback.so` (B006 report §4.1). A second holder of the 0900 files | Reported (public comment) |

## 3. Options and recommendation

| Option | Legitimacy | Risk | Status |
|---|---|---|---|
| A. Ask Zethrus or @alkeridrorto-ops (both hold unpacked 0900) for the small 0900 text files, or a summary | Researcher-to-researcher sharing of config text; the smallest artefact | Low | **Recommended**; in the revision-3 draft, awaiting owner approval |
| B. Download the 222 MB archive from the aerotab mirror | Unofficial host; upstream deliberately removed the links; hash = identity with upstream's copy, **not** DJI authentication | Medium (provenance, licence) | Not done; would need an explicit owner decision (trigger T4) |
| C. DJI Assistant | No download-only function; running it risks a flash | High | Excluded |
| D. Ask DJI | — | — | Excluded by D-032 |

If B is ever approved, the reviewed toolchain and isolation plan from B005 apply unchanged
([MEDIA_ARCHITECTURE_0900.md](MEDIA_ARCHITECTURE_0900.md) §7). The archive would stay in git-ignored
`work/n3/firmware/0900/`, never executed and never published.
