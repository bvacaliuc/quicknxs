# Plan: `liqref-reduce-and-plot` — the first LIQREF reduction seen in the window, acknowledged at once

**Campaign:** `liqref` · **Leaf:** `liqref-reduce-and-plot` (K10; refs `triage/liqref-reduce-and-plot-v2`, `feature/liqref-reduce-and-plot`, `qa/liqref-reduce-and-plot`) ·
**Status:** v2 dispatched 2026-12-09, attempt 2 of 3. v1 was built at `e458e75`: the gate passed, each of the 45 reference rows was drawn over its stored file, and the drawing, the marks, the axes, the dialog's closing and MAGREF's own way hold; the review gate rejected it on three small items (`todo.md` at `1c4ca58`). v2 continues from `1c4ca58`. Before that: dispatched 2026-12-09, attempt 1 of 3. Staged the same day against K20's first build; sealed against the tip K20 passed with, `62f3e68` ·
**Base:** `feature/liqref-window-seam` at `62f3e68` (K20's passing tip; it holds K25's line and K24's, the `magref` leg among them) ·
**PR:** draft; stacked on K20's request; only the human merges ·
**Requirement:** R6, R10 · **Review domains:** ui (block), design (block), test (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** One new file, and three existing ones in the places named.

1. `quicknxs/liqref/model.py` (K20's): `Model.pending`; `Model.curves()` and `Model.combined()`; `Model.open`
   also reads the opened file's data block, and `Model.opened_curve`, `Model.opened_said` hold what came of it
   (B1, B3). Its other members are what they are.
2. `quicknxs/main_gui.py`: `calc_refl`, for a LIQREF dataset: where the model is pending (B2), and where the
   advanced-background dialog is open (B8); `plot_refl`, for a LIQREF result with points (B4 to B6). No other
   function.
3. `tests/liqref_reduce_and_plot_test.py` (new).
4. `tests/responsiveness_test.py`: additions only (B2's test).

**Out.**

- A menu entry, a button or a dialog that opens a reduced file or sets the sequence: the next work item's
  (opening a reduced file in the window). Here a test and a script set the model's sequence, as in K20.
- The reduction table, the band widgets, the direct beams' panel, the settings' panel, the window's Save.
- A second thread (D-1).
- `quicknxs/liqref/adapter.py`, `reduced_file.py`, `files.py`, `direct_beam.py`, `quicknxs/results.py`,
  `quicknxs/qreduce.py`, `quicknxs/qcalc.py`, `quicknxs/advanced_background.py`; the `.ui` files; the gate's
  legs. `gate/legs/magref.py`: K10 records no baseline and does not change `BASELINE_TREE`.
- The other existing test files: not changed.

## 1. Request and symptom

R6: "**Reduce and look.** Each angle and the combined curve with errors, on logarithmic axes, over the curve
of the opened file. Points whose error exceeds their value are marked." Done when "seen by a scientist on
three sequences of their choice". R10: "**The program stays what it was.** The existing suite passes with
warnings as errors. A LIQREF reduction is acknowledged at once, by the program's own convention for a heavy
action ...: the window runs on one thread, and a second thread is used only if the work item's plan shows the
library is safe on one." Done when "the gate; the existing responsiveness test extended to a LIQREF
reduction".

After K20 the window draws one curve, the active run's, and the reduction of a sequence runs inside
`calc_refl` with nothing said while it runs. The opened file's own curve is not read at all.

### What v2 asks

v1's build passes the gate, and the review drew each of the 45 reference rows itself. Three items block, each
small (`todo.md` at `1c4ca58`):

1. **D-2: the busy scope is opened where nothing is reduced.** `calc_refl` opens it where the model is
   pending. For a LIQREF run that the model's sequence does not hold, the model reduces nothing and stays
   pending, so each `calc_refl`, each tick of a drag, shows "Reducing LIQREF sequence..." and a "Complete".
2. **B4: the error bars are held by no test.** T4 reads each curve's points and not its bars: a curve drawn
   without its errors, and one whose bars come from `dQ`, pass.
3. **M7: an entry added to MAGREF's plot stays green** where the MAGREF file has a direct beam: T7 draws it
   without one.

v2 asks for these three, each with its way. Beside them it takes two points the review advised, each with its
way: the scope after a change of the recipe, and T4's and T5's own first look at the state they build. The
rest is under "Left as it is in v2".

## 2. Verified facts (read on 2026-12-09 at `62f3e68`, the tip K20 passed with)

| # | Fact | Where |
|---|---|---|
| V1 | **The program's convention for a heavy action:** `with self.busy(u'...'):` shows the message and the wait cursor at once and "Complete" when the outermost scope ends; scopes are counted | the subject's `CLAUDE.md`, "GUI Responsiveness"; `quicknxs/main_gui.py`, `busy` |
| V2 | **The existing responsiveness test** stands a spy in the place of the heavy work and reads, inside it, `gui.activity_indicator.text()` and `gui._busy_depth`; afterwards the depth is 0 and the text "Complete" | `tests/responsiveness_test.py`, `BusyScopeTest` |
| V3 | **K20's model:** `Model(reduce=None)`, `set_recipe`, `recipe`, `open`, `forget`, `result`, `curve(run)`, `reductions`. It keeps one pair, the recipe a result was made from and what came of it: a `Result`, or the error `reduce` raised, of whatever type. `result()` reduces where nothing is kept for the model's recipe, inside whatever calls it | `quicknxs/liqref/model.py` |
| V4 | **K20's window:** `MainGUI.liqref` is the model; `calc_refl`, for a LIQREF dataset, takes the seam's answer in one call and returns; `plot_refl`, for a LIQREF result, cuts no point, says the result's sentence where it has one through the window's one function for a LIQREF sentence, and draws `Q`, `R`, `dR` by the branch that draws a normalized curve. A sentence said inside a busy scope is said again when the outermost scope ends | `quicknxs/main_gui.py` |
| V5 | **The reflectivity plot** is the widget `self.ui.refl`: its `errorbar`, `plot`, `set_xscale`, `set_yscale`, `legend` and `clear` pass on to the axes `self.ui.refl.canvas.ax`. The window draws a curve with `errorbar`; the y scale follows the checkbox `logarithmic_y`; the x scale is linear | `quicknxs/main_gui.py`, `plot_refl` |
| V6 | **K4's reader** reads the header of a combined file and its first data line, and gives the recipe; it does not give the file's data. K25's `files.read_regular(path, bound, what)` gives a file's whole content to a bound | `quicknxs/liqref/reduced_file.py`; `quicknxs/liqref/files.py` |
| V7 | **The library's own figure** of a sequence has both axes logarithmic | the library's copy, `nr_reduction_calc.py`, `reduce` |
| V9 | **The advanced-background dialog** connects its two drawings to the window's signals `fileLoaded` and `initiateReflectivityPlot`, and takes them off again in its own `closeEvent`. Its `drawBG` reads the window's result's `options['normalization'].Rraw`: for a LIQREF result that is a text, and the drawing raises `AttributeError` (seen by the review of K20) | `quicknxs/advanced_background.py` |
| V8 | **Not shown:** that the library is safe to call from a second thread. K2's adapter lets one call run at a time, and it holds pyplot's figures, which belong to the process | `quicknxs/liqref/adapter.py` |

## 3. Design — behaviours

"Values" are the values a guard's test takes; each is taken by the test named in section 6, and a test that
builds a state shows first that it built it.

### B1 — the model says when it will reduce, and gives the sequence's curves

- `Model.pending`: true where a recipe is kept and neither a result nor an error is kept for it; false with
  no recipe, with a kept result, and with a kept error. It reduces nothing.
- `Model.curves()`: for the kept result, one LIQREF result (K20's `LiqrefReflectivity`) for each angle, in
  the order of the positions, each as `curve(run)` gives it; with no recipe or a kept error: an empty list.
  It reduces where `result()` would.
- `Model.combined()`: the combined curve's `Q`, `R`, `dR`, `dQ` as copies, or None with no recipe or a kept
  error.

**Values (T1).** No recipe; a recipe just set (`pending` true, and `reductions` still 0 after it is asked);
after `result()` (false); after a failed reduction (false); after `forget()` (true); after a setting changed
(true). `curves()` of three angles: three results, positions 1 to 3, arrays equal to `curve(run)`'s.
`combined()`: the stand-in's arrays, as copies (a change of one does not change the kept result).

### B2 — a reduction is acknowledged at once (R10)

In `calc_refl`, for a LIQREF dataset: where the model is pending, the seam's call runs inside
`with self.busy(u'Reducing LIQREF sequence...')`. Where it is not pending, no busy scope is opened: asking
again for a kept result is no heavy action, and the window asks at each change of a widget.

**Values (T2, in `tests/responsiveness_test.py`; the adapter's `reduce_recipe` stood in by a spy).** A pending
model and a LIQREF dataset of its sequence: inside the spy, `gui.activity_indicator.text()` is `u'Reducing
LIQREF sequence...'` and `gui._busy_depth` is at least 1; after `calc_refl`, the depth is 0, the text is
"Complete", and no cursor is left set. A second `calc_refl`: the spy is not called again, and no busy scope is
opened (the test counts the calls of the window's `_activity_begin` during it: none). A reduction that raises
K2's error inside the scope: the depth is 0 afterwards and no cursor is left set.

### B3 — the opened file's own curve is read

`Model.open`, after K4's reader has given the recipe: the file's whole content is read through
`files.read_regular` with K4's `FILE_BOUND` and the words "the file", and its data lines (those that do not
start with `#`) are parsed as numbers in columns.

- At least four columns in each line, and at least one line: `Model.opened_curve` is the first four columns,
  `Q`, `R`, `dR`, `dQ`; `Model.opened_said` is None.
- Otherwise (a line with fewer columns, text that is no number, K2's error from the read): `opened_curve` is
  None and `opened_said` says which. **The open stands:** the recipe is the model's, and the `Opened` is
  returned. The file's curve is for looking; the recipe is what R3 needs.
- `set_recipe` empties both.

**Values (T3).** A combined file written by the library's own writer (as K4's tests write theirs): the four
arrays equal the file's columns. One with eight columns: the first four. One whose third data line has three
columns: None, a sentence, and the recipe is the opened one. One line that holds a word: the same. The read
stood in to raise K2's error: the same, the sentence holds the error's text. `set_recipe` after an open:
both None.

### B4 — what is drawn for a LIQREF sequence (R6)

`plot_refl`, where `self.refl` is a LIQREF result with points. In this order, so that the later lies over the
earlier:

1. the opened file's curve, where the model has one: `Q`, `R` with `dR`, by `self.ui.refl.errorbar`, grey,
   labelled "opened file";
2. each angle of the sequence that is not the active run's: with its errors, by `errorbar`, in the window's
   own list of colours, labelled by its run;
3. the combined curve: by `self.ui.refl.plot`, a thin line through its points, no markers, labelled
   "combined";
4. the active run's angle: with its errors, by `errorbar`, black, labelled "Active", as K20 draws it;
5. the marks of B5, by `plot` with a marker and no line.

With no points (K20's cases: no sequence, a run the sequence does not hold, a failed reduction): K20's way
stands, unchanged.

**Values (T4; the window without a display; the model given a made-up sequence of three angles and an opened
curve; the active data the second run).** The plot's entries, read after `plot_refl` **(amended at the build)**:
their labels from the axes' legend entries, and their order from where each entry's own line stands among the
axes' lines, which is the order of drawing (the legend's own list puts lines before curves with errors, whatever
the order of drawing): the labels in the order above; each curve's data equal to its arrays; the second run
drawn once, as "Active", and not among the others. Without an opened curve: no "opened file" entry. A sequence
of one angle: "Active" and "combined".

### B5 — points whose error exceeds their value are marked (R6)

A point of an angle with `dR > R` is marked. Those of them with `R > 0` are drawn once more with a marker of
their own (a cross, in a colour none of the curves has). The legend's entry for the mark says how many points
of the sequence have `dR > R`, those that a logarithmic axis cannot show among them. With no such point there
is no entry.

**Values (T5).** A sequence with two points of `dR > R` and `R > 0`, and one with `R < 0`: the mark's data
are the two points; its label holds 3. A sequence with none: no mark, no entry. The opened file's curve is
not marked.

### B6 — both axes logarithmic for a LIQREF sequence (R6)

For a LIQREF result with points the x axis is logarithmic, as the library's own figure has it; the y axis
follows the window's checkbox, which is how the window does it. For a MAGREF result the x axis is linear, as
it was, also after a LIQREF sequence was drawn.

**Values (T6).** LIQREF, the checkbox checked: x and y logarithmic. Unchecked: y linear, x logarithmic. Then
the repository's MAGREF file opened and drawn: x linear.

### B7 — MAGREF's plot is what it was

For a result that is not LIQREF's, `plot_refl` and `calc_refl` take their old way: no busy scope is added, no
line is added, the scales are what they were. The existing tests pass as they are; the `magref` leg passes
with the baseline as it is (K10 moves no baseline).

**Values (T7).** The repository's MAGREF file, drawn at K10's tip: the labels of the plot's entries and the x
scale are those the base gives for it (the test holds the list it expects, taken from the base and written
out).

### B8 — the advanced-background dialog does not stay open over a LIQREF run

In `calc_refl`, for a LIQREF dataset: where the window's advanced-background dialog is there, the window
closes it (`close()`: the dialog's own closing takes its two drawings off the window's signals, V9) and says
the sentence of K20's list for the advanced background, through the window's one function for a LIQREF
sentence. For a dataset that is not LIQREF's the dialog is not touched.

**Values (T8).** The dialog opened for the repository's MAGREF file (the test shows first that it is visible
and that the window's signal reaches its drawing); then a made-up LIQREF dataset made the active data,
`calc_refl()` called, and the window's signal for the reflectivity plot emitted: no exception is raised in a
slot (the test's hook for exceptions in slots saw none); the dialog is not visible; the sentence was said. A
MAGREF file after that, the dialog opened again: it draws as before.

### The standing sentences these act with, and what holds for each

- K20's, of `plot_refl` for a LIQREF result: "`Q`, `R`, `dR` are drawn whole by the branch that draws a
  normalized curve": for a result with points K10's drawing takes its place (the active run's curve is still
  drawn whole, as item 4); for a result without points K20's sentence holds as it is.
- K20's, "no point is cut by `rangeStart` and `rangeEnd`": holds for each curve K10 draws.
- K20's, of `Model.open`: "If the reader refuses, its error is raised and the model is what it was": holds. A
  failure to read the data block is not the reader's refusal: the open stands (B3).
- K20's, "an unchanged recipe is not reduced twice": holds; `pending` asks nothing of the adapter.
- K20's table of what is not available for LIQREF: not touched.
- The subject's convention (V1): a discrete heavy action is wrapped in `busy`; a continuous input is not.
  K10 opens the scope where a reduction will run and nowhere else.

### What this work item does not claim

- That a scientist has seen it: R6's "seen by a scientist on three sequences" is done at group A's session,
  when opening a reduced file from the window and the shared installation are merged. The pull request says
  so.
- That the window stays responsive while the library runs: it is acknowledged at once and then waits, as for
  each heavy action of the program (V1).
- The per-angle files' own stored curves are not drawn; the opened file is the combined one.

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B1, the model | `Model.will_reduce(run)`: true where asking `curve(run)` now would call `reduce`: a recipe is kept, neither a result nor an error is kept for it, and `run` is a whole number, not a truth value, that the sequence holds. False otherwise. It reduces nothing. `pending` stays as it is |
| B2, the window | In `calc_refl`, for a LIQREF dataset: where `self.liqref.will_reduce` is true for the dataset's run, the seam's call runs inside `with self.busy(u'Reducing LIQREF sequence...')`. Otherwise no busy scope is opened |

The standing sentences these act with, and what holds for each:

- B2 as dispatched, "where the model is pending, the seam's call runs inside `with self.busy(...)`. Where it is
  not pending, no busy scope is opened": holds for a run the sequence holds. The input on which the old words
  and the new meet: a pending model and a LIQREF run its sequence does not hold. By the old words a scope is
  opened at each call, and nothing is reduced; now none is opened.
- D-2, "the scope is opened where a reduction will run, and nowhere else": holds; the row above is what makes
  it hold.
- B1, `pending`: holds as it is; `will_reduce` stands beside it and is the one the window asks.
- K20's, of `curve`: "It does not raise for a run: with no recipe, with a run the sequence does not hold, with
  a `run` that is not an integer, and with a reduction that failed, it gives a result with no points": holds;
  `will_reduce` is false in each of the four.
- B4, "with its errors", and B7: not touched; they get the values below.

### Left as it is in v2 (advised by the review, and not taken)

Each goes into the pull request's text.

- B5: a point whose error equals its value has no test value; the marker's shape and colour are held by none.
- B3: the bound of the read is held by no value. B1: `curves()` without its ordering passes, as the stand-in
  gives the angles in order. B4: the combined curve drawn with markers passes.
- The two reads of the opened file, the reader's and the model's, are not tied to one another: a file put in
  its place between them gives one file's recipe and another's curve. It goes to the work item that opens a
  reduced file from the window.
- Wording of two commit bodies and of one description ("read once"; "only an interrupt passes through").
- Carried from K20: after a LIQREF sentence the indicator's "Complete" is set and not painted while the
  sentence is shown.

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart, and the assertion |
|---|---|---|---|
| B1 | for a model with a sequence of three runs, just set: `will_reduce` of a run it holds is true; of a run it does not hold, of a list, and of `True` where the sequence holds the run 1: false. After `result()`: false for each. After a failed reduction: false. After `forget()`, and after a setting changed: true for a run it holds. With no recipe: false. Asking it leaves `reductions` as it was | T1 | `will_reduce` reducing: `reductions` is what it was. True for each run while pending (v1's condition): false for the run not held |
| B1 | `will_reduce` and `curve` agree: for each of the four runs above, on a model just set, `reductions` grows by one over `curve(run)` where `will_reduce(run)` was true, and stays where it was false (the model is set again before each) | T1 | the two decided apart: for one of the four they differ |
| B2 | a pending model and a made-up LIQREF dataset whose run the sequence does not hold: over three `calc_refl`, no busy scope is opened (the calls of the window's `_activity_begin` are none), `reductions` is 0, and the result has no points | T2 | the scope opened where the model is pending (the build at `e458e75`): the calls of `_activity_begin` are none |
| B2 | after a reduction, a setting of the model's recipe is changed: the next `calc_refl` for a run of the sequence runs inside the scope again (inside the spy the indicator's text is the message), and `reductions` is 2 | T2 | the scope opened at the first reduction alone (`reductions == 0` asked in the place of the model): inside the spy, at the second reduction, the text is the message |
| B2 | after a reduction that failed: the next `calc_refl` opens no busy scope, and `reductions` stays 1 | T2 | a failed reduction taken as still to be done: the calls of `_activity_begin` are none |
| B4 | for each entry drawn with errors (the opened file's curve, each other angle, the active run): the ends of its bars, read from its container among the axes' containers, are `R - dR` and `R + dR` at its `Q`. T4 shows first that the model holds the three angles and the opened curve it drew from | T4 | a curve drawn without its errors (each of the three kinds in turn): its bars are there and at `R ± dR`. The bars taken from `dQ`: the same assertion |
| B5 | T5 shows first that its made-up result holds the three points with `dR > R` it asks about, two of them with `R > 0` | T5 | — (the state the test builds, shown) |
| B7 | the repository's MAGREF file with a direct beam set for it (the test shows first that `getNorm()` is not None), drawn at this tip: the labels of the plot's entries and the x scale are those the base gives (written out from `62f3e68`) | T7 | an entry added in the branch that draws a normalized curve: the labels are the list written out. The x axis left logarithmic there: x is linear |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/model.py` | `pending`, `curves`, `combined`, `opened_curve`, `opened_said`; `open` reads the data block |
| `quicknxs/main_gui.py` | `calc_refl` (the busy scope where the model is pending); `plot_refl` (B4 to B6) |
| `tests/liqref_reduce_and_plot_test.py` (new) | T1, T3 to T7 |
| `tests/responsiveness_test.py` | T2, added |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a sequence is set and one of its runs becomes the active data | common | "Reducing LIQREF sequence..." at once; then the curves | B2, B4; T2, T4 |
| 2 | a widget changes and the window draws again | common | no reduction, no busy scope, the same curves | B2; T2 |
| 3 | the opened file's data block cannot be read as columns | edge | the open stands; no "opened file" curve; a sentence | B3; T3 |
| 4 | the reduction fails | edge | K20's way: no points, the sentence; the busy scope is left | B2; T2 |
| 5 | points with errors larger than their values, some not positive | common at high Q | marked; counted | B5; T5 |
| 6 | a MAGREF file is drawn after a LIQREF sequence | common | MAGREF's plot as it was, x linear | B6, B7; T6, T7 |
| 7 | the window's drawing raises for a real sequence | not known before G1 | G1 fails and names the manifest row | section 6 |
| 8 | the advanced-background dialog is open and a LIQREF run is opened | edge | the dialog is closed; a sentence; nothing raised | B8; T8 |

## 6. Red-Green seed

Every token in the tests is made up. No test needs the facility.

| Test | Pins |
|---|---|
| T1 `test_the_model_says_when_it_will_reduce` | B1 |
| T2 `test_liqref_reduction_announces_before_reducing` (in `tests/responsiveness_test.py`) | B2 |
| T3 `test_the_opened_files_curve` | B3 |
| T4 `test_what_is_drawn_for_a_sequence` | B4 |
| T5 `test_points_with_an_error_larger_than_their_value_are_marked` | B5 |
| T6 `test_the_axes` | B6 |
| T7 `test_magrefs_plot_is_what_it_was` | B7 |
| T8 `test_the_advanced_background_dialog_and_a_liqref_run` | B8 |

On the facility, **G1:** for each manifest row, in a worker with the window made without a display (as K20's
leg makes it): the model opens the row's stored file with the row's raw directory and the cache's direct-beam
copies (as K4's leg reaches them); the row's first run is opened; `plot_refl()` is called. No error is raised
in the call or in a slot; the plot has an entry for each angle, "combined" and "opened file". The time of each
drawing is written down. A script in the campaign's ledger, not a leg of the gate.

## 7. Mutate-once gate

| # | Clause | Test | The wrong build | The assertion that goes red |
|---|---|---|---|---|
| M1a | B1 | T1 | `pending` reduces | `reductions` is 0 after `pending` is asked |
| M1b | B1 | T1 | `pending` true while an error is kept | false after a failed reduction |
| M1c | B1 | T1 | `combined()` gives the kept arrays themselves | a change of one leaves the kept result as it was |
| M2a | B2 | T2 | the busy scope opened after the reduction | inside the spy the indicator's text is the message |
| M2b | B2 | T2 | a busy scope at each `calc_refl` | the calls of `_activity_begin` during the second `calc_refl` are none |
| M2c | B2 | T2 | the scope not left when the reduction raises | the depth is 0 and no cursor is set |
| M3a | B3 | T3 | a file that cannot be read as columns refuses the open | the recipe is the opened one and the `Opened` is returned |
| M3b | B3 | T3 | the data read by a plain `open` | the stand-in for `files.read_regular` was called once with the path |
| M3c | B3 | T3 | `set_recipe` keeps the last opened curve | both are None after it |
| M4a | B4 | T4 | the active run drawn twice | its run is not among the other angles' labels |
| M4b | B4 | T4 | the opened file's curve drawn last | the order of the labels |
| M4c | B4 | T4 | the combined curve left out | the entry "combined" with the stand-in's points |
| M5a | B5 | T5 | points with `R <= 0` drawn as marks | the mark's data are the two points |
| M5b | B5 | T5 | the count leaves out the points not shown | the label holds 3 |
| M5c | B5 | T5 | the opened file's points marked | the mark's data are the sequence's alone |
| M6 | B6 | T6 | the x scale left logarithmic for MAGREF | x is linear for the MAGREF file drawn after |
| M7 | B7 | T7 | an entry added to MAGREF's plot | the labels are the list written out |
| M8a | B8 | T8 | the dialog left open over a LIQREF run | no exception was raised in a slot, and the dialog is not visible |
| M8b | B8 | T8 | the dialog hidden and still on the window's signals | no exception was raised in a slot when the signal was emitted |
| M8c | B8 | T8 | the dialog closed for a MAGREF file too | after the MAGREF file it is visible and draws |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, each
   leg with its wall time; G1 is written with the verdict.
2. `git diff --stat 62f3e68..HEAD` names the one new file and the three changed ones, and no other.
3. `git diff 62f3e68..HEAD -- tests/responsiveness_test.py` shows additions only.
4. The suite passes with warnings as errors; ruff is clean on the new and changed files.
5. The `magref` leg passes with the baseline as it is: K10 records none, and `gate/legs/magref.py` is not
   changed.
6. Each row of section 7 has its observed result in a commit body; the mutation ledger lists where each value
   of section 3 is taken.
7. Each sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, or marked as inferred.
8. The pull request says what R6 asks that is not done here (seen by a scientist), D-1, and the list of "does
   not claim".
9. **(v2)** Each wrong build named in the last column of "Values added in v2" leaves the suite red at the
   assertion named with it; the commit body says which test.
10. **(v2)** What v2 changes is in `quicknxs/liqref/model.py` (`will_reduce`), `quicknxs/main_gui.py`
    (`calc_refl`'s condition for the scope) and the two test files: `git diff --stat e458e75..HEAD` names
    those four and no other.
11. **(v2)** The pull request names what is left as it is in v2.

## 9. Decisions

- **D-1 — one thread.** R10 allows a second thread only where the plan shows the library safe on one. It is
  not shown (V8), so the reduction runs in the window's thread, inside the program's own busy scope.
- **D-2 — the scope is opened where a reduction will run, and nowhere else.** The window asks for the result
  at each change of a widget; a message at each would be the flash the program's convention forbids.
- **D-3 — a file whose curve cannot be read still opens.** The recipe is what the user came for.
- **D-4 — the x axis is logarithmic for a LIQREF sequence,** as the library's own figure; the y axis stays the
  checkbox's. MAGREF's axes are not touched.
- **D-5 — the combined curve is a line.** Its points are the angles' points; markers would draw each twice.
- **D-6 — the marks count what a logarithmic axis cannot show.** A point with a negative value is one whose
  error exceeds it; leaving it out of the count would say less than the data do.
- **D-8 — the dialog is closed, not taught.** Its module is not in this scope, and for a LIQREF run it has
  nothing to show. Closing it is what takes its drawings off the window's signals (V9).
- **D-7 — G1 is a script and not a leg.** K20's leg already holds the numbers through the window; G1 looks at
  the drawing, once, for each row.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| the model says when it will reduce, and gives the sequence's curves | B1 | T1 | M1a to M1c |
| a reduction is acknowledged at once | B2 | T2 | M2a to M2c |
| the opened file's own curve is read | B3 | T3 | M3a to M3c |
| what is drawn for a sequence | B4 | T4 | M4a to M4c |
| points whose error exceeds their value are marked | B5 | T5 | M5a to M5c |
| both axes logarithmic for a LIQREF sequence | B6 | T6 | M6 |
| MAGREF's plot is what it was | B7 | T7 | M7 |
| the advanced-background dialog does not stay open over a LIQREF run | B8 | T8 | M8a to M8c |
| the window draws each reference row's reduction over its stored file | section 6 | G1 | — |

## Revision history

- **Staged — 2026-12-09 (A-108):** written against K20's first build at QA (`71217ec`); not dispatched.
- **Sealed and dispatched — 2026-12-09 (A-117), attempt 1 of 3:** read again at `62f3e68`, the tip K20 passed
  with. What the seal settled: the model keeps one pair and an error of whatever type (V3); the window says a
  sentence through one function, and again at a busy scope's end (V4); the plot widget's calls are named in
  B4, and T4 reads the plot's entries from the axes (V5); M2b's assertion counts the busy scopes opened (its
  first form could not fail); B8 is new, from the review of K20 (the advanced-background dialog over a LIQREF
  run); G1 stays a script. K10 records no baseline.
- **Amended at the build — 2026-12-09 (A-118); not an attempt.** A wrong fact of this text, found by the
  Developer before building: the legend's list of entries does not keep the order of drawing (it puts lines
  before curves with errors). B4's order is the order of drawing; T4 reads it from the axes' own lines. No
  clause of B4 changes.

### v2 — 2026-12-09, dispatched, attempt 2 of 3: rejected at the review gate on three small items

**The rejection** (`todo.md` at `1c4ca58`; the gated commit `e458e75`; the gate passed; G1 by the review on the
facility: 45 of 45 rows drawn; the drawing, the marks, the axes, the acknowledgement for a run of the sequence,
the dialog's closing and MAGREF's own way hold):

1. D-2 and its standing sentence: the scope is opened where the model is pending; for a run the sequence does
   not hold nothing is reduced, the model stays pending, and each `calc_refl` opens the scope.
2. B4's values: the curves' points are read and their error bars are not.
3. Section 7, M7: T7 draws MAGREF's plot without a direct beam; an entry added in the other branch passes.

**What changes in this text.** "What v2 asks"; "Behaviours made exact in v2", two rows, and the standing
sentences they act with; "Left as it is in v2"; "Values added in v2", eight rows; acceptance 9 to 11.

**Where v1's text fell short.** B2 asked the model whether it would reduce, and the model's own `curve`
decides by the run as well: two answers to one question, in two places. B4's value said "each curve's data
equal to its arrays" and did not say that the errors are data. M7 named one wrong build and T7 drew one of
the plot's two branches for MAGREF.

**Type domains** (what each changed path acts on):

- the run asked of `will_reduce`: held by the sequence; not held; a list; a truth value. The model: no recipe;
  just set; a result kept; an error kept; forgotten; its recipe changed.
- an entry of the plot drawn with errors: the opened file's curve; another angle; the active run.
- MAGREF's plot: without a direct beam; with one.
