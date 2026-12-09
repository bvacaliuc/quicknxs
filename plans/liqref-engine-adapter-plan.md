# Plan: `liqref-engine-adapter` — a recipe in, arrays out: QuickNXS reduces LIQREF by calling the library, and the gate holds that path to the reference

**Campaign:** `liqref` · **Leaf:** `liqref-engine-adapter` (K2; refs `triage/liqref-engine-adapter-v2` for the merge of K1's branch, which is not an attempt; `triage/liqref-engine-adapter`, `feature/liqref-engine-adapter`, `qa/liqref-engine-adapter`) ·
**Status:** dispatched 2026-12-06 as v1, attempt 1 of 3, sealed against K1's branch at `37af210`. It goes out before K1 has passed, on the maintainer's word; K1's fourth attempt is in flight ·
**Base:** K1's branch at `37af210`, K1's third attempt as gated: the feature branch is cut from that commit, because this work item needs K1's environment, its copy of the library and its `gate/`. It takes K1's later commits only from K1's passing tip, by one regular merge, and its `qa/` tag is not pushed before that merge (acceptance 8). K1's fourth attempt changes `gate/leak.py`, `tests/gate_test.py` and the document, none of which this work item touches. The base is `feature/liqref` once K1 is merged ·
**PR:** draft; into `feature/liqref` once K1 is merged, stacked on K1's request before; only the human merges ·
**Requirement:** R1 · **Review domains:** design (block), numerical (block), test (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

This file is public: it rides `triage/liqref-engine-adapter` on the subject. It names an entry of the
campaign's reference by its row number in the manifest and nothing else. What needs more is in the campaign's
ledger, named here by file.

## Declared scope

**In.** Five new files, and one line of one existing file.

1. `quicknxs/liqref/__init__.py` and `quicknxs/liqref/adapter.py`: the recipe, the result, the one function
   that reduces, the one error type (B1 to B8).
2. Two files under `gate/`: the leg's file under `gate/legs/`, and in `gate/` the module that holds its row
   reduction (B9). K1's machinery asks for a function of a module: a leg is found by its file, under a name
   that the machinery's spawned workers cannot import.
3. `tests/liqref_adapter_test.py`: the pins of section 6 that need no facility.
4. One line of `tests/gate_test.py`, in K1's test of the legs the gate finds
   (`test_gate_runs_the_legs_it_finds`): the assertion that the legs found are exactly K1's three becomes the
   assertion that K1's three are among them. Nothing else of that file is changed. K1's own clause says that a
   later work item adds a leg by adding a file; as built, its test did not allow it (B10). The same line is
   changed in the same way by the MAGREF guard's work item; whichever is merged second finds it done.

**Out.**

- Every existing file of `quicknxs/`, `gate/` and `tests/`, but for the one line of the scope's item 4. K1's legs
  and its comparison are not changed.
- The window and the model object behind it (K20); a recipe read from a reduced file (K4); the direct-beam
  object (K5); any file written for a user (K6).
- Reducing the other angles when one fails, and telling a user about a setting the library does not know:
  those are R9's cases and K12's. This work item gives them one error type and a result with room for them
  (D-3).
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

R1: for each of the reference's sequences, the LIQREF path of QuickNXS, without a display, given the runs
and the settings of the recipe, produces the combined curve and each angle's curve, and every data block has
the recipe's hash. "A difference is a fault in the adapter." The request's row for this work item: "recipe
in, arrays out: no file, no window, no shared figure state; the configuration copied per call; every path
explicit."

Today QuickNXS's own LIQREF reduction is wrong and nothing in the program calls the library. After K1 the
library is in the environment and the gate shows that the environment reproduces the reference by calling
the library directly. The program has no path of its own to it.

## 2. Verified facts (2026-12-06; the library at `bb0b41e`, the subject's base `fbd8672`)

Read at those commits, not run: the facility's data are not on the Analyst's machine. "calc" is
`nr_reduction_calc.py`, "file" is `new_reduction_from_file.py`, "config" is `nr_reduction_config.py`, all in
the library's `src/lr_reduction/`.

| # | Fact | Evidence |
|---|---|---|
| V1 | The class is `NR_Reduction(config)`; `reduce(self, save=True, save_all=True, plot=None, eight_col=None, save_pdf_summary=False)` returns a dictionary: `Q`, `R`, `dR`, `dQ`, `L`, `dL`, `T`, `dT` for the combined curve, each also as `…_per_run` (lists, valid runs only), and `config`, `figures`, `used_log_vals` | calc:31, 111, 244-264 |
| V2 | With `save=False, save_all=False` and no summary, `reduce()` writes no file: each angle's file is under `if save_all:`, the combined file under `if save or save_all:`. `reduce_from_file` cannot be told not to write: it calls `reducer.reduce(eight_col=…, plot=…, save_pdf_summary=…)` | calc:190, 215; file:82 |
| V3 | **The files hold what `reduce()` returns.** A data block is `np.column_stack((results['Q'], results['R'], results['dR'], results['dQ']))` written by `np.savetxt(…, delimiter='\t')` with numpy's default format `'%.18e'`; nothing rounds, sorts or filters between the returned arrays and the file | `save_reduced_data.py:31, 44-45`; numpy 2.4.2, the default of `savetxt`'s `fmt` |
| V4 | The combined curve is made in memory: the angles' arrays are concatenated and ordered by `np.argsort(Q_combined)`, with no `kind`. Every angle is on one Q grid, so overlapping angles hold equal Q, and the order of two rows at equal Q is whatever that sort gives | calc:201-212, 418; the ledger's `todo-combined-curve-row-order-at-equal-q.md` |
| V5 | **The order of the runs decides the numbers.** Each angle is scaled against the previous valid one, in list order, inside `reduce()`; the first is normalized when the setting asks. The class takes the runs as given; `reduce_from_file` re-orders them by the files' own sequence log and fills gaps with `None` | calc:156-173, 1157-1160; file:159-182 |
| V6 | **The configuration passed in is changed and never copied.** `self.config = config`; `self.config.ScaleFactor[i] *= scale` inside the caller's list; `plotON`, `LambdaMinUse`, `LambdaMaxUse`, `IncidentTheta` during a reduction; `method_per_run`, `subname`, `useCalcTheta` and five defaults at construction | calc:40, 173, 132, 385-395, 43-109 |
| V7 | **One figure is made on every reduction, whatever the flags:** "Always create this last figure", `fig, ax = plt.subplots()`; it is kept in the result and closed by `plt.close()` with no argument when `plotON` is false. The subject chooses the Qt backend for its window: `matplotlib.use('QtAgg')` | calc:220-221, 235-239; `quicknxs/mplwidget.py:11` |
| V8 | The library prints on standard output at 23 reachable places and uses neither `logging` nor `warnings` | calc (17 places), `binary_processing.py` (4), `save_reduced_data.py` (2) |
| V9 | The configuration has four path settings. Unset, they resolve under the facility's directory of the experiment: outputs and binaries, raw runs, direct beams. A raw file is `<raw directory>/REF_L_<run>.nxs.h5`; a missing one raises `FileNotFoundError` before anything else of that run is read | config:110-135; calc:325-328 |
| V10 | What the library raises: `ValueError` from its validation at construction and from inside a reduction; `RuntimeError` for any failure of its reader; a bare `KeyError` for a direct-beam file without its direct pixel or detector angle. An unknown setting is refused by `reduce_from_file`'s loader (`AttributeError`), not by the class | calc:55-109, 350-351, 404-405; file:449 |
| V11 | The configuration's `__init__` sets 55 attributes and validates nothing itself | config:27-108 |
| V12 | The nine modules of the new workflow hold no mutable state at module or class level; what is shared in a process is pyplot's | read of each module's top level |
| V13 | In the subject, `quicknxs/__init__.py` imports neither Qt nor `quicknxs.config`. `quicknxs.config`, when imported, creates a directory in the user's home. Modules are flat, with relative imports; the sub-packages are `config/` and `buzhug/`. Tests are `tests/*_test.py`, and `tests/__init__.py` imports every one of them | `quicknxs/__init__.py`; `quicknxs/config/__init__.py:50-53`; `pyproject.toml:71-77` |
| V14 | **The library is K1's copy.** `quicknxs/liqref_engine/lr_reduction/` holds the library's files byte for byte at `bb0b41e`; importing `quicknxs.liqref_engine` loads the copy as `lr_reduction` and raises if another `lr_reduction` is already loaded in the process. That import pulls in the library's `__init__` only; `matplotlib.pyplot` comes with the first of its modules | K1 at `13f9f22`: `quicknxs/liqref_engine/__init__.py` (`COMMIT`, `FILES`, `_install`) |
| V15 | **K1's gate, as built at its v3.** A leg is a file of `gate/legs/` with `NAME`, `ORDER` and `run(ctx)`, found by `gate/runner.py` and loaded under a name of its own (`gate_leg_<file>`); the legs are `suite` (10), `ground-truth` (20) and `reference-leak` (40). `gate/rows.py` is the rows machinery: `leg(ctx, reduce)` checks the preconditions, makes a scratch directory outside the repository and the mount, reduces every manifest row with `reduce` in spawned workers under the reference build's run conditions, with a bound on each row, decides what is a host fault, and tallies. `reduce` is a function of a module (the workers find it by its module's name); it takes a `Row` (`number`, `recipe`, `cache`, `mount`, `scratch`) and returns an outcome and a detail that names no experiment, run or sequence; `rows.PASSING` is `identical` and `equal to nine digits`. `gate/truth.py` offers `reference_hashes`, `self_check` and `compare_row` (label, path and expected hashes for each file; it reads a file's data block, hashes its lines as they are and again at `%.9e`), and the library-direct `reduce_row`; its leg is `rows.preconditions`, the self-check, then `rows.leg(ctx, reduce_row)`. `gate/runner.py` offers `Context`, `LegResult`, `CannotRun` and `HostError` | K1 at `37af210`: `gate/rows.py:1-20, 37-38, 288-350`, `gate/truth.py:32-64, 99-143`, `gate/runner.py:66-99`, `gate/legs/ground_truth.py` |

Not established by reading, and what the leg of B9 shows: that the class, given a recipe's runs and settings
as they stand, reproduces what the reference made through `reduce_from_file`; and that the order of rows at
equal Q in this environment is the reference's.

## 3. Design — behaviours

| # | Behaviour |
|---|---|
| B1 | **One module, one function.** `quicknxs/liqref/adapter.py` offers one function that takes a recipe and returns a result. It reaches the library only through `quicknxs.liqref_engine` (V14), and imports the library's modules under the library's own name, never by the path of the copy's package, which would load each module a second time. Importing the module imports neither Qt, nor `quicknxs.config`, nor Mantid, and creates no file in the user's home or in the working directory. |
| B2 | **A recipe is plain data and every path in it is explicit.** It holds the runs in the order they are to be reduced, the settings under the library's own names, the experiment, the directory of the raw runs and the directory of the direct-beam files. A recipe without runs, without either directory, or with a setting the library's configuration does not have, is refused before the library is called. The adapter itself sets the runs, the experiment, the plotting switch and all four path settings on every call; a recipe whose settings give one of them another value is refused. The two output paths point into a scratch directory of the adapter's own, which is removed when the call returns. |
| B3 | **The adapter calls the library's class with the runs as given,** nothing saved and nothing plotted. It does not go through `reduce_from_file`, and it does not re-order, group or pad the runs. |
| B4 | **A call does not change the caller's recipe.** After a call it equals a deep copy taken before the call, its lists included; reducing one recipe twice gives equal arrays. |
| B5 | **A result is plain data.** For each angle: Q, R, dR, dQ. For the sequence: the combined Q, R, dR, dQ exactly as the library returned them, in the library's row order; they are not sorted, de-duplicated or rebuilt: rows at equal Q come back in the order the library gave them. Also the settings as the library left them, the library's version, and what the library printed. A result holds no object of a type the library defines. |
| B6 | **What the library does on its own is contained.** What the library prints through Python's standard output during a call does not reach the caller's; it is kept in the result. No figure is left: pyplot's list of figures after the call is what it was before, under a non-interactive backend and under the window's Qt backend. No file is left in the working directory, in the recipe's two directories or in the adapter's scratch directory, which is removed. What a compiled library writes to the process's output by itself is not caught and is not claimed. |
| B7 | **One call at a time.** A call that arrives in the same process while another is running waits for it. |
| B8 | **One error type.** An exception that the library raises during a call, and every refusal of B2, is raised as the adapter's one error type; an interrupt or an exit of the interpreter passes through unchanged. It carries the run it belongs to where one is known, the library's own message, and the library's exception as its cause. The adapter does not retry, leave an angle out, or drop a setting. |
| B9 | **The gate gets a leg of its own:** a file under `gate/legs/` with `NAME = "ground-truth-program"` and `ORDER = 25`, which puts it after K1's library-direct leg, and its row driver in a module of `gate/`. It uses K1's rows machinery and K1's comparison as they are (V15): the leg is the machinery's preconditions, the reference's self-check, and the machinery run with a row reduction of this work item's own; it copies none of them. The machinery gives the scratch directory, the workers, the run conditions, the bound on a row and the decision on a host fault. For every row of the manifest it makes the recipe from the row's reference recipe (the runs, the settings, the experiment; the raw runs from the facility's directory of that experiment; the direct beams from the copies the seat's cache verified), reduces it through B1, writes each returned set of arrays as the library writes a data block (V3: the four columns, tab-separated, numpy's default format) and holds the combined curve and every angle to the recipe's hashes with K1's comparison, so that a row reads identical where the arrays are the library's to the last bit, and equal to nine digits where they are not. It reduces under the conditions the reference's own rebuild sets, which the machinery sets: the non-interactive backend, and one thread for each numerical library. A failure names the manifest row and the curve, never an experiment, a sequence or a run. A row fails if its reduction through B1 left a figure open, left a file beside the ones the row reduction writes for the comparison, or let the library print on standard output. An input or output error on the mount, or a read that does not return, is the machinery's to decide, as in K1's leg. K1's library-direct leg is not changed and still runs: a difference then shows whether the environment or the program made it. |
| B10 | **K1's test of the legs lets a leg be added.** It asserts that K1's three legs are among the legs found and, as before, that `suite` and `ground-truth` come first and `reference-leak` last. It no longer asserts that they are the only ones. |

## 4. Files to change

| File | Change |
|---|---|
| `quicknxs/liqref/__init__.py` (new) | a docstring |
| `quicknxs/liqref/adapter.py` (new) | B1 to B8 |
| `gate/legs/ground_truth_program.py` (new) | the leg: `NAME`, `ORDER`, `run(ctx)` (B9) |
| `gate/program_truth.py` (new) | the leg's row reduction, a function of a module that the machinery's workers import (B9) |
| `tests/liqref_adapter_test.py` (new) | section 6 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a reference row reduces and every hash agrees | common | the leg passes that row | G1 |
| 2 | the combined curve fails and every angle of the row agrees | common on a first build | first B5: was the combined curve touched? Then the order of rows at equal Q, by the steps of the ledger's todo. The gate does not sort rows to pass | T5; G1 |
| 3 | every angle after the first fails | edge | the order of the runs was not kept (B3), or the settings changed between angles (B4) | T4, T7 |
| 4 | one recipe reduced twice gives different arrays | edge | the library's changes to its configuration leaked into the recipe (V6) | T4 |
| 5 | a figure stays, or a window appears | edge | B6 | T6; G3 |
| 6 | a run's file is missing; a direct-beam file lacks a value; a setting is unknown; the library refuses a geometry | common | the adapter's error, with the run and the library's message; nothing is left out or retried here | T3, T9, T10 |
| 7 | a later release of the library renames what the adapter calls | edge | T1 fails when the library's commit is moved | T1 |
| 8 | a later work item calls from a second thread while a reduction runs | edge | the second waits | T8 |
| 9 | the mount gives an input or output error during the leg | common on the analysis cluster | host error, no verdict on the subject | B9; K1's rule |
| 10 | a recipe's settings name an output directory | pathological | refused: a recipe has no output path, and the adapter writes nowhere | T3 |
| 11 | **observed 2026-12-06, on the MAGREF guard's branch:** K1's test of the legs asserts the exact set of K1's three, so the suite fails as soon as a leg is added | observed | the one line is edited (B10); nothing else of K1 is touched | B10; T11 |

## 6. Red-Green seed

Red today: `quicknxs.liqref` does not exist; the gate has no leg for the program's own path.

The repository's CI has no facility data, so the suite cannot reduce a run. In the suite the library's class
is replaced, by the test's own patching of the name the adapter imports, with a stand-in that behaves as
section 2 says the class behaves; the adapter gets no argument that exists only for tests. The real class is
held by T1 and T10 in the suite and by the leg on every row.

| Test (in `tests/liqref_adapter_test.py`) | Pins |
|---|---|
| T1 `test_library_seam` | after `quicknxs.liqref_engine` is imported, the class and the configuration import from the library; `reduce` takes `save`, `save_all` and `plot`; the configuration has the four path settings and the attributes the adapter sets |
| T2 `test_import_is_clean` | B1: in a child process whose home is a scratch directory, importing the adapter leaves Qt, `quicknxs.config` and `mantid` out of the loaded modules and creates no file; no module of the library is loaded under a second name |
| T3 `test_refused_recipes` | B2: no runs; no raw directory; no direct-beam directory; a setting the configuration lacks, named in the error; a path setting or a run list inside the settings that disagrees. The stand-in is not called |
| T4 `test_recipe_is_not_changed` | B4: the stand-in changes the configuration it is given as V6 lists, the multiplication inside the list included; the recipe equals its deep copy; two calls return equal arrays |
| T5 `test_result_is_plain_and_in_order` | B5: the arrays equal the stand-in's; the combined rows come back in the stand-in's order, which has two rows at equal Q in an order a sort by Q and R would change; no attribute of the result has a type from the library or from the stand-in; the settings as left and the version are there |
| T6 `test_contained` | B6: the stand-in prints, opens a pyplot figure and leaves it, and writes a file into each output path it was given. Nothing of it is on the caller's standard output, and the result holds what was printed; `plt.get_fignums()` is unchanged; no file is left in the working directory, in the recipe's two directories or in the scratch directory, which is gone. Run under `Agg` and under `QtAgg` with the offscreen platform |
| T7 `test_what_the_library_is_given` | B2, B3: the stand-in records its arguments: the runs in the recipe's order; all four path settings set, the raw and direct-beam directories the recipe's, the two output paths inside the adapter's scratch directory; `save`, `save_all` and `plot` false |
| T8 `test_one_call_at_a_time` | B7: two threads call; the stand-in records entry and exit; they do not overlap |
| T9 `test_library_errors_are_wrapped` | B8: for each kind of V10 raised by the stand-in, at construction and in `reduce`, the adapter's error carries the library's message and has the exception as its cause; an interrupt raised by the stand-in comes out as itself |
| T10 `test_real_class_missing_run` | the real class, as far as it goes without data: a recipe of made-up settings whose run has no file in an empty raw directory gives the adapter's error naming that run, with the library's `FileNotFoundError` as its cause; B6 holds for that call |
| T11 K1's `test_gate_runs_the_legs_it_finds`, as edited | B10: it passes with this leg in `gate/legs/`; it fails when one of K1's three leg files is not found |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** the new leg passes on every row of the manifest, combined curve and every angle, and each row's
  outcome is the one K1's library-direct leg gives for that row in the same run of the gate (identical where
  that leg says identical).
