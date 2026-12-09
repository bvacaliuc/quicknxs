# Plan: `liqref-window-seam` — the window makes a result at one place, and for LIQREF that place answers from a model that holds the sequence

**Campaign:** `liqref` · **Leaf:** `liqref-window-seam` (K20; refs `triage/liqref-window-seam-v3`, `feature/liqref-window-seam`, `qa/liqref-window-seam`) ·
**Status:** v3 dispatched 2026-12-09, attempt 3 of 3, the last before the cap. v2 was built at `1dce147`: the gate passed, each of v1's five items is mended and shown mended, and the review gate rejected it on one item, in the tests (`todo.md` at `517a248`). v3 continues from `517a248`. Before that: v2 dispatched 2026-12-09, attempt 2 of 3. v1 was built at `71217ec`: the gate passed, the seam, the model, the drawing, MAGREF's own way and the new leg hold, and the MAGREF baseline's move was checked by the review; the review gate rejected it on five small items (`todo.md` at `4cc31a1`). v2 continues from `4cc31a1`. Before that: dispatched 2026-12-09, attempt 1 of 3; **amended at step 0 on the same day** (the Developer had stopped there, as the step says; nothing was built; this is not an attempt): see "Amended at step 0"; **and amended at the gate** (the Developer had built it and stopped at the `magref` leg; not an attempt): see "Amended at the gate" ·
**Base:** `feature/liqref-readers-open-safely` at `eedfc7d` (K25's passing tip; it holds K2's adapter, K4's reader and K5's module), and K24's passing tip `d7e3353` taken by one regular merge as the branch's first commit: it holds the `magref` leg, the guard of what K20 touches (V15). K20 changes no file of either ·
**PR:** draft; stacked on K25's request, and it says that it also holds K24's branch; only the human merges ·
**Requirement:** R6 and R10, their ground · **Review domains:** design (block), test (block), ui (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Six new files, and six existing ones in the places named.

1. `quicknxs/results.py` (new, no Qt): the one function that makes a specular result (B1).
2. `quicknxs/liqref/model.py` (new, no Qt): the model, the LIQREF result, the closed list of sentences (B2, B3).
3. `tests/liqref_model_test.py` and `tests/liqref_window_seam_test.py` (new).
4. `gate/legs/ground_truth_window.py` and `gate/window_truth.py` (new): the gate's leg and its row function (B8).
5. `quicknxs/main_gui.py`, in these places and no other:
   - its three calls of the class `Reflectivity` (in `calc_refl` and in `recalculateReflectivity`) call the seam;
   - the window makes its model when it is made, and gives it to the seam;
   - `calc_refl` and `plot_refl`, for a LIQREF dataset (B4);
   - one helper, and its call at the top of each function of B5's table; `automaticExtraction`'s stop,
     `plot_xtof`'s sentence and `calcReflParams`' way for a LIQREF dataset, as that table says.
6. `quicknxs/qio.py`: its three calls of the class call the seam. Nothing else.
7. `quicknxs/separate_plots.py` and `quicknxs/rawcompare_plots.py`: the one call in each calls the seam.
   Nothing else.
8. `quicknxs/liqref/__init__.py`: one sentence of its description (the standing sentences below).
9. `gate/legs/magref.py` **(added at the gate)**: the value of `BASELINE_TREE` and the comment beside it; no
   other line (B7).

**Out.**

- `quicknxs/qreduce.py`: the reader, `LRDataset`, the class `Reflectivity`. The detector axis is decided here
  (D-1) and done by the work item of the band widgets.
- `quicknxs/qcalc.py`, `quicknxs/polarization_gui.py`, the off-specular and GISANS classes, the `.ui` files.
- `quicknxs/liqref/adapter.py`, `reduced_file.py`, `files.py`, `direct_beam.py`: used as they are.
- A widget, a menu entry or a dialog for LIQREF; opening a reduced file from the window; the reduction table
  for LIQREF; the direct beams' panel; the window's Save for LIQREF; the state file. Each is a later work
  item's.
- The existing test files: not changed.
- `pyproject.toml` and the lock. Any change to the library; Mantid; anything of the reference.

## 0. Before anything is built: the merge, and two premises (step 0)

The leg of B8 opens the raw runs of the manifest rows with the window's own reader, without a display. No seat
has done that with these runs, and the earlier review saw modal warnings for runs of another period. So it is
shown first, on the facility, before a line of K20 is written.

**First the merge.** The branch is cut from `eedfc7d`, and `d7e3353` is merged into it by one regular merge
(V15: no conflict is expected). At that commit `pixi run gate` returns zero, the `magref` leg among its legs.
If the leg cannot run there or does not pass: stop, as below.

**Then the two premises,** at that commit.

1. **In one process,** with the platform plugin `offscreen` and the home pointed at a scratch directory before
   the window's module is imported: `MainGUI([])` is made as `tests/main_gui_test.py` makes it (its delayed
   trigger switched off the same way), and each run of each manifest row is opened with
   `fileOpen(path, do_plot=False)`. For each: the active dataset's channel is an `LRDataset` and its `number`
   is the run; the time of the open. From the making of the window to the last open, no `QMessageBox` was
   asked for (its `warning`, `critical`, `question` and `exec_` are stood in and counted). At the end: the
   process's peak memory.
2. **In a worker of K1's rows machinery** (a spawned process): the same for the runs of one row.

- **Each run opens, no dialog is asked for, the sum of the times is under 1200 s, and the peak memory is
  under 4 GiB:** go on. The numbers go into the first commit's body and into the verdict.
- **Otherwise:** build nothing more and make no `qa/` tag. Write into the campaign's ledger, in the
  Developer's logbook and its notes for this work item (not into the subject): the manifest rows by their
  numbers, and for each run that did not open what happened (the error's type, or the dialog's title); or the
  times and the memory. Which rows the leg can take is then the Analyst's to settle, with the human where it
  changes what the row of the charter asks.

The script of the step is kept in the ledger beside those notes.

