# Plan: `liqref-engine-environment` — the environment that carries the LIQREF library is decided and locked, the gate exists, and the MAGREF baseline is recorded before any source edit

**Campaign:** `liqref` · **Leaf:** `liqref-engine-environment` (K1; refs `triage/liqref-engine-environment`, `feature/liqref-engine-environment`, `qa/liqref-engine-environment`) ·
**Status:** dispatched 2026-12-05 as v1, attempt 1 of 3: the charter's backlog holds this work item's row, marked by the maintainer ·
**Base:** `feature/liqref` @ `fbd8672`, cut from the base (no feature branch is open, so there is nothing to stack on) ·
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
| B2 | **`pixi run gate` is one command with no argument.** It prints first, one per line: the release installed in the facility's new-workflow environment; the release the expected numbers were built under; the commit of the library the environment holds (the lock's, or in the copy form the constant's); the tip of upstream `exp`; then the interpreter and the numpy of this environment and of the facility's. Its legs are the files of `gate/legs/`: it runs every leg it finds there, in the order each declares, and prints for each its name, its verdict and its wall time. A later work item adds a leg by adding a file and changes no existing one. It exits 0 only if every leg passed. **A leg that cannot run is a failure and says why**; it is never printed as passed or as skipped. If the installed release is not the one the expected numbers were built under, the gate gives no verdict: it exits non-zero and says that the expected numbers are to be rebuilt. If the tip of `exp` cannot be read, that line says so and the legs still run. |
| B3 | **The `ground-truth` leg holds the environment to the reference.** For every row of the manifest it reduces the row's recipe through `reduce_from_file` in this environment, into a scratch directory outside the repository and outside `/SNS`, with every path setting explicit and the direct-beam files taken from the copies the seat's cache verified. It compares the data block of the combined file and of each angle's file with the recipe's hash at nine significant digits, by the reference's rule (comment and blank lines left out; each value written as `%.9e`). Identical and equal to nine digits pass. Anything else fails and names the manifest row and which file, never an experiment, a sequence or a run. Before it compares, the leg hashes a made-up file with its own function and with the reference's script and fails if the two differ. This leg calls the library and stays as it is: when the program's own LIQREF path exists, that path gets a leg of its own, so that a difference shows whether the environment or the program made it. Library output on standard output is not printed; figures are closed. |
| B4 | **Tests need no display and draw on none.** With `QT_QPA_PLATFORM`, `DISPLAY` and `WAYLAND_DISPLAY` unset, `pixi run test --collect-only -q` lists the tests and exits 0. A value of `QT_QPA_PLATFORM` that is set is respected. |
| B5 | **The MAGREF baseline is recorded twice, outside the repository.** A recorder reduces and exports, without a display, the sets `magref-specular` and `magref-declared-correct` of the reference's list of test runs and the three sample files under `tests/`, and writes every output into a directory under the seat's cache with a record of the commit, the tree of `quicknxs/`, the lock file's hash, the host and the date. Record 1: at `fbd8672` in the base's locked environment. Record 2: in the chosen environment, with the tree of `quicknxs/` still the one of V14. A comparison of two records leaves out the two header lines of V11 and nothing else, and lists every other difference by file and line. Recording the same thing twice in one environment gives no difference; that is shown before either record is trusted. No output and no hash of an output enters the repository; the two records' file lists and the comparison go to the ledger. |
| B6 | **How a seat prepares its two directories is one documented command.** The subject names the reference only by `QUICKNXS_LIQREF_REFERENCE` and the rebuilt numbers only by `QUICKNXS_LIQREF_CACHE`. `pixi run liqref-reference` checks both: the reference directory holds the manifest and its recipes, the cache holds a build record and the expected files, and the reference's own `verify --quick` passes; it prints the tally and the release the numbers were built under, and no row's experiment. The document says where the two variables point and that the commands that fill them are in the campaign's reference. The facility's interpreter is read from `QUICKNXS_LIQREF_FACILITY_PYTHON`; no path of the facility's installation is written in the repository (D-3). |
| B7 | **The version derivation ignores the protocol's tags and can be run.** `[tool.versioningit.vcs]` gets `match = ["v[0-9]*"]`; `versioningit` is in the environment; `pixi run show-version` prints a version. With lightweight and annotated `qa/…` and `review/…` tags on HEAD and one commit behind it, the derivation gives a version and does not raise. |
| B8 | **What pixi creates under `.pixi/` is ignored, and the tracked configuration stays visible.** `git check-ignore .pixi/envs` matches; `.pixi/config.toml` stays tracked and is not matched. |
| B9 | **The `reference-leak` leg checks what a branch adds over the campaign's base**: the diff of the working tree against the merge base with the base branch, and the messages of the commits since it. It fails on an experiment of the reference written as `IPTS-<n>`; a run of the reference where it stands as a run (a raw file name, a list of runs, a run setting), not on any number of five or six digits; a direct-beam file name of the reference, except names that give only an angle; a hash of the reference at the lengths it is recorded. It reports the file and line, or the commit, and the class of what it found, not the value. The tokens come from the exported reference at run time: the manifest, the recipes and the list of test runs. What the base already holds does not fail it (V13). The rule is shown on a made-up reference in a scratch repository, one case for each class and each exception. |
| B10 | **A failure of the host is told apart from a failure of the subject.** An input or output error while a leg reads the facility mount is reported as a host error with the path's directory, and the gate exits non-zero without a verdict on the subject. The gate takes `git status --porcelain` before its first leg and after its last and fails if they differ: the gate itself writes nothing into the working tree. |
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
| 7 | the reference, the cache or the mount is missing on a seat's machine | common | the leg fails and says which; never a pass, never a skip | B2; T6 |
| 8 | the mount gives an input or output error during a leg | common on the analysis cluster | host error, no verdict on the subject; the seat records the event and runs once more | B10; T14 |
| 9 | the repository's CI cannot install the chosen form | edge | the form fails criterion (a): recorded with the workflow's log, and the next form is tried. If the copy form cannot be installed there either, STOP with a decision request. The workflow is not edited | B1(a); Declared scope |
| 10 | a direct-beam file of the reference was regenerated in place on the mount | edge | the leg uses the seat's verified copy; it never reads the mount's copy | B3; T4 |
| 11 | a test or fixture of this branch names a real run | pathological | the `reference-leak` leg fails; the branch is not tagged | B9; T9 to T11 |
| 12 | a later release of the library imports Mantid in the chain of V5 | edge | T2 fails on the bump; the bump is not taken, and the form is decided again by a work item of its own, without Mantid | T2, T19 |
| 13 | the gate's own run changes a tracked file | edge | the gate fails on the status difference | B10; T15 |
| 14 | two gates of one account on one node | edge | not this work item's to prevent; one gate at a time per node is the seats' rule | — |
| 15 | a dependency added later pulls Mantid in | pathological | T19 fails; the dependency is not taken | B11; T19 |
| 16 | the suite or the `ground-truth` leg fails with the versions the solve gave | common | versions are moved toward the facility's, numpy and scipy first, then the interpreter; each step written down; no test is loosened | B1 |
| 17 | **observed 2026-12-06:** the source form meets every criterion on the analysis node, and the repository's CI cannot install it, because the library's test-data submodule cannot be read from there (V15) | observed | the source form is recorded as failed on criterion (a) and the copy form is taken. The source form returns by one dependency line when the library's build no longer needs that submodule; asking the library's maintainers for that is the maintainer's to route | B1(a); T22, T23 |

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
| T3 `test_listing_needs_no_display` | B4: a child process with the three variables unset lists the tests and exits 0 |
| T4 `test_nine_digit_comparison` | B3: on made-up files, identical passes; a change in the twelfth significant digit passes as equal to nine digits; a change in the ninth fails and names the row and the file; a missing file fails; a self-check that disagrees with a made-up second hash function fails the leg |
| T5 `test_gate_fails_when_a_leg_fails` | B2: with made-up legs, one failing leg makes the exit status non-zero and the other legs still run and are printed |
| T6 `test_leg_that_cannot_run_is_a_failure` | B2: a missing reference directory, a missing cache and a missing mount each give a failure that names what is missing; the word for a pass never appears on that leg's line |
| T7 `test_no_verdict_when_releases_differ` | B2: a build record naming another release than the installed one gives a non-zero exit and the rebuild message, and no leg verdict |
| T8 `test_gate_prints_its_facts_and_leg_times` | B2: the four lines and the two environments' interpreter and numpy, in order, and a wall time on each leg's line; an unreadable upstream tip is printed as such |
| T9 `test_leak_rule_finds_each_class` | B9: one made-up case per class (experiment, run in each of its three contexts, direct-beam name, hash at each length), in a file and in a commit message |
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

Tests that start a child process give it a timeout below the suite's 90 seconds. No test of the suite reads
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

Shown on the facility, by the Developer and again by the Integrator, and written with the verdict: the
`ground-truth` leg fails on a deliberately broken input (one expected hash of a copy of the reference in a
scratch directory changed; the leg names that row), and passes on the reference as it is.

## 8. Acceptance criteria

1. From the repository root, on a machine that mounts the facility data, with the charter's exports and
   `QUICKNXS_LIQREF_FACILITY_PYTHON` set: `pixi run gate` returns zero; its output shows the four facts,
   both environments' interpreter and numpy, and the legs `suite`, `ground-truth`, `reference-leak`, each with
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
9. Nothing of the reference is in the diff, the commit messages, the branch name or the pull request's text.
10. The lock file names no `mantid` package and names `orsopy`, and the document lists every version
    constraint that was changed, with the criterion that asked for it.
11. In the copy form the pull request's body says that the copied files are the library's, under the library's
    licence, which is copied with them, and that the subject carries no licence file of its own: whether the
    two fit is the maintainer's to confirm before the merge.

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
| host errors apart; the tree untouched | B10 | T14, T15 | M15 |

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
