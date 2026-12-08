# Plan: `liqref-engine-environment` — the environment that carries the LIQREF library is decided and locked, the gate exists, and the MAGREF baseline is recorded before any source edit

**Campaign:** `liqref` · **Leaf:** `liqref-engine-environment` (K1; refs `triage/liqref-engine-environment-v5` for the merge of the base, which is not an attempt; `triage/liqref-engine-environment`, `feature/liqref-engine-environment`, `qa/liqref-engine-environment`) ·
**Status:** closed by the maintainer's decision, 2026-12-06: accepted as built at `3a14159`, the fourth attempt. The three items of the fourth rejection are out of this work item's scope and are the work item `liqref-leak-leg-unreadable-content`'s. What is left to deliver is the same tree without `todo.md`, and the `qa/` tag ("How this work item closes"). v1 to v4 each passed the gate and were rejected at the review gate (the `todo.md` at the feature branch's tips `60a4a9a`, `065e979`, `47109a3` and `79e556a`) ·
**Base:** `feature/liqref` @ `fbd8672`; the closing commit goes on `feature/liqref-engine-environment` @ `79e556a`, the existing branch with the fourth rejection's `todo.md` on top ·
**PR:** draft into `feature/liqref` on the fork; only the human merges; no auto-merge ·
**Requirements:** R14; R2 as far as the baseline · **Review domains:** design (block), test (block), numerical (block), security (block, on the private reference only) ·
**Gate:** `pixi run gate` from the repository root. This work item creates it.

Campaign: liqref

This file is public: it rides `triage/liqref-engine-environment` on the subject. It names an entry of the
campaign's reference by its row number or by the purpose label of its list of test runs, and nothing else.
What needs more is in the campaign's ledger, named here by file.

## Declared scope

**In.**

1. `pyproject.toml` and `pixi.lock`: the library enters the environment in the form section 3 decides (B1);
   the version constraints of the environment's other dependencies, where the solve needs them changed (B1);
   `versioningit` enters it (B7) and `orsopy` (B12); the tasks `gate` and `liqref-reference` (B2, B6). In
   the copy form also: the lint's exclusion of the copied files and, where a copied file raises a warning
   when it is imported, one entry of the suite's warning filter that names that module (B1).
2. `.gitignore`: what pixi creates under `.pixi/` (B8).
3. `tests/__init__.py`: the offscreen platform is chosen before any test module is imported (B4).
4. New `gate/`: the gate's entry, its legs `suite`, `ground-truth` and `reference-leak`, the MAGREF baseline
   recorder and its comparison, the reference set-up helper (B2, B3, B5, B6, B9, B10).
5. New `tests/gate_test.py`: the pins of section 7 that need no facility.
6. New `doc/liqref-engine-environment.md`: the decision of B1 with what was tried, and how a seat prepares
   the two directories of B6.

**Out.**

- Mantid, in any form and by any way in (B11).
- Every file under `quicknxs/` in the source form of B1. In the copy form only new files under
  `quicknxs/liqref_engine/`: the copy, which is not edited, and one module of the subject's own that makes
  it importable. No existing file of the package changes in either form.
- The adapter and any LIQREF reduction through the program's own code (K2); the MAGREF leg of the gate (K3);
  the gate's legs for ORSO and for runs before 2024 (K15, K16).
- The repository's CI workflow. A form the workflow cannot install as it is fails criterion (a), and the
  next form is tried; the workflow is not edited (section 5, rows 9 and 17).
- `quicknxs_v1.egg-info/PKG-INFO`: the install rewrites its version line; it is restored, never committed.
- Any change to the library, and any file of the campaign's reference.

## How this work item closes (the maintainer's decision, 2026-12-06)