**Step 0 was run on 2026-12-09, and stopped the build as it says** (the Developer's logbook, D-101). The
merge gates, the `magref` leg among its legs. The opens took 36 s in all and 0.9 GiB at the peak, and no dialog
was asked for. But for four of the 116 runs the window raised in a slot while it opened the run: its
automatic search for the reflected peak (`calcReflParams`, `qcalc.get_xpos`) found no peak, and that function
then slices with a position that is not an integer. What follows from it is in "Amended at step 0". The step
is not run again as a gate: G1 opens each run.

## 1. Request and symptom

The charter's row: "The places where the window makes a result call one function; for a LIQREF file it answers
from a model object without Qt that holds the sequence, calls the adapter and keeps each result until its
recipe changes; the features that need the old engine's inner arrays say that they are not available for
LIQREF; the detector axis decided." Done: "through the window's own classes, without a display, a reference
row reduces to R1's numbers; an unchanged recipe is not reduced twice; each unavailable feature is a test that
it says so; the existing suite passes with warnings as errors."

Today the window shows, for a LIQREF run, the numbers of its own engine, which the earlier review found wrong
(the angle is taken along the other detector axis). K2's adapter gives the right ones, and nothing in the
window calls it.

### What v2 asks

v1's build passes the gate; the review found the seam, the model, the drawing, MAGREF's own way and the new
leg to hold. Five items block, each small (`todo.md` at `4cc31a1`):

1. **B5: the sentence is not in the status bar** after `automaticExtraction` with the window's own `fileOpen`:
   the function opens its last file again, and that open clears the status bar.
2. **B7: GISANS is refused for a MAGREF file** opened after a LIQREF run: `plot_gisans` asks about the result
   too, and it runs before a result is made for the new file.
3. **The Declared scope** does not list the stop inside `autoRef`'s walk, which the build has and which is
   right.
4. **M5a: "the caller returns at once" stays green** for `cutPoints`, `plot_xtof` and `plot_gisans` when the
   function goes on: the tests build no state in which going on does anything.
5. **M1c: "no call of the class" stays green** for a call by the module's name.

v2 asks for these five, each with its way. Beside them it takes four things the review advised, each with its
way too: a sentence said inside a busy scope is said again when the scope ends; an error of another type than
K2's is kept as well; the recipe's sameness gets a value for each of its fields; the normalized image is
`plot_overview`'s too. The rest is under "Left as it is in v2".

### What v3 asks

v2's build passes the gate, and each of v1's five items is mended and shown mended. One item blocks, in the
tests (`todo.md` at `517a248`):

- **B1, M1c: T1's check of the four files misses a call by the class's own name** where the name reached the
  file by a star import, or by an import from another module than `qreduce`.

v3 is the last attempt before the cap. It asks for this one item, with its way, in the test file alone. It
takes in nothing else: what the review advises beside it is under "Left as it is in v3".

## 2. Verified facts (read on 2026-12-09 at `eedfc7d`; `mg` is `quicknxs/main_gui.py`)

| # | Fact | Where |
|---|---|---|
| V1 | **A specular result is made at eight places, each by naming the class:** `calc_refl`; `recalculateReflectivity`, twice; the header parser of QuickNXS's own reduced files, for a direct-beam run and for a data run; the exporter; the reduction preview; the raw comparison. Five more are in `polarization_gui.py` and are MAGREF's | `mg`; `quicknxs/qio.py`; `quicknxs/separate_plots.py`; `quicknxs/rawcompare_plots.py` |
| V2 | **`calc_refl`** builds its options from the widgets and from the dataset's angles and distances, makes the result, and at once reads the result's `ai` and `Iraw` for two labels | `mg`, `calc_refl` |
| V3 | **`plot_refl`** cuts the active result by the widgets `rangeStart` and `rangeEnd`, not by the result's options; with a normalization it draws `Q`, `R`, `dR`; without one it reads `lamda`, `I`, `dI`, `BG`, `dBG`. With fewer than two points above zero it writes "No points to show" | `mg`, `plot_refl` |
| V4 | **The window's direct beam is a run's result,** kept in `ref_norm` and matched by `getNorm` through `norm.Rraw` and `lambda_center`. `setNorm` puts the active result there; `addRefList` puts it into `reduction_list` and changes its `options` in place | `mg`, `getNorm`, `setNorm`, `addRefList` |
| V5 | **Loading one of QuickNXS's own reduced files** parses the header, makes a result for each run, then sets `self.refl` and calls `setNorm` and `addRefList` for each | `mg`, `loadExtraction` |
| V6 | **`qcalc`** checks `type(refl) is Reflectivity` in its two functions that read a result, and `isinstance(data, MRDataset)` in three that read a dataset; `LRDataset` is a subclass of `MRDataset` | `quicknxs/qcalc.py`; `quicknxs/qreduce.py` |
| V7 | **A message at INFO** is shown in the status bar by the window's log handler; one at WARNING opens a modal `QMessageBox` | `quicknxs/gui_logging.py`, `QtHandler`; installed in `MainGUI.__init__` |
| V8 | **The class refuses an option it does not know;** its defaults are 25 keys | `quicknxs/qreduce.py`, `Reflectivity` |
| V9 | **The tests of the window** make `MainGUI([])` under the `offscreen` platform, switch its delayed trigger off, and open the repository's MAGREF files; one asserts `isinstance(gui.refl, Reflectivity)`. One sample file of the repository's tests is LIQREF's (V17, found at the gate; this row said that there was none); the tests of the event reader name files of the facility and skip without them | `tests/main_gui_test.py`; `tests/conftest.py`; `tests/test_event_h5.py` |
| V10 | **K2's adapter:** `reduce_recipe(recipe)` returns `Result(angles, combined, ...)`; an angle is `Angle(position, run, Q, R, dR, dQ)`; a `Recipe` is plain data; one error type | `quicknxs/liqref/adapter.py` |
| V11 | **K4's reader:** `open_reduced_file(path, raw_directory, direct_beam_directory, experiment=None)` returns an `Opened` whose `recipe` is K2's | `quicknxs/liqref/reduced_file.py` |
| V12 | **K1's rows machinery** runs a function of a module for each manifest row, in spawned workers, with a bound on a row | `gate/rows.py` |
| V13 | **The LIQREF package's description** says that each of its modules "holds no state of its own" | `quicknxs/liqref/__init__.py` |
| V14 | **Shown by step 0 (2026-12-09):** the window's reader opens the manifest rows' runs without a display and without a dialog, 36 s for the 116; for four of them the window's automatic search for the peak raises in a slot (V16) | section 0; the campaign's ledger |
| V17 | **The MAGREF baseline holds one LIQREF case.** The baseline's recorder lists three sample files under `tests/`; the third, `test_refl_histo.nxs`, opens as an `LRDataset`. Its case, `sample-test_refl_histo`, is exported through `qio`'s exporter, and the baseline holds what the old engine exported for it | `gate/magref_baseline.py`, `SAMPLE_FILES`; `tests/test_refl_histo.nxs` |
| V16 | **The old engine's peak search raises where it finds no peak.** `qcalc.get_xpos`, with no peak found, takes a position that is not an integer (the expected pixel, or half the projection's length) and slices with it: `TypeError`. `calcReflParams` calls it for each opened file while the action "automatic X peak" is checked, from a signal. It is code of the base that MAGREF runs through too | `quicknxs/qcalc.py`, `get_xpos`; `mg`, `calcReflParams` |
| V15 | **The guard of MAGREF is not on K25's tip.** K3's leg `magref` (ordered 30) holds what QuickNXS exports for MAGREF to the seat's baseline; it is on K24's passing tip `d7e3353` and not on `eedfc7d`. The two merge without a conflict (`git merge-tree --write-tree eedfc7d d7e3353` gives a tree; one file, `tests/gate_test.py`, is changed on both sides). The leg's description says who may move the baseline: a work item that changes the environment, or one that had to change MAGREF so that LIQREF works | `gate/legs/magref.py` at `d7e3353` |

## 3. Design — behaviours

"Values" are the values a guard's test takes. Each one named is taken by the test named in section 6, and a
test that builds a state shows first that it built it.

### B1 — the seam: one function makes a specular result

`quicknxs/results.py`. Importing it imports no Qt.

- `is_liqref(dataset)`: true for an instance of `qreduce.LRDataset`, false for another.
- `use(model)`: the window gives its model. `model()` gives back the one given; where none was given, an
  empty model made at the first call and kept (the three places in `qio.py` can be reached without a window).
- `reflectivity(dataset, **options)`:
  - for a dataset that is not LIQREF's: `Reflectivity(dataset, **options)`, given back as it is;
  - for a LIQREF dataset: `model().curve(dataset.number)`, with the dataset's `origin` and `read_options` put
    on it. The options are not used.
- The eight places of V1 call it. No file of the four names the class as a call after K20.

**Values (T1).** The repository's LIQREF sample (V17), read by the base's reader **(added at the gate)**:
`is_liqref` is true for its dataset, and the seam's answer for it is the model's. The repository's MAGREF file:
the result's type is `Reflectivity`, and its `Q`, `R`, `dR`, `dQ` and `options` equal those of the class called
with the same dataset and options. A made-up `LRDataset` (made in the test without a file; the test shows first
that `is_liqref` is true for it and false for the MAGREF dataset): the model's curve for its `number`, with the
dataset's `origin` on it. No model given: the answer of an empty model (no points, and its sentence), the same
object on a second call of `model()`. A model given: `model()` is that one.

### B2 — the model holds the sequence, reduces it, and keeps the result until the recipe changes

`quicknxs/liqref/model.py`, class `Model`. Importing it imports no Qt, nor the library, nor pyplot.

| Member | What it does |
|---|---|
| `Model(reduce=None)` | `reduce` is the function that reduces a recipe; None means K2's `reduce_recipe`, looked up when it is called |
| `set_recipe(recipe)` | keeps a deep copy of K2's `Recipe`; None empties the model |
| `recipe` | a deep copy of the kept recipe, or None |
| `open(path, raw_directory, direct_beam_directory, experiment=None)` | K4's reader; the opened recipe becomes the model's; returns the `Opened`. If the reader refuses, its error is raised and the model is what it was |
| `result()` | the kept `Result` if it was made from a recipe that is the same as the model's; else it reduces, keeps what came (a `Result`, or K2's error), and gives it. A kept error is raised again, and nothing is reduced again for it. With no recipe: K2's error |
| `curve(run)` | the LIQREF result (B3) for the first position of the sequence that holds `run`. It does not raise for a run: with no recipe, with a run the sequence does not hold, with a `run` that is not an integer, and with a reduction that failed, it gives a result with no points and a sentence that says which |
| `reductions` | how many times `reduce` was called |
| `forget()` | drops the kept result or error; the recipe stays |

**Two recipes are the same** when their runs, experiment and two directories are equal and their settings are
equal key by key, each value of the same type as well as equal, through lists and dictionaries. A recipe that
differs in a type alone (the integer 1 for the number 1.0) is another recipe: reducing once too often is safe,
once too seldom is not.