- **G2** the leg is shown to fail: in a scratch copy of the reference, one combined hash changed, then one
  angle's hash changed; each time the leg names that row and that curve.
- **G3** the leg's own check of B6 on each row holds, and is shown to fail, naming the manifest row, when the
  adapter's capture of standard output is switched off for one run.

## 7. Mutate-once gate

Each row is applied once to the thing the test names; the observed `<test> -> N failed` is written in the
commit body; the mutation is removed before the commit. The frame is enumerated first: every helper this
branch introduces, one row per call site.

| # | Clause | Test | Mutation | Must go red |
|---|---|---|---|---|
| M1 | B3 | T7 | the library called with `save=True`; then with the runs sorted | T7, both |
| M2 | B4 | T4 | the deep copy made shallow | T4 |
| M3 | B5 | T5 | the combined rows re-ordered by Q and R; then a library object left in the result | T5, both |
| M4 | B6 | T6 | the capture of standard output removed; the figure left; the scratch directory left | T6, each |
| M5 | B2 | T7, T3 | one path setting left unset; a missing raw directory given a default instead of refused | T7, T3 |
| M6 | B7 | T8 | the wait removed | T8 |
| M7 | B8 | T9 | a library exception let through as it is; the cause dropped | T9, both |
| M8 | B1 | T2 | `quicknxs.config` imported by the adapter | T2 |
| M9 | B9 | G2 | the leg made to compare the combined curve only | G2's second run |
| M10 | T1 | T1 | one of the attributes the adapter sets misspelt in the pin's list | T1 |
| M11 | B10 | T11 | one of K1's three leg files hidden from the discovery, each in turn | K1's test, each |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, with
   K1's legs and the new leg, each with its wall time; G1, G2 and G3 are written with the verdict.
