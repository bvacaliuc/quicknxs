# Plan: `gpl-v3-declared` — the program states its licence again: GPL v3, as its author declared it, with the notices the licence asks of a modified version

**Campaign:** `liqref` · **Leaf:** `gpl-v3-declared` (K23; refs `triage/gpl-v3-declared`, `feature/gpl-v3-declared`, `qa/gpl-v3-declared`) ·
**Status:** dispatched 2026-12-07 as v1, attempt 1 of 3 ·
**Base:** `feature/liqref` @ `fbd8672`: the feature branch is cut from the base itself, not from a work item; before the `qa/` tag it takes K22's change by one regular merge (D-10) ·
**PR:** draft into `feature/liqref` on the fork; only the human merges; merged after K22's request (#23) and before K1's (#22) ·
**Requirement:** none of R1 to R17: the repository's own licence, decided by the maintainer · **Review domains:** design (block), security (advise) ·
**Gate:** the base has no `pixi run gate` yet (K1 brings it). What is run instead is in section 8.

Campaign: liqref

## Declared scope

**In.** Six files.

1. `LICENSE` (new, at the root): the Free Software Foundation's text of the GNU General Public License,
   version 3, unchanged. One file, one hash (B1).
2. `pyproject.toml`: in `[project]`, the two keys `license = "GPL-3.0-only"` and `license-files = ["LICENSE"]`;
   in `[build-system]`, the floor of setuptools raised to a version that reads them (B2).
3. `pixi.lock`: the one line that records the hash of the project's own packaging files, written by pixi
   0.60.0. The lock stays in format 6 (B3).
4. `README.md`: a section "License" at the end, with the text of B4.
5. `quicknxs/main_gui.py`: the string that `aboutDialog` shows gains the five lines of B5. That string only.
6. `tests/license_test.py` (new): four tests, one for each place the licence is stated (B6).

**Out.**

- Every other file and every other line of those files. In particular:
  - no header is added to any source file. The licence's appendix advises one; no condition of the licence
    asks for it, and the original had none (D-9);
  - `setup.py` stays the shim it is. The three lines the migration removed are quoted in the README, not put
    back as code (D-9);
  - `doc/`, whose own copyright line is as the original wrote it; `MANIFEST.in`; `tests/main_gui_test.py`.
- Who holds the copyright in the fork's own changes; the `authors` and `maintainers` of the package's
  metadata; a wider grant ("or any later version"). Each is the maintainer's to state. Nothing is written
  for them (D-3, D-4).
- The library that K1 copies in: it is not in the base, it is unmodified, and it keeps its own `LICENSE`.
- `quicknxs_v1.egg-info/`, which an install rewrites: restored after an install, never committed. The tracked
  `PKG-INFO` therefore stays without the licence; what becomes of that directory is with the maintainer.
- The repository's default branch and its other long-lived branches: the licence reaches them when the
  maintainer merges onward.
- MAGREF's reduction: no line of it changes. The one file of `quicknxs/` in the scope is the GUI's, and in it
  one string.
- Anything of the campaign's reference.

## 1. Request and symptom

The repository is public and states no licence. Its author declared one, "GPL v3", in the original's
`setup.py`; the fork's move to `pyproject.toml` dropped those lines, and no licence file ever existed, here or
upstream. K1 brings in a copy of a library under GPL 3.0, which made the question visible.

The maintainer decided: the fork keeps the same GPL v3 licence as the original, and the adjustments that the
licence requires of a modified version are to be made. This work item makes them, on the base, before K1.

## 2. Verified facts (2026-12-07; the base `fbd8672` unless another commit is named)

| # | Fact | Where |
|---|---|---|
| V1 | The repository is a fork of `aglavic/quicknxs`. GitHub reads no licence for either: neither has a licence file | `gh repo view` of both, `licenseInfo` |
| V2 | Before the migration, `setup.py` held `__author__="Artur Glavic"`, `__copyright__="Copyright 2012-2015"`, `__license__="GPL v3"`. Of the three, only the author was handed to `setup()`: the licence was never in the package's metadata | `3ae8356^:setup.py:20-22, 129-144` |
| V3 | The commit `3ae8356` (2026-02-10) made `setup.py` a shim and wrote `pyproject.toml` without a licence. Since then no line of the tree states the program's licence | `git show --stat 3ae8356`; a search of the base for the words licence, copyright, GPL, warranty |
| V4 | The other notices the tree had before the migration are unchanged at the base: `doc/conf.py:48`, `quicknxs/mpfit.py:403-407`, `quicknxs/buzhug/buzhug.py:3`, `doc/buzhug.rst:6`. A vendored `configobj.py` and its notice left together: the file is no longer in the tree | the same search at `3ae8356^` and at the base |
| V5 | The original's branch tips `master` (`742c8e5`, 2018-08-13) and `py3_qt5` (`8604e7b`, 2017-07-28) are both in the base's history; `py3_qt5` was merged on 2026-02-10 (`c16a3db`). The fork's own commits begin on 2026-02-08 (`d7f9689`) | `git ls-remote` of the original; `git merge-base --is-ancestor`; `git log --reverse 742c8e5..fbd8672` |
| V6 | `aboutDialog` shows the program's name, its version and the versions of six libraries. It shows no copyright, no word on warranty and no licence, and showed none before the migration. It uses `self` only as the message box's parent | `quicknxs/main_gui.py:3158-3183`; `3ae8356^:quicknxs/main_gui.py:2492-2516` |
| V7 | The string of `aboutDialog` is filled with `%`: eight `%s`. A `%` in an added line would break it. Two tests already call the dialog with the message box replaced | `quicknxs/main_gui.py:3170-3183`; `tests/main_gui_test.py:363-378` |
| V8 | The build backend is setuptools; the lock holds 82.0.0. With it, `license = "GPL-3.0-only"` and `license-files = ["LICENSE"]` give the metadata `License-Expression: GPL-3.0-only` and `License-File: LICENSE`, and the built metadata carries the file as `licenses/LICENSE`, for a normal and for an editable build. The older table form is deprecated: setuptools' own message gives 2027-02-18 as its end and says the string form is read from 77.0.0 on | `pyproject.toml:22-24`; `pixi.lock`; a scratch project built with that setuptools |
| V9 | For the project's own entry (`- pypi: ./`), the lock records `sha256`: the SHA-256 of `pyproject.toml`, `setup.py` and `setup.cfg`, concatenated in that order. It holds at the base (`62054a2f…`) and at K1's tip. The CI installs locked, so a changed `pyproject.toml` with the old line fails the install | `pixi.lock:2728-2733`; `cat pyproject.toml setup.py setup.cfg \| sha256sum`; the action's `locked` input |
| V10 | In a test run, `importlib.metadata.distribution("quicknxs-v1")` returns the tracked `quicknxs_v1.egg-info` at the root, not the installed metadata: `tests/` is a package, so pytest puts the root first on the path. The installed metadata is the one `quicknxs_v1-*.dist-info` directory in the environment's `site-packages` | tried in the subject's environment with the root first on the path |
| V11 | The Free Software Foundation's text, as GNU packages ship it in their `COPYING`: 674 lines, 35147 bytes, SHA-256 `8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903`. The copy K1's library carries differs from it in three lines of the appendix (placeholders written with braces): it is not the text for the root | `COPYING` of GNU bash on the planning host, identical in 44 packages there; `diff` against the library's file at K1's tip |
| V12 | The lines this plan adds to `pyproject.toml` merge with K1's changes to that file without a conflict. The lock's one line conflicts by construction when K1's branch later takes the base: both sides change it | `git merge-tree` of a simulated tree with K1's tip `c4b04b3` |

## 3. Design — behaviours

| # | Behaviour | Values |
|---|---|---|
| B1 | **The licence text is at the root.** `LICENSE` is the text of V11, byte for byte | one file; SHA-256 `8ceb4b9e…` (V11) |
| B2 | **The package's metadata names the licence.** `[project]` holds `license = "GPL-3.0-only"` and `license-files = ["LICENSE"]`, after `description`. `[build-system]` requires `setuptools>=77.0.3`. The installed package's metadata then holds `License-Expression: GPL-3.0-only` and `License-File: LICENSE`, and carries the file, equal to the root's | the two keys; the one floor; the two metadata fields; the carried file |
| B3 | **The lock follows, in one line.** The `sha256` of the project's own entry is the SHA-256 of the three files of V9 as they are on the branch. It is written by pixi 0.60.0. The lock's first line stays `version: 6`, and no other line of the lock changes | one line |
| B4 | **The README carries the notices.** A section `## License` at the end of `README.md`, with exactly the text below | the text below |
| B5 | **The About dialog shows the legal notices.** The string of `aboutDialog` gains, after the line of HDF5 and one empty line, exactly the five lines below. No `%` is in them. Nothing else of the method changes | the five lines below |
| B6 | **Each place is held by a test** in `tests/license_test.py`: T1 the root file's hash; T2 the installed metadata, read from the `.dist-info` directory in `site-packages` (V10), its two fields and the carried file's hash; T3 the About text, taken by replacing the message box's `about` and calling `aboutDialog` with a stand-in for `self`, no main window built; T4 the README's section. Each fails when its place is taken away | T1 to T4; the strings each looks for are listed below |
| B7 | **Nothing else changes.** Apart from what the merge of K22 brings (D-10), the branch differs from the base in the six files of the declared scope | — |

**The text of B4** (the section, as it is to stand in `README.md`):

````markdown
## License

QuickNXS v1 is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License as published by the Free Software Foundation, version 3 of the License
(SPDX: `GPL-3.0-only`). The full text is in the file [LICENSE](LICENSE).

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public
License for more details.

### Origin and changes

This repository is a modified version of QuickNXS by Artur Glavic
(<https://github.com/aglavic/quicknxs>). The original declared, in its `setup.py`:

    __author__="Artur Glavic"
    __copyright__="Copyright 2012-2015"
    __license__="GPL v3"

This fork starts from the original's branches `master` (commit `742c8e5`, 2018-08-13) and `py3_qt5`
(commit `8604e7b`, 2017-07-28). It has been modified since 2026-02-08: the port to Python 3 and Qt 5,
which the original began on its branch `py3_qt5`, was carried through; the environment and the build are
managed with pixi; and the program is developed further. The history of this repository records every
change with its author and its date.

Parts that come from other projects keep their own notices in their files or directories:
`quicknxs/mpfit.py`, `quicknxs/buzhug/`, and any directory that carries its own `LICENSE` file.
````

**The five lines of B5** (after the line `  HDF5 %s` and one empty line):

```text
Copyright 2012-2015 Artur Glavic. Modified in this fork since 2026-02-08 (see README.md).
This program comes with ABSOLUTELY NO WARRANTY.
This is free software: you may redistribute it and/or modify it under the terms of
the GNU General Public License, version 3. The license text is in the file LICENSE
that comes with this program, and at https://www.gnu.org/licenses/gpl-3.0.html
```

**The strings the tests look for.**

- T3, in the About text: `Copyright 2012-2015 Artur Glavic`; `2026-02-08`; `ABSOLUTELY NO WARRANTY`;
  `GNU General Public License, version 3`; `LICENSE`; `https://www.gnu.org/licenses/`.
- T4, in the README: `## License`; `GNU General Public License`; `version 3 of the License`; `GPL-3.0-only`;
  `(LICENSE)`; `WITHOUT ANY WARRANTY`; `https://github.com/aglavic/quicknxs`; `__author__="Artur Glavic"`;
  `__copyright__="Copyright 2012-2015"`; `__license__="GPL v3"`; `742c8e5`; `2018-08-13`; `8604e7b`;
  `2017-07-28`; `2026-02-08`.

## 4. Files to change

| File | What |
|---|---|
| `LICENSE` (new) | B1 |
| `pyproject.toml` | B2: two keys in `[project]`, one floor in `[build-system]` |
| `pixi.lock` | B3: one line |
| `README.md` | B4: one section at the end |
| `quicknxs/main_gui.py` | B5: five lines and one empty line in one string |
| `tests/license_test.py` (new) | B6: T1 to T4 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | the licence text is altered on the way in: an editor strips or converts something, or another variant is taken (the library's copy, a text with other addresses) | common | T1 fails: the hash is not the one of V11 | B1; T1, M1 |
| 2 | the licence is written in a form the build does not read, or the floor is left where a setuptools below it cannot read the file | edge | the install fails, or the metadata lacks the two fields: T2 fails | B2; T2, G2 |
| 3 | the lock's line is left as it was | common: it is easy to forget | the locked install fails, in a clean worktree and in the CI; the line is not the hash of the three files | B3; G2, M5 |
| 4 | the lock is written by a newer pixi | common on a host with one | its first line is no longer `version: 6`, or more than one line changes: not committed | B3; G2 |
| 5 | pixi 0.60.0 changes more of the lock than the one line | edge | the Developer stops and reports what changed; nothing more than the one line is committed without the Analyst's word | B3; G2 |
| 6 | a `%` in a line added to the About string | edge | the two existing About tests raise; T3 fails | V7; T3 |
| 7 | the metadata test reads the tracked `quicknxs_v1.egg-info` and not what is installed | common: it is what `importlib.metadata` returns first | T2 reads the `.dist-info` directory in `site-packages`, by its place | V10; B6 |
| 8 | the suite is run in an environment installed before this change | common | T2 fails, rightly: that environment's metadata names no licence. After `pixi install` it passes | T2, M2 |
| 9 | a sentence of the README says something the history does not show | edge | each fact of the section is one of V2 to V5, and the text is fixed here; a changed fact fails T4 | B4; T4, M3 |
| 10 | the notices are dropped again by a later change, as the migration dropped them once | the case this work item exists for | T1 to T4 fail in the CI | B6 |
| 11 | MAGREF's reduction changes | not expected: no line of it is touched | `git diff -- quicknxs/` shows one string of `quicknxs/main_gui.py`; the suite passes as at the base | B7; G3, G4 |
| 12 | K1's branch takes the base afterwards and the lock conflicts | certain (V12) | not this work item's to resolve: said in the request's text (acceptance 9). The line is written again by pixi 0.60.0 on that merge and equals the hash of the merged three files | — |

## 6. Red-Green seed

The four tests are written first and fail at the base, each for its own reason: T1 no `LICENSE`; T2 no licence
in the installed metadata; T3 no notice in the About text; T4 no section in the README. Then the six files.

What is run on the branch and written, with its output, in a commit body and with the verdict:

- **G1 (B1)** `sha256sum LICENSE` gives the hash of V11.
- **G2 (B2, B3)** `head -1 pixi.lock` is `version: 6`. The lock's diff against the base is the one `sha256`
  line of the entry `- pypi: ./`. Its value equals `cat pyproject.toml setup.py setup.cfg | sha256sum`. In a
  clean worktree of the branch, `pixi install --locked` with pixi 0.60.0 exits zero. Then, from a directory
  that is not the repository's root, the installed metadata shows the two fields of B2.
- **G3 (B7)** against the commit of K22 that the branch merged (D-10), `git diff --stat` lists the six files
  only; `git diff -- quicknxs/` shows only the added lines of the About string.
- **G4** the suite: `pixi run pytest` passes; it collects the base's tests and four more.
- **G5** `pixi run ruff check quicknxs/` returns zero.
- **G6** the repository's CI on the pushed branch: `lint` and `test` both green.

## 7. Mutate-once gate

| # | Clause | Test | Mutation | Shown |
|---|---|---|---|---|
| M1 | B1 | T1 | one character of `LICENSE` changed | T1 fails |
| M2 | B2 | T2 | the environment as installed from the base, before this change | T2 fails there and passes after the install from the branch |
| M3 | B4 | T4 | one of the dates taken out of the README's section | T4 fails and names the string |
| M4 | B5 | T3 | the line of the warranty taken out of the About string | T3 fails and names the string |
| M5 | B3 | G2 | the lock's line set back to the base's value | the hash no longer equals that of the three files, and the locked install fails |

## 8. Acceptance criteria

1. `LICENSE` has the hash of V11 (G1).
2. `pyproject.toml` holds the two keys and the floor of B2, and nothing else of it changes.
3. The lock: format 6, one line changed, equal to the hash of the three files; a locked install with pixi
   0.60.0 exits zero in a clean worktree (G2).
4. The README's section and the About's five lines are the texts of section 3, character for character.
5. T1 to T4 pass; M1 to M5 are shown.
6. `pixi run pytest` passes with the base's tests and four more; `pixi run ruff check quicknxs/` returns zero.
7. The repository's CI on the pushed branch: `lint` and `test` both green.
8. G3 holds: six files, and in `quicknxs/` one string. Nothing of the reference is in the diff, the commit
   messages, the branch name or the pull request's text.
9. The pull request's text says:
   - that it is to be merged after K22's request and before K1's;
   - that K1's branch then takes the base by one regular merge, in which the lock's one line conflicts by
     construction and is written again by pixi 0.60.0 (V12);
   - the two readings left to the maintainer: `GPL-3.0-only` (D-3), and no line about who holds the copyright
     in the fork's own changes (D-4);
   - that the About dialog gains notices the licence does not strictly ask of this fork (D-2);
   - that the tracked `quicknxs_v1.egg-info/PKG-INFO` does not carry the licence, being a generated file whose
     fate is with the maintainer;
   - that GitHub reads a repository's licence from its default branch, which this request does not reach.

## 9. Learnings relied on

From K1 (the ledger's `plans/liqref-engine-environment-learning.md`): push the branch early and read the
repository's CI before the `qa/` tag; a clean-worktree locked install is the check that a lock and a manifest
agree. From K22: where the base has no gate, the commands of section 8 are the gate, each run again by the
Integrator.

## 10. Decisions

- **D-1 — what the licence asks, and where each is met.** Section 4 of the GPL v3: give every recipient a copy
  of the licence (B1), publish an appropriate copyright notice and keep the notices intact (B4 quotes the
  original's three lines as they stood). Section 5, for a modified version that is conveyed: (a) prominent
  notices that it was modified, with a date (B4, and one line of B5); (b) prominent notices that it is released
  under this licence (B4, B2, B5); (c) the whole work under this licence (the first sentence of B4; B2);
  (d) the interface's legal notices (B5; see D-2).
- **D-2 — the About dialog.** Section 5(d) says that where the original's interface displayed no such notices,
  the modified work "need not make them do so"; the original's About displayed none (V6). The backlog's row
  asks for them all the same, and they are what the licence's section 0 calls Appropriate Legal Notices: the
  copyright, that there is no warranty, that the work may be conveyed under this licence, and where the
  licence can be read. So the About gains them: one string of the GUI's file, and no line of the reduction.
- **D-3 — `GPL-3.0-only`.** The original wrote "GPL v3" and named no later version. A permission to use later
  versions is the copyright holders' to give, and nobody has given it. If the maintainer says otherwise, one
  key and two sentences change.
- **D-4 — nothing is claimed for the fork's own changes.** Who holds the copyright in them, and who the
  package's authors and maintainers are, is for the maintainer to state. The README says that the work was
  modified, since when, and where each change is recorded; the licence asks for that much.
- **D-5 — the Free Software Foundation's text, not the library's copy.** The licence's own first lines allow
  verbatim copies only. The copy K1's library carries has three lines of the appendix rewritten (V11).
- **D-6 — the string form, and a floor that tells the truth.** The table form still builds but is on its way
  out (V8). With the string form, a setuptools below 77 cannot read the file, so the floor moves with it.
  77.0.3 is this plan's choice, a few releases after the form's first.
- **D-7 — the lock's one line.** It is not a choice: the lock records a hash of the packaging files (V9), and
  the CI installs locked. The rule that gives its value needs no tool, so the line can be checked by anyone.
- **D-8 — a test for each place.** The declaration was lost once without anyone noticing. T2 reads the
  installed metadata by its place, because the first metadata Python finds in a test run is the stale tracked
  copy (V10). T3 builds no main window: the dialog's method needs none (V6).
- **D-9 — no headers in source files, and `setup.py` as it is.** The original had no headers; adding them to
  every file would touch MAGREF's code for a notice the README and the About already carry. The three lines
  that were in `setup.py` did nothing there but state; the README states them now, quoted.
- **D-10 — cut from the base, with K22's change merged in before the tag.** The base's lint is red on two
  lines that K22 repairs, and this work item's CI must be green. So before the `qa/` tag the branch takes
  K22's change by one regular merge: of a commit of K22 that has passed (`e5f888a` has), or of the base once
  the maintainer has merged K22 there. The maintainer merges K22's request first, then this one.
- **D-11 — the wording is fixed here.** The README's section and the About's lines are legal notices; one
  wording is reviewed, and the Developer copies it.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| the licence text at the root, unchanged | B1 | T1, G1 | M1 |
| the package's metadata names the licence and carries the file | B2 | T2, G2 | M2 |
| the lock follows in one line, format 6 | B3 | G2 | M5 |
| the README carries the notices | B4 | T4 | M3 |
| the About dialog shows the legal notices | B5 | T3 | M4 |
| each place is held by a test | B6 | T1 to T4 | M1 to M4 |
| nothing else changes | B7 | G3, G4 | — |

## Revision history

- **v1 — 2026-12-07, dispatched, attempt 1 of 3.** The maintainer's decision on the licence; the backlog's row
  K23. Read at the base `fbd8672`.
