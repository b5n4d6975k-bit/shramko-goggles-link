# Upstream contribution readiness (B006)

Two small, independent product changes for `AndriiShramko/shramko-goggles-link`. Both are on branches
in the fork only: **no PR has been opened**, and none will be without the owner's explicit approval.

| Branch | Base | Commit | Files | Verdict |
|---|---|---|---|---|
| `n3/upstream-name-normalization` | `upstream/main` `2c59118` (1.4.0+) | `d6ef33b` | `orchestrator/winpnp.py`, `tests/test_device_profiles.py` | **Ready**, pending owner approval and DCO confirmation |
| `n3/upstream-manifest-parsing` | `upstream/main` `2c59118` (1.4.0+) | `83d3245` | `orchestrator/duml.py`, `tests/test_duml_manifest.py` | **Ready**, pending owner approval and DCO confirmation |

B005 based both branches on `ae539e7`. B006 re-applied them onto current `upstream/main`: first
`79be78b` (1.4.0, 142 commits later), then `2c59118` after upstream moved on during B006. Neither touched
file changed upstream, and the rebases were clean. B006 also added the QA fixes below and a DCO
`Signed-off-by` line.

## 1. Test environment (B006 §6)

- **Ordinary clones** (`git clone --no-hardlinks`) in git-ignored `work/n3/qa/<name>`. They are outside
  any `.claude` directory.
- Full gates run through the fork-local wrapper `gates_guarded.py --root <clone>`: G1, G2, G5, G6 and
  LINKS via `scripts/gates.py` unchanged, plus G3 and G4 under `hwguard`, which guards that clone through
  `HWGUARD_ROOT`.
- No upstream test was changed, skipped or weakened.
- **Guard finding (D-038):** upstream 1.4.0 added `tests/test_libusb0_device.py`, which runs the real
  `Libusb0Link` and `WinUsbLink` classes on fake devices. Our guard stubbed those two classes, so 15 of
  its 18 tests failed under the guard **on pure `upstream/main` too**. That is a guard artefact, not a
  branch defect.
  - The guard no longer stubs the two classes. Every real entry point stays blocked
    (`_libusb0_backend`, `_find_dji_dll`, `usb.core.find`, `winpnp.interface_path`, `bind_winusb`,
    `run_elevated`), and DJI nodes stay hidden.
  - A negative check confirms this. An independent review is recorded in the B006 report.
  - Result: 18 of 18 pass on pure upstream.

**`test_scan_injection` (verified worktree-path artefact):**
- `scripts/scan_injection.py:is_steering()` flags any path containing `/.claude/` as an agent-steering
  file (NOTICE). `test_clean_fixture_gives_nothing` asserts that there is no NOTICE.
- The identical `tests/fixtures/scan/clean.md` copied under `…/.claude/x/` gives
  `0 hard, 1 notice ("agent-steering file changed")`. Under a plain path it gives `0 hard, 0 notice`.
- In the ordinary clones the test passes (results in §4). The B005 failures were caused only by the
  worktree path.

## 2. Independent review (agent B006-Q, read-only) and disposition

| ID | Finding | Disposition |
|---|---|---|
| B1 | No `Signed-off-by` (CONTRIBUTING.md requires DCO 1.1, `git commit -s`) | Fixed: both commits carry the sign-off of the fork's git identity. **The owner must confirm before any PR that they certify the DCO**, since a sign-off is a personal statement |
| S1 | `_chosen` did `dev['bus_name'].lower()`, which raises on a `None` bus name (pre-existing) | Fixed: `(dev['bus_name'] or '')`; test added |
| N1 | Docstring said "a DJI product can …" | Fixed: "Windows reports the DJI Goggles N3 as …" |
| S2 | Failure modes not tested | Fixed: 10 new tests (truncation, length-field mismatch, remaining counter, duplicate and reordered chunks, interleaved other commands, degenerate frames, 256-byte chunks, version only from `<dji>`, non-ASCII bytes, identity unchanged) |
| S3 | `version=` fallback would take any element's attribute after `<dji` | Fixed: only the `<dji …>` start tag is read; tests added |
| S4 | 130-character line with a lost continuation | Fixed: a named `is_chunk` condition with parentheses |
| S5 | The chunk header is stripped only when its length field matches; real-stream assumption | **Resolved on real data:** all 28 `00/4f` replies in the two local N3 captures (S2, S3) pass the check, and `remaining` counts down to 0 |
| N3 | `reassemble_payload` duplicates the frame walk of `reassemble` | Kept on purpose (`reassemble` unchanged); mentioned in the PR text |
| N4 | No CRC check (same as `reassemble`) | Documented in the docstring; no CRC claim is made |
| — | Docstring said "validated" | Changed to "plausible: status 0 and a length field equal to the data that follows" |

