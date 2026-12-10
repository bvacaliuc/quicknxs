# Plan: `liqref-settings-panel` — a LIQREF sequence's own settings in a panel of the window: calculated angles, normalization, scaling between angles, Q bin, detector resolution, wavelength limits, time bin

**Campaign:** `liqref` · **Leaf:** `liqref-settings-panel` (K8; refs `triage/liqref-settings-panel`, `feature/liqref-settings-panel`, `qa/liqref-settings-panel`) ·
**Status:** dispatched 2026-12-10, attempt 1 of 3. Staged 2026-12-09 against K7's build as it stood at
`bb0c0fb`; sealed against the tip K7 passed with, `ce332c1`. **Amended at the build 2026-12-10 on the
Developer's stop at step 0 (not an attempt):** the leg clicks the normalization on and off again and does
not reduce a normalized sequence (step 0, B9's step 2, V4). **Passed at its first attempt 2026-12-10**
(the built tip `6419601`; its draft request stacked on K7's). **After the pass, not an attempt:** the list of
the settings G1 sets takes the normalization's limit, which this text had left out (revision history).
**Base:** `feature/liqref-sequence-table` at `ce332c1` (K7's passing tip; it holds K9's line, K11's, K10's, K20's, K25's and K24's) ·
**PR:** draft; stacked on K7's request; only the human merges ·
**Requirement:** R4 · **Review domains:** ui (block), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Six new files, and existing ones in the places named.

1. `quicknxs/liqref/settings.py` (new): what a sequence holds for itself, a change of one of its settings,
   and the texts between a setting and the panel (B1 to B3). No Qt, no numpy, no pyplot at import; the
   library's defaults and choices are read at a call, through K1's copy.
2. `quicknxs/liqref/settings_panel.py` (new): the panel's widget (B6). Qt as `main_gui.py` imports it. It
   does not import the model and holds no setting of its own.
3. `quicknxs/liqref/model.py` (K20's, K10's, K11's, K9's, K7's): three new members of `Model`:
   `sequence_settings`, `set_sequence_setting`, `factors_used` (B4), **as new lines directly after
   `move_position`**; and in `curve`, what its last `return` gives as the result's sentence (B4). No other
   line changes.
4. `quicknxs/main_gui.py`: `__init__` (the panel, its dock and the dock's entry in the "Reduction" menu,
   made before `readSettings` is called); `_band_mode` (one call, directly after K7's `_table_mode()`);
   `calc_refl` (one call in its LIQREF branch, before that branch's `return True`); and new private
   methods. No other function.
5. `gate/settings_truth.py` (new) and `gate/legs/ground_truth_window_settings.py` (new): the leg (B9). They
   use `gate/window_truth.py`'s functions and change neither that file nor `gate/bands_truth.py`.
   **`gate/table_truth.py` (K7's), in two places and no other:** the body of `table_row`, which makes a
   row's window and holds its walk to the reference, becomes a function that is given the walk and the
   name of the row's scratch directory, and `table_row` calls it; and the function that gives a number's
   text gets a public name. K8's leg uses both and writes neither again (V14, D-11). K7's leg does what it
   did: 45 identical.
6. `tests/liqref_settings_panel_test.py` (new).

**Out.**

- The settings of an angle (K7's table), the bands (K9's fields), the direct beams' panel, saving.
- `qmin` and `qmax`, and every setting of the library that R4 does not name: not shown and not set.
- `quicknxs/default_interface.py`, `quicknxs/docked_interface.py` and the `.ui` files: the dock and its
  widgets are made by the window's code.
- `quicknxs/liqref/sequence.py`, `bands.py`, `adapter.py`, `reduced_file.py`, `files.py`, `direct_beam.py`,
  `quicknxs/results.py`, `quicknxs/qreduce.py`, `quicknxs/qcalc.py`, `quicknxs/mplwidget.py`, the library's
  copy, `pixi.lock`, the workflows, the other legs. `gate/legs/magref.py`: K8 records no baseline and does
  not change `BASELINE_TREE`.
- **Every existing test file: not changed.** The base's tests were searched for what they hold of the places
  K8 changes (section 2, V9): none holds the "Reduction" menu's entries, the window's docks, the model's
  list of members or the window's saved state. If one of them goes red, stop and say so in the logbook.

**MAGREF is not changed.** For a dataset that is not LIQREF's the panel is blank and its widgets cannot be
used; the dock is not shown unless the user asked for it; the "Reduction" menu has one entry more, at its
end (B5 and B6 give the values). Where a clause below cannot be built without changing more than that, stop
and say so in the logbook; the campaign's rule for that case is the human's (charter, "MAGREF and LIQREF at
odds").

## 1. Request and symptom

The charter's row K8: "R4. Group B. The sequence's settings in the window." Done: "the set
`liqref-by-hand-settings` takes the settings the reductions made by hand differ in, without leaving the
program, and reduces; gate green; draft request".

R4 names, for the sequence: "calculated angles, normalization, scaling between angles, Q bin, detector
resolution function and width, wavelength limits, time bin". A scientist who reduces by hand changes these
and three more that the window already takes: the method of each angle (K7's table), the low-resolution
range (K9's fields) and the direct beam (K7's cell).

**Before K8:** a sequence opened from its reduced file is reduced with the sequence's settings as the file
holds them. The window shows none of them and changes none: to try another Q bin the user leaves the
program.

**After K8:** a panel in a dock of the window shows the nine settings of the open sequence, and each can be
changed there. A change is written into the sequence, said in one sentence, and the sequence is reduced
again at the next drawing, as a change in K7's table is.

**Two first questions of the row, settled here and named for the human (section 9).**

- **The wavelength limits are by angle in the library, and for the sequence in R4.** The library reads
  `LambdaMin` and `LambdaMax` by the run's index. Of the reference's 45 recipes, 20 leave both to the
  library, 13 give the same pair to every angle and 12 give pairs that differ between the angles. The panel
  shows the three cases as they are, and what is typed there is one pair for every angle (D-1).
- **Scaling between angles: the switch, and what the library used.** K7's D-1 left both to this work item.
  The switch is the library's `AutoScale`. With it on, the library multiplies each angle after the first by
  a factor it finds and keeps the product: the panel shows, read only, the factors of the last reduction
  (D-4). The window's own stitching stays not available for LIQREF, as K20 says it.

## 2. Verified facts (read on 2026-12-09 at `bb0c0fb`, K7's build before its pass, and again on 2026-12-10 at `ce332c1`, the tip it passed with; "run" = run at the Analyst's seat, headless)

Between the two commits nothing of `quicknxs/` differs but the text of one sentence of K7's; what is said
below of `main_gui.py` and `model.py` holds at both.


- **V1 (read and run).** The adapter makes a fresh configuration of the library for each reduction and puts
  the recipe's settings over it, so a setting the recipe does not hold has the library's default. The
  defaults, run from the library's configuration class through K1's copy: `useCalcTheta` `False`,
  `Normalize` `False`, `Qnorm` `0.015`, `AutoScale` `False`, `dqbin` `0.005`, `qmin` `0.001`, `qmax` `0.5`,
  `DetResFn` `'rectangular'`, `DetSigma` `0.8`, `LambdaMin` and `LambdaMax` `None`, `tof_bin` `50`.
- **V2 (read).** `useCalcTheta`: the library takes a false value as off, `True` as `detector_angle`, and a
  text that, lowered, is one of `reduction_choices.CALC_THETA_CHOICES` (`detector_angle`, `sample_angle`;
  run); anything else raises. The library's own note: an editor that shows it as a checkbox cannot express
  `sample_angle` and silently downgrades a loaded one.
- **V3 (read).** `DetResFn` is compared as it is, not lowered, with `'rectangular'` and `'gaussian'`
  (`reduction_choices.DET_RES_CHOICES`, run). A third value, `'none'`, is taken by one of the library's two
  readers and raises in the other (the library's own note): not offered. With `'gaussian'` the library
  divides by `DetSigma`.
- **V4 (read and run).** `Normalize` acts on the run of index 0 alone: its `r` and `dr` are divided by the
  mean of `r` where `q <= Qnorm`. Run with numpy: the mean of an empty selection is `nan` (a warning, no
  error), and an array divided by it is `nan` throughout. **Added at the build (read and run):** `dr` is
  divided by the same mean, so where that mean is below 0 every error of the first angle is below 0; and
  the library always draws one last figure of the angles with their errors. Run with matplotlib: `errorbar`
  with an error below 0 raises `ValueError: 'yerr' must not contain negative values`. So a sequence whose
  first angle has a mean at and below the limit that is not above 0 does not reduce with normalization on:
  the library fails at its own figure, with that message.
- **V5 (read).** `LambdaMin`, `LambdaMax`: `None`, or a list at least as long as the runs, read by the run's
  index; with `None` the library takes the chopper's range. The limits it used are kept in the configuration
  as one number each, the last run's: not a record of every angle.
- **V6 (read).** The Q vector: `nr_tools.log_qvector(qmin, qmax, dqbin)` gives
  `floor(ln(qmax / qmin) / ln(1 + dqbin)) + 2` points. The time axis of an angle:
  `numpy.arange(tof_min, tof_max, tof_bin)`, that is `ceil((tof_max - tof_min) / tof_bin)` bins. Both grow
  without a bound as the bin goes to 0.
- **V7 (read; K7's V5).** With `AutoScale` on, each angle after the first valid one is multiplied by a
  factor found against the angle before, and the configuration's `ScaleFactor` entry is multiplied by it.
  The adapter's `Result.settings` is a copy of the configuration after the reduction: its `ScaleFactor`
  holds, for each position, the factor the library used.
- **V8 (counted on the reference; `scripts/analyst-k8-reference-setting-forms.py` in the ledger, counts
  only).** In the 45 recipes: `useCalcTheta` is `False` in 37 and the text `detector_angle` in 8;
  `Normalize` a truth value, false in 45; `AutoScale` a truth value, true in 20; `Qnorm`, `dqbin`, `qmin`,
  `qmax`, `DetSigma` decimals, each above 0, `qmin` below `qmax`; `DetResFn` `gaussian` in 32 and
  `rectangular` in 13; `tof_bin` a whole number above 0; the wavelength limits both `None` in 20 and both
  lists of decimals in 25, of which 13 hold one pair at every position and 12 pairs that differ; in none is
  one `None` and the other a list. The window takes every one of them (B1). The largest Q vector among
  them has 626 points and the longest time axis 5000 bins.
- **V9 (searched at `bb0c0fb` and again at `ce332c1`).** `tests/` and `gate/` hold no assertion of: `menuReduction`'s actions; a
  dock (`QDockWidget`, `findChildren`); the list of `Model`'s members; `saveState` or `restoreState`. The
  legs are asserted one by one, by name and order, never as a whole set. `Normalize`, `AutoScale`,
  `useCalcTheta`, `dqbin`, `DetResFn`, `Qnorm`, `tof_bin` stand in K2's adapter tests and in K7's made-up
  sequence only.
- **V10 (run; `scripts/analyst-k8-panel-widgets.py` in the ledger).** A dock made by a window's code, given
  an object name, added and hidden: `isHidden()` is true though the window was never shown; its
  `toggleViewAction()` is checkable, not checked, and has the dock's title as its text; triggered, the dock
  is not hidden; triggered again, hidden. **A saved state:** a state saved by a window without the dock,
  given to a window with it, leaves it hidden; a state saved with the dock shown shows it in a new window;
  one saved with it hidden hides it.
- **V11 (run, the same script).** A change the program makes gives `currentIndexChanged` of a combo box and
  not `activated`; `toggled` of a checkbox and not `clicked`; `textChanged` of a line edit and not
  `editingFinished`. `click()` of a checkbox gives `clicked`; of a disabled one, nothing. A line edit the
  program filled has `isModified()` false; a key typed into it makes it true, also in a window never shown;
  `editingFinished` leaves it true; `setText` makes it false; `setModified(True)` makes it true and keeps
  the text.
- **V12 (read).** `MainGUI.__init__` calls `setupUi` first and `readSettings` near its end; `readSettings`
  gives the window's saved state back with `restoreState`, and `closeEvent` keeps it with `saveState`. Both
  layouts have `menuReduction`. `plot_refl` says a LIQREF result's own sentence (`refl.said`) after
  `calc_refl`. K7's `_say_change(sentence)` says a sentence and remembers it where `Model.will_reduce` is
  true for the run looked at; K7's `_table_mode()` gives true where the table is the sequence's.
- **V13 (run; `scripts/analyst-k8-plan-values.py` in the ledger).** The rules of B1 to B3 as a reference
  implementation on the tree of `ce332c1`, with every value of this text: every one holds; 20 refusals of
  a change and 5 of a typed text.
- **V14 (read at `ce332c1`).** K7's leg: `gate/table_truth.py`'s `table_row(row)` checks the row's
  direct-beam copies, makes the window with its dialogs stood in and its delayed trigger a recorder, gives
  the model the row's recipe, calls `walk(gui, number, given, positions, path_of, compare, scratch)`, and
  holds the curves the walk wrote to the reference's hashes. It is K9's `bands_row` written again, with
  another trigger and another directory name (the design review of K7 says so, advisory). The same file's
  `_text` gives a number's text as the leg reads it, and `_write` writes the window's result as K1's leg
  writes a curve.

## Step 0 — before building, on the facility

Two premises of the leg cannot be run at this seat. The Developer runs them first and writes the counts to
`plans/liqref-settings-panel-step0.md` in the ledger (counts only).

For each of the 45 manifest rows, the row's recipe **changed as the leg changes it** (B9, step 2), by the
script's own writing of the settings.

**(a) The changed recipe reduces.** K2's `reduce_recipe` gives a result without an error.
**Expected: 45 of 45.**

**(b) It reduces to the same curves twice.** Two calls give, for every angle, the same bytes when each
curve is written as K1's leg writes one. **Expected: 45 of 45.** The premise would pass wrongly if the comparison were asked of the
unchanged recipe: the script shows first that the recipe it reduces differs from the row's in the settings
B9 names.

**Stop** where a count is below 45: write the count, which of the nine changes the rows that differ have in
common (each change made alone on those rows), and whether a curve holds a value that is not a number. The
leg is then not built; the rest of the work order does not depend on it, and this seat amends the leg's
changes.

**Amended at the build.** The first run stopped at both counts, and what the rows that failed had in common
was normalization turned on (the record is in the ledger). The cause is V4's: a first angle whose mean at
and below the limit is not above 0. That is a matter of a sequence's data, which no rule of the leg can
read from a recipe, so the leg no longer reduces with normalization on (B9's step 2 as it reads now). Step
0 is run once more, (a) and (b), with the recipe changed as the leg now changes it, and the counts are
written beside the first. **Expected: 45 of 45, each.** The leg is built where both are 45.

**For the record, not a premise** (the counts go to the same file): each of the nine changes made alone:
the rows that reduce, and the rows whose combined curve differs from the unchanged recipe's;
`useCalcTheta` `sample_angle` alone: the rows that reduce; `Normalize` on with `Qnorm` `1e-9`: the rows
that reduce without an error, and among them the rows whose first angle holds no finite `R` (V4).

## 3. Design — behaviours

The made-up sequence the values use, `P` (runs `[7, 8, 9]`; no file of it exists):

```
DBname ["a.txt", "b.txt", "c.txt"]
useCalcTheta False      Normalize False      Qnorm 0.012      AutoScale True
dqbin 0.024              qmin 0.002           qmax 0.4
DetResFn "gaussian"     DetSigma 0.7         tof_bin 40
LambdaMin [3.0, 3.0, 3.0, 4.5]               LambdaMax [8.0, 8.0, 8.0, 11.0]
tof_min [12500, 12600, 12700]                tof_max [22500, 22600, 22700]
```

"`P` but X" is `P` with that one setting given as X.

### B1 — what a sequence holds for itself

`settings.read(runs, settings)` gives a `Settings` of nine members, each a value or None ("not taken": the
settings hold no value of it that the window takes). A setting **as held** is the settings' own where they
hold the name, and the library's default where they do not (V1), read from the library's configuration
class at the call. A **number** is K7's (`sequence.number`): a whole number or a decimal that is finite; a
truth value is none. A list is **absent** as K7 has it: missing, None, or empty.

| Member | The library's setting | Taken as | Not taken |
|---|---|---|---|
| `angles` | `useCalcTheta` | `off` for `False` and None; `detector_angle` for `True`; a text that, lowered, is one of the library's choices: that choice | anything else |
| `normalize` | `Normalize` | a truth value | anything else |
| `limit` | `Qnorm` | a number above 0 | anything else |
| `autoscale` | `AutoScale` | a truth value | anything else |
| `qbin` | `dqbin` | a number above 0, where `qmin` and `qmax` as held are numbers with `0 < qmin < qmax` | anything else |
| `resolution` | `DetResFn` | a text that is one of the library's two choices as it is | anything else |
| `width` | `DetSigma` | a number above 0 | anything else |
| `wavelength` | `LambdaMin`, `LambdaMax` | `"library"` where both are absent; where both are lists that hold every position, each position's two entries numbers with `0 < min < max`: the pair `(min, max)` where every position holds the same pair, `"by angle"` where they differ | anything else: one absent, a list shorter than the runs, an entry that is no number, a `min` not below its `max`, no run |
| `timebin` | `tof_bin` | a number above 0 | anything else |

The pair is position 1's two entries as they are held; entries beyond the runs are not read.

**Values.**

| Settings | `read([7, 8, 9], ...)` |
|---|---|
| `P` | `Settings(angles="off", normalize=False, limit=0.012, autoscale=True, qbin=0.024, resolution="gaussian", width=0.7, wavelength=(3.0, 8.0), timebin=40)` |
| `{"DBname": ["a.txt", "b.txt", "c.txt"]}` alone | `Settings("off", False, 0.015, False, 0.005, "rectangular", 0.8, "library", 50)`: the library's defaults |
| `P` but `useCalcTheta` `True`; `"Sample_Angle"`; None | `angles`: `detector_angle`; `sample_angle`; `off` |
| `P` but `useCalcTheta` `"theta"`; `""`; `1` | `angles` None, each |
| `P` but `Normalize` `1`; `AutoScale` `"True"` | `normalize` None; `autoscale` None |
| `P` but `Qnorm` `0`; `True` | `limit` None, each |
| `P` but `qmin` `0`; `qmin` `0.4`; `dqbin` `"0.024"` | `qbin` None, each |
| `P` but `DetResFn` `"none"`; `"Gaussian"` | `resolution` None, each |
| `P` but `DetSigma` `-0.7`; `tof_bin` `0` | `width` None; `timebin` None |
| `P` but both wavelength lists None; `LambdaMin` `[]` and `LambdaMax` missing | `wavelength` `"library"`, each |
| `P` but `LambdaMin` `[3.0, 3.5, 3.0, 4.5]` | `wavelength` `"by angle"` |
| `P` but `LambdaMin` `[3, 3.0, 3.0]` | `wavelength` `(3, 8.0)` |
| `P` but `LambdaMax` None; `LambdaMin` `[3.0, 3.0]`; `LambdaMin` `[9.0, 3.0, 3.0]` | `wavelength` None, each |

### B2 — one setting of the sequence changed

`settings.changed(runs, settings, member, value)` gives `(settings, wrote)`: new objects, the arguments not
changed, as a whole or not at all; each refusal is K2's error with the text below. In this order: a member
that is not one of the nine is refused; a member `read` does not take is refused; the value is checked; **a
value equal to what `read` gives writes nothing** and gives the settings it was given; then the two counts
are asked (they are asked of a value that would be written, not of one that is held); then it is written.

| Member | A value it takes | Written |
|---|---|---|
| `angles` | `off`, or one of the library's choices as the library declares it | `useCalcTheta`: `False` for `off`, else the text |
| `normalize`, `autoscale` | a truth value | `Normalize`, `AutoScale`: it |
| `limit`, `width` | a number above 0 | `Qnorm`, `DetSigma`: it, as given |
| `qbin` | a number above 0 whose Q vector, with `qmin` and `qmax` as held, has at most 50000 points (V6) | `dqbin`: it, as given |
| `resolution` | one of the library's two choices | `DetResFn`: it |
| `wavelength` | `"library"`; a pair of numbers with `0 < min < max`; `"by angle"` where `read` gives it | `"library"`: both settings None. A pair: in each list the entries of the runs' positions are the pair's number, the entries beyond them stay, and an absent list is made of as many entries as the runs |
| `timebin` | a number above 0 that gives no position more than 50000 time bins (V6), counted for each position whose time-of-flight range K7's `rows` takes | `tof_bin`: it, as given |

**Values**, each from `P`:

| Change | Result |
|---|---|
| `qbin` `0.016` | `dqbin` `0.016`; wrote; `P` equal to a copy kept before |
| `qbin` `0.024` | not wrote, and the settings are the object that was given |
| `angles` `"detector_angle"` | `useCalcTheta` `"detector_angle"` |
| from that, `angles` `"off"` | `useCalcTheta` is `False` |
| `P` but `useCalcTheta` `True`: `angles` `"detector_angle"` | not wrote: `True` stays |
| the same, `angles` `"sample_angle"` | `useCalcTheta` `"sample_angle"` |
| `normalize` `True`; `autoscale` `False`; `limit` `0.02`; `resolution` `"rectangular"` | `Normalize` `True`; `AutoScale` `False`; `Qnorm` `0.02`; `DetResFn` `"rectangular"` |
| `width` `1` | `DetSigma` `1`, a whole number |
| `timebin` `80`; `timebin` `40.0` | `tof_bin` `80`; not wrote |
| `timebin` `0.2` | wrote: 50000 time bins at each position |
| `wavelength` `(3.5, 7.5)` | `LambdaMin` `[3.5, 3.5, 3.5, 4.5]`, `LambdaMax` `[7.5, 7.5, 7.5, 11.0]` |
| `wavelength` `(3.0, 8.0)` | not wrote |
| `wavelength` `"library"` | both None |
| `P` but both lists None: `wavelength` `[3.5, 7.5]` | `LambdaMin` `[3.5, 3.5, 3.5]`, `LambdaMax` `[7.5, 7.5, 7.5]` |
| `P` but `LambdaMin` `[3.0, 3.5, 3.0, 4.5]`: `wavelength` `"by angle"` | not wrote |
| the same: `wavelength` `(3.0, 8.0)` | the settings equal `P` |
| `{"DBname": [...]}` alone: `qbin` `0.005`; `qbin` `0.008` | not wrote, and `dqbin` is still missing; `dqbin` `0.008` |
| `P` but `dqbin` `0.0001`: `qbin` `0.0001` | not wrote: a held value is not asked for its count |

**Refusals** (the text after K2's error type), each from `P` unless said:

| Change | Text |
|---|---|
| member `"bin"` | `'bin' is not a setting of the sequence` |
| `P` but `DetResFn` `"none"`: `resolution` `"gaussian"` | `the sequence's settings hold no detector resolution the window takes` |
| `P` but `LambdaMax` None: `wavelength` `(3.0, 8.0)` | `the sequence's settings hold no wavelength limits the window takes` |
| `angles` `"Detector_Angle"`; `True` | `calculated angles are off, detector_angle or sample_angle, not 'Detector_Angle'`; `... not True` |
| `normalize` `1` | `normalization is on or off, not 1` |
| `autoscale` `"yes"` | `scaling between angles is on or off, not 'yes'` |
| `limit` `0` | `a normalization limit is a number above 0, not 0` |
| `qbin` `-0.01`; `True` | `a Q bin is a number above 0, not -0.01`; `... not True` |
| `qbin` `0.0001` | `a Q bin of 0.0001 would make 52987 points of Q (at most 50000)` |
| `resolution` `"none"` | `a detector resolution is rectangular or gaussian, not 'none'` |
| `width` `0`; infinity | `a detector resolution width is a number above 0, not 0`; `... not inf` |
| `timebin` `0` | `a time bin is a number above 0, not 0` |
| `timebin` `0.1` | `a time bin of 0.1 would make 100000 time bins at position 1 (at most 50000)` |
| `wavelength` `(8.0, 3.0)`; `(0, 8.0)`; `5` | `wavelength limits are two numbers, the first above 0 and below the second, not 8.0 to 3.0`; `... not 0 to 8.0`; `... not 5` |
| `wavelength` `"by angle"` | `wavelength limits by angle are not typed here` |

The choices in the two texts that list them are read from the library, not written out twice. Where two
positions have the same count of time bins, the text names the first.

### B3 — between a setting and the panel

- `settings.choices(member)`: for `angles`, `("off", "detector_angle", "sample_angle")`: `off`, then the
  library's choices, lowered, in its order; for `resolution`, `("rectangular", "gaussian")`: the library's.
- `settings.typed(member, text)`: for `limit`, `qbin`, `width` and `timebin`, K7's `sequence.typed`. For
  `wavelength`, of the text without its outer spaces: the empty text is `"library"`; `by angle` is
  `"by angle"`; two numbers with the word `to` between them, each as K7's `typed` reads it, are the pair;
  anything else: `'<text>' is not two numbers with the word to between them, as 3 to 8`.
- `settings.text(member, value)`: a number by K7's `sequence.text`; a pair `<min> to <max>`, each by that
  rule; `"library"` the empty text; `"by angle"` `by angle`.
- `settings.said(runs, member, before, after)`:
  `LIQREF sequence of <n> angles: <the member's words> <before> -> <after>.` (`1 angle`). The words:
  `calculated angles`, `normalization`, `normalization limit`, `scaling between angles`, `Q bin`,
  `detector resolution`, `detector resolution width`, `wavelength limits`, `time bin`. A value: `on` or
  `off` for a truth value; `left to the library` for `"library"`; a choice and `by angle` as they are;
  the rest by `text`.

**Values.** `typed("qbin", " 0.016 ")` is `0.016`; `typed("timebin", "80")` is the whole number `80`;
`typed("wavelength", "")` and `("wavelength", "  ")` are `"library"`; `"by angle"` is `"by angle"`;
`"3.5 to 7.5"` is `(3.5, 7.5)`; `" 3  to  8 "` is `(3, 8)`. Refused: `typed("qbin", "fine")`:
`'fine' is not a number`; `typed("wavelength", ...)` of `"3.5, 7.5"`, `"3.5 to"`, `"3 to 5 to 8"` and
`"a to b"`, each with the text above. `text("wavelength", (3.0, 8.0))` is `3.0 to 8.0`, and typed again it
is `(3.0, 8.0)`; `text("wavelength", (3, 8.0))` is `3 to 8.0`; `text("width", 1.0)` is `1.0`. Sentences:
`LIQREF sequence of 3 angles: Q bin 0.024 -> 0.016.`;
`LIQREF sequence of 3 angles: wavelength limits by angle -> 3.0 to 8.0.`;
`LIQREF sequence of 1 angle: wavelength limits 3.0 to 8.0 -> left to the library.`;
`LIQREF sequence of 3 angles: normalization off -> on.`;
`LIQREF sequence of 3 angles: calculated angles off -> detector_angle.`

### B4 — the model's doors

Three members of `Model`, directly after `move_position`:

- `sequence_settings()`: `settings.read` of the kept recipe; None with no recipe. It reduces nothing.
- `set_sequence_setting(member, value)`: `settings.changed`, written into the kept recipe as `set_bands`
  and K7's doors write (not through `set_recipe`: `opened_curve` and `opened_said` stand); refused or equal,
  the model is what it was; nothing is reduced, and after a change the model is `pending`. With no recipe:
  K2's error, `no sequence is open in the model`. Gives `sequence_settings()` as it then is.
- `factors_used()`: where the model keeps a result for the recipe as it is (it is not `pending`, and what
  is kept is a result, not an error): a tuple with one entry for each position, the entry of the kept
  result's `settings["ScaleFactor"]` at that position where it is a number, else None. In every other case
  None. It reduces nothing.

**The normalization that found no point** (V4). In `curve(run)`, the result its last `return` gives has a
sentence where all three hold: the kept recipe's settings hold `Normalize` as the truth value `True`; the
angle is position 1's; its `R` has at least one value and none of them is finite. The sentence:
`normalization found no point at or below the normalization limit: the first angle's curve is not a number`.
In every other case the result has no sentence, as today. The window says a result's sentence at its
drawing (V12); K8 changes nothing there.

**Values.** The model made with a stand-in reduction that counts, keeps the recipe it is given and gives a
result whose settings hold `ScaleFactor` `[1.0, 0.5, 0.25, 9.0]`; the recipe `P`, `opened_curve` set to a
marker.

| Step | Result |
|---|---|
| no recipe: `sequence_settings()`; `factors_used()`; `set_sequence_setting("qbin", 0.016)` | None; None; K2's error `no sequence is open in the model` |
| `P`: `sequence_settings()` | B1's first value |
| `factors_used()` before any reduction | None, and `reductions` is 0 |
| `result()`, then `factors_used()` | `(1.0, 0.5, 0.25)`; `reductions` is 1 |
| `set_sequence_setting("qbin", 0.016)` | gives a `Settings` whose `qbin` is `0.016`; the recipe's `dqbin` is `0.016`; `pending`; `reductions` is 1; `opened_curve` is the marker; `factors_used()` is None |
| `set_sequence_setting("qbin", 0.016)` again | the recipe equal to a copy kept before it |
| `set_sequence_setting("qbin", 0)` | K2's error; the recipe equal to the copy |
| a stand-in that raises: `curve(8)`, then `factors_used()` | None |
| a result whose settings hold no `ScaleFactor`; one whose `ScaleFactor` is `[1.0, 0.5]` | `(None, None, None)`; `(1.0, 0.5, None)` |
| `P` but `Normalize` `True`, the stand-in's position 1 `R` `[nan, nan]` | `curve(7).said` is the sentence; `curve(8).said` is None |
| the same with position 1's `R` `[nan, 1.0]`; with `R` `[]` | `curve(7).said` is None, each |
| `P` (normalization off), position 1's `R` `[nan, nan]`; `P` but `Normalize` `1`, the same `R` | None, each |

### B5 — the dock

Made in `__init__`, **before `readSettings` is called** (V12): the panel (B6) in a `QDockWidget` of the
window, title `LIQREF sequence settings`, object name `liqrefSettingsDock`, in the right dock area, hidden.
Its own `toggleViewAction()` is added to the "Reduction" menu as that menu's last entry. The window keeps
the panel as `liqrefSettings` and the dock as `liqrefSettingsDock`. The dock is the user's to show and hide:
no code of K8 shows it or hides it after `__init__`, and the window's saved state carries it as it carries
its other docks (V10).

**Values.** A window made as the tests make it, its home holding no saved state:

- `liqrefSettingsDock.isHidden()` is true; its title and object name are the ones above.
- The test shows first that `menuReduction` holds `actionRemove` and `actionClear`; the menu's last action
  is the dock's `toggleViewAction()`: its text `LIQREF sequence settings`, checkable, not checked.
- That action triggered: `isHidden()` is false. Triggered again: true.
- Shown, `state = gui.saveState()`; hidden again; `gui.restoreState(state)`: `isHidden()` is false.
- A window made with `readSettings` stood in by a recorder: at its call the window holds
  `liqrefSettingsDock`.

### B6 — the panel, filled

`settings_panel.SettingsPanel`, a `QWidget` with a form of these widgets, each an attribute of that name:

| Attribute | Widget | Its label | It shows |
|---|---|---|---|
| `state` | a label, the form's first line | | `LIQREF sequence of <n> angles.` (`1 angle`), or `No LIQREF sequence is shown.` |
| `angles` | a combo box, its entries `choices("angles")` | `Calculated angles` | the entry that is the member |
| `normalize` | a checkbox | `Normalize the first angle` | the member |
| `limit` | a line edit | `at and below Q` | `text` of the member |
| `autoscale` | a checkbox | `Scale each angle to the one before` | the member |
| `factors` | a label | `Factors used` | B8 |
| `qbin` | a line edit | `Q bin` | `text` |
| `resolution` | a combo box, its entries `choices("resolution")` | `Detector resolution` | the entry that is the member |
| `width` | a line edit | `Width` | `text` |
| `wavelength` | a line edit, its placeholder `left to the library` | `Wavelength limits` | `text` |
| `timebin` | a line edit | `Time bin` | `text` |

`fill(read, factors, angles)` puts a `Settings` into the widgets; with None for it, the panel is **blank**:
`state` says that no sequence is shown, each of the nine setting widgets is disabled and shows nothing (a
combo box no current entry, a checkbox unchecked, a line edit empty), and `factors` is empty. A member that
is **not taken** is shown the same way, alone, with the tooltip K7's table gives such a cell: `Not shown:
the sequence's settings hold no value the window takes here.` A member that is taken is enabled and has no
tooltip of that kind.

**A field being typed is left as it is:** a fill does not touch a line edit whose `isModified()` is true
(V11): the user has typed there and not yet finished.

**What the user's change gives.** The panel has one signal, `asked(member, value)`: a combo box's
`activated` gives its entry's text; a checkbox's `clicked` gives its truth value; a line edit's
`editingFinished` gives its text, **where `isModified()` is true**, and makes it false first. A change the
program makes gives nothing (V11). The panel does not read or write the model.

**In the window** one new method fills the panel. The panel is **the sequence's** where K7's table is (the
state K7's `_table_mode` keeps; the method does not ask `_table_mode` itself, which fills the table):
`fill(Model.sequence_settings(), Model.factors_used(), <the runs' count>)`.
Otherwise it is blank; **where it is blank already, nothing is done**. It is asked: by `_band_mode`,
directly after K7's `_table_mode()`, at every call; by `calc_refl` at the end of its LIQREF branch; and
after a change or a refusal (B7).

**Values.** The model holds `P`; a made-up LIQREF dataset of run 8 made active.

| Step | The panel |
|---|---|
| run 8 active | `state`: `LIQREF sequence of 3 angles.`; `angles` current `off`; `normalize` not checked; `limit` `0.012`; `autoscale` checked; `factors` empty; `qbin` `0.024`; `resolution` current `gaussian`; `width` `0.7`; `wavelength` `3.0 to 8.0`; `timebin` `40`; each of the nine enabled |
| a made-up LIQREF dataset of run 100 made active | the same |
| the model's recipe `P` but `DetResFn` `"none"` and `LambdaMax` None; run 8 active | `resolution`: no current entry, disabled, the tooltip; `wavelength`: empty, disabled, the tooltip; the other seven as in the first row |
| `P` but `Normalize` `1` and `tof_bin` `0` | `normalize`: not checked, disabled, the tooltip; `timebin`: empty, disabled, the tooltip; the other seven as in the first row, none of them with that tooltip |
| `P` but `LambdaMin` `[3.0, 3.5, 3.0, 4.5]` | `wavelength`: `by angle`, enabled |
| `P` but both wavelength lists None | `wavelength`: empty, enabled |
| the repository's MAGREF file's data made active, `calcReflParams` | `state`: `No LIQREF sequence is shown.`; the nine disabled and showing nothing |
| that four times more | the panel's `fill` is not called (a recorder on it) |
| the model's recipe set to None; run 8 active | blank |
| from the first row: `width.setText("0.9")`, `width.setModified(True)`, then `_band_mode()` | `width` shows `0.9`; `qbin` shows `0.024` |
| then `width.editingFinished.emit()` | the model's `DetSigma` is `0.9` |
| from the first row: `width.editingFinished.emit()` (nothing typed) | the model's `set_sequence_setting` is not called (a recorder) |
| a fill with `P` but `Normalize` `True` | `normalize` checked, and `set_sequence_setting` is not called |

### B7 — a setting changed

One new method answers `asked(member, value)`.

1. Where the panel is not the sequence's (K7's table is not), the panel is filled, which leaves it blank,
   and it returns.
2. The value: a line edit's text through `settings.typed`; a combo box's entry and a checkbox's truth value
   as they are.
3. `Model.set_sequence_setting(member, value)`.
4. **Refused** (K2's error at step 2 or 3): `LIQREF: <the member's words> is not changed: <the error>`,
   said through `_say_liqref`; the panel filled; nothing drawn.
5. **Equal** (the member is what it was): the panel filled; nothing said, nothing drawn.
6. **Changed:** the panel filled; `settings.said` of the change through K7's `_say_change`, so that it is
   said once more when the drawing it asks for has ended (K7's B9);
   `self.trigger('initiateReflectivityPlot', False)`.

**Values.** The window made as K7's tests make it (its delayed trigger answered at once and recorded, the
dialogs stood in, the reduction B4's stand-in); the model holds `P`; run 8 looked at. **In every row that
changes the model with run 8 looked at, the change's sentence is said twice and one drawing is asked for;**
three rows say so in full, one for each kind of widget. A line edit is typed
as B6's tenth value types it (`setText`, `setModified(True)`, `editingFinished.emit()`); a combo box chosen
with `setCurrentIndex` and `activated.emit`; a checkbox with `click()`. Each row starts from `P`.

| Gesture | Result |
|---|---|
| `qbin` typed `0.016` | the model's `dqbin` `0.016`; said twice, the status bar's message: `LIQREF sequence of 3 angles: Q bin 0.024 -> 0.016.`; one drawing asked for; the stand-in reduced once more; `qbin` shows `0.016` |
| `qbin` typed ` 0.024 ` | nothing said; no drawing; nothing reduced; `qbin` shows `0.024` |
| `qbin` typed `fine` | said: `LIQREF: Q bin is not changed: 'fine' is not a number`; `qbin` shows `0.024`; the model equal to a copy kept before; no drawing |
| `qbin` typed `0.0001` | said: `LIQREF: Q bin is not changed: a Q bin of 0.0001 would make 52987 points of Q (at most 50000)`; the model equal to the copy |
| `angles` chosen `detector_angle` | `useCalcTheta` `"detector_angle"`; said twice, the status bar's message: `LIQREF sequence of 3 angles: calculated angles off -> detector_angle.`; one drawing asked for |
| `normalize` clicked | `Normalize` `True`; said twice, the status bar's message: `LIQREF sequence of 3 angles: normalization off -> on.`; one drawing asked for |
| `autoscale` clicked | `AutoScale` `False`; `LIQREF sequence of 3 angles: scaling between angles on -> off.` |
| `limit` typed `0.02` | `Qnorm` `0.02`; `LIQREF sequence of 3 angles: normalization limit 0.012 -> 0.02.` |
| `resolution` chosen `rectangular` | `DetResFn` `"rectangular"`; `LIQREF sequence of 3 angles: detector resolution gaussian -> rectangular.` |
| `width` typed `1` | `DetSigma` the whole number `1`; `LIQREF sequence of 3 angles: detector resolution width 0.7 -> 1.` |
| `wavelength` typed `3.5 to 7.5` | B2's lists; `LIQREF sequence of 3 angles: wavelength limits 3.0 to 8.0 -> 3.5 to 7.5.` |
| `wavelength` typed the empty text | both None; `LIQREF sequence of 3 angles: wavelength limits 3.0 to 8.0 -> left to the library.` |
| `wavelength` typed `3.5, 7.5` | said: `LIQREF: wavelength limits is not changed: '3.5, 7.5' is not two numbers with the word to between them, as 3 to 8`; `wavelength` shows `3.0 to 8.0` |
| `timebin` typed `80` | `tof_bin` the whole number `80`; `LIQREF sequence of 3 angles: time bin 40 -> 80.` |
| a LIQREF dataset of run 100 looked at; `qbin` typed `0.016` | the model changed; the sentence said once; one drawing asked for; nothing reduced |
| the repository's MAGREF file's data active; `liqrefSettings.asked.emit("qbin", "0.016")` | the model what it was; nothing said; no drawing; the panel blank |

### B8 — the factors the library used

`factors` shows what `Model.factors_used()` gives: the empty text for None; else each entry with four
significant digits (`%.4g`), `?` for an entry that is None, joined by `, `. Its tooltip: `The scale factor
the library used for each angle at the last reduction.`

**Values.** `(1.0, 0.5, 0.25)`: `1, 0.5, 0.25`. `(1.0, 0.123456789, None)`: `1, 0.1235, ?`. In the window,
`P`, run 8 active, the delayed trigger recorded and **not** answered: `calc_refl()`: `factors` shows
`1, 0.5, 0.25`; `qbin` typed `0.016`: `factors` is empty; `calc_refl()`: `1, 0.5, 0.25`. With `P` but
`Normalize` `True` and the stand-in's position 1 `R` `[nan, nan]`, run 7 active, `plot_refl()`: the last
sentence said is B4's.

### B9 — the leg `ground-truth-window-settings`

`gate/settings_truth.py` and `gate/legs/ground_truth_window_settings.py`, `ORDER = 37`: after K7's leg and
before the leak leg. For every row of the manifest, in a worker of K1's rows machinery, the window made and
its model given the row's recipe **by K7's leg's own function** (the scope's item 5: the harness of
`table_row`, given K8's walk), its delayed trigger answered by a recorder.

1. The first position's run opened with `fileOpen(path, do_plot=False)`: **each of the nine widgets holds
   the leg's own reading of the recipe** (the settings read by the leg, not through
   `quicknxs/liqref/settings.py`; a number's text by K7's leg's function); `state` holds the runs' count. A row with a setting the window does not take fails, and says which.
2. Each setting changed through its widget, as B7's values type, choose and click:
   `angles` to `detector_angle` where it shows `off`, else to `off`; `autoscale` clicked; **`normalize`
   clicked, the model's recipe then holding `Normalize` as the other truth value, and clicked again** (as
   amended at the build: the switch is held to the model both ways, and no normalized sequence is reduced);
   `limit`, `qbin`, `width` and `timebin` typed with the text of twice the number each holds; `resolution`
   to its other entry; `wavelength`, **only where it shows one pair whose second number is more than 1
   above its first**, typed `<min + 0.25> to <max - 0.25>`. Then the model's recipe is the leg's own changed
   copy of the row's (the model's comparison, each value's type included): it differs from the row's in
   those settings alone.
3. With the first run looked at, `calc_refl()`; then for each position `fileOpen`, `calc_refl()`: the
   window's result, written as K7's leg writes a curve, is the same bytes as that position's angle of what
   K2's `reduce_recipe` gives, called by the leg on its changed copy and written the same way; `factors`
   shows that call's `ScaleFactor` entries of the positions by B8's rule; the model reduced once.
4. Each setting put back through its widget to what step 1 read (`normalize` is that already): the recipe
   is the one given (types included); then for each position `fileOpen`, `calc_refl()`, the curve written and held to the
   reference's hashes by K1's comparison; the model reduced twice in all.
5. No dialog was asked for, nothing was raised in a slot, and no sentence of a failed reduction was said.

A failure names the manifest row, the step and the member, never an experiment, a sequence or a run. The
walk of one row is a function that is given the window, the recipe, the positions and the functions that
give a run's path, reduce a recipe and compare a curve, so that a test can run it with stand-ins.

### The standing sentences these act with, and what holds for each

- K7, B9: "The sentence of a change stays until the drawing it asked for has ended": holds; B7 says its
  sentence through the same method. **The input on which they meet:** a cell of K7's table typed, then a
  setting of the panel changed before the drawing: each change's sentence is said, and the last one is said
  once more at the scope's end.
- K7, B5: "one new method decides which [content], for the dataset looked at": holds, and the panel asks
  nothing of its own: it is the sequence's where the table is. **The input on which they meet:** a LIQREF
  dataset of a run the sequence does not hold: the table is the sequence's (K7's D-3) and so is the panel.
- K7, D-8: "A member the window does not take is shown empty and is not set here": the panel does the same.
- K7, B2: "equal writes nothing": the same here; the equal value is judged against what `read` gives, so a
  legacy `True` and the choice `detector_angle` are equal.
- K10, B2: the reduction's scope is opened where `will_reduce` is true: holds; K8 adds, after the branch's
  result is made, one fill of the panel, which reduces nothing.
- K20, the model's `curve`: "never raises for a run"; a good result has no sentence: holds for every result
  but the one B4 names. **The input on which they meet:** a result with normalization off, or with one
  finite `R` in its first angle: no sentence.
- K9 v2, B6 and K7, B5: for MAGREF "nothing is done where [it] is MAGREF's already": the panel does nothing
  where it is blank already (B6's eighth value).
- K20: the window's own stitching is not available for LIQREF: holds; `autoscale` is the library's.
- The Declared scope, "MAGREF is not changed": B5's first value and B6's seventh and eighth hold it.

### Type domains (what each changed path acts on)

- `read`, `changed`: the settings as K4's reader gives them, which is as JSON gives them (a truth value, a
  whole number, a decimal, a text, a list, None), each of the twelve names held or missing; one run and
  more.
- `typed`: any text.
- The panel's fill: a `Settings` with each member taken or not; None.
- The window's method that fills: no dataset; a dataset that is not LIQREF's; a LIQREF dataset with and
  without a sequence, of a run the sequence holds and of one it does not; a result kept, an error kept,
  neither.
- `factors_used`: no recipe; pending; a kept result whose `ScaleFactor` is missing, short, as long as the
  runs, longer; a kept error.

### What this work item does not claim

- `qmin` and `qmax` are not shown and not set; a sequence whose two are not numbers with `0 < qmin < qmax`
  has its Q bin not taken.
- The wavelength limits of one angle alone are not set here: what is typed is one pair for every angle
  (D-1). A sequence that holds pairs by angle is reduced with them until a pair is typed.
- The limits the library used where they are left to it are not shown: the library keeps the last run's
  alone (V5).
- Whether a setting's value suits the data is the library's to say: a reduction that fails says so in K10's
  sentence, and the settings stay as typed. The two counts of B2 keep a slip of the keyboard from asking for
  arrays without a bound; they are not a judgment of a bin.
- **Normalization of a sequence whose first angle has a mean at and below the limit that is not above 0**
  (V4): the library fails at its own figure, with its own message, which does not name the cause. K10's
  sentence says that message; the settings stay as typed, and the switch clicked off reduces again. A
  sentence that names the cause is not K8's: it is put to the work item of the failures that are said (K12).
- The dock is not shown by the program. Whether it should come up by itself when a sequence is opened is
  named for the human (D-6).
- Units are not written on the labels: this text has not verified them.

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/settings.py` (new) | `MEMBERS`, `Settings`, `read`, `changed`, `choices`, `typed`, `text`, `said` |
| `quicknxs/liqref/settings_panel.py` (new) | `SettingsPanel`: the widgets, `fill`, `asked` |
| `quicknxs/liqref/model.py` | three members after `move_position`; the sentence of `curve`'s last result |
| `quicknxs/main_gui.py` | the functions of the Declared scope |
| `gate/settings_truth.py` (new), `gate/legs/ground_truth_window_settings.py` (new) | the leg, `ORDER = 37` |
| `gate/table_truth.py` | `table_row`'s body made a function given the walk; the number's text public |
| `tests/liqref_settings_panel_test.py` (new) | T1 to T9 |

## 5. Failure-mode matrix

| Case | What happens | Clause |
|---|---|---|
| common: a number typed into a field | the setting changes; one sentence; the sequence reduced again at the drawing | B7 |
| common: the same value typed, or a field left without typing | nothing written, nothing said, nothing reduced | B2, B6, B7 |
| common: a switch clicked, an entry chosen | the same as a number typed | B7 |
| common: a MAGREF file | the panel blank, its widgets not usable; nothing done at a drawing | B6 |
| edge: a text that is no number; a value the setting does not take | the field shows what the model holds; one sentence; no dialog | B7 |
| edge: a setting the sequence's file does not hold | the library's default is shown, and a change writes it | B1, B2 |
| edge: a legacy `True` for the calculated angles | shown as `detector_angle`; it stays `True` until another entry is chosen | B1, B2 |
| edge: wavelength limits that differ between the angles | shown as `by angle`; a pair typed replaces them at every angle, and the sentence says from what | B1, B2, B3 |
| edge: a list of the wavelength limits longer than the runs | its tail stays through a change | B2 |
| edge: a drawing ends while another field is being typed | that field is left as it is | B6 |
| edge: the run looked at is not a run of the sequence | the panel is the sequence's; a change is said once, nothing is reduced | B6, B7 |
| pathological: a bin so small that the arrays have no bound | refused with the count it would make | B2 |
| pathological: a value in the file that the window does not take | that widget empty and not usable, with the tooltip; the others work | B6 |
| pathological: normalization finds no point | the first angle's result says so at its drawing | B4 |
| pathological: normalization where the first angle's mean is not above 0 | the library fails at its own figure; K10's sentence says its message; the settings stay as typed | K10; V4 |
| pathological: the reduction fails after a change | K10's sentence of the failed reduction; the settings stay as typed; `factors` empty | K10, B8 |
| pathological: a state saved by a window without the dock | the dock stays hidden | B5 |

## 6. Red-Green seed

One test file, `tests/liqref_settings_panel_test.py`; the window's tests make the window as K7's do, and a
LIQREF dataset is an `LRDataset` made in the test.

| Test | Clause | What it asserts (the values are the clause's own) |
|---|---|---|
| T1 | B1 | each row of B1's values; the defaults row read from the library, not written out twice |
| T2 | B2 | each row of B2's values; each refusal's text; the arguments equal to a copy kept before |
| T3 | B3 | B3's values and refusals |
| T4 | B4 | each row of B4's table |
| T5 | B5 | B5's five values |
| T6 | B6 | each row of B6's table; each label's text; the placeholder; the two combo boxes' entries |
| T7 | B7 | each row of B7's table; after each refusal the model equals a copy kept before |
| T8 | B8 | B8's values; `factors`' tooltip |
| T9 | B9 | the leg is found, named and ordered (37: after 36, before 40); the walk of one row with the window's reduction stood in and a made-up recipe of three runs: it holds; with a stand-in window whose `qbin` shows another text: step 1 fails naming the row, the step and the member; with a stand-in reduction for the window that ignores `dqbin`: step 3 fails; with a panel whose `timebin` typed back writes a decimal: step 4 fails |

### On the facility

- Step 0, before building.
- The gate, with the new leg. `magref` green with no baseline recorded.
- **G1, reported in the request** (no path, no experiment, no run, no value of a setting): the set
  `liqref-by-hand-settings`. Its stored file opened by "Load Extraction"; the dock shown by its entry; the
  settings the reductions made by hand differ in, set by the window's own handlers: the calculated angles,
  normalization **and its limit** (the limit typed before the switch is clicked on; added after the pass,
  see the revision history), scaling between angles, the Q bin, the detector resolution and its width and
  the wavelength limits in the panel, the method of every angle in K7's table, the low-resolution range in
  K9's field. The values are the reference's (its table of every setting in which the reductions made by
  hand differ from the automated ones, not the shorter table of its first document) and stand in the
  ledger's script, never in the subject. Reported: the names of the settings in which the recipe then
  differs from the row's, and that it differs in no other; for each angle, that the reduction gave points
  and no error was said (**where the reduction fails with normalization on, V4's case: G1 says so, with the
  library's message and no value, clicks the switch off through the panel, and reports the rest with it
  off**); what `factors` holds, as a count of numbers; how often the sequence was reduced;
  the seconds one reduction took in the window, to the whole second. Then the file opened again, and each
  angle's curve held to the reference by K1's comparison.

## 7. Mutate-once gate

Each mutation is made once, alone, and the test named goes red.

| # | Clause | Test | Mutation | What goes red |
|---|---|---|---|---|
| M1a | B1 | T1 | a text of the calculated angles not lowered | `"Sample_Angle"`: `sample_angle` |
| M1b | B1 | T1 | a legacy `True` read as off | `detector_angle` |
| M1c | B1 | T1 | a missing setting read as not taken | the defaults row |
| M1d | B1 | T1 | `DetResFn` lowered before it is compared | `"Gaussian"`: None |
| M1e | B1 | T1 | the wavelength limits judged over the lists' tails too | `P`: `(3.0, 8.0)` |
| M1f | B1 | T1 | one list absent read as left to the library | `P` but `LambdaMax` None: None |
| M1g | B1 | T1 | a truth value taken as a number | `Qnorm` `True`: None |
| M2a | B2 | T2 | an equal value written | `qbin` `0.024`: the object that was given |
| M2b | B2 | T2 | equal judged against the setting, not against what is read | the legacy `True` after `detector_angle` |
| M2c | B2 | T2 | `off` written as its text | `useCalcTheta` is `False` |
| M2d | B2 | T2 | a pair written over the lists' tails | `LambdaMin` `[3.5, 3.5, 3.5, 4.5]` |
| M2e | B2 | T2 | a pair refused where both lists are None | `[3.5, 3.5, 3.5]` |
| M2f | B2 | T2 | the Q vector's count not asked | `qbin` `0.0001`'s refusal |
| M2g | B2 | T2 | the count asked of a held value too | `P` but `dqbin` `0.0001`: not wrote |
| M2h | B2 | T2 | the time bins counted from 0 to 100000 whatever the position holds | `timebin` `0.2`: wrote |
| M2i | B2 | T2 | the settings given are changed | `P` equal to its copy after `qbin` `0.016` |
| M2j | B2 | T2 | a member that is not taken written | `P` but `DetResFn` `"none"`: its refusal |
| M3a | B3 | T3 | a comma taken between the two limits | `"3.5, 7.5"`'s refusal |
| M3b | B3 | T3 | the empty text refused | `"library"` |
| M3c | B3 | T3 | a truth value said as it is | `normalization off -> on.` |
| M4a | B4 | T4 | a change made through `set_recipe` | `opened_curve` |
| M4b | B4 | T4 | a change reduces | `reductions` after it: 1 |
| M4c | B4 | T4 | the factors given while the model is pending | None after the change |
| M4d | B4 | T4 | the factors read from the recipe | `(1.0, 0.5, 0.25)` |
| M4e | B4 | T4 | asking for the factors reduces | `reductions` is 0 before any reduction |
| M4f | B4 | T4 | the sentence given to every angle | `curve(8).said`: None |
| M4g | B4 | T4 | the sentence given where one `R` is finite | `[nan, 1.0]`: None |
| M4i | B4 | T4 | the sentence given to an angle without a point | `[]`: None |
| M4h | B4 | T4 | the sentence given with normalization off | None |
| M5a | B5 | T5 | the dock shown at the start | `isHidden()` |
| M5b | B5 | T5 | the dock without its object name | not hidden after `restoreState` |
| M5c | B5 | T5 | the dock made after `readSettings` | the recorder's value |
| M5d | B5 | T5 | the entry put before the menu's own | the menu's last action |
| M6a | B6 | T6 | the panel decided by K9's mode | run 100: filled |
| M6b | B6 | T6 | a member not taken left enabled | `resolution` disabled |
| M6c | B6 | T6 | the panel filled for a MAGREF dataset while a sequence is open | blank |
| M6d | B6 | T6 | a blank panel filled again at every call | `fill` not called |
| M6e | B6 | T6 | a field being typed overwritten by a fill | `width` shows `0.9` |
| M6f | B6 | T6 | a field left without typing asks | `set_sequence_setting` not called |
| M6g | B6 | T6 | a checkbox asks at `toggled` | `set_sequence_setting` not called at a fill |
| M6h | B6 | T6 | limits by angle shown as the empty text | `by angle` |
| M7a | B7 | T7 | a refused field left as typed | `qbin` after `fine`: `0.024` |
| M7b | B7 | T7 | an equal value said and drawn | the drawings asked for after ` 0.024 ` |
| M7c | B7 | T7 | the sentence not said through K7's method | said twice |
| M7d | B7 | T7 | a typed number read as a decimal | `tof_bin` after `80`: a whole number |
| M7e | B7 | T7 | a change taken while the panel is not the sequence's | the model after the MAGREF row |
| M7f | B7 | T7 | no drawing asked for after a change | one drawing after `qbin` `0.016` |
| M8a | B8 | T8 | the factors not filled after the reduction | `1, 0.5, 0.25` after `calc_refl()` |
| M8b | B8 | T8 | the factors left standing after a change | empty after `qbin` `0.016` |
| M8c | B8 | T8 | a factor shown in full | `0.1235` |
| M9a | B9 | T9 | the leg reads the panel through the program's own module | the stand-in window with another text |
| M9b | B9 | T9 | step 3 does not compare with the direct call | the stand-in reduction that ignores `dqbin` |
| M9c | B9 | T9 | step 4 does not compare the types | the panel that writes a decimal |

## 8. Acceptance criteria

1. `pixi run gate` green on the facility, the leg `ground-truth-window-settings` among its legs; `magref`
   green with `BASELINE_TREE` what it was.
2. Step 0's counts in the ledger, and no stop of it open.
3. T1 to T9 green; each mutation of section 7 red once, recorded in the mutation ledger.
4. `git diff ce332c1 -- quicknxs/liqref/model.py` shows the three members after `move_position` and the one
   expression in `curve`; `git diff ce332c1 -- gate/table_truth.py` shows the scope's two places and no
   other, and K7's leg is 45 identical; `quicknxs/liqref/sequence.py`, `bands.py`, `quicknxs/qreduce.py`,
   `gate/window_truth.py`, `gate/bands_truth.py`, `gate/legs/magref.py`, the two interface modules, the
   `.ui` files and every existing test file are not in the diff.
5. Nothing of the reference in the diff or in the request: the campaign's leak leg, and the request's text
   read once for a path, an experiment, a run or a setting's value.
6. G1 in the request.

## 9. Decisions

Each is this seat's, made for this work order, and is named in the draft request for the human.

- **D-1. The wavelength limits are one pair for the sequence in the panel, and by angle in what is kept.**
  R4 names them for the sequence, and by hand one pair was given for every angle; the library reads them by
  angle, and 12 of the reference's 45 sequences hold pairs that differ. The panel says `by angle` there and
  changes nothing until a pair is typed. Two columns more in K7's table would set them by angle; that is one
  step more, on top of this.
- **D-2. One widget for one value.** The wavelength limits are one field, `3 to 8`, and empty for "left to
  the library": no state of the panel differs from the model's between two keystrokes.
- **D-3. The normalization's limit stands beside its switch.** R4 names normalization; its one parameter,
  `Qnorm`, decides where the mean is taken, and a switch whose parameter cannot be seen is half a setting.
- **D-4. The factors the library used are shown, read only,** with four significant digits; K7's table
  holds what was given. K7's D-1 left this to K8.
- **D-5. A bin that would make more than 50000 points of Q or time bins of an angle is refused.** The
  reference's largest are 626 and 5000. The number is this seat's.
- **D-6. The dock is the user's to show: an entry of the "Reduction" menu, hidden at the start,** as K18's
  staged panel is. The window's saved state keeps the user's choice. Showing it by itself when a sequence is
  opened is one line, if the scientists ask for it.
- **D-7. The library's own names for its choices** (`detector_angle`, `sample_angle`, `rectangular`,
  `gaussian`), as K7's table shows the methods.
- **D-8. A setting the file does not hold is shown with the library's default,** read from the library, and
  is written only when the user changes it.
- **D-9. The leg changes every setting it can put back, on every row, and holds the window to the library
  called directly;** the wavelength limits only where one pair is held. From "left to the library" to a
  pair, and from pairs by angle, are tests and G1. **The normalization's switch is clicked on and off there
  and reduced with in the tests and in G1** (amended at the build): whether a sequence can be normalized is
  a matter of its data (V4).
- **D-10. A result whose normalization found no point says so.** The library gives a curve that is not a
  number and no error (V4).
- **D-11. K7's leg's harness is made a function and used, not written a third time.** K7's was K9's written
  again, and its review said so; K8's leg would have been the third copy.

## Clause, test, mutation (the table the gate audits)

| Clause | Tests | Mutations |
|---|---|---|
| B1 | T1 | M1a, M1b, M1c, M1d, M1e, M1f, M1g |
| B2 | T2 | M2a, M2b, M2c, M2d, M2e, M2f, M2g, M2h, M2i, M2j |
| B3 | T3 | M3a, M3b, M3c |
| B4 | T4 | M4a, M4b, M4c, M4d, M4e, M4f, M4g, M4h, M4i |
| B5 | T5 | M5a, M5b, M5c, M5d |
| B6 | T6 | M6a, M6b, M6c, M6d, M6e, M6f, M6g, M6h |
| B7 | T7 | M7a, M7b, M7c, M7d, M7e, M7f |
| B8 | T8 | M8a, M8b, M8c |
| B9 | T9 | M9a, M9b, M9c |

## Revision history

- **Draft notes — 2026-12-09 (A-142):** the row, R4's list against the library's settings, seven first
  questions.
- **Staged — 2026-12-09 (A-145):** written against K7's build at `bb0c0fb`, before its pass. The library's
  reading of each setting was read and, where this seat can, run (V1 to V7); the reference's forms were
  counted (V8); the base's tests were searched for what they hold of the places K8 changes (V9); the
  widgets' calls were run (V10, V11); the rules of B1 to B3 were run as a reference implementation with
  every value of the text (V13).
- **Sealed and dispatched — 2026-12-10 (A-148), attempt 1 of 3:** read again at `ce332c1`, the tip K7
  passed with (I-47, draft #38). What the seal settled: since `bb0c0fb` nothing of `quicknxs/` changed but
  the text of one sentence; the reference implementation holds on the tree of `ce332c1`; V9's search gives
  the same there. **Three values added, from the review of K7:** its own wrong builds found seven places
  where K7's code did what its plan said and no value of the plan held it. Read against that, this text had
  a value for a combo box and a line edit that are not taken and none for a checkbox or a number's field
  (B6's fourth row now); "said twice" in one row of B7 for nine members (now a sentence for every row, and
  three rows in full, one for each kind of widget); `factors`' tooltip in no test (T8 now). **And the leg
  shares K7's harness instead of copying it** (the scope's item 5, V14, D-11), after that review's design
  advisory. Three wordings tightened before the seal: a change asked while the panel is not the sequence's
  leaves it blank; the normalization's sentence reads the recipe's own `Normalize`; twelve names.
- **Amended at the build — 2026-12-10 (A-149), not an attempt:** on the Developer's stop at step 0. **Where
  the dispatched text fell short:** the leg turned normalization on for every row and reduced, on the
  premise that the changed recipe reduces everywhere. This seat cannot run a reduction, so the premise went
  into step 0, which is what a step 0 is for; it did not hold. The cause was read and run after the stop
  (V4): the mean that normalization divides by can be below 0, the errors then are below 0, and the
  library's last figure refuses them. **What changes:** the leg clicks the switch on and off and holds the
  model to it both ways, and reduces with normalization as the row holds it; step 0's two counts are run
  once more with that change; G1 says what it does where normalization fails on its set; "does not claim"
  and the failure matrix name the case. Nothing of B1 to B8 changes. **Type domain of the changed step:**
  a row with normalization off and one with it on (the click gives the other truth value, and back).
- **After the pass — 2026-12-10 (A-152), not an attempt:** found by this seat at its checks of the delivery.
  **Where the text fell short:** G1's list of the settings made by hand named normalization and left out its
  limit. This seat took the list from the reference's first document, whose table shows some of the settings
  that differ; the reference's full table holds the limit too, and by hand it is not the value the opened
  file holds. G1 was run as the list says, by the Developer and by the Integrator: normalization was clicked
  on at the file's limit, the first angle had no point at or below it, and the request says that the
  reduction fails with normalization on. That sentence is about a limit no reduction made by hand had.
  **What changes:** the list reads "normalization and its limit", the limit typed first; G1 is run once
  more with it (a script of the ledger; the built tip stands), and the request's paragraph on G1 says what
  that run gave. Nothing of B1 to B9, of the tests or of the wrong builds changes. **What the miss teaches
  this seat:** a list of values for a run on the facility is taken from the reference's full record, and
  the count of what the record holds is set beside the count of what the list names.