The fourth attempt at `3a14159` passed the gate, rebuilt independently, and was rejected at the review gate on
three items (`todo.md` at the feature branch's tip `79e556a`). The cap and its one extension were used, and the
work item was escalated a second time (`plans/liqref-engine-environment-escalate.md`). The maintainer decided:
this work item is accepted as built at `3a14159`, and the three items become a work item of their own,
`liqref-leak-leg-unreadable-content`. The ledger holds the words. Where this section and the earlier ones
differ, this section holds.

**Declared scope of the closing.**

- **In.** One commit on the feature branch that removes `todo.md`; its tree is the tree of `3a14159`. Then the
  `qa/` tag.
- **Out.** Everything else. No file of `3a14159` is changed. The three items of the fourth rejection are not
  asked here: (1) a tracked file changed in the working tree whose directory cannot be searched; (2) the pin
  of a symbolic link to a file whose target path holds a token; (3) the pin of the recipes' nine-digit
  hashes. A finding against the build at `3a14159` that is not a demonstrated harm goes to that work item if
  it is one of the three, and otherwise to the ledger's list of limits (`todo-k1-gate-known-limits.md`); it is
  named in the draft request and does not hold this work item.

**What the clauses say now.** They are restated as what was built and shown at `3a14159`.

| Where | It said | It says now |
|---|---|---|
| B9; "What v4 asks", item 2 | added content that cannot be read makes the leg unable to run: a committed file, a tracked file changed in the working tree, an untracked regular file | the same, for a tracked file that cannot be read by its own mode. A tracked file that git reports as deleted because its directory cannot be searched is passed over: the other work item asks it |
| T39; "What v4 asks", item 2 | an untracked symbolic link to a file, to a directory and to nothing is read as the path it points to: a made-up token in that path is a finding | a link to a directory and a link to nothing are pinned so; a link to a file is pinned as not read through. The pin of a token in the target path of a link to a file is the other work item's |
| T27; "What v4 asks", item 5 | T27 pins each recipe field the document lists | each but the nine-digit hashes, which the leg reads and no test pins: the other work item's |

**Acceptance of the closing** (acceptance 15). The gate passes at the closing commit; `git diff 3a14159 <the
closing commit>` is empty; no `todo.md` is in the tree at the `qa/` tag; the draft request names the three
items and the work item that carries them.

## What v4 asks (attempt 4: the one extension of the cap, granted by the maintainer)

v3 at `37af210` passed the gate, rebuilt independently, and was rejected at the review gate on three items
(`todo.md` at the feature branch's tip `47109a3`). The cap of three attempts was reached and the work item was
escalated (`plans/liqref-engine-environment-escalate.md`); the maintainer granted one more attempt, narrow. What
that `todo.md` lists as right in v3 stands and is not redone. Where this section and the earlier ones differ,
this section holds.

v4 asks the three items, and two things beside them that the same review named and that would be the next to
block: the tests' margins on a loaded node, and two pins that do not tell their case apart. Nothing else.

| # | Clause | What is asked (behaviour) | Values | Tests | Mutations |
|---|---|---|---|---|---|
| 1 | B10, acceptance 13 | T37 takes the value it did not take: the mount recovering before the row's result. (a) The mount does not answer while the row reads, and answers before the row's result comes back: the row's failure stands. (b) The mount answers when the row is handed out, and fails before the row's result: the host's | (a) and (b), each for a row that raised with no number and for a row ended at its bound | T37 | M42 |
| 2 | B9, acceptance 2 | added content that cannot be read makes the leg unable to run, and the leg says which path: a committed file, a tracked file changed in the working tree, an untracked regular file. An untracked symbolic link is read as git would add it, as the path it points to, not through it. An untracked path that git cannot add (a FIFO, a socket, a device) is not opened: the leg names it and goes on. The document and the description in the code say this and no more | the three kinds of content that cannot be read; a link to a file, to a directory and to nothing; a FIFO | T39 | M43 |
| 3 | B9 | the whole of each commit's message is read, whatever characters it holds | a message whose token stands on a line after a line that holds the control character of the rejection's reproduction | T9 | M44 |
| 4 | section 6 | no test asserts an elapsed time: T34 shows that the wait ended by the row being reported as not ended and by the worker that slept being gone; its own limit is the only clock. Each test that starts worker processes or makes a record has a limit of at least ten times its time alone; the mutation ledger gives both numbers | — | T24, T34 to T37, T39, and any other that does | — |
| 5 | section 7 | two pins tell their case apart: T24's case that is raised inside a worker from a system error carries one of the host's numbers, with a probe that answers, so that it is a host error only if the chain arrives; T27 pins each recipe field the document lists, one made-up number in each | as named | T24, T27 | M45 |

Not asked: the rejection's other advisories. They stay on the ledger's list for the maintainer
(`todo-k1-gate-known-limits.md`) and go into the draft request's body as the review gate wrote them.

## What v3 asks (attempt 3 of 3, the last)

v2 at `5500178` passed the gate, rebuilt independently, and was rejected at the review gate on five items, each
against a clause of this plan. Their reproductions are in `todo.md` at the feature branch's tip `065e979` and are
part of this work order: each is run again after the fix and gives the opposite result. What that `todo.md`
lists as right in v2 stands and is not redone. Where this section and "What v2 asks" differ, this section
holds.

The five items lie in two places: the host's faults in the rows machinery (B10) and the leak leg (B9). Both
rejections have the same two causes: a sentence that says more than the code does, and a guard that does not
take the values its clause names. v3 asks the five items, each with the values its guard takes, and it takes
back four sentences of this plan that no guard can show.

**The five items.** Each value named under "Values" is taken by a test.

| # | Clause | What is asked (behaviour) | Values | Tests | Mutations |
|---|---|---|---|---|---|
| 1 | B10 | an error that a row raises is read together with everything it was raised from: its causes and its contexts. It is the host's if any error of that chain is a system error that carries one of the host's numbers. If no error of the chain carries a number, whatever their types, the directory the row was reading is probed, and any state but an answer makes the error the host's. If the chain carries a number that is not one of the host's, the error stays the row's | the raiser: a system error itself; an error of another type raised while a system error is being handled, which is what the copied library's event read does; an error raised from a system error; an error with nothing behind it. The number: one of the host's, another, none. The file name: on the error, not on it. The probe where it is asked: answers, error, silent, absent. The classification is shown on every value; one case of each raiser is raised inside a worker of the leg, so that what a worker reports carries the chain | T24 | M37 |
| 2 | B10, F | the directory a row was reading is probed when the row's error comes back, or when the row is ended at its bound, before another row's result is taken. That state stays with the row and is what classifies it | the mount recovers before the row's result (the row's failure stands), between the row's result and the leg's end (the host's), never (the host's); for a row that raised and for a row ended at its bound | T37 | M38 |
| 3 | B9 | what the leg reads does not depend on the seat's git configuration or attributes in six respects: the prefixes a diff prints, the quoting of names, a textconv driver, an external diff driver, an attribute that marks a path as binary or as having no diff, and rename detection. No other respect is claimed | each of the six, set in the scratch repository's own configuration or attributes, with a made-up token in a committed file each time | T26 | M39 |
| 4 | section 7 | the five pins of the rejection's table take what their clauses name: (a) a directory that raises when it is read, made for real, through the real probe, is a host error, and an absent one a leg that cannot run; (b) the probe's four states in both places where it is asked; (c) the names committed, not only untracked: plain, non-ASCII, with a tab, with a double quote, with a backslash; (d) the places asserted exactly, the untracked one among them; (e) a commit that renames a file to a name that holds a made-up token is a finding | as named | T25; T24, T34; T26; T28; T38 | M40 |
| 5 | acceptance 2, B9 | every run number the reference records is a token. In its tables: the columns named for runs, for a sequence and for files; the last because the table of sequences that are not clean records, in its column of per-angle files, runs that no other column holds. In its recipes: the fields the document lists. The numbers of settings (the limits of the time of flight) are not runs. The description in the code and the document say which columns and fields are read, and no more than that | the shape of a cell: one number; several, separated by commas or by spaces; pairs of a position and a run; a file's name with numbers in it; a path. A table the leg was written for, and one added later | T27 | M41 |

How the six respects of item 3 are made to hold is the Developer's: reading names and contents from git's
objects, with no diff of contents asked of git, makes them hold at once; switching each off by a flag does as
well.

**Four sentences of this plan taken back.** Each claimed more than a guard can show. The clauses now say what
is shown.

| # | Where | It said | It says now |
|---|---|---|---|
| i | B9 | "however the seat's git is configured" | the six respects of item 3 |
| ii | B9 | "every added line is read" | every added line is read as text: UTF-8, and a file that git holds as binary byte for byte. A token written in another encoding or inside compressed content is not seen; the document says so |
| iii | B10, row 18 | "its workers stopped"; "the gate itself always ends" | the leg's wait for a row ends at the bound, and the worker is told to stop. A worker held in a read that the system does not interrupt cannot be stopped by the gate; the document says so, and no description in the code says otherwise |
| iv | B9 | a merge commit counts "not for what its parents brought" | a merge commit is read for what it adds beyond its parents. What the base holds never fails the leg (V13), so the other half could not be shown; T29's third case, which could not fail, goes |

**The suite on a loaded node.** A test that starts worker processes or makes a record carries its own limit
and small bounds inside it; the suite's 90 seconds stay for every other test. The mutation ledger gives each
such test's time alone on the node and its limit, which is at least five times that time.

**Four sentences of the build that are known to say too much** (acceptance 2), corrected: the sentence of
`3ee6743`'s body about the nine-digit cases (they go red under `%.8e` as well; said in a commit body of v3);
"and nothing else" in the MAGREF recorder (the comparison also leaves out the record's own file); the two row
times in the document (the command or the record beside them, or they go); T26's description of what it
commits.

**Two passes before the `qa/` tag.** They are the Developer's method against the two causes above, not
criteria of their own; the mutation ledger says that each was made and what it changed.

- Sentences: read once through what v2 and v3 added or changed in `gate/`, in `tests/gate_test.py` and in the
  document for sentences that say every, never, always, cannot, whatever or however. Each is pinned by a test,
  or reworded to what a test shows, or marked as inferred where it stands.
- Values: for every row of "Vary" in v2 and of "Values" above, try a mutation that breaks the behaviour for
  one value alone, and see the test go red.

Not asked: the rejection's advisories beyond what is named above. They go into the draft request's body as the
review gate wrote them, and the ledger keeps them as one list for the maintainer
(`todo-k1-gate-known-limits.md`).

## What v2 asks (attempt 2 of 3)

v1 at `13f9f22` passed the gate, rebuilt independently on another node (the suite, 45 identical, no leak), and
was rejected at the review gate on seven items, each against a clause of this plan. The reproductions are in
`todo.md` at the feature branch's tip `60a4a9a`; they are part of this work order, and each one of items 1 to 4 is run
again after the fix and gives the opposite result (item 5's command gives what it gave: its sentence is what
changes, D-10). Everything of v1 that is not named here stands as built.

**The seven items of the rejection.** "Vary" is what the guard must vary; a guard that holds one shape only is
the defect that let v1 through.

| # | Clause | What is asked (behaviour) | Vary | Tests | Mutations |
|---|---|---|---|---|---|
| 1 | B10 | an error raised while a row is reduced is a host error when its number is one of the host's, with or without a file name on it; an error with no number is one only if a bounded probe of the directory that row was reading fails or does not answer at that moment; anything else stays the subject's. A mount that is absent is a leg that cannot run; a mount that errors when read is a host error | the file name present and absent; the number one of the host's, another, none; raised inside a worker of the ground-truth leg, not only handed to the function | T24, T25 | M23, M24 |
| 2 | B9 | every added line of every changed or untracked file is read whatever the file is called and however the seat's git is configured; a line the leg cannot attribute to a path makes it unable to run, never pass | the name: plain, non-ASCII, with a tab, with a quote; the configuration: no prefix, mnemonic prefix, quoted paths off | T26 | M25 |
| 3 | B9 | every run number a recipe or a table records is a token, whatever the shape of the field | a list of numbers, a list of strings, one string of numbers; T9's made-up reference carries the shape the exported recipes have | T27; T9 | M26 |
| 4 | B9 | each added, renamed or untracked path is a place of its own, matched as a line is; a reported place never shows a token | the token in a file's name, in a directory's, in both; a text file, a binary one, an untracked one | T28 | M27 |
| 5 | acceptance 2 | the document and the test's description say what the code does: the rows are reduced in worker processes started for the leg, never in the gate's own; a worker reduces more than one row | — | the sentence read against `in_workers` | — |
| 6 | acceptance 2 | the sentence of commit `16735df` about the ninth-decimal case is corrected in a later commit's body and in the mutation ledger; history is not rewritten | — | read | — |
| 7 | section 7, acceptance 6 | each of the five mutations of the rejection's table goes red: the suite leg on a suite that fails; the suite leg on a project whose first warning filter is not `error`; a row's failure whose message holds an experiment and a run; a gate run whose copy differs from upstream, and one with no facility interpreter; the BLAS library's line. The mutation ledger's frame lists them | — | T30 to T33; T8 | M29 to M33 |

**Six corrections of this plan's own**, which the review brought out. They are asked now because this work
item is not changed again once it is merged.

| # | Clause | What was wrong in the plan | What is asked | Tests | Mutations |
|---|---|---|---|---|---|
| A | B10 | "with the path's directory": that directory names an experiment, and the gate's output is public text | a host error names the mount and the manifest row, never a directory of an experiment | T24 | M23 |
| B | B9 | "the diff of the working tree": a token added in one commit and removed in a later one stays in the published history and passed | the leg reads what every commit since the base adds, a merge commit for what it adds itself, and names the commit. A token in a commit already pushed is not answered by a later commit (failure-mode row 19, D-12) | T29 | M28 |
| C | B5 | a record held the clone's own path, so two seats' records of one tree differed | a record does not depend on where the clone is | T35 | M34 |
| D | B3 | the leg's preconditions, scratch directory, workers and tally were written for one reduction; the leg for the program's own path would have copied them | they are one function that takes the row's reduction as its argument | T36 | M35 |
| E | B4 | T3 is satisfied where a plug-in starts a display, without the fix | the listing child runs with the virtual-display plug-in off | T3 | M3 |
| F | B10; section 6 | no row said what happens when a read of the mount does not return: the leg's workers had no bound. And the sentence on the child processes of tests asked for bounds below the suite's 90 seconds, which the gate's own children do not have and do not need | a row's reduction that has not ended after a bound is ended by the leg, its workers stopped, and the rows that did not end named by manifest row; the probe of item 1 decides between a host error and a failed row. The sentence in section 6 is corrected | T34 | M36 |

Not asked: the rejection's other advisories. They go into the draft request's body as the review gate wrote them.

Asked, taken back, and built: the widening of item 3 to every table of the reference was asked at build (the
revision history, A-18), taken back the same day on a wrong premise of this plan's author (A-19), and built by
the Developer at `5500178` from the amended text. v3's item 5 asks it in full.

## 1. Request and symptom

The work document, section 3: QuickNXS calls the scientists' library and does not compute LIQREF reflectivity
itself. Whether the locked environment can hold the library "is not known; nobody has tried. The first work
item finds out and decides, in writing." R14 asks that the decision be written with what was tried and that
the lock file resolve on an analysis node and in the repository's own CI. R2 asks that the MAGREF baseline be
recorded twice: in the environment of the base, and in the new environment before any source edit. Section 5
of the campaign's design gives the gate: one command, `pixi run gate`, which fails when any leg fails.

Today the base has no library, no gate, a test listing that dies without a display, a version derivation
that the protocol's own tags break, and an untracked link under `.pixi/` that `git add -A` would publish.

## 2. Verified facts (2026-12-05, the Analyst's clone, base `fbd8672`)

| # | Fact | Evidence |
|---|---|---|
| V1 | The base's lock is format 6 and holds Python 3.12.12, numpy 2.4.2, matplotlib 3.10.8, scipy 1.17.0, h5py 3.15.1, pyqt 5.15.11; `pyproject.toml` asks for `python >=3.10,<3.13`, `matplotlib >=3.8`, one channel (`conda-forge`), platform `linux-64`, the package itself editable, and the tasks `show-version`, `test`, `test-core`, `test-gui`, `test-db`. There is no `gate` task | `git show fbd8672:pixi.lock`, `git show fbd8672:pyproject.toml` |
| V2 | The environment at the base has none of `lr_reduction`, `sympy`, `mantid`, `orsopy`, `versioningit`; it has `pytest-timeout` | `pixi run python -c "import importlib.util …"` in the installed environment |
| V3 | **The library moved.** Upstream `exp` stands at `bb0b41e`, tagged `exp3.1.1rc1`, `exp3.1.2rc1` and `exp3.1.2`; the tags `exp3.1.0` and `exp3.1.1` both name `6454b75`, where the reference was made. Between the two: two files, six lines added, one removed (the attenuator log alias in `binary_processing.py`; a comment in `event_reduction.py`). The reference's own record says its numbers rebuilt identically under the candidate that is now the tip | `git ls-remote https://github.com/neutrons/LiquidsReflectometer.git 'refs/heads/exp*' 'refs/tags/exp3*'`; `git diff --stat 6454b75 bb0b41e` |
| V4 | **The library's Python metadata declares no dependency.** `[project]` has no `dependencies`; Mantid `>=6.14.0,<6.15`, matplotlib `==3.9.4`, `lmfit`, `plot-publisher`, `periodictable`, `sympy` are conda run-dependencies of its conda package only (`[tool.pixi.package.run-dependencies]`). `requires-python = ">=3.11"`; it builds with hatchling and versioningit; its tags are matched as `exp[0-9]*` | `git show bb0b41e:pyproject.toml` |
| V5 | **The new workflow's modules import no Mantid.** At `bb0b41e`, `new_reduction_from_file`, `nr_reduction_calc`, `nr_reduction_config`, `nr_tools`, `binary_processing`, `direct_beam_maker`, `save_reduced_data`, `reduction_choices` and `user_defined_function` import `json`, `os`, `re`, `pathlib`, `datetime`, `h5py`, `numpy`, `scipy`, `matplotlib` and `sympy`; `mantid` occurs in them in comments only; `lr_reduction/__init__.py` imports its version and nothing else; `settings.json` is read from the package directory (`nr_tools.py:581`) | `git show bb0b41e:src/lr_reduction/<module>.py`, top-level imports and `grep -i mantid` |
| V6 | `reduce_from_file(run_array, setting_file, experiment_id, datapath=None, override_params=None, plot=True, save_json=False, check_for_prior=False, save_pdf_summary=False)` is the entry the reference's own rebuild calls, with `plot=False`, the output and binary paths and the direct-beam path overridden, and the figures closed after it | `new_reduction_from_file.py:18` at `bb0b41e`; the reference's `scripts/ground_truth_reference.py`, `build_one` |
| V7 | `tests/__init__.py` imports every `tests/*.py` when the package is imported, which is before `tests/conftest.py` chooses the offscreen platform. **Three** modules make a `QApplication` on import: `tests/activity_status_test.py:12`, `tests/main_gui_test.py:16`, `tests/responsiveness_test.py:18` (the campaign's design names one) | `git show fbd8672:tests/__init__.py`; `git grep -n 'QApplication(' fbd8672 -- tests/` |
| V8 | With `QT_QPA_PLATFORM=offscreen`, `pixi run test --collect-only -q` exits 0: 298 tests. With `QT_QPA_PLATFORM`, `DISPLAY` and `WAYLAND_DISPLAY` unset it exits **134** here and prints only pixi's task line (pixi 0.67.2); the campaign's design measured exit 1 on an analysis node (pixi 0.60.0). Either way nothing is listed | run on this clone, both ways |
| V9 | `pixi run show-version` fails at the base: "No module named versioningit". `[tool.versioningit.vcs]` has `method` and `default-tag` and no `match`; a lightweight or annotated `qa/…` or `review/…` tag reachable from a commit makes the derivation raise `InvalidVersionError` | this clone; the ledger's `todo-subject-versioningit-no-match-glob.md` and `scripts/probe-versioningit-protocol-tags.sh` |
| V10 | `.gitignore` does not cover `.pixi/`; after an install `git status` lists `?? .pixi/envs`, a link to an absolute path of the seat's machine. `.pixi/config.toml` (`detached-environments = true`) is tracked | `git check-ignore -v .pixi/envs` exits 1; the ledger's `todo-subject-pixi-envs-untracked-link.md` |
| V11 | The two header lines R2 leaves out of the comparison are written at `quicknxs/qio.py:289-290`: `Datafile created by QuickNXS <version>` and `Date: <time>` | `git grep -n -E 'str_version|strftime' fbd8672 -- quicknxs/qio.py` |
| V12 | The repository's CI runs `pixi run ruff check quicknxs/` and `pixi run pytest --cov=quicknxs --cov-report=xml` on every push to `feature/**`, with `QT_QPA_PLATFORM=offscreen` and no facility data. It does not run on `triage/**` or `analysis/**` | `git show fbd8672:.github/workflows/ci.yml` |
| V13 | The base already names real experiments in 35 files (`git grep -l -E 'IPTS-[0-9]' fbd8672`). They are the maintainer's and stay | the command |
| V14 | The tree of `quicknxs/` at the base is `e8b71c9abf0c675ebc3bab3feedfb8b8e4a9878f` | `git rev-parse fbd8672:quicknxs` |
| V15 | The nine modules import each other under the library's own name (`import lr_reduction.nr_tools as tools` and the like) and import nothing else of the library; the only file they read from the package is `settings.json`. The library's licence is the GNU General Public License, version 3; the subject carries no licence file. The library's repository has one submodule, of test data, hosted where the repository's CI cannot read it, and a git dependency on the library fetches that submodule at install | the import lines of each module at `bb0b41e`; `nr_tools.py:577-581`; the library's `LICENSE` and `.gitmodules`; `git ls-tree fbd8672`; the ledger's `plans/liqref-engine-environment-ci-install-decision-request.md` |

Not established here, and the first thing this work item finds out: whether any form of B1 resolves, installs
and reproduces the reference's numbers.

## 3. Design — behaviours

| # | Behaviour |
|---|---|
| B1 | **The library's form is decided by trying, in this order, and the first form that meets every criterion is taken.** *The source form*: `lr_reduction` as a git dependency of the environment at the full commit id of upstream `exp`'s tip on the day of the build, with `sympy` beside it. *The copy form*, which is the simple form of the work document: the library's `__init__.py`, the nine modules of V5, `settings.json` and the library's licence file, byte for byte as they are at the commit named in one constant, under `quicknxs/liqref_engine/lr_reduction/`, with a notice of their origin beside them. The modules name each other as `lr_reduction` (V15), so `quicknxs.liqref_engine`, when imported, makes the copy importable under that name; if a `lr_reduction` from another place is already loaded in the process, it raises an error that names both places. A test that needs no network holds every copied file to the git blob id recorded for it; the gate's first lines hold the recorded ids to upstream at that commit and say so if upstream cannot be read. The copied files are held to their source and not to the subject's style: they are excluded from the lint, and a warning one of them raises on import gets one entry in the suite's warning filter that names that module, never a broader one. **The library's conda package is not a form**: it brings Mantid, which stays out of this effort (B11). **Versions are not fixed.** The environment starts from the subject's lock. Where the solve needs it, the version constraints of the other dependencies are changed. Where criterion (c) or (d) fails with the versions the solve gave, versions are moved toward those of the facility's new-workflow environment, which the gate prints: numpy and scipy to its minor versions first, the interpreter second. Each change is written in the document with the criterion that asked for it. **Criteria, each observed and recorded:** (a) `pixi install --locked` exits 0 from an empty cache with a pixi below 0.68 on an analysis node, the lock stays format 6, and the repository's CI installs the same lock; (b) the modules of V5 import in the environment; (c) the existing suite passes with warnings as errors and lists no fewer tests than the base; (d) the `ground-truth` leg passes on every row of the reference's manifest (B3); (e) the two MAGREF baselines of B5 are compared and every difference is reported. A form that fails a criterion is recorded with the command and its output, and the next is tried. A form that was not tried is written as not tried. If neither form meets the criteria, the work stops with a decision request and what was observed. |
| B2 | **`pixi run gate` is one command with no argument.** It prints first, one per line: the release installed in the facility's new-workflow environment; the release the expected numbers were built under; the commit of the library the environment holds (the lock's, or in the copy form the constant's); the tip of upstream `exp`; then the interpreter, the numpy and the BLAS library of this environment and of the facility's. Its legs are the files of `gate/legs/`: it runs every leg it finds there, in the order each declares, and prints for each its name, its verdict and its wall time. A later work item adds a leg by adding a file and changes no existing one. It exits 0 only if every leg passed. **A leg that cannot run is a failure and says why**; it is never printed as passed or as skipped. If the installed release is not the one the expected numbers were built under, the gate gives no verdict: it exits non-zero and says that the expected numbers are to be rebuilt. If the tip of `exp` cannot be read, that line says so and the legs still run. |
| B3 | **The `ground-truth` leg holds the environment to the reference.** For every row of the manifest it reduces the row's recipe through `reduce_from_file` in this environment, into a scratch directory outside the repository and outside `/SNS`, with every path setting explicit and the direct-beam files taken from the copies the seat's cache verified. It compares the data block of the combined file and of each angle's file with the recipe's nine-digit hash, by the reference's rule (comment and blank lines left out; each value written as `%.9e`, which keeps ten significant digits). Identical and equal to nine digits pass. Anything else fails and names the manifest row and which file, never an experiment, a sequence or a run. Before it compares, the leg hashes a made-up file with its own function and with the reference's script and fails if the two differ. This leg calls the library and stays as it is: when the program's own LIQREF path exists, that path gets a leg of its own, so that a difference shows whether the environment or the program made it. The leg's machinery (its preconditions, its scratch directory, its workers, its tally) is one function that takes the row's reduction as its argument, so that the later leg uses it with a reduction of its own and copies none of it. The rows are reduced in worker processes started for the leg, never in the gate's own process, under the conditions the reference's own rebuild sets: the non-interactive backend and one thread for each numerical library. A row's failure never holds an experiment, a sequence or a run, whatever raised it. Library output on standard output is not printed; figures are closed. |
| B4 | **Tests need no display and draw on none.** With `QT_QPA_PLATFORM`, `DISPLAY` and `WAYLAND_DISPLAY` unset, `pixi run test --collect-only -q` lists the tests and exits 0. A value of `QT_QPA_PLATFORM` that is set is respected. The pin holds without a display that a plug-in starts. |
| B5 | **The MAGREF baseline is recorded twice, outside the repository.** A recorder reduces and exports, without a display, the sets `magref-specular` and `magref-declared-correct` of the reference's list of test runs and the three sample files under `tests/`, and writes every output into a directory under the seat's cache with a record of the commit, the tree of `quicknxs/`, the lock file's hash, the host and the date. Record 1: at `fbd8672` in the base's locked environment. Record 2: in the chosen environment, with the tree of `quicknxs/` still the one of V14. A comparison of two records leaves out the two header lines of V11 and nothing else, and lists every other difference by file and line. Recording the same thing twice in one environment gives no difference; that is shown before either record is trusted. A record does not depend on where the clone is: two records of one tree in one environment, made from clones in different directories, compare equal. No output and no hash of an output enters the repository; the two records' file lists and the comparison go to the ledger. |
| B6 | **How a seat prepares its two directories is one documented command.** The subject names the reference only by `QUICKNXS_LIQREF_REFERENCE` and the rebuilt numbers only by `QUICKNXS_LIQREF_CACHE`. `pixi run liqref-reference` checks both: the reference directory holds the manifest and its recipes, the cache holds a build record and the expected files, and the reference's own `verify --quick` passes; it prints the tally and the release the numbers were built under, and no row's experiment. The document says where the two variables point and that the commands that fill them are in the campaign's reference. The facility's interpreter is read from `QUICKNXS_LIQREF_FACILITY_PYTHON`; no path of the facility's installation is written in the repository (D-3). |
| B7 | **The version derivation ignores the protocol's tags and can be run.** `[tool.versioningit.vcs]` gets `match = ["v[0-9]*"]`; `versioningit` is in the environment; `pixi run show-version` prints a version. With lightweight and annotated `qa/…` and `review/…` tags on HEAD and one commit behind it, the derivation gives a version and does not raise. |
| B8 | **What pixi creates under `.pixi/` is ignored, and the tracked configuration stays visible.** `git check-ignore .pixi/envs` matches; `.pixi/config.toml` stays tracked and is not matched. |
| B9 | **The `reference-leak` leg checks what a branch adds over the campaign's base**: what each commit since the merge base with the base branch adds (a merge commit for what it adds beyond its parents), what the working tree adds beyond them, tracked or not, the name of every path added or renamed, and the whole of each of those commits' messages, whatever characters they hold. Every added line is read as text (UTF-8; a file that git holds as binary, byte for byte), whatever the file is called; a token in another encoding or inside compressed content is not seen. What is read does not depend on the seat's git configuration or attributes in six respects: the prefixes a diff prints, the quoting of names, a textconv driver, an external diff driver, an attribute that marks a path as binary or as having no diff, and rename detection. A line the leg cannot attribute to a path, and added content it cannot read (a committed file, a tracked file changed in the working tree that cannot be read by its own mode, an untracked regular file), make it unable to run. An untracked symbolic link is read as the path it points to; an untracked path that git cannot add is named and not opened. It fails on an experiment of the reference written as `IPTS-<n>`; a run of the reference where it stands as a run (a raw file name, a list of runs, a run setting), not on any number of five or six digits; a direct-beam file name of the reference, except names that give only an angle; a hash of the reference at the lengths it is recorded. It reports the file and line, or the commit, and the class of what it found, not the value; a path that holds a token is printed with the token left out. The tokens come from the exported reference at run time: its recipes and every table of it, the tables read by their columns' names so that one added later is read too. Every experiment, direct-beam file name and hash they record is a token, and every run number: in a table, in the columns named for runs, for a sequence and for files; in a recipe, in the fields the document lists; whatever the shape of the field. The numbers of settings are not runs. What the base already holds does not fail it (V13). The rule is shown on a made-up reference in a scratch repository, one case for each class and each exception. |
| B10 | **A failure of the host is told apart from a failure of the subject.** An input or output error while a leg reads the facility mount is a host error, and the gate exits non-zero without a verdict on the subject. An error that a row raises is read with everything it was raised from, its causes and its contexts. It is the host's if any error of that chain is a system error that carries one of the host's numbers, with or without a file name on it. If no error of the chain carries a number, the directory that row was reading is probed, with a bound, and any state but an answer makes the error the host's. A chain that carries another number stays the subject's. A row's reduction that has not ended after a bound (stated in the document, far above the slowest row measured) is ended by the leg: its wait ends and the worker is told to stop; the same probe decides whether that is a host error or a failed row that says it did not end. The probe is made when the row's error comes back or when the row is ended, before another row's result is taken, and its state stays with the row. A worker held in a read that the system does not interrupt cannot be stopped by the gate; the document says so. A mount that is absent is a leg that cannot run; a mount that errors when read is a host error. A host error names the mount and the manifest row, never a directory of an experiment. The gate takes `git status --porcelain` before its first leg and after its last and fails if they differ: the gate itself writes nothing into the working tree. |
| B11 | **Mantid is not in the environment.** No form, no dependency and no later change brings it in: the lock file names no `mantid` package, and the environment cannot import one. |
| B12 | **`orsopy` is in the environment.** A later work item writes ORSO files with it; it enters here because the environment is frozen once this work item is merged. Its version is that of the analysis nodes' Refl1D environment, or the nearest the solve allows, written in the document. |

## 4. Files to change

| File | Change |
|---|---|
| `pyproject.toml` | the dependency of B1 (the source form: one line under `[tool.pixi.pypi-dependencies]`, `sympy` and `orsopy` under `[tool.pixi.dependencies]`); other version constraints only where the solve needs them; `versioningit` in a feature of the default environment; `match` under `[tool.versioningit.vcs]`; the tasks `gate` and `liqref-reference` |
| `pixi.lock` | regenerated for the dependency change; format 6; the package's own record still editable |
| `.gitignore` | `.pixi/*` and `!.pixi/config.toml` |
| `tests/__init__.py` | the offscreen default before the import loop |
| `gate/` (new) | the entry, and one file per leg under `gate/legs/`; not part of the installed package (`[tool.setuptools.packages.find]` includes `quicknxs*` only) |
| `tests/gate_test.py` (new) | the pins of section 7 |
| `doc/liqref-engine-environment.md` (new) | the decision and the set-up of B6 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | the source form resolves, installs, imports and reproduces the reference | common | taken; the copy form written as not tried | B1; T1, T2, the gate's run |
| 2 | the source form resolves and the library's version reads as a development version, because the build saw no `exp` tag | edge | accepted: the gate prints the commit the lock names, which is what pins the library | B2; T8 |
| 3 | the source form does not build or resolve with the versions as locked | common | the constraints that stand in the way are changed and written down; if it still does not resolve, recorded, and the copy form tried | B1 |
| 4 | a version had to change, and the suite fails under it or lists fewer tests | common | recorded with the failing tests; another solve or the copy form is tried; no test is loosened to make a form fit | B1(c) |
| 5 | the two MAGREF records differ in a new environment | edge | every difference listed. A solve that leaves MAGREF unchanged and still meets the criteria is tried first. If there is none, the form is taken: LIQREF takes precedence, and the differences go to a todo in the campaign's ledger, named in the draft request | B5; T12; D-7 |
| 6 | the installed release differs from the one the expected numbers were built under | edge | no verdict; the gate says to rebuild | B2; T7 |
| 7 | the reference, the cache or the mount is missing on a seat's machine | common | the leg fails and says which; never a pass, never a skip | B2; T6, T25 |
| 8 | the mount gives an input or output error during a leg | common on the analysis cluster | host error, no verdict on the subject; the seat records the event and runs once more | B10; T14, T24, T25 |
| 9 | the repository's CI cannot install the chosen form | edge | the form fails criterion (a): recorded with the workflow's log, and the next form is tried. If the copy form cannot be installed there either, STOP with a decision request. The workflow is not edited | B1(a); Declared scope |
| 10 | a direct-beam file of the reference was regenerated in place on the mount | edge | the leg uses the seat's verified copy; it never reads the mount's copy | B3; T4 |
| 11 | a test or fixture of this branch names a real run | pathological | the `reference-leak` leg fails; the branch is not tagged | B9; T9 to T11, T26 to T28 |
| 12 | a later release of the library imports Mantid in the chain of V5 | edge | T2 fails on the bump; the bump is not taken, and the form is decided again by a work item of its own, without Mantid | T2, T19 |
| 13 | the gate's own run changes a tracked file | edge | the gate fails on the status difference | B10; T15 |
| 14 | two gates of one account on one node | edge | not this work item's to prevent; one gate at a time per node is the seats' rule | — |
| 15 | a dependency added later pulls Mantid in | pathological | T19 fails; the dependency is not taken | B11; T19 |
| 16 | the suite or the `ground-truth` leg fails with the versions the solve gave | common | versions are moved toward the facility's, numpy and scipy first, then the interpreter; each step written down; no test is loosened | B1 |
| 17 | **observed 2026-12-06:** the source form meets every criterion on the analysis node, and the repository's CI cannot install it, because the library's test-data submodule cannot be read from there (V15) | observed | the source form is recorded as failed on criterion (a) and the copy form is taken. The source form returns by one dependency line when the library's build no longer needs that submodule; asking the library's maintainers for that is the maintainer's to route | B1(a); T22, T23 |
| 18 | a read of the mount does not return | common on a network mount | the leg's wait for the row ends at its bound and the worker is told to stop; the probe of the directory the row was reading, made then, decides: a host error, or a failed row that says it did not end. A worker held in a read that the system does not interrupt is beyond the gate, and the document says so | B10; T34, T37 |
| 19 | a commit of the branch holds a token of the reference, also where a later commit removes it | pathological | the `reference-leak` leg fails and names the commit. A commit not yet pushed is made again without the token before any push. A commit already pushed is not answered by a later one: the published history keeps it and is not rewritten, so the leg fails at every later tip as well. STOP with a decision request; what becomes of the branch is the human's decision | B9; T29; D-12 |

## 6. Red-Green seed

Red on the base today, each observed (section 2): `pixi run gate` is no task; the modules of V5 do not import
(V2); the test listing dies without a display (V8); `pixi run show-version` fails (V9); `.pixi/envs` is not
ignored (V10).

Order of work, one commit or more per step, RED before GREEN where a test can be red:

1. **Record 1 of the MAGREF baseline** at `fbd8672`, before anything else is changed. The recorder is written
   on the branch and run against a checkout of the base; its record goes to the ledger.
2. **The environment.** The source form first. The commit that changes `pyproject.toml` and `pixi.lock` changes
   nothing else. T1, T2, T19 and T20 pin it. Then Record 2 and the comparison (B5). Where the copy form follows
   the source form on the same branch: the source dependency leaves in the commit that brings the copy, T22
   and T23 come with it, Record 2 is taken again, and every pin of section 7 that names the library is observed
   again.
3. **The bootstrap pins**: T3 (B4), T16 and T17 (B7), T18 (B8).
4. **The gate**: the entry and its aggregation (T5 to T8, T15, T21), the `ground-truth` leg (T4, then its run on
   the facility), the `reference-leak` leg (T9 to T11), the set-up helper (T13).
5. **The document.**

| Test (in `tests/gate_test.py` unless said) | Pins |
|---|---|
| T1 `test_library_modules_import` | B1(b): the modules of V5 import under the library's own name; the commit of the library is reported (in the copy form, the constant); the library's own reader finds its `settings.json` |
| T2 `test_library_import_loads_no_mantid` | B11: in a fresh interpreter, after importing the modules of V5, `mantid` is not among the loaded modules |
| T3 `test_listing_needs_no_display` | B4: a child process with the three variables unset and the virtual-display plug-in off (`-p no:xvfb`) lists the tests and exits 0 |
| T4 `test_nine_digit_comparison` | B3: on made-up files, identical passes; a change in the twelfth significant digit passes as equal to nine digits; a change in the ninth fails and names the row and the file; a missing file fails; a self-check that disagrees with a made-up second hash function fails the leg |
| T5 `test_gate_fails_when_a_leg_fails` | B2: with made-up legs, one failing leg makes the exit status non-zero and the other legs still run and are printed |
| T6 `test_leg_that_cannot_run_is_a_failure` | B2: a missing reference directory, a missing cache and a missing mount each give a failure that names what is missing; the word for a pass never appears on that leg's line |
| T7 `test_no_verdict_when_releases_differ` | B2: a build record naming another release than the installed one gives a non-zero exit and the rebuild message, and no leg verdict |
| T8 `test_gate_prints_its_facts_and_leg_times` | B2: the four lines and the two environments' interpreter and numpy, in order, and a wall time on each leg's line; an unreadable upstream tip is printed as such; the BLAS library of each environment beside its numpy, the expected value taken from the lock file and not from the function under test |
| T9 `test_leak_rule_finds_each_class` | B9: one made-up case per class (experiment, run in each of its three contexts, direct-beam name, hash at each length), in a file and in a commit message; the message's token stands on a line after a line that holds a control character (v4 item 3) |
| T10 `test_leak_rule_exceptions` | B9: a five-digit number that is no run of the reference; an angle-only direct-beam name; a token the base already holds; none fails |
| T11 `test_leak_report_gives_place_and_class_not_value` | B9 |
| T12 `test_baseline_comparison` | B5: two made-up records that differ only in the two header lines compare equal; any other differing line is listed with file and line; a file present in one record only is listed |
| T13 `test_reference_setup_check` | B6: a made-up reference and cache pass; each missing piece is named; no experiment is printed |
| T14 `test_host_error_is_not_a_verdict` | B10: an input or output error raised while reading the mount is reported as a host error and gives a non-zero exit |
| T15 `test_gate_fails_if_it_changed_the_tree` | B10 |
| T16 `test_version_ignores_protocol_tags` | B7: in a scratch clone with the four kinds of tag, the derivation returns a version |
| T17 `test_show_version_task_runs` | B7: `python -m versioningit` exits 0 in the environment |
| T18 `test_pixi_directory_is_ignored` | B8: `.pixi/envs` is matched, `.pixi/config.toml` is not |
| T19 `test_environment_has_no_mantid` | B11: the environment finds no module `mantid`; the lock file names no `mantid` package |
| T20 `test_orsopy_is_in_the_environment` | B12: `orsopy` imports and reports a version |
| T21 `test_gate_runs_the_legs_it_finds` | B2: the three legs of this work item are found, in their order; a made-up leg file added to a scratch copy of `gate/legs/` is run with no other file changed; a leg file that does not load is a failure of the gate, not a leg left out |
| T22 `test_copied_files_equal_their_source` (copy form) | B1: every copied file has the git blob id recorded for it at the commit the constant names; no file is in the copy that has no recorded id, and none is missing |
| T23 `test_the_copy_is_what_lr_reduction_means` (copy form) | B1: in a child process, after `quicknxs.liqref_engine` is imported, `lr_reduction` is the copy; with a made-up `lr_reduction` from another place already loaded, the import raises and names both places |
| T24 `test_host_error_whatever_the_error_carries` | B10 (item 1 of v2, A; v3 items 1, 4b): the classification on every value of v3's item 1: the raiser (a system error; an error of another type raised while a system error is handled, as the copied library's event read does; an error raised from a system error; an error with nothing behind it), the number (one of the host's, another, none), the file name (on it, not on it), and the probe's four states where it is asked. One case of each raiser is raised inside a worker of the leg. A host's number anywhere in the chain gives a host error and a non-zero exit with no verdict; another number stays a failed row; no number follows the probe; the text names the mount and the manifest row and holds no experiment. The case raised inside a worker from a system error carries one of the host's numbers, with a probe that answers (v4 item 5) |
| T25 `test_absent_mount_and_erroring_mount_differ` | B10 (item 1 of v2; v3 item 4a): through the real probe, an absent mount is a leg that cannot run, and a directory that raises when it is read, made for real (a directory without permissions), is a host error |
| T26 `test_leak_scan_reads_every_name_and_configuration` | B9 (item 2 of v2; v3 items 3, 4c): a made-up token in committed files, and in untracked ones, named plainly, with a non-ASCII letter, with a tab, with a double quote, with a backslash: each is found. A made-up token in a committed file under each of the six respects of v3's item 3, set in the scratch repository's own configuration or attributes: found each time. A line that cannot be attributed makes the leg unable to run. The scratch repositories of the leak tests do not read the user's or the system's git configuration. The test's description says what it commits |
| T27 `test_every_recorded_run_is_a_token` | B9 (item 3 of v2; v3 item 5): the direct-beam runs of a made-up recipe as a list of numbers, a list of strings and one string of numbers; in made-up tables, a cell of one number, of several separated by commas and by spaces, of pairs of a position and a run, of a file's name with numbers in it, of a path; in a table the leg was written for and in one added later whose column is named for runs, for a sequence or for files: each run is a token. An experiment that only the path of a made-up direct-beam file names is a token. The number of a setting is not. Each recipe field the document lists, but the nine-digit hashes, is pinned by a made-up number of its own (v4 item 5, as closed) |
| T28 `test_paths_are_places_and_reports_show_no_token` | B9 (item 4 of v2; v3 item 4d): a made-up run in a file's name, in a directory's, in both; the file text, binary, untracked: the places found are exactly the ones made, the untracked one among them, and no printed place holds the token |
| T29 `test_leak_scan_reads_every_commit` | B9 (B): a made-up token added in one commit and removed in the next is a finding that names the commit; so is one that a merge commit adds itself |
| T30 `test_suite_leg_fails_on_a_failing_suite` | B1(c), B2 (item 7a): the suite leg on a made-up project whose one test fails does not pass |
| T31 `test_suite_leg_requires_warnings_as_errors` | B1(c) (item 7b): the suite leg on a made-up project whose first warning filter is not `error` does not pass |
| T32 `test_row_failure_text_holds_no_experiment_or_run` | B3 (item 7c): a row whose reduction raises with an experiment and a run in its message is reported without them |
| T33 `test_gate_fails_on_a_differing_copy_and_without_the_facility_interpreter` | B1, B2, D-3 (item 7d): each makes the gate exit non-zero and say why |
| T34 `test_a_row_that_does_not_end_is_ended` | B10 (F; v3 item 4b): a made-up row reduction that does not return, under a short bound: the leg's wait ends, with the test's own limit as the only clock (v4 item 4), the worker that slept is gone, and the rows that did not end are named by manifest row; the probe's four states: with an answer it is a failed row, with error, silent or absent a host error |
| T35 `test_record_does_not_depend_on_the_clone_directory` | B5 (C): two records of this tree made from two directories, with the three sample files and made-up MAGREF sets, compare with no difference |
| T36 `test_a_later_leg_can_use_the_rows_machinery` | B3 (D): the machinery run with a made-up row reduction gives that reduction's outcomes, in workers, under the run conditions, with the scratch directory gone afterwards |
| T37 `test_the_probe_is_made_when_the_row_comes_back` | B10 (v3 item 2): with a probe whose answer changes in time, for a row that raised with no number and for a row ended at its bound: a mount that recovers before the row's result leaves the row's failure; one that recovers between the row's result and the leg's end, or never, gives a host error. v4 item 1, each for both kinds of row: the mount silent while the row reads and answering before its result leaves the row's failure; the mount answering when the row is handed out and failing before its result gives a host error |
| T38 `test_a_renamed_path_is_a_place` | B9 (v3 item 4e): a commit that renames a file to a name that holds a made-up run is a finding that names the commit and shows the name without the token |
| T39 `test_added_content_that_cannot_be_read` | B9 (v4 item 2): a committed file whose content cannot be read, a tracked file changed in the working tree that cannot be read, an untracked regular file that cannot be read: each makes the leg unable to run and is named. An untracked symbolic link to a directory and to nothing is read as the path it points to: a made-up token in that path is a finding. A link to a file is not read through: a token in the file it points to is no finding. An untracked FIFO is not opened: the leg names it and ends |

A child process that a test starts has a bound, its own or the one the gate gives it; where that bound is
longer than the suite's 90 seconds, the suite's limit is what ends a test that hangs (v1 asked for every such
bound to be below the 90 seconds). No test of the suite reads
the facility mount or the reference: the repository's CI has neither. What needs them is a leg of the gate.

## 7. Mutate-once gate

Each row is applied once to the thing the test names, the observed `<test> -> N failed` is written in the
commit body, and the mutation is removed before the commit. A mutation that leaves the suite green is a
finding. The frame is enumerated first: every helper this branch introduces, one row per call site.

| # | Clause | Test | Mutation | Must go red |
|---|---|---|---|---|
| M1 | B1(b) | T1 | the dependency line removed from `pyproject.toml` (the environment reinstalled) | T1 |
| M2 | B11 | T2 | a made-up module that imports a made-up `mantid` added to the modules the child imports | T2 |
| M3 | B4 | T3 | the offscreen default moved below the import loop in `tests/__init__.py` | T3 |
| M4 | B3 | T4 | the comparison's precision changed from nine digits to eight, and to ten | T4, both ways |
| M5 | B3 | T4 | the comparison made to pass on a missing file | T4 |
| M6 | B2 | T5 | the exit status taken from the last leg only | T5 |
| M7 | B2 | T6 | a leg that cannot run returned as passed | T6 |
| M8 | B2 | T7 | the release comparison removed | T7 |
| M9 | B2 | T8 | the wall time dropped from a leg's line; one of the fact lines dropped | T8 |
| M10 | B9 | T9 | the matcher stubbed to find nothing; then each class's matcher alone | T9, once per class |
| M11 | B9 | T10 | the run matcher widened to any number of five or six digits; the comparison with the base removed | T10 |
| M12 | B9 | T11 | the report made to print the token | T11 |
| M13 | B5 | T12 | a third line added to the lines left out of the comparison | T12 |
| M14 | B6 | T13 | the check made to pass without a build record | T13 |
| M15 | B10 | T14, T15 | the host error reported as a failed leg; the status comparison removed | T14, T15 |
| M16 | B7 | T16, T17 | `match` removed; `versioningit` removed from the environment | T16, T17 |
| M17 | B8 | T18 | the two ignore lines removed; then the exception alone | T18 |
| M18 | B11 | T19 | a made-up `mantid` module put on the child's path; a made-up lock text that names a `mantid` package given to the check | T19, both ways |
| M19 | B12 | T20 | `orsopy` removed from the environment | T20 |
| M20 | B2 | T21 | the list of legs written into the entry instead of found; a leg file that does not load passed over | T21, both ways |
| M21 | B1 (copy form) | T22 | one byte of a copied file changed; a file added to the copy; a file removed | T22, each |
| M22 | B1 (copy form) | T23 | the check for another `lr_reduction` removed | T23 |
| M23 | B10 | T24 | the file name required again; the host's numbers emptied; the experiment's directory printed | T24, each |
| M24 | B10 | T25 | the mount's precondition made to read an error as absence | T25 |
| M25 | B9 | T26 | the parsing of quoted names removed; a line without a path skipped instead of refused | T26, both |
| M26 | B9 | T27, T9 | a string of numbers read character by character again | T27, T9 |
| M27 | B9 | T28 | paths no longer matched; the token left in a printed path | T28, both |
| M28 | B9 | T29 | only the final tree read | T29 |
| M29 | B1(c), B2 | T30 | the suite leg returns a pass whatever the suite's exit status | T30 |
| M30 | B1(c) | T31 | the check of the warning filter returns true | T31 |
| M31 | B3 | T32 | the redaction of a row's failure removed | T32 |
| M32 | B1, B2 | T33 | a differing copy, or a missing facility interpreter, no longer counted as a problem | T33, each |
| M33 | B2 | T8 | the BLAS library's version made to read "unknown" always | T8 |
| M34 | B5 | T35 | the clone's path left in a record | T35 |
| M35 | B3 | T36 | the machinery made to call the library's reduction whatever it is given | T36 |
| M36 | B10 | T34 | the bound on a row removed; the workers left running after it | T34, each |
| M37 | B10 | T24 | the chain not read (the error alone); the probe asked for system errors only; another number treated as none | T24, each |
| M38 | B10 | T37 | the probe made after the last row | T37 |
| M39 | B9 | T26 | each of the six respects given back to the seat's configuration, one at a time | T26, each |
| M40 | section 7 | T25, T24, T34, T26, T28, T38 | the five mutations of the second rejection's table (its item 4, a to e) | each red |
| M41 | B9 | T27 | the column of files left out; a setting's number taken for a run | T27, each |
| M42 | B10 | T37 | the directory probed once when the row is handed out, and that state used at its result and at its bound | T37 |
| M43 | B9 | T39 | a committed file that cannot be read gives nothing (the review's own mutation); the untracked file that cannot be read passed over again; a link read through; a path that git cannot add opened | T39, each |
| M44 | B9 | T9 | the messages split on a character a message can hold | T9 |
| M45 | section 7 | T24, T27 | the chain dropped on the way from a worker; one listed recipe field left unread, each in turn | T24; T27, each |

Shown on the facility, by the Developer and again by the Integrator, and written with the verdict: the
`ground-truth` leg fails on a deliberately broken input (one expected hash of a copy of the reference in a
scratch directory changed; the leg names that row), and passes on the reference as it is.

## 8. Acceptance criteria

1. From the repository root, on a machine that mounts the facility data, with the charter's exports and
   `QUICKNXS_LIQREF_FACILITY_PYTHON` set: `pixi run gate` returns zero; its output shows the four facts,
   both environments' interpreter, numpy and BLAS library, and the legs `suite`, `ground-truth`, `reference-leak`, each with
   a wall time; the `ground-truth` leg covers
   every row of the manifest.
2. `doc/liqref-engine-environment.md` names the form taken, each form tried with its command and its
   observed output, each form not tried as not tried, and the commit of the library. Every sentence in it of
   the kind "doing X causes Y" or "cannot" is checked by the command that would falsify it, with the
   observation beside it, or is marked as inferred. The same holds for comments and commit bodies.
3. The repository's CI on the pushed branch: `test` passes with the new lock; `lint` reports the two lines it
   reports at the base (the ledger's `todo-subject-base-lint-red.md`) and nothing more.
4. `git diff --stat fbd8672..HEAD -- quicknxs/` is empty in the source form; in the copy form it lists only
   added files under `quicknxs/liqref_engine/`.
5. The ledger holds the two MAGREF records' file lists and their comparison; the pull request's body gives
   the number of differences and points there. A difference that had to be accepted is a todo in the ledger,
   named in the pull request.
6. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame and
   every change that has no row.
7. `pixi run ruff check quicknxs/ gate/ tests/gate_test.py` reports nothing but the base's two lines, with the
   repository's configuration; in the copy form that configuration excludes the copied files and nothing else.
8. `git status --short` after an install and a gate run lists nothing under `.pixi/` and nothing of the
   reference or the cache; `pixi.lock` is unchanged by the run; the lock's record of the package itself is
   editable.
9. Nothing of the reference is in what any commit of the branch adds, in the names of its paths, in the commit
   messages, the branch name or the pull request's text.
10. The lock file names no `mantid` package and names `orsopy`, and the document lists every version
    constraint that was changed, with the criterion that asked for it.
11. In the copy form the pull request's body says that the copied files are the library's, under the library's
    licence, which is copied with them, and that the subject carries no licence file of its own: whether the
    two fit is the maintainer's to confirm before the merge.
12. v2: each reproduction of items 1 to 4 of the rejection's `todo.md` is run again at the new tip and gives the
    opposite result, and each mutation of item 7's table leaves the suite red; both are written in the commit
    bodies that answer them. The two sentences of items 5 and 6 are corrected; item 5's command still counts
    one worker for three rows (D-10). No `todo.md` is in the tree at the `qa/` tag; the mutation ledger's frame
    lists the rows of items 1 to 4 and 7 and of the corrections A to F.
13. v3: each reproduction of the second rejection's `todo.md` is run again at the new tip and gives the opposite
    result (items 1, 2, 3 and 5), and each of the five mutations of its item 4 leaves the suite red; both are
    written in the commit bodies that answer them. Each value named in "What v3 asks" is taken by a test, and
    the mutation ledger says where. The ledger's check of the leg's tokens
    (`scripts/analyst-leak-leg-token-check.py`), run at the `qa/` tip, finds none unknown. Each test that starts
    worker processes or makes a record carries its own limit, at least five times its time alone on the node.
    No `todo.md` is in the tree at the `qa/` tag.
14. v4: each reproduction of the third rejection's `todo.md` is run again at the new tip and gives the opposite
    result: its mutation of item 1 and the review's mutation named in item 2 leave the suite red, and the
    scratch repositories of items 2 and 3 give their findings or their refusal; written in the commit bodies
    that answer them. Each value named in "What v4 asks" is taken by a test, and the mutation ledger says
    where. No test asserts an elapsed time, and each test that starts worker processes or makes a record has a
    limit of at least ten times its time alone. No `todo.md` is in the tree at the `qa/` tag.
15. The closing: the gate passes at the closing commit; `git diff 3a14159 <the closing commit>` is empty; no
    `todo.md` is in the tree at the `qa/` tag; the draft request names the three items of the fourth rejection
    and the work item that carries them. Criterion 14's "each value named" is read with the clauses as
    "How this work item closes" restates them.

## 9. Learnings relied on

There is no learning of this campaign yet. From the campaign's design and its ledger: the baseline for a
change is taken before the first edit, not after; a gate's legs are shown to fail before they are trusted; a
gate tool never imports the code under test for the property it checks (the nine-digit comparison is the
gate's own and is held to the reference's script by the leg's self-check, B3); the version derivation of a subject breaks on the
protocol's tags unless it matches release tags only.

## 10. Decisions

- **D-1 — the source form first, then the copy; the conda package not at all.** Decided by the maintainer on
  2026-12-05; the words are in the campaign's ledger (`plans/liqref-engine-environment-form-decision-request.md`,
  "Resolution"). V4 and V5 show that Mantid and the pinned matplotlib belong to the library's conda package
  and not to the library: taken as source at one commit it follows the scientists' releases by changing one
  commit id, and the reference gate guards it. Mantid stays out of this effort, so the conda package is not a
  fallback. The versions of the environment's other dependencies are free to change where the solve needs
  it; what a change does to MAGREF is what B5 shows. `orsopy` does not arrive with Mantid, so it is named here (B12).
  **Outcome, 2026-12-06:** the source form met every criterion on the analysis node and could not be installed
  by the repository's CI (row 17), so the copy form is taken, as the backlog's row has it ("as source at one
  commit of `exp`, else the copy"). The first version of row 9 said to stop there; it should have said to
  try the next form, and does now.
- **D-2 — the library is taken at the tip of `exp`, `bb0b41e` on the day this was written, not at
  `6454b75`.** The campaign follows the tip of `exp` and what is deployed. The commit id is read again on the
  day of the build and written in the document; if the tip has moved, the newer tip is taken and criterion
  (d) decides.
- **D-3 — no path of the facility's installation in the repository.** Decided by the maintainer on
  2026-12-05 (the same resolution). The gate reads the interpreter from `QUICKNXS_LIQREF_FACILITY_PYTHON`;
  without it the first fact cannot be read, and on a seat's machine that is a failure. The variable comes to
  the seats with the charter's exports once the charter carries it; until then a seat exports it itself, with
  the value of the charter's precondition P-21, and says so in its transcript.
- **D-4 — the baseline lives in the seat's cache and its record in the ledger.** The campaign forbids reduced
  curves of users' experiments in any repository; a hash of such an output is kept out of the public
  repository too.
- **D-5 — the `ground-truth` leg calls the library directly, and stays.** It proves the environment. The
  program's own LIQREF path gets a leg of its own with the next work item. This work item is frozen once
  merged: a later one adds a leg as a file and changes none, which is why legs are found and not listed.
- **D-6 — one work item, as the request draws it and the backlog keeps it** (the maintainer: one item, with
  `orsopy`). Criterion (d) decides the form and needs the gate, so the environment is not merged before the
  gate has shown that it reproduces the reference.
- **D-7 — where MAGREF and LIQREF are at odds, LIQREF is made to work,** and the issue is written to a todo
  in the campaign's ledger and named in the draft request (the backlog's rule, by the maintainer's decision of
  2026-12-05). Until that point MAGREF is not changed: this work item edits no existing file of the package,
  and the two records show what the environment did.
- **D-8 — the lint at the base.** The repository's lint reports two lines of `quicknxs/qreduce.py` at the
  base, before any work of this campaign. This work item edits no existing file of the package, so its
  criterion is that it adds no finding (acceptance 3 and 7). Who mends the two lines is not this work
  item's to say.
- **D-10 — workers are started for the leg and reduce more than one row (item 5).** The reference's own
  rebuild reduces many rows in one process, its own or a worker of its pool, and the numbers were identical
  with one worker and with four. The sentence is corrected, not the pool.
- **D-11 — the bottom layer is corrected now, not later.** The corrections A to F are not asked by the rejection;
  they are this plan's own faults that the review showed. Once this work item is merged, each would be a work
  item of its own with its own gate, and two of them (C, D) are what the next two work items build on.
- **D-16 — the work item closes by a decision about its scope, not by a fifth attempt.** Four reviews found
  7, 5, 3 and 3 items, the last two sets against what those attempts themselves asked, and none in the
  environment, the copy or the numbers. The maintainer took the last three out of this work item: none of
  them is a way for anything of the reference to be published, and nothing else builds on them. They are
  asked by a work item of their own, which is the one way this plan allows the bottom layer to be changed
  once it is accepted (D-5).
- **D-15 — the fourth attempt is narrow.** It asks the three items of the third rejection and two things the
  same review named beside them: the tests' margins on a loaded node, and two pins. The other advisories are
  not taken at an extension: each would be new ground for a review, and there is no attempt after this one
  without the maintainer.
- **D-13 — at the last attempt the clauses say what is shown.** Two reviews found sentences of this plan that
  no guard can show: "however the seat's git is configured", "every added line", "the gate always ends". v3
  states each as a finite list and names what lies outside it. What lies outside goes to the maintainer as one
  list in the ledger, not into this work item.
- **D-14 — the runs in the column of per-angle files are tokens.** The other answer the rejection offers, to
  say that the column is not read, would leave run numbers of the reference unknown to the guard that exists
  to catch them.
- **D-12 — a token in a pushed commit is not answered by a later commit.** The leak leg reads every commit
  so that a seat sees the token before the push, while the commit can still be made again. Once pushed, the
  subject's public history holds it; no seat rewrites history, so the leg stays red and the human decides
  what becomes of the branch (row 19).
- **D-9 — the copy keeps the library's name and the library's licence.** The modules are not rewritten to
  import each other differently: a copy that is not byte for byte its source cannot be held to it. The
  library's licence file travels with the copy; the question of the subject's own licence is the
  maintainer's (acceptance 11).

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| the form is decided by trial and written | B1 | acceptance 2; T1 | M1 |
| Mantid stays out | B11 | T2, T19; acceptance 10 | M2, M18 |
| the copy equals its source and answers to the library's name (copy form) | B1 | T22, T23; the gate's first lines | M21, M22 |
| the lock installs locked, format 6 | B1(a) | the install's exit and the lock's first line, recorded; acceptance 3 | the commit id changed in `pyproject.toml` alone: `pixi install --locked` exits non-zero (observed, recorded) |
| the suite passes, warnings as errors | B1(c) | the `suite` leg | — (the existing suite) |
| the environment reproduces the reference | B1(d), B3 | the `ground-truth` leg on the facility, with its self-check against the reference's script; T4 | M4, M5; the broken-input run |
| the MAGREF baseline twice, compared | B1(e), B5 | the two records and the comparison in the ledger; T12 | M13 |
| one command, every leg, a failure fails | B2 | T5, T6 | M6, M7 |
| the facts and leg times | B2 | T8 | M9 |
| legs are files the gate finds; a later one is added, none changed | B2 | T21 | M20 |
| `orsopy` in the environment | B12 | T20 | M19 |
| no verdict across releases | B2 | T7 | M8 |
| no display needed | B4 | T3 | M3 |
| the two directories checked by one command | B6 | T13 | M14 |
| version derivation | B7 | T16, T17 | M16 |
| `.pixi/` ignored | B8 | T18 | M17 |
| nothing of the reference added | B9 | T9, T10, T11; the `reference-leak` leg on this branch | M10, M11, M12 |
| host errors apart, by the chain an error carries and by a probe made when the row comes back; no experiment in their text; the tree untouched | B10 | T14, T15, T24, T25, T37 | M15, M23, M24, M37, M38, M40, M42, M45 |
| the leak leg reads every name, every commit and every path, added or renamed, independently of the seat's git in six respects, and the whole of every message; every recorded run is a token; added content that cannot be read stops it | B9 | T9, T26, T27, T28, T29, T38, T39 | M25, M26, M27, M28, M39, M40, M41, M43, M44, M45 |
| the suite leg fails on a failing suite and on warnings not turned into errors | B1(c), B2 | T30, T31 | M29, M30 |
| a row's failure holds no experiment or run | B3 | T32 | M31 |
| a differing copy or no facility interpreter fails the gate | B1, B2, D-3 | T33 | M32 |
| a record does not depend on the clone's directory | B5 | T35 | M34 |
| the rows' machinery serves a later leg | B3 | T36 | M35 |
| the leg's wait for a row that does not end is ended | B10 | T34 | M36, M40 |
| the document, the descriptions and the commit bodies say what the code does | acceptance 2, 12 | items 5 and 6, read | — |

## The branch takes the base (2026-12-08; work order `triage/liqref-engine-environment-v5`)

**This is not an attempt at K1.** K1 is accepted as built (the maintainer, 2026-12-06) and closed at `c4b04b3`;
nothing of its scope is built, changed or reviewed again. The work order is on the bus only because the bus is
how the Developer takes work.

**Why.** K22 and K23 are in the base since 2026-12-07 (`feature/liqref` @ `aa6b8a9`). The charter's row K22
says that K1's branch then takes the base by one regular merge. Until it has, request #22 shows a conflict and
cannot be merged, and the requests stacked on it wait.

**What is done.**

1. On `feature/liqref-engine-environment` at `c4b04b3`: one regular merge of the base's tip (`aa6b8a9` on
   2026-12-08). No rebase, no squash.
2. **One conflict is certain: `pixi.lock`, the `sha256` line of the entry `- pypi: ./`.** K1 changed it for its
   `pyproject.toml`, K23 for the licence keys. The resolution is neither side's value: it is the line that pixi
   0.60.0 writes for the merged files, and it equals `cat pyproject.toml setup.py setup.cfg | sha256sum`. The
   lock stays in format 6. No other line of the lock differs from both parents.
3. **Any other conflict stops the work:** it is written to the campaign's ledger, and nothing is merged by hand.
4. The gate on the merge commit, and the clean-worktree locked install.
5. `qa/liqref-engine-environment` at the merge commit.

**Declared scope.** In: the merge commit, and that one line of `pixi.lock`. Out: every other content of every
file; any change to what K1 built.

**Acceptance.**

1. The commit at the tag has two parents: `c4b04b3` and the base's tip.
2. `git diff <the base's tip>..<the tag> --stat` names what K1 added to the base and no other file; `git diff
   c4b04b3..<the tag> --stat` names what K22 and K23 brought, and `pixi.lock`.
3. In `pixi.lock`, the lines that differ from both parents are that one line; its value is the one of point 2;
   the file's `version:` is 6.
4. `pixi run gate` returns zero on the merge commit, each leg with its wall time; the locked install from a
   clean worktree returns zero. K22's and K23's tests are in the suite, and the two lines of the base that
   failed the lint are gone.
5. No `todo.md` is in the tree at the tag.

A finding against K1's build that is not a demonstrated harm goes to the campaign's list of K1's known limits,
as before, and does not reopen K1.

## Revision history

- **v1 — 2026-12-05 (A-3):** staged, not dispatched. Sealed against the base `fbd8672` and upstream `exp` @
  `bb0b41e`: every path, line and name of section 2 was read at those commits; V8 and V9 were run. Written
  from the work document's proposed row for K1, before the backlog map exists; a row of the map that differs
  amends this plan before dispatch.
- **v1 amended at staging — 2026-12-05 (A-7), on the maintainer's resolution of the two open questions:** the
  conda package is no longer a form (Mantid stays out: B11, T19, M18, T2 without its condition, rows 12 and
  15, acceptance 10); the forms are named instead of numbered; version constraints may change where the solve
  needs it (B1, rows 3 and 4, the declared scope); D-1 and D-3 are decisions, not defaults. Still staged, not
  dispatched.
- **v1 amended at staging — 2026-12-05 (A-8), reconciled with the proposed backlog map under its defaults**
  (the ledger's `plans/03-work-document-backlog-map.md`, section 5 and questions 1 to 3): `orsopy` enters here
  (B12, T20, M19); the order in which versions move when a criterion fails (B1, row 16); the gate prints both
  environments' interpreter and numpy (B2, T8); legs are files the gate finds, so that a later work item adds
  one and changes none, and the library-direct leg stays (B2, B3, T21, M20, D-5, D-6). Read again when the map
  is marked. Still staged, not dispatched.
- **v1 dispatched — 2026-12-05 (A-9), attempt 1 of 3:** the charter's backlog holds this work item's row,
  marked by the maintainer, and the answers to the map's questions 1 to 3 are its defaults. One rule of the
  backlog is taken in: MAGREF and LIQREF at odds (row 5, acceptance 5, D-7). The base (`fbd8672`) and upstream
  `exp` (`bb0b41e`) were read again on the day and stand where section 2 has them.
- **v1 amended at build — 2026-12-06 (A-13), on the Developer's decision request (D-6):** the repository's CI
  cannot install the source form (row 17, V15), which this plan's row 9 answered with a stop where the backlog's
  row gives the next form. Row 9 and criterion (a) now say so; the copy form is taken and is spelt out (where
  the copy lives, how it answers to the library's name, how it is held to its source without a network, the
  lint and the warning filter, the licence: B1, T22, T23, M21, M22, D-9, acceptance 11). The lint that is red
  at the base is no longer asked of this work item beyond adding nothing to it (acceptance 3 and 7, D-8).
  Still v1, attempt 1 of 3: nothing was gated.

- **2026-12-08 (A-74): the branch takes the base.** A work order on the bus (`triage/liqref-engine-environment-v5`) that is not an attempt: the section above. The attempts of K1 stay four.

### v2 — 2026-12-06 (A-16), attempt 2 of 3

The review gate rejected v1 at `13f9f22` (`review/liqref-engine-environment` @ `60a4a9a`; the canonical record is
`todo.md` at that commit; the gate itself passed, rebuilt independently). Cause: seven items, each against a
clause of this plan. B10: a host fault on the library's reads became a verdict, because the error carried no
file name. B9, three times: files whose names git quotes were not read; the direct-beam runs of the recipes
never became tokens; an added file's name was never matched and a path was printed as it was. Acceptance 2,
twice: a sentence of the document and one of a commit body did not hold. Section 7: five mutations left the
suite green. v2 asks those seven as behaviours with what each guard must vary ("What v2 asks"), and six
corrections of this plan's own that the review brought out: no experiment in a host error's text; every
commit read by the leak leg; a record that does not depend on the clone's directory; the rows' machinery as
one function for a later leg; T3 without a plug-in's display; a bound on a row that does not end. Clauses B2, B3, B4, B5, B9 and B10 are reworded in
place; T3 and T8 amended; T24 to T36 and M23 to M36 added; failure-mode rows 18 and 19, rows 7, 8 and 11 widened; the sentence on child
processes in section 6; acceptance 12, D-10 to D-12. B3 no longer says "nine significant
digits": the rule is the format. The other advisories of the rejection are not asked. Type domains, as the rejection enumerates them for B10: the error's number an
integer or none, its file name a string or none, the raiser the library, the HDF5 reader or the system; for
B9: a field of runs a list of numbers, a list of strings or one string; a path plain or quoted by git.

**v2 amended at build — 2026-12-06 (A-18), by this plan's author, before anything of v2 was gated.** Acceptance
12 and the opening of "What v2 asks" asked for the opposite result of every reproduction, item 5's included,
which D-10 rules out: they now name items 1 to 4 and the mutations of item 7. Item 3 is widened from the
direct-beam runs to every token the reference records, in a recipe or in any of its tables: measured at v1's
tip, the leg did not know the runs that only the table of known failures records either (B9, T27, M26; the
ledger's `scripts/analyst-leak-leg-token-check.py` repeats the measurement). Type domains for it: a field of
runs a list of numbers, a list of strings, one string of numbers, a table's cell of several numbers; an
experiment in a cell, in a recipe's field, inside a path; a table the leg knows and one added later.
Acceptance 1 names the BLAS library and acceptance 9 every commit, as B2 and B9 already do. Still v2, attempt
2 of 3.

**v2, the same day (A-19): the widening of item 3 is taken back out of v2.** It reached the subject after the
Developer had begun: v2 was taken up at `e05bff3` and built against that text, and a clause the builder never
saw is not gated. Item 3, B9, T27 and M26 read again as they were dispatched. What stays from the amendment
above asks no new work: acceptance 12 (items 1 to 4 and item 7's mutations), acceptance 1 and acceptance 9.
The gap in the leg's tokens stays measured and open in the ledger, and "What v2 asks" says where it goes.
Still v2, attempt 2 of 3.

### v3 — 2026-12-06 (A-22), attempt 3 of 3

The review gate rejected v2 at `5500178` (`review/liqref-engine-environment` @ `065e979`; the canonical record is
`todo.md` at that commit; the gate itself passed, rebuilt independently). Cause: five items, each against a
clause of this plan. B10, twice: the copied library wraps a failed read in an error of another type, so the
host's fault was never looked for on the path every row takes; and the probe was made after the last row, not
when the row came back. B9: a textconv driver of the seat's git hid committed lines. Section 7: five pins did
not take the values their clauses name. Acceptance 2: the description of the widened token reading said more
than the reading does, which leaves the runs in one table's column of per-angle files unknown.

v3 asks those five with the values each guard takes ("What v3 asks"). It takes back four sentences of this
plan that no guard can show (D-13): the seat's git "however" it is configured becomes six named respects;
"every added line" becomes every line as text; "the gate itself always ends" becomes the leg's wait; the
second half of the merge sentence goes, and T29's third case with it. It asks that the tests which start
workers or make records carry their own limits, because the suite failed under load on the node. It names
four sentences of the build to correct, and two passes as the Developer's method.

What v2 built against the amended text of A-18 stands and is asked here in full as item 5; the paragraph of
"What v2 asks" that said otherwise is corrected. Clauses B9 and B10 are reworded in place; T24 to T29 and T34
amended; T37, T38 and M37 to M41 added; failure-mode row 18; acceptance 13; D-13, D-14.

Type domains. An error a row raises: a system error or not; a number on itself, on an error of its chain of
causes and contexts, or nowhere; a file name on it or not; the probe's state: answers, error, silent, absent.
The time of the probe: before the row's result, between it and the leg's end, never. The seat's git: the six
respects. A path: added, changed, renamed, untracked; its name plain, non-ASCII, with a tab, a double quote, a
backslash. A table's cell: one number, several, pairs, a file's name, a path; a table known or added later.

### v4 — 2026-12-06 (A-25), attempt 4: the one extension of the cap

The review gate rejected v3 at `37af210` (`review/liqref-engine-environment` @ `47109a3`; the canonical record is
`todo.md` at that commit; the gate itself passed, rebuilt independently). Cause: three items. A value that T37
did not take, the behaviour being right. An untracked file that cannot be read was passed over, against B9's
sentence and the document's. A commit message was not read past one control character. The cap of three was
reached and the work item was escalated (`plans/liqref-engine-environment-escalate.md`, the tag
`review/liqref-engine-environment-escalate`). The maintainer granted one more attempt, narrow; the ledger holds
the words.

v4 asks the three items and, beside them, what the same review named and would block next: the tests'
margins on a loaded node, and two pins that do not tell their case apart ("What v4 asks", D-15). B9 is
reworded in two sentences; T9, T24, T27, T34 and T37 amended; T39 and M42 to M45 added; acceptance 14.

Type domains. Added content: committed, tracked and changed, untracked; readable or not; a regular file, a
symbolic link (to a file, to a directory, to nothing), a path that git cannot add. A commit message: with or
without a control character before the token. The mount in time: answering or not when the row is handed
out, while it reads, when its result comes back or it is ended.

**v4 closed by the maintainer's decision — 2026-12-06 (A-33).** The review gate rejected v4 at `3a14159`
(`review/liqref-engine-environment` @ `79e556a`; the canonical record is `todo.md` at that commit; the gate itself
passed, rebuilt independently) on three items: a tracked file changed in the working tree is passed over when
its directory cannot be searched; T39's link to a file has no token in its target path; the recipes'
nine-digit hashes are not pinned. The extension was used; the work item was escalated a second time; the
maintainer chose the split. This plan is closed as "How this work item closes" has it: accepted as built at
`3a14159`, the three items in the work item `liqref-leak-leg-unreadable-content`, B9, T39 and T27 restated as
what was built, acceptance 15, D-16. No `### v5`: nothing more is attempted here.