2. What this branch adds beyond K1's branch is the five new files and the one line of `tests/gate_test.py` named in the scope, and no other: `git diff
   --stat <K1's commit that this branch holds>..HEAD`.
3. The suite passes with warnings as errors and lists no fewer tests than its base plus this file's; ruff is
   clean on the new files with the repository's configuration.
4. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame and
   every change without a row.
5. K1's leg for the reference passes on this branch: nothing of the reference is in the diff, the commit
   messages, the branch name or the pull request's text.
6. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
7. The pull request says how a failing row is looked at: with the campaign's comparison tool, outside the
   gate and outside the repository (the ledger names it).
8. The branch holds K1's passing tip, taken by one regular merge, and the gate of criterion 1 is run at or
   after that merge. The `qa/` tag is not pushed before K1 has passed. If K1's fourth attempt is rejected, this
   work item waits where it is and says so in the ledger.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`), each as it bears here. *A git
dependency drags its submodules in:* push the branch early and read the repository's `test` job before the
`qa/` tag. *Run a new guard on the branch it guards before trusting it:* K1's leak leg passed every made-up
case and failed its first real run; this work item's leg is run on the facility, on every row, before the
`qa/` tag, and every finding is read before a rule is changed. *A copy that answers to the library's own
name:* V14. *A nine-digit hash is a check of the build:* from K1's build, in the ledger (`todo-nine-digit-hash-sensitive-to-blas.md`): the reference's hash is a check
that a build repeats, not a tolerance. Another build of the BLAS library moved eight rows past it with every
value within a few parts in a hundred billion, and the pin of that library in K1's environment is what
makes the numbers repeat. So R1's sentence "a difference is a fault in the adapter" holds only while K1's
library-direct leg passes in the same run on the same node: if both legs fail, it is the environment or the
node; if only this work item's leg fails, it is the adapter. Also from the ledger: the order of rows at
equal Q (`todo-combined-curve-row-order-at-equal-q.md`, not seen in K1's environment); the reference's rule
is a text format, and K1's comparison is the only one (K1's plan, B3).

K1's later learnings, from its three reviews, bear on every guard and every sentence here. *A guard that
holds one shape is the defect:* before a guard is written, the shapes its input takes in the real data are
listed, and the fixture carries the real shape. *Make the guard's test see the case it claims:* after a case
is written, the guard is broken for that case alone and the test is seen to go red. *A sentence that says
every, never, always, cannot or whatever* is pinned by a named test, or reworded to what a test shows, or
marked as inferred where it stands: this is what acceptance 6 was held to, three times, in K1.

## 10. Decisions

- **D-7 — the one line of K1's test is edited here, and in the MAGREF guard's work item, in the same way.** K1 is at
  its review and is not changed for it. The edit makes K1's own sentence true: a later work item adds a leg by
  adding a file. Each later leg is ordered between K1's `ground-truth` and its `reference-leak`, which K1's
  test still asserts.
- **D-1 — the class, not `reduce_from_file`.** The class writes nothing when told so (V2), which makes "no
  file" true instead of contained. And the window's table will decide the order of the angles (K7), while
  `reduce_from_file` re-orders and regroups by the files' own log (V5). For the reference's rows the two give
  the same order; that they give the same numbers is what the leg shows, on every row.
- **D-2 — a new sub-package, `quicknxs/liqref/`.** Each later work item without a window (the recipe from a
  reduced file, the direct beam, the writer) adds a file of its own there, so that they do not overlap and can
  be built side by side.
- **D-3 — failures: one error type, nothing more here.** R9's cases in a user's hands are K12's. A result
  keeps its angles as a list of entries, so that a status per angle can be added later without changing what
  a caller reads today.
- **D-4 — a stand-in in the suite.** The repository's CI cannot reduce a run. The stand-in holds the adapter's
  own logic; T1 and T10 hold the real class as far as it goes without data; the leg holds everything on the
  facility. A stand-in that drifts from the class shows as a leg that fails with a suite that passes.
- **D-5 — calls are serial.** The library's figure goes through pyplot, which belongs to the process (V7,
  V12). Until the library makes its figures as objects, one call at a time; a second thread is a later work
  item's decision and starts from this.
- **D-6 — no second comparison, and the library's own format.** The leg writes the arrays as the library
  writes a data block (V3) and hands the files to K1's comparison; it does not hash by a rule of its own.
  Written at nine digits instead, a row could never read identical, and the leg could not tell the
  library's own bits from numbers that are merely close.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| one module, clean import | B1 | T2 | M8 |
| every path explicit; refusals | B2 | T3, T7 | M5 |
| the class, the runs as given, nothing saved or plotted | B3 | T7 | M1 |
| the recipe unchanged | B4 | T4 | M2 |
| a plain result in the library's order | B5 | T5 | M3 |
| contained | B6 | T6; G3 | M4 |
| one call at a time | B7 | T8 | M6 |
| one error type | B8 | T9, T10 | M7 |
| the library's seam | V1, V9 | T1 | M10 |
| the program's own path reproduces the reference | B9, R1 | G1, G2 | M9 |
| K1's test of the legs lets a leg be added | B10 | T11 | M11 |

## The branch takes K1's branch as merged (2026-12-09; work order `triage/liqref-engine-adapter-v2`)

**This is not an attempt at K2.** K2 has passed at `76c8af1`, and nothing of its scope is built, changed or
reviewed again. The work order is on the bus only because the bus is how the Developer takes work.

**Why.** K22 and K23 are in the base, and K1's branch holds the base since 2026-12-08 (`f7ad3c6`, gated by the
Integrator). This branch is cut from K1's, and takes that line by one regular merge before its own request is
merged.

**What is done.**

1. On `feature/liqref-engine-adapter` at `76c8af1`: one regular merge of K1's branch at `f7ad3c6`. No rebase, no squash.
2. **No conflict is expected.** This branch changed none of the files the base brought, and neither
   `pyproject.toml`, `setup.py`, `setup.cfg` nor `pixi.lock`; a merge of the two commits made without a working
   tree (`git merge-tree`) is clean (2026-12-09). **A conflict stops the work:** it is written to the campaign's
   ledger, and nothing is merged by hand.
3. The gate on the merge commit, and the clean-worktree locked install.
4. `qa/liqref-engine-adapter` at the merge commit.

**Declared scope.** In: the merge commit. Out: every other content of every file; any change to what
K2 built.

**Acceptance.**

1. The commit at the tag has two parents: `76c8af1` and `f7ad3c6`.
2. `git diff f7ad3c6..<the tag> --stat` names what this branch added to K1's and no other file; `git diff
   76c8af1..<the merge commit> --stat` names what K1's branch brought: K22's and K23's files, and `pixi.lock`.
3. `pixi.lock` at the tag is byte for byte K1's at `f7ad3c6`.
4. `pixi run gate` returns zero at the tag, each leg with its wall time; the locked install from a clean
   worktree returns zero.
5. No `todo.md` is in the tree at the tag.

## Revision history

- **2026-12-09 (A-76): the branch takes K1's branch as merged.** A work order on the bus (`triage/liqref-engine-adapter-v2`) that is not an attempt: the section above.
- **v1 — 2026-12-06 (A-11):** staged, not dispatched. Sealed against the library at `bb0b41e` and the subject's
  base `fbd8672`: every line of section 2 was read at those commits. Not yet sealed against K1's branch, which
  does not exist on the bus: the name of the leg's file, the name of K1's comparison and the form in which the
  library is imported are read there before dispatch, and this plan is amended for them.
- **v1 amended at staging — 2026-12-06 (A-12), on what K1's build found:** the leg's run conditions are named
  (B9); section 9 takes in that the hash checks a build, and how the two ground-truth legs are read together.
- **v1 sealed against K1's branch — 2026-12-06 (A-14), at `13f9f22`:** the library is K1's copy, reached through
  `quicknxs.liqref_engine` (V14, B1, T1); the leg is two files, as K1's legs are, with its name and its order
  (V15, B9, section 4, acceptance 2); K1's four learnings are taken in (section 9). If K1 is rejected and its
  branch changes, this seal is made again.
- **v1 amended at staging — 2026-12-06 (A-16), from the review of K1:** the library's modules are imported under
  the library's own name only (B1, T2): the review found that the copy's package path loads a second copy of
  a module. K1 is at its second attempt; this plan's seal against K1's branch is made again when K1 passes,
  and its leg then uses K1's machinery for the rows instead of a copy of it.
- **v1 sealed again — 2026-12-06 (A-20), against K1's branch at `3ee6743`** (K1's v2 as built; not yet passed).
  K1's v2 moved what this leg shares into `gate/rows.py`: the leg is now the machinery with a row reduction
  of its own and copies nothing (V15, B9, the scope's item 2, section 4). Two changes of this plan's own at
  the seal: the arrays are written in the library's format, so that a row can read identical (B9, D-6, G1:
  each row's outcome is the library-direct leg's); the checks for a figure, a file or printed output are made
  on each row, which names the row (B9, G3). The library is unchanged (`bb0b41e`), so V1 to V13 stand. Sealed
  once more only if K1 passes with another tip.
- **v1 sealed once more — 2026-12-06 (A-23), against K1's branch at `37af210`** (K1's v3 as built; not yet
  passed). The machinery's interface is the one this plan uses (`rows.leg(ctx, reduce)`, a `Row`, an outcome and
  a detail); K1's v3 changed how it tells a host's fault and when it probes, which this leg takes as it is.
  Only line numbers moved (V15). `gate/truth.py` and `gate/runner.py` changed two sentences of description.
- **v1 dispatched — 2026-12-06 (A-26), attempt 1 of 3,** on the maintainer's word, after K1's fourth attempt
  and before K1 has passed (the ledger holds the words). The branch is cut from `37af210` and takes K1's passing
  tip by a merge before its `qa/` tag (the header's base line, acceptance 2 and 8). Before it went out the
  clauses were read once for what cost K1 two reviews, sentences that say more than a test can show: B1, B4,
  B5, B6, B7 and B8 now say what T2, T4, T5, T6, T8 and T9 show, and B6 names what it does not claim. Section 9
  takes in K1's later learnings.
- **v1 amended at build — 2026-12-06 (A-28), on the Developer's decision request for the MAGREF guard (D-24),**
  which names this work item too: K1's own test of the legs asserts the exact set of K1's three, so the gate
  fails as soon as a leg is added. The declared scope is widened by that one line (the scope's item 4, B10, T11,
  M11, row 11, acceptance 2, D-7). Still v1, attempt 1 of 3: nothing was gated.
