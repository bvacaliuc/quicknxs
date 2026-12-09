# The environment that carries the LIQREF library, and the gate

QuickNXS calls the scientists' library, `lr_reduction`, for LIQREF reflectivity. This page records how the library
entered QuickNXS's locked environment (what was tried, what was taken, and why), and how to run the gate that holds
the environment to the campaign's reference. It names no experiment, run, file or number of the reference; a row of
the reference is named by its number in the reference's manifest.

## The decision

**Taken: the copy form.** The library's `__init__.py`, the nine modules of its new workflow, its `settings.json` and
its licence are copied byte for byte, at one full commit of the library's upstream branch `exp`, into
`quicknxs/liqref_engine/lr_reduction/`. `quicknxs/liqref_engine/__init__.py` names the commit (`COMMIT`), records
every copied file's upstream path and git blob id (`FILES`), and, when imported, makes the copy importable as
`lr_reduction`, the name its modules use for each other. If an `lr_reduction` from another place is already loaded,
that import raises and names both places. `quicknxs/liqref_engine/README.md` says whose files they are and under
which licence.

`bb0b41e` was the tip of `exp` when the copy was made (read with
`git ls-remote https://github.com/neutrons/LiquidsReflectometer.git refs/heads/exp` on 2026-12-05 and again on
2026-12-06). The copy's own `__version__` reads `unknown` (the library writes its version file at build time, and
that file is not in its repository); the commit pins it, and the gate prints the commit.

The copy is held to its source twice: `tests/gate_test.py::test_copied_files_equal_their_source` computes every
copied file's blob id without a network and compares it with `FILES` (no file more, none missing), and the gate's
first lines fetch the commit from upstream, without its file contents, and compare `FILES` with upstream's tree.
The copied files are excluded from QuickNXS's lint (they are held to their source, not to QuickNXS's style); none
raises a warning when imported, so the suite's warning filter is unchanged.

**To follow a later commit of `exp`:** copy the same files at that commit (`git show <commit>:src/lr_reduction/<file>`
and `git show <commit>:LICENSE`), set `COMMIT` and every blob id in `FILES` (`git hash-object`), and let the gate
decide. Never edit a copied file.

**Tried first, and failed on criterion (a): the source form** — `lr_reduction` as a git dependency of the
environment at the same commit. It met every criterion on an analysis node (the gate passed with it: suite, ground
truth at 45 identical, no leak), and the repository's CI could not install it: the dependency fetches the library's
one git submodule, of test data, which is hosted where GitHub's runners are refused (HTTP 403, observed in the CI's
`test` job). A source archive of the same commit does not build either: the library takes its version from git
(observed: `versioningit` raised `NotSdistError`). The source form returns by one dependency line, and the copy
leaves, when the library's build no longer needs that submodule.