**Values (T2; `reduce` is a stand-in that counts its calls and gives a made-up `Result`).** A recipe of three
runs: `curve` of the second run has the arrays of the angle at position 2; after three `curve` and two
`result`, `reductions == 1`. The same recipe set again as a deep copy: still 1. A setting changed (the second
scale factor): 2. A setting changed in its type alone: 3. The caller changes the object it gave after
`set_recipe`: the model's recipe is what it was, and nothing is reduced again. `recipe` changed by the caller:
the same. A `reduce` that raises K2's error: `curve` has no points and its sentence holds the error's text;
`result()` raises that error; `reduce` was called once for the two; after `forget()` it is called again. No
recipe: `curve(7)` has no points and says that no sequence is open. A run the sequence does not hold: no
points, and the sentence holds the run. A `run` that is a list: no points. A sequence whose second position
has no run: the curves of positions 1 and 3. A run that stands twice: the first position's. `open` on a file
written by the library's own writer (as K4's tests write theirs): the model's recipe is the opened one. `open`
refused (a file that is not of the new workflow): K2's error, and the recipe and `reductions` are what they
were.

### B3 — the LIQREF result: the curve, and a refusal for what the library does not give

`model.LiqrefReflectivity`. What a reader of the curve needs, and no more:

- `Q`, `R`, `dR`, `dQ`: copies of the angle's arrays, in the order the library gave them; empty where there
  are no points.
- `options`: a dictionary of its own: the 25 keys of `Reflectivity.DEFAULT_OPTIONS` with their defaults, and
  `number` the run's text, `P0` and `PN` 0, `scale` 1.0, `normalization` the direct-beam name the settings
  give for that position (a text that is not empty; where there are no points, the text "none").
- `said`: None, or the sentence that says why there are no points.
- `origin`, `read_options`: the dataset's, put on by the seam.
- Each of `ai`, `lamda`, `I`, `dI`, `BG`, `dBG`, `Rraw`, `Iraw`, `BGraw`, when it is read, raises
  `model.NotAvailable`, an `AttributeError`, whose text is the sentence of the list for "inner arrays".

`model.NOT_AVAILABLE` is the closed list of sentences, by key: the twelve keys of B5's table and "inner
arrays". Each sentence names its feature and holds the words "not available for LIQREF".

**Values (T3).** Each of the nine names raises `NotAvailable` with the sentence; `hasattr` is false for each.
`options` holds the 25 keys, and the five values named. A change of one curve's `options`, and of its `Q`,
changes neither a second curve of the same run nor the kept `Result` (the test shows first that the window's
own code changes `options` in place: V4). The keys of `NOT_AVAILABLE` are the thirteen, and each sentence holds
the words.

### B4 — in the window, a LIQREF run's result comes through the seam, and is drawn

- The window has a model, `MainGUI.liqref`, made when the window is made and given to the seam.
- **`calc_refl`,** where the active dataset is LIQREF's: `self.refl` is the seam's answer for it; the labels
  for the angle and for the counts in the region show a dash; it returns True. It reads nothing of the dataset
  but what the seam reads, and nothing of the old engine's arrays.
- **`plot_refl`,** where `self.refl` is a LIQREF result: no point is cut by `rangeStart` and `rangeEnd`
  (V3); `Q`, `R`, `dR` are drawn whole by the branch that draws a normalized curve. With no points, the
  plot's own "No points to show", and the result's sentence in the status bar, at INFO.
- **Not reduced twice:** drawing again, and asking again for a run of the same sequence, reduce nothing
  (B2).