**Reviewer-verified:**
- Callers of all four changed `winpnp` functions and of `parse_version` behave the same for Goggles 3
  names and replies.
- `device_profiles._name_code` already classified `Goggles_N3 -x` as `zv300` / `not_zv902`, so the
  refusal does not depend on this change.
- Nothing transmitted to goggles changes: `enable_plan()`, `frame()` and the plan packets are
  untouched.
- One intended behaviour change: a reply carrying `version="x"` but no `<dji` start tag now yields no
  firmware. Only `last['firmware']` is affected, not any gate.

## 3. Real-data check (manifest branch)

The branch's `parse_version()` on the real N3 0900 manifest replies (local captures, never committed)
gives `('zv300', '01.00.0900')` for both the 00/4f replies alone and all inbound frames.
`parse_identity` gives `zv300`, unchanged.

## 4. Gate results (isolated clones, guarded)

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

## 5. PR descriptions (drafts; not submitted)

### PR 1 — Normalise DJI bus names with a space before the dash

> Windows reports the DJI Goggles N3 bus name as `Goggles_N3 -<serial>`, with a space before the dash.
> `--goggles Goggles_N3` therefore did not match in `winpnp._chosen`, and `goggles_name()`,
> `usb_label()` and `known_goggles()` kept a trailing space.
>
> This adds `winpnp.short_name()` (the name before the first `-`, stripped) and uses it in those four
> places. `_chosen` also tolerates a node without a bus name.
>
> Goggles 3 names (`Goggles3-<serial>`) are unchanged. The N3 is still classified `zv300` /
> `not_zv902` and refused before any packet: the new test asserts that.
>
> The N3 bus name comes from one N3 (firmware 01.00.0900) on Windows 11 in our fork; we know you
> have no N3 to check it. Fake-based tests only; no hardware needed.
>
> Signed-off-by is on the commit (DCO 1.1).

### PR 2 — Manifest parsing: drop DUML and chunk headers, ignore the XML declaration's version

> `parse_version()` reassembled multi-frame `00/4f` replies with the DUML command header and each
> 9-byte chunk header still inside the text. A value that crossed a chunk boundary could come out
> corrupted. Its `version="` fallback also matched `<?xml version="1.0"`.
>
> - New `duml.reassemble_payload()`: frame payloads only. A `00/4f` chunk header (status 0, length field
>   equal to the data) is dropped; anything else is kept as is.
> - `parse_version()` tries it first, then the previous two sources.
> - The `version=` fallback is read only from the `<dji …>` start tag.
> - `reassemble()` and `parse_identity()` are unchanged. The frame walk is duplicated on purpose so that
>   `reassemble()` stays untouched.
> - No CRC check, as before.
>
> Tested with fakes for boundary sweeps and the failure modes listed above. On our N3 (0900) the 14 real
> manifest replies parse to `('zv300', '01.00.0900')`, and all 14 chunk headers pass the check. Nothing
> sent to the goggles changes.
>
> Signed-off-by is on the commit (DCO 1.1).

## 6. Not changed: libusb0 product string

With DJI's `libusb0_device`, each interface's iProduct is the interface string (`BULK Interface`), so
`_libusb0_links` name matching with `bus_name`/`strict` may skip it. It was observed on the N3 only.
There is no Goggles 3 evidence, so no change was made. It is a question in the maintainer message.

## 7. Before opening the PRs (owner)

1. Approve opening each PR. They are independent and can go separately.
2. Confirm that you certify the DCO for these commits (the sign-off is in your fork identity's name).
3. Preferably after the maintainer has seen the contact message. The maintainer asks contributors to
   discuss first in #10 or #7.

## 8. B007 status (2026-12-04)

- **Compatible with current upstream:**
  - Both branches rebased locally onto `upstream/main` `38d8ede`: `af71dc4` and `6acae9c`, not pushed.
  - The four new upstream commits touch only README and one unrelated test, and `merge-tree` is clean.
  - Full guarded gates were run with the hardened guard (B007 report §10).
- **Content check of the diffs:**
  - Only the two product files per branch.
  - No governance documents, captures, serials, personal paths or proprietary material.
  - The N3 guard is unchanged.
- **New evidence for PR 1:** upstream 1.4.0 itself logs `Goggles_N3 ` with a trailing space on our N3
  (issue #7 comment of 2026-12-04).
- **Submission:** waits for Andrii's response (B007 §5). It then needs:
  - the owner's explicit DCO certification;
  - separate approval of each PR;
  - a final rebase;
  - `gh pr create` from the fork branch to `AndriiShramko/shramko-goggles-link:main`, with the URL
    reported.