**Not a form: the library's conda package.** It brings Mantid, which stays out of this environment. The library's
Python metadata declares no dependency; its conda package declares Mantid and others
(`[tool.pixi.package.run-dependencies]` of the library's `pyproject.toml` at `bb0b41e`, read). The new workflow's
modules import no Mantid (their imports read at `bb0b41e`; and observed: `tests/gate_test.py::
test_library_import_loads_no_mantid` loads them in a fresh interpreter and finds no `mantid` module loaded).

## What changed in the environment, and which criterion asked for it

| Change in `pyproject.toml` | Why |
|---|---|
| `sympy = "*"` | the library's modules import it (read at `bb0b41e`) |
| `orsopy = "==1.2.1"` | a later work item writes ORSO files with it; 1.2.1 is the analysis nodes' Refl1D environment's version |
| `libopenblas = "0.3.34.*"` | criterion (d): the ground-truth leg passes with it and fails without it (below) |
| `versioningit = "*"` in the `dev` feature | `pixi run show-version` needs it in the environment |
| `match = ["v[0-9]*"]` under `[tool.versioningit.vcs]` | the campaign's `qa/...` and `review/...` tags are not versions (`tests/gate_test.py::test_version_ignores_protocol_tags`) |
| `extend-exclude` of the copy under `[tool.ruff]` | the copy is held to its source, not to QuickNXS's style |
| `[tool.setuptools.package-data]` for the copy's `settings.json`, `LICENSE` and the notice | the copy reads `settings.json` beside its modules, and the licence and the notice travel with the files they cover (observed in a built wheel) |

No version constraint of the base was loosened or tightened. Adding `sympy` and `orsopy` changed no locked version;
the OpenBLAS constraint moved `libopenblas` 0.3.30 → 0.3.34 and, with it, the GCC runtime 15.2.0 → 16.2.0
(`libgcc`, `libgfortran`, `libgomp`, `libstdcxx`).

## The criteria, as observed (analysis-node01, 2026-12-05 and 2026-12-06, pixi 0.60.0)

| Criterion | Observation |
|---|---|
| (a) `pixi install --locked` exits 0 from an empty cache with a pixi below 0.68 on an analysis node, the lock stays format 6, and the repository's CI installs the same lock | the copy form: exit 0 on the analysis node in a clean worktree with empty `PIXI_CACHE_DIR`, `RATTLER_CACHE_DIR` and `UV_CACHE_DIR`; `head -1 pixi.lock` prints `version: 6`; the repository's CI installed the same lock and its `test` job passed (309 passed, 18 skipped, on 2026-12-06). The source form: exit 0 on the analysis node from empty caches, and the CI refused (above) |
| (b) the new workflow's modules import | `tests/gate_test.py::test_library_modules_import` passes: they import as `lr_reduction.*` from the copy, and the library's own reader finds its `settings.json` |
| (c) the existing suite passes with warnings as errors and lists no fewer tests than the base | the gate's `suite` leg passes; the base lists 298 tests; this branch lists the base's and those of `tests/gate_test.py` |
| (d) the `ground-truth` leg passes on every row of the reference's manifest | 45 rows, 45 identical |
| (e) the two MAGREF baselines are compared, every difference reported | 0 differences, in the source form and again in the copy form (the records and their comparison are in the campaign's ledger) |

### How criterion (d) was met

The ground-truth leg compares the data written by the library with the reference's hashes at nine digits: each value
written as `%.9e`. That format changes wherever a value sits near a rounding boundary, so the comparison can fail on
differences far below the ninth digit (observed: the first row of the table below).

| Environment | Ground-truth leg |
|---|---|
| python 3.12.12, numpy 2.4.2, scipy 1.17.0, OpenBLAS 0.3.30 (the solve's first result) | 37 identical, 8 differ (rows 1, 2, 5, 7, 40, 41, 42, 43); in row 1 the largest relative difference per column is below 4e-11 |
| numpy moved to the facility's minor version, 2.1.3 | the same 8 rows |
| and the interpreter moved to the facility's, 3.11.18 (scipy 1.17.1 and h5py 3.16.0 with it) | the same 8 rows |
| that environment with the library from source at the facility release's commit instead of `bb0b41e` | row 1: the same differences |
| the leg's own row driver under the facility's interpreter | row 1 identical |
| the subject's interpreter with the facility's OpenBLAS library preloaded (a diagnostic, not a configuration) | row 1 identical |
| python 3.12.12, numpy 2.4.2, **OpenBLAS 0.3.34** | **45 identical** (the source form, and again the copy form) |

So the interpreter and numpy were left where the solve put them, and only OpenBLAS follows the facility's environment.
**The pin is load-bearing:** a refresh of the lock that moves `libopenblas` is expected to fail the ground-truth leg
with no change to any code (inferred from the table; observed only for 0.3.30). The gate prints both environments'
OpenBLAS on every run, so such a move is visible.

## The gate

```sh
pixi run gate
```

from the repository root. It prints, first, the facts its verdict rests on: the release installed in the facility's
new-workflow environment; the release the expected numbers were built under; the commit of the library (the copy's
`COMMIT`); the tip of upstream `exp`; the copy against upstream at that commit (a difference fails the gate, an
upstream that cannot be read is said and does not); this environment's and the facility's python, numpy and
OpenBLAS. Then it runs every leg it finds in `gate/legs/`, in the order each declares, and prints each with its verdict and wall
time.

| Leg | Order | Checks |
|---|---|---|
| `suite` | 10 | `python -m pytest`, everything QuickNXS already tests, with warnings as errors |
| `ground-truth` | 20 | every row of the reference's manifest, reduced by the library in this environment, equals the reference's hashes at nine digits. The rows are reduced in worker processes started for the leg, never in the gate's own process, and a worker reduces more than one row (`QUICKNXS_GATE_JOBS` of them at once), under the reference build's run conditions (the non-interactive plotting backend, one thread for OMP, OpenBLAS and MKL), over the seat's own values of those variables |
| `reference-leak` | 40 | what the branch adds over the base names nothing of the reference: what each commit since the merge base adds (a merge commit for what it adds beyond its parents), what the working tree adds beyond them (tracked or not), the name of each added path (a renamed path under its new name), the whole of each commit's message and the branch's name |

Exit status: 0 every leg passed; 1 a leg failed (a leg that cannot run fails and says why), a leg file did not load,
a fact could not be read, or the run changed the working tree; 2 no verdict, the facility mount failed under a leg;
3 no verdict, the expected numbers were built under another release than the facility's environment has (rebuild
them).

**Adding a leg** is adding a file `gate/legs/<name>.py` that defines `NAME`, `ORDER` and `run(ctx)`, returning
`gate.runner.LegResult` or raising `gate.runner.CannotRun` or `gate.runner.HostError`. No other file changes. The
`ground-truth` leg calls the library directly and stays as it is; QuickNXS's own LIQREF path gets a leg of its own,
so that a difference shows whether the environment or the program made it. Such a leg reduces the same rows with
the same machinery: `gate.rows.leg(ctx, reduce)`, with `reduce` a module-level function (the workers are spawned and
find it by its module's name) that takes a `gate.rows.Row` and returns `(outcome, detail)`; the preconditions, the
scratch directory, the workers, the bound, the host faults and the tally are the machinery's
(`tests/gate_test.py::test_a_later_leg_can_use_the_rows_machinery`).

**Host faults and rows that do not end.** An error a row raises is read with everything it was raised from, its
causes and its contexts: the copied library catches a failed read of a run and raises an error of its own while
handling it, so the system error is found behind it. The error is the host's if any error of that chain carries the
number of an input or output error a failing network mount gives (EIO, ESTALE, ETIMEDOUT, ENOTCONN and the like),
with or without a file name on it; the row's if the chain carries another number; and if no error of the chain carries
a number, the directory the row was reading is probed (one `stat` and one directory entry, given 30 s) when the error
comes back, before another row's result is taken, and any state but an answer makes it the host's. A row that has not
ended 600 s after its worker took it up is ended: the wait for it ends, its worker is told to stop, and the same probe,
made then, decides between a host error and a failed row that says it did not end. The bound is far above the slowest
row measured on an analysis node (the measurement, and the command that made it, are in the campaign's ledger);
`QUICKNXS_GATE_ROW_BOUND` changes it. A worker held in a read that the system does not interrupt cannot be stopped by
the gate (inferred, not shown: such a process does not act on a signal, the kill included, until the read returns). A
mount that is absent is a leg that cannot run; a mount that errors when read, or does not answer, is a host error. A
host error names the mount and the manifest rows, never a directory of an experiment, and gives no verdict on the
subject (exit 2).

**What the `reference-leak` leg reads, and what it does not.** Names of changed paths are listed by git
NUL-separated with rename detection off; contents are read from git's objects and the added lines are computed by the
leg, so no diff of contents is asked of git. What is read therefore does not depend on the seat's git configuration
or attributes in six respects: the prefixes a diff prints, the quoting of names, a textconv driver, an external diff
driver, an attribute that marks a path as binary or as having no diff, and rename detection
(`tests/gate_test.py::test_leak_scan_reads_every_name_and_configuration`); nor, a seventh, on the language the seat's
git speaks: the leg runs git with `LC_ALL=C` and without `LANGUAGE` wherever it reads git's text
(`test_the_verdict_does_not_depend_on_the_language`, German and French; two calls that read none of git's text, of a
file's content and of a ref's existence, run git as the seat has it); no other respect is claimed. Every added
line is read as text: UTF-8, and a file holding a NUL byte (what git takes for binary) byte for byte; a token written
in another encoding (UTF-16, say) or inside compressed content (gzip, a compressed HDF5 dataset, a git-lfs object) is
not seen. Added content that cannot be read -- a committed file, a tracked file changed in the working tree, an
untracked file, by its own mode or through a directory that cannot be searched, listed or entered -- makes the leg
unable to run. A path git reports as deleted from the working tree is looked at there: only a refusal of the system
(a directory above it that cannot be searched) is content that cannot be read; in every other state it is a deletion,
and what stands at its place now is read as an untracked path is (`test_content_that_cannot_be_reached`). The leg
listens for git's notices that it could not reach a path ("could not open directory", "unable to access",
"permission denied") on two calls only, the working tree's diff and its untracked listing, whatever path a notice
there names (the seat's own git configuration included); a notice met while the base is read or ignored paths are
listed does not stop the leg (`test_only_what_the_branch_adds_can_stop_the_leg`). A refusal names the path and gives the reason with every token
left out, the reason cut after that (`test_a_refusal_shows_no_token`). An untracked symbolic link is read as git
would add it, as the path it points to, not through it. An untracked path that git cannot add (a FIFO, a socket, a
device) is not opened: the leg names it and goes on (`tests/gate_test.py::test_added_content_that_cannot_be_read`).
Each commit's message is read whole, from the commit object, whatever characters it holds.

The tokens are read from the exported reference: every table `reference/*.tsv` by its columns' names (a column named
`ipts` or for an experiment; for runs, a sequence or files, whose numbers of four digits or more are runs;
`direct_beam`; for hashes; and an `IPTS-<n>` in any cell), so that a table added later is read too; and in each
recipe, every `IPTS-<n>`, the numbers of its file name, `sequence`, `runs`, `config.RBnum`, `config.Sname`,
`config.DBname`, each direct-beam file's name, hash, runs and path, and the expected runs and hashes. Other fields are
not read: the numbers of settings (the time-of-flight limits) are not runs
(`tests/gate_test.py::test_every_recorded_run_is_a_token`).

**A token of the reference in a commit.** The leg reads each commit since the merge base, so that a token is seen
before the push, while the commit can still be made again without it. A commit already pushed is not answered by a
later one: the published history keeps it and is not rewritten, so the commit is read again, and the leg is red
again, at each later tip until the branch is merged; what becomes of the branch is the maintainer's decision. A path
that holds a token is printed with the token left out.

**What the gate needs**, all from the environment; no path of the facility's installation is written in this
repository:

| Variable | Points to |
|---|---|
| `QUICKNXS_LIQREF_FACILITY_PYTHON` | the interpreter of the facility's new-workflow environment |
| `QUICKNXS_LIQREF_REFERENCE` | the campaign's reference, exported (the directory that holds `reference/manifest.tsv`) |
| `QUICKNXS_LIQREF_CACHE` | the expected numbers rebuilt from it (the directory that holds `BUILD.json`) |
| `QUICKNXS_LIQREF_BASE` | optional: the branch the `reference-leak` leg compares with; without it, `feature/liqref` as fetched |
| `QUICKNXS_GATE_JOBS` | optional: how many rows the `ground-truth` leg reduces at once (4) |
| `QUICKNXS_GATE_ROW_BOUND` | optional: the seconds after which a row that has not ended is ended (600) |

and a readable `/SNS/REF_L`. A missing variable, directory or mount is a failure of the leg that needs it, never a
pass and never a skip.

## Preparing the two directories

The commands that export the reference and rebuild its expected numbers are in the campaign's reference
(`04-campaign-design.md`, section 5): they put both directories inside the subject clone's git directory, where no
`git add` reaches (observed after the export: `git status --short` lists nothing of either). Then

```sh
pixi run liqref-reference
```

checks both: the manifest and every recipe it names, the build record and every expected file of every row, and the
reference's own `verify --quick`. It prints the number of rows, the tally and the release the numbers were built
under, and nothing that names an experiment.

## The MAGREF baseline

```sh
python -m gate.magref_baseline record --out <a directory outside the working tree>
python -m gate.magref_baseline compare <record A> <record B>
```

`record` reduces and exports, without a display, the reference's two MAGREF sets and the three sample files under
`tests/` (or under `--inputs <directory>`); `compare` lists every difference by file and line, leaving out the two
header lines that carry the program's version and the date. QuickNXS writes each input's absolute path into the
headers it exports and pads a header column to that path's width, so the recorder writes the clone's directory as
`<clone>` and drops the trailing spaces of those comment lines: a record does not depend on where the clone is
(`tests/gate_test.py::test_record_does_not_depend_on_the_clone_directory`). Two records were taken: one at the base
in the base's environment (from a worktree of the base under another directory), one in this environment with no
existing file of `quicknxs/` changed. They compare with 0 differences. The records and their file lists stay out of
this repository (the campaign's ledger holds the lists).

## Tests without a display

`tests/__init__.py` chooses Qt's offscreen platform before it imports any test module, so the test listing needs no
display and draws on none; a platform that is already set is respected
(`tests/gate_test.py::test_listing_needs_no_display`, which runs the listing with the virtual-display plug-in off, so
that a display the plug-in starts cannot satisfy it).