**Values (T4; the window without a display, as V9; the active data a made-up container of one made-up
`LRDataset`; K2's `reduce_recipe` stood in by a function that counts its calls).** A model that holds the run: after
`calc_refl`, `gui.refl.Q`, `R`, `dR`, `dQ` equal the stand-in's arrays for that angle, and the two labels show
the dash. After three `calc_refl` and two `plot_refl`: `gui.liqref.reductions == 1`. A second run of the same
sequence made the active data: its curve, and still 1. `rangeStart` set to 2: the drawn line has each point of
the result (the test reads the line's data). A model with no sequence: no points, "No points to show" on the
plot, and the sentence in the status bar. In each: no `QMessageBox` was asked for (stood in; a call fails the
test).

### B5 — what is not available for LIQREF says so, and changes nothing

One helper of the window says whether a feature is not for LIQREF: it is true where `self.refl` is a LIQREF
result or the active dataset is LIQREF's; it then logs the feature's sentence at INFO (V7: the status bar, no
dialog) and the caller returns at once. For a MAGREF result and dataset it is false and says nothing.

**At four places the helper looks at the dataset alone (amended at the build):** `calcReflParams`,
`plot_xtof`, and inside the loops of `automaticExtraction` and `autoRef`. Each runs for a file that was just
opened, before a result is made for it, and `self.refl` is still the last file's there. The dataset looked at
is the file's first channel.

| Function of the window | Key in `NOT_AVAILABLE` | Why | Who takes it later |
|---|---|---|---|
| `cutPoints` | cut points | it reads the direct beam's raw spectrum; the library trims the curve by its own settings | no one, until it is asked for |
| `setNorm` | direct beam from a run | LIQREF's direct beam is a file for each angle | the direct beams' panel |
| `normalizeTotalReflection` | total reflection | how the window's scale factor meets the library's scaling is the first question of the sequence table | the sequence table |
| `addRefList` | reduction table | the table's recipe is the old engine's options | the sequence table |
| `autoRef` | automatic sequence | it reads the old engine's angle | the sequence table |
| `automaticExtraction` | automatic extraction | the same. It works on a list of files: where a file of the list opens as LIQREF's, the sentence is said and the loop ends there; the table was emptied at its start, as for each automatic extraction | the sequence table |
| `exportRawData` | raw export | the old engine's inner arrays | no one, until it is asked for |
| `open_advanced_background` | advanced background | the old engine's inner arrays | no one, until it is asked for |
| `open_rawdata_dialog` | raw comparison | the old engine's inner arrays | no one, until it is asked for |
| `plot_gisans` | GISANS | out of this campaign's scope; the plots are cleared as they are without a direct beam | no one |
| `plot_xtof`, where the normalized image is asked for | normalized image | it reads the direct beam's raw spectrum; the image is drawn without the normalization, as it is without a direct beam | no one, until it is asked for |
| `calcReflParams` **(added at step 0)** | automatic regions | the old engine's search for the peak and for the regions runs along the detector axis LIQREF does not resolve along, and it raises where it finds no peak (V16). For a LIQREF dataset the function calls none of `get_xpos`, `get_xregion`, `get_yregion`; it leaves the band widgets and the kept peak finder as they are, and sets its background level to 0, as it does where the automatic limits are off | the band widgets (D-1) |

For each of the first nine: the sentence is in the status bar, and no dialog and no file dialog was asked
for. For each of them but `automaticExtraction`, whose row says what it changes: `reduction_list`, `ref_norm`,
and the values of `rangeStart` and `rangeEnd` are what they were.

**Values (T5).** Each row of the table, with a LIQREF active dataset and its result (`automaticExtraction`
with `fileOpen` stood in, so that a file of its list becomes the made-up LIQREF dataset). For `calcReflParams`:
the three functions of `qcalc` it calls are stood in to raise, and none is called (the test shows first that
with the repository's MAGREF file the first of them is called); the values of the six band widgets are what
they were; the sentence is said. **(Added at the build)** A MAGREF file made the active data while `self.refl`
is still a LIQREF result: `calcReflParams` runs the search and says no sentence. `autoRef` started on a
MAGREF file, in a folder whose next file is LIQREF's: the walk ends there with the sentence, and raises
nothing. `setNorm` and
`addRefList` also with a MAGREF active dataset and `self.refl` a LIQREF result (what loading a reduced file of
LIQREF runs sets up: V5). Each of the first nine also with the repository's MAGREF file as the active data:
the helper is false, and no sentence of the list is said (the functions that would then open a dialog are
called with the dialog stood in).

### B6 — no LIQREF result enters the reduction table or the direct beams

Because `addRefList` and `setNorm` are in B5's table, `reduction_list` and `ref_norm` hold MAGREF's results
alone. The functions of the window that work on those two lists, or on files of QuickNXS's own format, are
not changed and need no row in the table: `clearRefList`, `removeRefList`, `reductionTableChanged`,
`changeActiveChannel`, `stripOverlap`, `scaleOnPlot`, `reduceDatasets`, `quickReduce`, `updateStateFile`,
`open_reduction_preview`, `open_compare_window`, `open_filter_dialog`, `plot_offspec`. The functions that read
the dataset alone are not changed either: the image, the projections, the logs. (`calcReflParams` stood in
this list before step 0; it is in B5's table now.)

**Values (T6).** After each row of T5: both lists are empty. After `setNorm(do_plot=False, do_remove=False)`
and `addRefList(do_plot=False)` called for three LIQREF results in turn, as `loadExtraction` calls them (V5):
both lists are empty, and the sentence was said each time.

### B7 — MAGREF is what it was

For a dataset that is not LIQREF's the seam gives the class's own object (B1), the helper is false (B5), and
`calc_refl` and `plot_refl` take their old way. The existing tests pass as they are, and the gate's other legs
give what they gave.

**The `magref` leg (amended at the gate).** Its baseline has five cases, and one of them is not MAGREF's:
`sample-test_refl_histo` is the repository's LIQREF sample (V17).

- **The four cases that are MAGREF's:** K20 does not change what QuickNXS exports for them. Against the
  baseline as it was they show no difference, or the build is wrong.
- **The fifth:** what the old engine exported for a LIQREF file gives way to D-5. The exporter gets the
  model's answer, and its read of an inner array raises `NotAvailable` (B3).
- **So K20 moves the baseline, by the leg's own rule** for a work item that had to change what the baseline
  holds so that LIQREF works: it records a new baseline at its tip with the leg's two commands; it shows the
  comparison of the old baseline with the new one in the campaign's ledger (the four cases: no difference;
  the fifth: exported before, raised now); and it changes `BASELINE_TREE` in the same commit.
- The charter's rule for MAGREF and LIQREF at odds is used for that one case; the campaign's ledger has its
  todo, and the pull request names it.

### B8 — the gate gets a leg

`ground-truth-window`, ordered 32: after the `magref` leg (30) and before the leak leg (40). A file under
`gate/legs/` and its row function in `gate/window_truth.py`, inside K1's rows machinery. In a worker, before
the window's module is imported: the home is a directory under the leg's scratch, and the platform plugin is
`offscreen`. For every row of the manifest:

1. the row's direct-beam copies are held to the recipe's hashes, as K2's leg holds them;
2. `MainGUI([])` is made as V9's tests make it, with `QMessageBox` stood in so that a dialog asked for fails
   the row;
3. the window's model is given the row's recipe (`program_truth.recipe_of`);
4. for each run of the row, in the sequence's order: `fileOpen(path, do_plot=False)`, then `calc_refl()`; the
   result's `Q`, `R`, `dR`, `dQ` are written as K2's leg writes a curve, and held to that angle's hashes by
   K1's comparison;
5. `gui.liqref.reductions` is 1, or the row fails and says how many;
6. the window is closed.

A failure names the manifest row and the position, and no experiment, sequence or run.

### B9 — the detector axis is decided

D-1 below. K20 changes no reader and no widget for it: the model's recipe holds the library's own settings,
so no number of K20 depends on which way the window shows the detector.

### The standing sentences these act with, and what holds for each

- The LIQREF package's description, "each module here does one thing with the scientists' library and holds
  no state of its own": holds for the modules. A `Model` is an object that holds a sequence and a result; the
  module `model.py` holds none, and the one reference to the window's model is on the window's side, in
  `results.py`. The description gets one sentence that says so.
- K2's, "One call at a time" and "One error type": hold; the model calls the adapter and adds no lock and no
  error type but `NotAvailable`, which is raised for a read of an inner array and for nothing else.
- K4's, of the reader: holds; `Model.open` calls it and changes nothing of what it gives.
- The window's test, `isinstance(gui.refl, Reflectivity)` for the repository's MAGREF file: holds (B1).
- The `magref` leg's, "Only a work item that changes the environment, or one that had to change MAGREF so
  that LIQREF works, records a new baseline": holds; K20 is of the second kind for one case of the five, the
  repository's LIQREF sample, and for no case of MAGREF's (amended at the gate; before, this line said that
  K20 records none).
- `qcalc`'s checks of the result's type (V6): hold; no LIQREF result reaches them (B5: `normalizeTotalReflection`;
  B6: the lists).

### What this work item does not claim

- A file that changes on the disk under an unchanged recipe is not noticed; `forget()` is there for a caller
  that knows.
- The model's sequence is not written to the window's state file, and is gone when the window closes.
- Nothing in the window sets the model's sequence yet: a test and the leg do. Opening a reduced file from the
  window is a later work item's.
- A run of a LIQREF dataset that is a sum of runs is not served.
- The band widgets do not change a LIQREF recipe yet, and the window shows the detector as it did.

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B5, the helper: two kinds of callers | **(a) The dataset alone** (the file's first channel), at the functions that can run for a file that was just opened, before `calc_refl` has made its result: `calcReflParams`; `plot_overview` and `plot_xtof`, where the normalized image is asked for; `plot_gisans`; and inside the loops of `automaticExtraction` and `autoRef`. **(b) The result or the dataset,** at the functions the user starts on the result on screen: `cutPoints`, `setNorm`, `normalizeTotalReflection`, `addRefList`, `autoRef` at its start, `exportRawData`, `open_advanced_background`, `open_rawdata_dialog` |
| B5 and B7, `plot_gisans` | It is a caller of kind (a). For a dataset that is not LIQREF's while the result on screen is a LIQREF result, `calc_refl()` is called first, so that the options GISANS is given are that file's own. A LIQREF result's options are handed to no GISANS calculation |
| B5, `automaticExtraction` | Where its loop ended at a LIQREF file, the sentence is said at the function's end, after its own last open of a file: it is what the status bar holds when the function returns |
| B5, the row "normalized image" | It is `plot_xtof`'s and `plot_overview`'s: each draws its image without the normalization for a LIQREF dataset, and says the sentence where the normalization is asked for |
| B4 and B5, a sentence said inside a busy scope (new) | One function of the window says a LIQREF sentence, a sentence of the list or a result's own: at INFO, as before; and where a busy scope is open, the sentence is remembered. When the outermost scope ends, after its closing text is shown, the remembered sentence is said once more and forgotten; where more than one was said, the last. Outside a scope nothing is remembered. The indicator's own text is what it was ("Complete") |
| B2, `result()` and `curve` | What is kept is a `Result`, or the error `reduce` raised: K2's, or another `Exception`. `curve` then gives no points and a sentence with the error's type and text; `result()` raises the kept error again, and nothing is reduced again for it. An interrupt and an exit of the interpreter pass through, and nothing is kept for them |

**The Declared scope's `quicknxs/main_gui.py`, as it stands in v2** (it replaces item 5's list):

- its three calls of the class call the seam; the window makes its model and gives it to the seam;
- `calc_refl` and `plot_refl`, for a LIQREF dataset (B4);
- the helper, and the one function that says a LIQREF sentence;
- the helper's call at the top of `cutPoints`, `setNorm`, `normalizeTotalReflection`, `addRefList`, `autoRef`,
  `exportRawData`, `open_advanced_background`, `open_rawdata_dialog`, `plot_gisans` and `calcReflParams`; in
  `plot_xtof` and in `plot_overview`, where the normalized image is asked for;
- inside the loops of `automaticExtraction` and `autoRef`: the stop at a LIQREF file; `automaticExtraction`'s
  sentence at its end;
- in `plot_gisans`: `calc_refl()` first, where the result on screen is LIQREF's and the dataset is not;
- in `_activity_end`: the remembered sentence said once more.

The standing sentences these act with, and what holds for each:

- B5 as dispatched, "it is true where `self.refl` is a LIQREF result or the active dataset is LIQREF's": holds
  for the callers of kind (b). For those of kind (a) it is the dataset alone. The input on which the two meet:
  a MAGREF file opened after a LIQREF result. There `calcReflParams` runs its search and GISANS starts, and no
  sentence is said.
- B5, "the sentence is in the status bar": holds when the function has returned and the window is idle. For
  `automaticExtraction` by its sentence at the end; for a sentence said inside a busy scope by its being said
  again at the scope's end. It is not claimed for a sentence said while a continuous input settles.
- B5, "and the caller returns at once": holds; T5 now builds the state in which going on does harm.
- B7, "the helper is false" for a dataset that is not LIQREF's: holds for the callers of kind (a) whatever the
  result on screen is; for those of kind (b) where the result is MAGREF's too. `setNorm` and `addRefList`
  with a MAGREF dataset and a LIQREF result refuse, as dispatched and as the review found right.
- B2, "keeps what came (a `Result`, or K2's error)": the error may be of another type. "A kept error is
  raised again, and nothing is reduced again for it": holds for each kept error.
- B1, "No file of the four names the class as a call": holds; T1 reads it from the syntax tree.
- The subject's own tests of the busy scope and of the indicator: pass as they are; the indicator's closing
  text is not changed, and the sentence goes to the status bar's message.
- "Amended at the build", which named four callers of kind (a): `plot_gisans` and `plot_overview` are the
  fifth and the sixth.

### Left as it is in v2 (advised by the review, and not taken)

Each goes into the pull request's text.

- A sentence said while a continuous input settles (a spin box, a region dragged) can be cleared when the
  input has settled.
- `calcReflParams` says its sentence at each open of a LIQREF file, also where the automatic peak is off.
- The seam keeps the model of a window that was closed; a second window would take the seam.
- The range and band widgets stay editable for a LIQREF run and change nothing; nothing says so. It is the
  band widgets' work item's.
- The advanced-background dialog, left open while a LIQREF run is opened, raises in its own drawing. The
  dialog's module is not in this scope; the campaign's ledger has it for the work item of the first reduction
  seen.
- The kept error's traceback grows each time it is raised again.
- The description of the seam's module says "the one place"; five results of MAGREF's are made in
  `polarization_gui.py`.
- The points of the tests the review lists beside these.

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart, and the assertion |
|---|---|---|---|
| B5, `automaticExtraction` | the window's own `fileOpen`, a list that holds the repository's LIQREF sample, the reduction stood in: when the call has returned, the status bar's message is the sentence for automatic extraction, and the table is empty | T5 | the sentence said in the loop alone (the build at `71217ec`): the status bar's message is the sentence |
| B5 and B7, `plot_gisans` | the repository's MAGREF file with a direct beam set for it (shown first: `getNorm()` is not None), opened after a LIQREF result, the GISANS tab active, the GISANS calculation stood in: it is started once, with options whose `normalization` is not a text; no sentence of the list is said | T5 | the helper asked about the result too (the build at `71217ec`): the stand-in was called once. A LIQREF result's options handed on: the options' `normalization` is not a text |
| B5, "the caller returns at once" | a made-up LIQREF dataset and a MAGREF direct beam that matches it (shown first: `getNorm()` is not None for it). `cutPoints`: `rangeStart` and `rangeEnd` are what they were. `plot_xtof` and `plot_overview`, the normalization asked for: the image drawn is the dataset's own, not divided (the test reads the image's data). `plot_gisans`: the stood-in GISANS calculation is not started | T5 | the sentence said and the function going on, for each of the four: the assertion named for it |
| B1 | T1 reads the four files through the syntax tree: no call whose function is `qreduce`'s class `Reflectivity`, under whatever name it is imported or bound. The test shows first, on three made-up sources, that it finds `Reflectivity(...)`, `qreduce.Reflectivity(...)` and a call through a name bound by `as` | T1 | a call by the module's name; a call through another name: the calls found in that file are none |
| B4 and B5, a sentence inside a busy scope | the window's own `fileOpen` on the repository's LIQREF sample, no sequence in the model: when it has returned, the status bar's message is the result's sentence. Then the repository's MAGREF file opened: the status bar's message is neither that sentence nor one of the list | T4 | the sentence said inside the scope alone (the build at `71217ec`): the message is the sentence. The sentence not forgotten: after the MAGREF file the message is not it |
| B2, an error of another type | `reduce` raises `RuntimeError`: `curve` has no points, and its sentence holds the type's name and the error's text; `result()` raises that same object; `reduce` was called once for the two. `reduce` raises `KeyboardInterrupt`: it passes through `curve`, and asked again `reduce` is called again | T2 | K2's error kept alone: `curve` returns, and `reductions == 1`. Each `BaseException` kept: the interrupt passes through, and the second ask reduces |
| B2, the recipe's sameness | a recipe that differs from the kept one in its runs alone; in its experiment alone; in its raw directory alone; in its direct-beam directory alone: each is reduced again, `reductions` one more each time | T2 | the comparison without that field, each in turn: `reductions` grew |

### Behaviours made exact in v3

| Row | What it says now |
|---|---|
| B1, T1's check of a source | A call is found where its function is: **(a)** the bare name `Reflectivity`, whatever the source imports; **(b)** an attribute named `Reflectivity`, of whatever it is an attribute; **(c)** a name the source binds to the class, by an import with `as` from whatever module, or by an assignment from a name or an attribute that (a), (b) or (c) already knows. A read of an attribute of the class (`Reflectivity.DEFAULT_OPTIONS`, and a call of something on it) is not a call of the class |

The standing sentences this acts with, and what holds for each:

- v2's value for B1, "no call whose function is `qreduce`'s class `Reflectivity`, under whatever name it is
  imported or bound": holds; (a) to (c) say what the check takes for such a call. The input on which v2's
  check and this meet: a source that reaches the class by a star import and calls it by its own name. v2's
  check follows the names an import from `qreduce` binds, and finds nothing there; now (a) finds the call.
- B1, "The eight places of V1 call it. No file of the four names the class as a call": not touched; the four
  files are as v2 built them, and v3 changes none of them.
- Acceptance 4, the `git grep` for a call of the class in the four files: stays as it is, beside T1.

**What T1 does not claim:** a call made through a name that is worked out when the program runs (the class
taken with `getattr`, or handed to another function that calls it) is not seen by a check of the text.

### Left as it is in v3 (advised by the second review, and not taken at the last attempt)

Each goes into the pull request's text.

- The class reached with `getattr`, or handed to `functools.partial`, is not found by T1 (it says so above).
- The recipe's sameness: lists compared without their length, and the first recipe's keys alone, pass the
  tests.
- The callers of kind (b) have a value for two of the eight; a sentence remembered outside a scope, and the
  helper saying its sentence by another way than the one function, pass the tests.
- After a LIQREF sentence the indicator's fading "Complete" is hidden while the sentence is shown.
- An error of whatever type is kept by the model, so a fault of the program shows as a sentence until the
  recipe changes; the recipe's five fields are named by hand where they are compared.
- What "Left as it is in v2" lists.

### Values added in v3 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart, and the assertion |
|---|---|---|---|
| B1 (a) | a made-up source that has `from .qreduce import *` and calls `Reflectivity(...)`: the call is found | T1 | the bare name followed where an import from `qreduce` names it alone (the build at `1dce147`): one call is found |
| B1 (a) | a made-up source that imports the class from another module (`from .qio import HeaderParser, Reflectivity`) and calls it: found | T1 | the same wrong build: one call is found |
| B1 (b) | a made-up source that has `from . import qio` and calls `qio.Reflectivity(...)`: found | T1 | an attribute followed for a module known as `qreduce` alone: one call is found |
| B1 (c) | a made-up source that binds the class with `as` in an import from another module, and one that assigns it to another name, and calls by that name: each found | T1 | a name bound outside `qreduce`'s own imports not followed: one call is found in each |
| B1 | a made-up source that reads `Reflectivity.DEFAULT_OPTIONS` and calls `Reflectivity.DEFAULT_OPTIONS.keys()` and nothing else of the class: no call is found. The four files as they are: none in each | T1 | each use of the name taken for a call: none is found in `qio.py`, which has such reads |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/results.py` (new) | `reflectivity`, `is_liqref`, `use`, `model` (B1) |
| `quicknxs/liqref/model.py` (new) | `Model`, `LiqrefReflectivity`, `NotAvailable`, `NOT_AVAILABLE` (B2, B3) |
| `tests/liqref_model_test.py` (new) | T0, T2, T3 |
| `tests/liqref_window_seam_test.py` (new) | T1, T4 to T8 |
| `gate/legs/ground_truth_window.py`, `gate/window_truth.py` (new) | the leg: `NAME`, `ORDER = 32`, `run(ctx)`; its row function (B8) |
| `quicknxs/main_gui.py` | the three calls; the window's model; `calc_refl`, `plot_refl`; the helper and its calls (B4, B5) |
| `quicknxs/qio.py`, `quicknxs/separate_plots.py`, `quicknxs/rawcompare_plots.py` | the calls of the class call the seam (B1) |
| `quicknxs/liqref/__init__.py` | one sentence of the description |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a LIQREF run is the active data and the model holds its sequence | common, from the next work items on | the library's curve for that run, drawn; the sequence reduced once | B4; T4; the leg |
| 2 | a LIQREF run is the active data and no sequence is open | common today: nothing in the window opens one yet | no points, a sentence; not the old engine's numbers | B2, B4; T4 |
| 3 | the user asks, with a LIQREF run, for a feature of the table | common | one sentence in the status bar; no dialog; nothing changed | B5; T5 |
| 4 | a MAGREF run is the active data | common: it is the program's daily use | as before K20, object for object | B1, B7; T1, T7; the existing tests; the `magref` leg |
| 5 | one of QuickNXS's own reduced files, made of LIQREF runs, is loaded | edge | each of its results is refused by the table; both lists stay empty | B5, B6; T5, T6 |
| 6 | the recipe changes in one value | common, from the settings' panel on | reduced again, once | B2; T2 |
| 7 | the reduction fails | edge | no points and the error's sentence; not reduced again until the recipe changes or `forget()` | B2; T2 |
| 8 | code of the window that K20 did not guard reads an inner array of a LIQREF result | pathological | `NotAvailable`, with the sentence: it fails loudly, and no wrong number is shown | B3; T3 |
| 9 | the window opens a LIQREF run in which the old engine's search finds no peak | edge: four of the 116 runs at step 0 | the search is not run for a LIQREF dataset; a sentence; the run opens | B5 (`calcReflParams`); T5; G1 |
| 10 | a dataset that is a sum of LIQREF runs | edge | no points, a sentence | B2; T2 |

## 6. Red-Green seed

Every token in the tests is made up. No test needs the facility: a LIQREF dataset is an `LRDataset` made in
the test without a file, and what reduces is stood in. The tests of the window follow `tests/main_gui_test.py`
in how they make the window and how they clean the state file up.

| Test | Pins |
|---|---|
| T0 `test_imports_are_clean` | importing `quicknxs.results` and `quicknxs.liqref.model`, each in a fresh interpreter, imports no Qt; the second imports neither the library nor pyplot |
| T1 `test_the_seam` | B1: each value of its list; and the text of the four files of V1 holds no call of the class |
| T2 `test_the_model_keeps_a_result_until_the_recipe_changes` | B2: each value of its list |
| T3 `test_the_liqref_result` | B3: each value of its list; a LIQREF result is not an instance of `Reflectivity` |
| T4 `test_a_liqref_run_in_the_window` | B4: each value of its list |
| T5 `test_what_is_not_available_says_so` | B5: each value of its list |
| T6 `test_no_liqref_result_enters_the_lists` | B6: each value of its list |
| T7 `test_magref_is_what_it_was` | B7: the repository's MAGREF file opened in the window with its plot: `type(gui.refl) is Reflectivity`, and its `Q`, `R`, `dR` equal those of the class called with the same dataset and the result's own options |
| T8 `test_the_leg_is_found_and_ordered` | B8: found under its name, ordered after 30 and before 40; the detail the row function makes for a failing position of a made-up row holds the manifest row and the position, and no number of four digits or more |

On the facility: **G0** is step 0. **G1:** each manifest row passes, each position held to its hashes, each row
reduced once. **G2:** the leg is shown to compare and to count (M8). **G3 (reported, and fails nothing):** step
0's script is run once more on the built branch with `fileOpen(path, do_plot=True)`; what the window's drawing
raises for a LIQREF run, if anything, goes into the campaign's ledger for the work item of the first reduction
seen.

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time, at the assertion named.

| # | Clause | Test | The wrong build | The assertion that goes red |
|---|---|---|---|---|
| M1a | B1 | T1, T7 | the seam gives a wrapper or a subclass for a MAGREF dataset | `type(result) is Reflectivity` |
| M1b | B1 | T1 | the LIQREF branch does not ask the model | the result `is` the object the stood-in model gave |
| M1c | B1 | T1 | one of the eight places left naming the class (each file in turn) | the text of that file holds no call of the class |
| M1d | B1 | T1 | `model()` makes a new empty model at each call | two calls give the same object |
| M2a | B2 | T2 | reduced at each `curve` | `reductions == 1` after three `curve` and two `result` |
| M2b | B2 | T2 | recipes compared by `==` alone | the change of a type alone: `reductions == 3` |
| M2c | B2 | T2 | the caller's object kept, not a copy | after the caller's change the model's `recipe` is what it was |
| M2d | B2 | T2 | a failed reduction not kept | `reduce` was called once for `curve` and `result` |
| M2e | B2 | T2 | `curve` raises for a run the sequence does not hold | it gives a result without points, with the run in its sentence |
| M2f | B2 | T2 | `forget()` drops the recipe too | after it `recipe` is there and `result()` reduces |
| M2g | B2 | T2 | `open` leaves the model changed when the reader refuses | the recipe and `reductions` are what they were |
| M3a | B3 | T3 | an inner array given as None, or as an empty array | reading each of the nine raises `NotAvailable` |
| M3b | B3 | T3 | `options` or the arrays shared between two curves or with the kept result | after a change of one, the other and the kept `Result` are what they were |
| M3c | B3 | T3 | the result made a subclass of `Reflectivity` | `isinstance(curve, Reflectivity)` is false |
| M3d | B3 | T3 | a key of `NOT_AVAILABLE` missing; a sentence without its words | the keys are the thirteen; each sentence holds "not available for LIQREF" |
| M4a | B4 | T4 | `calc_refl` takes the old way for a LIQREF dataset | `gui.refl` is a `LiqrefReflectivity` and its arrays are the stand-in's |
| M4b | B4 | T4 | the two labels read from the result | the labels show the dash (a read of `ai` or `Iraw` raises) |
| M4c | B4 | T4 | the plot cut by `rangeStart` | the drawn line holds each point of the result |
| M4d | B4, B5 | T4, T5 | a sentence said through `warning` | the stood-in `QMessageBox` was not asked for |
| M4e | B4 | T4 | the window does not give its model to the seam | `results.model() is gui.liqref` |
| M5a | B5 | T5 | the helper's call left out of one function of the table (each in turn) | that row: the status bar holds its sentence, and the lists and the two widgets are what they were |
| M5d | B5 | T5 | `calcReflParams` runs the old engine's search for a LIQREF dataset | the stood-in `get_xpos` was not called |
| M5b | B5 | T5 | the helper looks at the dataset alone | `setNorm` and `addRefList` with a MAGREF dataset and a LIQREF result: the sentence, and the lists empty |
| M5c | B5 | T5, the window's own tests | the helper true for MAGREF | with the MAGREF file no sentence of the list is said; the existing tests of the window |
| M6 | B6 | T6 | `addRefList` or `setNorm` lets a LIQREF result in | both lists are empty |
| M8 | B8 | G2 | on the facility, for the first three manifest rows with more than one angle, the row function changed for the trial and changed back: (a) the result's `R` multiplied by 1.001 before it is written; (b) the model's result forgotten before each run | (a) each row fails, naming the row and the position; (b) each row fails and says how many times it was reduced |

## 8. Acceptance criteria

1. Step 0's numbers (the campaign's ledger, D-101) are written with the verdict. Then, from the repository
   root on the facility, with the charter's exports: `pixi run gate` returns zero, with each leg of the base
   and the new one, each with its wall time; G1, G2 and what G3 reported are written with the verdict.
2. With `M` the branch's first commit, the merge of `d7e3353` into `eedfc7d`: `git diff --stat M..HEAD` names
   the six new files and the six changed ones, and no other.
3. `git diff M..HEAD -- quicknxs/qio.py quicknxs/separate_plots.py quicknxs/rawcompare_plots.py` shows,
   in each, the import of the seam, the calls, and what an import no longer used asks; no other line.
4. `git grep -n -E '\bReflectivity\(' -- quicknxs/main_gui.py quicknxs/qio.py quicknxs/separate_plots.py
   quicknxs/rawcompare_plots.py` lists no call of the class.
5. `git diff --stat M..HEAD -- tests/` names the two new test files alone: the existing tests pass as they
   are.
6. The suite passes with warnings as errors and lists no fewer tests than its base plus the two files'; ruff
   is clean on the new and changed files with the repository's configuration.
7. The `magref` leg passes on this branch with the baseline K20 recorded, and the gate's other legs give what
   they gave at `M`. Against the baseline as it was, the four cases of MAGREF show no difference and the fifth
   shows what B7 says: that comparison is in the campaign's ledger, and the review can repeat it from its own
   old baseline before it records the new one.
8. Each row of section 7 has its observed result in a commit body; the mutation ledger lists where each value
   of section 3 is taken.
9. Each sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request is
   checked by the command that would falsify it, with the observation, or marked as inferred.
10. The branch holds `eedfc7d` and `d7e3353`.
11. The pull request says: what a LIQREF run gets in the window after this work item (the library's curve for
    a run of the model's sequence, and nothing of the old engine's numbers); B5's table, with who takes each
    row later; D-1, for the maintainer to see; the list of "does not claim"; and that the MAGREF baseline
    moved for one case, which is a LIQREF file, with the campaign's todo for it named.
12. **(v2)** Each wrong build named in the last column of "Values added in v2" leaves the suite red at the
    assertion named with it; the commit body says which test.
13. **(v2)** What v2 changes is in `quicknxs/main_gui.py`, `quicknxs/liqref/model.py` and the two test files
    of this work item: `git diff --stat 71217ec..HEAD` names those four, and `gate/legs/magref.py` where the
    baseline is recorded again at the new tip (the value of `BASELINE_TREE` and its comment alone), and no
    other. Against the baseline as it was before K20, the four cases of MAGREF still show no difference.
14. **(v2)** The subject's own tests of the busy scope and of the indicator pass as they are.
15. **(v2)** The pull request names what is left as it is in v2.
16. **(v3)** Each wrong build named in the last column of "Values added in v3" leaves the suite red at the
    assertion named with it; the commit body says which test.
17. **(v3)** What v3 changes is in `tests/liqref_window_seam_test.py`: `git diff --stat 1dce147..HEAD` names
    that file and no other. `quicknxs/` is as v2 built it, so the baseline is not recorded again.
18. **(v3)** The pull request names what is left as it is in v3, and what T1 does not claim.

## 9. Learnings relied on

K1's (the ledger's `plans/liqref-engine-environment-learning.md`): *a guard that holds one shape is the defect*
(B5's helper looks at the result and at the dataset: T5 has the case where they differ); *make the guard's
test see the case it claims*, and a test that builds a state shows that it built it. From K25: one place for
one act, and a wrong build named in words must fit one build, so section 7 names the assertion. From K6's
step 0 (the ledger): a premise read and not run is run before the build that rests on it. From the earlier
review of the window: it keeps recipes and makes results again, so who owns the making owns what follows.

## 10. Decisions

- **D-1 — the detector axis: a LIQREF dataset is turned in the reader,** so that the axis the reflection is
  resolved along is the window's first axis, as MAGREF's is. It is done by the work item of the band widgets,
  not here. Why this way: the window's widgets, its projections and its mouse handlers take the first axis as
  the resolving one, and MAGREF's detector has 304 pixels there; LIQREF resolves along its own 304-pixel
  axis, so a turned LIQREF dataset has MAGREF's shape. The change is local to the reader of LIQREF files, and
  no class of MAGREF's is touched. The other way, teaching each calculation and widget the instrument,
  touches the result class, off-specular, GISANS, `qcalc`, the plots and the mouse handlers. With the engine
  behind the seam, no number depends on the choice: what depends on it is which projection the band widgets
  point at. What the later work item has to mind: the image is then shown turned against the instrument's own
  tools, so the axes' labels must say which detector axis each is; and the reader's tests of shapes change
  there.
- **D-2 — what is not available is a finite table, and each row says so.** A feature that half works with the
  old engine's numbers is the harm the earlier review found. A row leaves the table when a work item gives
  the feature its LIQREF way.
- **D-3 — no LIQREF result enters the two lists** (B6). It keeps the table short: the functions that work on
  the lists stay MAGREF's without a guard in each.
- **D-4 — the LIQREF result is not a subclass of `Reflectivity`.** `qcalc`'s checks of the type then tell the
  two apart, and an inner array raises where a subclass would hold a number of the old engine.
- **D-5 — a LIQREF dataset never gets the old engine's numbers,** also while no sequence is open. An empty
  plot with a sentence is right; a curve along the other detector axis is not.
- **D-6 — a failed reduction is kept too.** The window draws again at each change of a widget; without the
  kept error each drawing would call the library again.
- **D-7 — recipes are compared with their types.** Reducing once too often costs seconds; once too seldom
  shows an old curve under new settings.
- **D-8 — the reference to the window's model is in the seam's module.** Three of the eight places are in
  `qio.py`, which has no window; a model handed through each call would change each signature.
- **D-9 — the leg takes every manifest row,** if step 0's times allow it. The charter's row asks for one; the
  rows differ in the number of their angles and in their settings, and a failure of the window's own reader
  on one of them is better met here than by a scientist.
- **D-10 — a sentence at INFO, not a warning.** A warning opens a dialog that stops the window (V7).
- **D-13 — the repository's LIQREF sample in the MAGREF baseline gives way to D-5, and the baseline moves by
  the leg's rule** (added at the gate). The other way, leaving `qio`'s three places on the old engine for a
  LIQREF dataset, keeps the leg green without a move. It also keeps the old engine's numbers for LIQREF
  coming out of the exporter, and lets them into the two lists when one of QuickNXS's own reduced files is
  loaded, so B6 would not hold. The leg's rule was written for this case: the move is shown case by case,
  and the four cases of MAGREF must not differ.
- **D-12 — the old engine's search is not run for a LIQREF dataset** (added at step 0). It searches along the
  axis LIQREF does not resolve along, its result goes to band widgets that feed no LIQREF recipe yet, and at
  step 0 it raised for four runs. Not running it is B5's rule applied once more; mending `qcalc.get_xpos`
  itself is the base's shared code and is filed for the work item of the band widgets, which turns the
  dataset and needs the search to work.
- **D-11 — the branch takes K24's tip before anything is built.** K20 is the first work item that changes
  code MAGREF runs through. The `magref` leg is the guard the charter names for that, and it is on a branch
  beside this one's base, not under it.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| the premises: the window's reader opens the rows' runs without a display and without a dialog | section 0 | G0 | — |
| one function makes a specular result, at the eight places | B1 | T1 | M1a to M1d |
| the model keeps a result until its recipe changes | B2 | T2 | M2a to M2g |
| the LIQREF result: the curve, and a refusal for an inner array | B3 | T3 | M3a to M3d |
| in the window a LIQREF run's result comes through the seam and is drawn | B4 | T4 | M4a to M4e |
| what is not available says so and changes nothing | B5 | T5 | M5a to M5d |
| no LIQREF result enters the two lists | B6 | T6 | M6 |
| MAGREF is what it was | B7 | T7, the existing tests, the `magref` leg | M1a, M5c |
| the leg: each row through the window, reduced once | B8 | T8, G1, G2 | M8 |
| importing the two modules is clean | section 4 | T0 | — |

## Type domains (what each changed path acts on)

- the dataset given to the seam: MAGREF's; LIQREF's; LIQREF's with a `number` that is a list.
- the model: no recipe; a recipe; a recipe changed in a value; changed in a type alone; a reduction that
  fails; forgotten.
- `curve`'s run: held; not held; held twice; a position without a run beside it; not an integer.
- the LIQREF result: with points; without.
- for the helper, `self.refl` and the active dataset: both MAGREF's; both LIQREF's; a LIQREF result with a
  MAGREF dataset; no result yet.

## Amended at step 0 (2026-12-09; the Developer had stopped; nothing was built; not an attempt)

**What step 0 showed** (V14, V16): the window's reader opens the rows' runs fast and without a dialog; for four
of the 116, the window's automatic search for the peak raises while the run is opened.

**What changes in this text, and no more:**

- B5's table has a twelfth row, `calcReflParams`: for a LIQREF dataset the old engine's search is not run.
  T5 takes it; M5d names its wrong build; D-12 says why.
- `NOT_AVAILABLE` has thirteen keys.
- G3 is new, and fails nothing: what the window's drawing raises for a LIQREF run is written down for the
  next work item.
- Section 0 says what the step gave; V14 and the failure matrix's row 9 say what is known now.

**The standing sentences this acts with, and what holds for each:**

- B6, "The functions that read the dataset alone are not changed either: the image, the projections,
  `calcReflParams`, the logs": holds but for `calcReflParams`, which is in B5's table now. The input on which
  the two meet: a LIQREF dataset opened with the action "automatic X peak" checked. Before: the search ran,
  and raised for a run without a peak. Now: it is not run, and a sentence is said. For a MAGREF dataset the
  function is what it was (T5 shows that the search is called there).
- B5, "For each of the first nine ...": holds; the new row is the twelfth, and its own cell says what the
  function leaves as it is.
- B8, the leg: holds as written, each manifest row; with the new row the four runs open.
- D-9, "the leg takes every manifest row, if step 0's times allow it": they allow it.
- The Declared scope: `quicknxs/qcalc.py` stays out. The fault in `get_xpos` is in code MAGREF runs through;
  it is filed in the campaign's ledger and is not mended here.

## Amended at the gate (2026-12-09; the Developer had built it and stopped at the `magref` leg; not an attempt)

**What the gate showed** (the campaign's ledger, D-104, D-105): B1 to B8 are built; the new leg passes, 45
rows identical, each reduced once; 51 of section 7's 51 wrong builds are red; G2 holds; G3 raised nothing in
116 opens with the drawing on. The gate fails in one leg: `magref`, in one of its five cases, the repository's
LIQREF sample (V17), which the old engine exported and which now raises `NotAvailable`.

**What changes in this text, and no more:**

- B7 says what holds for the four cases of MAGREF and what holds for the fifth, and K20 moves the baseline
  by the leg's rule. D-13 says why. The Declared scope gains the one constant of `gate/legs/magref.py`.
- V9 was wrong and is corrected; V17 is new; T1 takes the repository's LIQREF sample.
- Acceptance 2, 7 and 11 follow.
- The count of step 0's opens is 116, not 113 (the Developer's correction of its own count).

**The standing sentences this acts with, and what holds for each:**

- B7 as dispatched, "The `magref` leg passes with the baseline as it is ... K20 moves no baseline, and the
  charter's rule for MAGREF and LIQREF at odds is not used here": holds for the four cases of MAGREF, word
  for word. The input on which it and D-5 meet is the fifth case, `sample-test_refl_histo`: there D-5 holds
  and the baseline moves.
- D-5, "a LIQREF dataset never gets the old engine's numbers", and B1, the three calls in `qio.py`: hold as
  built.
- B6, "no LIQREF result enters the reduction table or the direct beams": holds; it is one reason for D-13.
- The leg's own rule for moving the baseline: holds; K20 follows it.
- The charter's, "Where LIQREF cannot be made to work without breaking MAGREF, LIQREF is made to work and the
  issue is written to a `todo-*.md`": followed for the one case. No case of MAGREF's changes.

## Amended at the build (2026-12-09, after the tag; the Analyst's reading of the build's departures)

The build is at `qa/liqref-window-seam`. It departs from B5's sentence on the helper in four calls, and says so
in its commit bodies. **The departures are right, and the sentence was wrong there.**

- **B5 as dispatched:** the helper "is true where `self.refl` is a LIQREF result or the active dataset is
  LIQREF's". At `calcReflParams`, at `plot_xtof`, and inside the loops of `automaticExtraction` and `autoRef`,
  a file has just been opened and no result is made for it yet: `self.refl` is the last file's. The input on
  which the sentence and the build meet: a MAGREF file opened after a LIQREF result. By the sentence, the
  window would say that the automatic regions are not available and skip the MAGREF file's search: MAGREF
  would not be what it was (B7). The build looks at the dataset alone there, and a test of its own holds it.
- **`autoRef`'s walk** (found by the subject's CI): started on a MAGREF file, it steps through the folder and
  can reach a LIQREF file; it ends there with the sentence, as `automaticExtraction` does.
- **The first channel:** where one of QuickNXS's own reduced files is loaded, the window's data has no active
  channel for a moment; the helper reads the file's first channel.

B5 and T5 say so now. Nothing else of the text changes; no clause is asked of the build that it does not have.

## Revision history

- **Dispatched — 2026-12-09 (A-98), attempt 1 of 3.** The Analyst's notes of the same day (in the campaign's
  ledger) hold what was read, in which order, and what was left open on the way. Found while sealing: K25's
  tip does not hold the `magref` leg, so the branch takes K24's tip first (V15), and the new leg is ordered 32,
  not 30.
- **Amended at step 0 — 2026-12-09 (A-101); not an attempt.** Step 0 stopped the build: four runs raise in
  the old engine's search for the peak while the window opens them. One row is added to B5's table
  (`calcReflParams`); the rest is as dispatched. The section above says what changed and what holds.
- **Amended at the gate — 2026-12-09 (A-105); not an attempt.** The build stopped at the `magref` leg: one
  of its five cases is a LIQREF file of the repository's tests, which this text had not seen (its V9 was
  wrong). B7 is amended: the four cases of MAGREF must not differ; the fifth gives way to D-5, and the
  baseline moves by the leg's rule.
- **Amended at the build — 2026-12-09 (A-106), after the tag; not an attempt.** The helper's rule at four
  calls: the build's way is taken into B5 and T5 (the sentence as dispatched would have changed MAGREF's own
  path after a LIQREF run).
- **A count corrected at the build — 2026-12-09 (A-102).** `Reflectivity.DEFAULT_OPTIONS` has 25 keys, not
  26: the Analyst's miscount, flagged by the Developer at its first cycle. Three places of this text say 25
  now. No clause is added or changed: the clause is the keys of `DEFAULT_OPTIONS`.

### v2 — 2026-12-09, dispatched, attempt 2 of 3: rejected at the review gate on five small items

**The rejection** (`todo.md` at `4cc31a1`; the gated commit `71217ec`; the gate passed, the new leg 45
identical; the baseline's move repeated by the review from its own old baseline: the four cases of MAGREF no
difference; G2 held; 124 wrong builds red):

1. B5: with the window's own `fileOpen`, `automaticExtraction`'s sentence is cleared by the function's last
   open of a file: the indicator clears the status bar when a busy scope begins and when it ends.
2. B7: `plot_gisans` asks about the result too, and runs before a result is made for a file just opened: a
   MAGREF file after a LIQREF run gets the LIQREF sentence and no GISANS.
3. The Declared scope: the stop inside `autoRef`'s walk is not in its list.
4. Section 7, M5a: with the `return` dropped, `cutPoints`, `plot_xtof` and `plot_gisans` stay green.
5. Section 7, M1c: a call written `qreduce.Reflectivity(...)` passes T1's pattern.

**What changes in this text.** "What v2 asks"; "Behaviours made exact in v2", six rows, the scope's list for
`main_gui.py`, and the standing sentences they act with; "Left as it is in v2"; "Values added in v2", seven
rows; acceptance 12 to 15.

**Where v1's text fell short.**

- "The sentence is in the status bar" was given no moment. The indicator clears the status bar at each
  scope's begin and end; a sentence said before either is gone when the window is idle.
- One rule for the helper, where its callers are of two kinds. This seat's amendment at the build named four
  callers that run before a result is made; `plot_gisans` is on the same path, and was not looked for.
- That amendment changed B5 and T5 and left the scope's list as it was.
- Section 7 named one assertion for a wrong build: for M5a no state in which going on does anything, for M1c
  one spelling of a call.

**Type domains** (what each changed path acts on):

- the helper's caller: of kind (a); of kind (b). For each: the dataset MAGREF's or LIQREF's; the result on
  screen MAGREF's, LIQREF's, or none.
- a LIQREF sentence: said outside a busy scope; inside one; inside one, and another after it; followed by a
  MAGREF file.
- what `reduce` raises: nothing; K2's error; another `Exception`; an interrupt.
- two recipes: the same; another in a setting's value; in a type alone; in the runs; in the experiment; in
  one of the two directories.
- a call of the class in a source: by its name; by the module's name; through a name bound by `as`; none.

### v3 — 2026-12-09, dispatched, attempt 3 of 3, the last before the cap: rejected at the review gate on one item, in the tests

**The rejection** (`todo.md` at `517a248`; the gated commit `1dce147`; the gate passed; each of v1's five
items mended and shown mended, each of v2's values red at its assertion; MAGREF's digests those of the base;
the baseline's comparison repeated by the review):

1. B1, section 7's M1c: T1's check follows the names an import from `qreduce` binds. A call by the bare name
   after `from .qreduce import *`, and one after the class is imported from `qio`, pass it.

**What changes in this text.** "What v3 asks"; "Behaviours made exact in v3", one row, with the standing
sentences it acts with and what T1 does not claim; "Left as it is in v3"; "Values added in v3", five rows;
acceptance 16 to 18. The declared scope names the same files; v3 changes one of them, a test file.

**Where v2's text fell short.** It named the check by what it should find ("under whatever name it is
imported or bound") and gave three spellings as its values. The check that was built follows three ways of
binding, and a fourth and a fifth pass. v3 says which forms of a call the check takes, so that a spelling is
either in the list or named as not claimed.

**Why nothing else is taken in.** This is the last attempt. What the review advises beside the one item has
no harm shown; each is named.

**Type domains** (what the changed path acts on):

- a call in a source: by the class's bare name, with the name imported from `qreduce`, from another module,
  by a star import, or not imported at all; by an attribute of that name, of `qreduce` or of another module;
  by a name bound with `as` or by an assignment; not a call of the class (a read of its attribute); through a
  name worked out at run time (not claimed).
