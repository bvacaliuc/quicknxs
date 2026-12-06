# The environment that carries the LIQREF library, and the gate

QuickNXS calls the scientists' library, `lr_reduction`, for LIQREF reflectivity. This page records how the library
entered QuickNXS's locked environment (what was tried, what was taken, and why), and how to run the gate that holds
the environment to the campaign's reference. It names no experiment, run, file or number of the reference; a row of
the reference is named by its number in the reference's manifest.

## The decision

**Taken: the source form.** `lr_reduction` is a git dependency of the environment, at one full commit of the
library's upstream branch `exp`:

```toml
[tool.pixi.pypi-dependencies]
lr_reduction = { git = "https://github.com/neutrons/LiquidsReflectometer.git", rev = "bb0b41eb85448683e4f7e55d339c008de8f4c81f" }
```

`bb0b41e` was the tip of `exp` when the environment was built (read with
`git ls-remote https://github.com/neutrons/LiquidsReflectometer.git refs/heads/exp` on 2026-12-05 and again on
2026-12-06). The built package reports version `3.1.1rc1`: three release tags name that commit, and the version
string is not what pins the library — the commit is, and the gate prints it. To follow a later tip, change the commit
id, run `pixi lock`, and let the gate's ground-truth leg decide.

**Not tried: the copy form** (the library's modules copied into the package). The source form met every criterion,
so the order of trial stopped there.

**Not a form: the library's conda package.** It brings Mantid, which stays out of this environment. The library's
Python metadata declares no dependency; its conda package declares Mantid and others
(`[tool.pixi.package.run-dependencies]` of the library's `pyproject.toml` at `bb0b41e`, read). The new workflow's
modules import no Mantid (their imports read at `bb0b41e`; and observed: `tests/gate_test.py::
test_library_import_loads_no_mantid` loads them in a fresh interpreter and finds no `mantid` module loaded).

## What changed in the environment, and which criterion asked for it

| Change in `pyproject.toml` | Why |
|---|---|
| `lr_reduction` from git at `bb0b41e` (pypi dependency) | the decision above |
| `sympy = "*"` | the library's modules import it (read at `bb0b41e`) |
| `orsopy = "==1.2.1"` | a later work item writes ORSO files with it; 1.2.1 is the analysis nodes' Refl1D environment's version |
| `libopenblas = "0.3.34.*"` | criterion (d): the ground-truth leg passes with it and fails without it (below) |
| `versioningit = "*"` in the `dev` feature | `pixi run show-version` needs it in the environment |
| `match = ["v[0-9]*"]` under `[tool.versioningit.vcs]` | the campaign's `qa/...` and `review/...` tags are not versions (`tests/gate_test.py::test_version_ignores_protocol_tags`) |

No version constraint of the base was loosened or tightened. The solve that added the library changed no locked
version; the OpenBLAS constraint moved `libopenblas` 0.3.30 → 0.3.34 and, with it, the GCC runtime 15.2.0 → 16.2.0
(`libgcc`, `libgfortran`, `libgomp`, `libstdcxx`).

## The criteria, as observed (analysis-node01, 2026-12-05 and 2026-12-06, pixi 0.60.0)

| Criterion | Observation |
|---|---|
| (a) `pixi install --locked` exits 0 from an empty cache with a pixi below 0.68; the lock stays format 6 | exit 0 in a clean worktree of this branch with empty `PIXI_CACHE_DIR`, `RATTLER_CACHE_DIR` and `UV_CACHE_DIR` (17 s, 4.7 GB fetched); `head -1 pixi.lock` prints `version: 6` |
| (b) the new workflow's modules import | `tests/gate_test.py::test_library_modules_import` passes |
| (c) the existing suite passes with warnings as errors and lists no fewer tests than the base | the gate's `suite` leg passes; the base lists 298 tests, this branch 322 (the base's 298 and the 24 of `tests/gate_test.py`) |
| (d) the `ground-truth` leg passes on every row of the reference's manifest | 45 rows, 45 identical |
| (e) the two MAGREF baselines are compared, every difference reported | 0 differences (the records and their comparison are in the campaign's ledger) |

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
| python 3.12.12, numpy 2.4.2, **OpenBLAS 0.3.34** | **45 identical** |

So the interpreter and numpy were left where the solve put them, and only OpenBLAS follows the facility's environment.
**The pin is load-bearing:** a refresh of the lock that moves `libopenblas` is expected to fail the ground-truth leg
with no change to any code (inferred from the table; observed only for 0.3.30). The gate prints both environments'
OpenBLAS on every run, so such a move is visible.

## The gate

```sh
pixi run gate
```

from the repository root. It prints, first, the facts its verdict rests on: the release installed in the facility's
new-workflow environment; the release the expected numbers were built under; the commit of the library that
`pixi.lock` names; the tip of upstream `exp`; this environment's and the facility's python, numpy and OpenBLAS. Then
it runs every leg it finds in `gate/legs/`, in the order each declares, and prints each with its verdict and wall
time.

| Leg | Order | Checks |
|---|---|---|
| `suite` | 10 | `python -m pytest`, everything QuickNXS already tests, with warnings as errors |
| `ground-truth` | 20 | every row of the reference's manifest, reduced by the library in this environment, equals the reference's hashes at nine digits; each row in a freshly started worker process, under the reference build's run conditions (the non-interactive plotting backend, one thread for OMP, OpenBLAS and MKL), whatever the seat's environment sets |
| `reference-leak` | 40 | what the branch adds over the base names nothing of the reference |

Exit status: 0 every leg passed; 1 a leg failed (a leg that cannot run fails and says why), a leg file did not load,
a fact could not be read, or the run changed the working tree; 2 no verdict, the facility mount failed under a leg;
3 no verdict, the expected numbers were built under another release than the facility's environment has (rebuild
them).

**Adding a leg** is adding a file `gate/legs/<name>.py` that defines `NAME`, `ORDER` and `run(ctx)`, returning
`gate.runner.LegResult` or raising `gate.runner.CannotRun` or `gate.runner.HostError`. No other file changes. The
`ground-truth` leg calls the library directly and stays as it is; QuickNXS's own LIQREF path gets a leg of its own,
so that a difference shows whether the environment or the program made it.

**What the gate needs**, all from the environment; no path of the facility's installation is written in this
repository:

| Variable | Points to |
|---|---|
| `QUICKNXS_LIQREF_FACILITY_PYTHON` | the interpreter of the facility's new-workflow environment |
| `QUICKNXS_LIQREF_REFERENCE` | the campaign's reference, exported (the directory that holds `reference/manifest.tsv`) |
| `QUICKNXS_LIQREF_CACHE` | the expected numbers rebuilt from it (the directory that holds `BUILD.json`) |
| `QUICKNXS_LIQREF_BASE` | optional: the branch the `reference-leak` leg compares with; without it, `feature/liqref` as fetched |
| `QUICKNXS_GATE_JOBS` | optional: how many rows the `ground-truth` leg reduces at once (4) |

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
`tests/`; `compare` lists every difference by file and line, leaving out the two header lines that carry the
program's version and the date. Two records were taken: one at the base in the base's environment, one in this
environment with `quicknxs/` unchanged. They compare with 0 differences. The records and their file lists stay out of
this repository (the campaign's ledger holds the lists).

## Tests without a display

`tests/__init__.py` chooses Qt's offscreen platform before it imports any test module, so the test listing needs no
display and draws on none; a platform that is already set is respected
(`tests/gate_test.py::test_listing_needs_no_display`).
