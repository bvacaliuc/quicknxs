# Plan: `liqref-failures-said` — a LIQREF angle that fails is left out, named with its reason, and the other angles reduce; a setting the library does not know is not given to it; no dialog

**Campaign:** `liqref` · **Leaf:** `liqref-failures-said` (K12; refs `triage/liqref-failures-said`, `feature/liqref-failures-said`, `qa/liqref-failures-said`) ·
**Status:** dispatched 2026-12-10, attempt 1 of 3. Written and sealed against K8's passing tip `6419601`.
Its rules were run before it was written (a reference implementation with every value below; the same
rules written into a scratch copy of the base, whose whole suite was then run). **Amended at the build
2026-12-10 on the Developer's stop at step 0 (not an attempt):** where a recipe's settings hold `RBnum`, a
run that is left out is None there too (B2), and the leg writes a run in both places (B8, V15).
**Base:** `feature/liqref-settings-panel` at `6419601` (K8's passing tip; it holds K7's line, K9's, K11's, K10's, K20's, K25's and K24's) ·
**PR:** draft; stacked on K8's request; only the human merges ·
**Requirement:** R9 · **Review domains:** ui, test (block) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files, and existing ones in the places named.

1. `quicknxs/liqref/failures.py` (new): what is left out of a reduction and why, the reduction of what
   reduces, and the sentences (B1 to B4). No Qt, no library, no numpy, no pyplot at import.
2. `quicknxs/liqref/adapter.py` (K2's): **one new function, `unknown_settings`, as new lines directly before
   `raw_file`** (B5). No other line changes; `reduce_recipe` does what it did.
3. `quicknxs/liqref/model.py`: `Model.__init__` (one attribute more), `Model.result`, `Model.curve`, and two
   new members, `left_out` and `dropped`, **as new lines directly after `factors_used`** (B6). No other
   function.
4. `quicknxs/liqref/settings_panel.py` (K8's): where the two combo boxes get their entries (B7). Nothing else
   of the panel.
5. `gate/failures_truth.py` (new) and `gate/legs/ground_truth_window_failures.py` (new): the leg (B8). They
   use `gate/table_truth.py`'s `window_row` and `gate/program_truth.py`'s `write_block`, and change no
   existing file of `gate/`. A result is written by `write_block` and not by K7's `_write` (V14).
6. `tests/liqref_failures_said_test.py` (new). **In `tests/liqref_settings_panel_test.py` (K8's), two
   assertions and no other line:** the two that hold the words of K8's sentence for a first angle that is
   not a number (in `test_the_models_doors` and in `test_the_factors_the_library_used`); D-7 replaces those
   words, and B6 gives the new text for K8's own stand-in.

**Out.**

- **`quicknxs/main_gui.py`: not changed.** The window says a result's sentence where it draws it
  (`plot_refl`), and K12 changes what the model gives it. If a clause below cannot be built without the
  window's file, stop and say so in the logbook.
- `quicknxs/liqref/sequence.py`, `bands.py`, `settings.py`, `reduced_file.py`, `files.py`, `direct_beam.py`,
  `quicknxs/results.py`, `quicknxs/qreduce.py`, the library's copy, `pixi.lock`, the workflows, the other
  legs and their modules. `gate/legs/magref.py`: K12 records no baseline and does not change
  `BASELINE_TREE`.
- Marks in K7's table or K8's panel for an angle that is left out; saving; a run before 2024 (R16).
- **Every other existing test file: not changed.** The base's own tests were run against these rules
  (section 2, V12): two assertions change, the two named above. If another test goes red, stop and say so in
  the logbook.

**MAGREF is not changed.** Nothing of a dataset that is not LIQREF's passes through the model. One thing of
the window's start changes, for MAGREF too, and it is less than before: the window no longer loads the
library's copy when it is made (B7).

## 1. Request and symptom

The charter's row K12: "R9. Group B. The four failure cases in the window." Done: "each of the four cases is
a test: the run and the reason are named, no dialog stops everything, the other angles reduce; gate green;
draft request".

R9's four cases: a setting the library does not know; a background written as one band the old way; a
geometry the library refuses; a library error on one angle of several.

**Before K12:** a reduction that fails is kept by the model as one error for the whole sequence. Every
angle's result is empty and says the same sentence, `the reduction of the sequence failed: ...`. So where
one angle of four cannot be reduced, the user sees no curve at all. A setting the library does not know
makes K2's adapter refuse the whole recipe by that setting's name. A background written as one band is
reduced by the library, and where the band lies on one side of the peak the curve it gives is the signal
with itself subtracted (V5). No dialog opens in any of these: the sentences go out at INFO.

**After K12:** an angle the library fails on is left out; the others are reduced again without it and are
drawn. Looking at the run left out, the window says the run, its position and the library's reason; looking
at another, it says which position is left out and why. A setting the library does not know is not given to
it, and every drawing says so; the sequence keeps it. A background the library cannot take, or would take
wrongly, leaves its angle out before the library is called, with a reason that says what the band and the
peak are. Where every angle fails, the sentence names each run with its reason. Under normalization, a
failure that names no run is looked at once more, and where the cause is the first angle's mean, the
sentence says so.

## 2. Verified facts (read on 2026-12-10 at `6419601`; run where a run is named)

- **V1. The library's loop.** Its `reduce` goes over the runs by index. A run that is None is noted and
  passed over. Every other run is reduced by one call (`_reduce_single_run`), and an error there ends the
  whole reduction: nothing of the angles already reduced is returned. The class's construction, before the
  loop, checks the lengths of the lists against the count of runs (None included) and touches no run's file.
  After the loop the arrays are joined (with no angle: an error) and one last figure is always drawn.
- **V2. What a gap does.** Scaling between angles is found against the last angle that reduced, whatever
  positions lie between. Normalization acts where the run's index is 0, on the angle's last arrays: it
  divides `r` and `dr` by the mean of `r` where `q <= Qnorm`. With position 1 passed over, nothing is
  normalized, and nothing says so.
- **V3. K2's error.** `LiqrefError(message, run=None)`: its text is `run <run>: <message>` where a run is
  given; `.message` and `.run` hold the two. An error the library raises while a run is reduced carries
  that run and the message `<the library's error type>: <its text>`. A refusal before the library is called
  carries no run. B8 of K2's contract: "Nothing is retried, no angle is left out, no setting is dropped."
  That contract stands: K12 does all three in the model, around the adapter.
- **V4. An unknown setting today.** `_configure` refuses, in the settings' order: a path property (its own
  words), an owned setting with another value, then a name that is no attribute of a new configuration:
  `<name> is not a setting of the library's configuration`. K4's reader does not look at the names: an
  unknown one arrives at the reduction.
- **V5. A background of one band, run** (`scripts/analyst-k12-one-band-background.py` in the ledger: the
  library's own `_background_roi_sorter` and `background_subtract`, as they stand in the copy, on a made-up
  image). The library puts the peak's two ends where the two zeros are and sorts the four. With a peak of six
  rows on a sloped background:

  | The background | The four bounds the sorter gives | Left in the peak's rows |
  |---|---|---|
  | two bands, one each side of the peak | as given | the peak (100 %) |
  | one band below the peak, two zeros | the band, then the peak's own rows | 0 |
  | one band above the peak, two zeros | the peak's own rows, then the band | 0 |
  | one band that reaches beyond the peak on both sides, two zeros | from the band's start to the peak's first row; from the peak's last row to the band's end | 95 % |
  | one band that starts inside the peak, two zeros | two bands, one of them inside the peak | 10 % |
  | one, three or four zeros | none | the library fails: `TypeError: 'NoneType' object is not subscriptable` |

  So a band on one side of the peak makes the library fit its line through the signal's own mean, and the
  subtraction takes the signal away. A band that reaches beyond the peak on both sides is the form the
  library means ("assume adjacent to ROI"): it gives two bands beside the peak. (The 5 % it loses on this
  made-up peak is the library's: it counts the peak's first and last row among the background.)
- **V6. K9 reads the form and K7 can write it.** `bands.read` takes a background of four whole pixels with
  no zero or two; `bands.bounds` gives the sorter's four; the sentence of a run's bands shows them. K9's
  mouse never gives a bound of 0; K7's table takes a typed 0. No sentence says that a band is the peak's own.
- **V7. Where a result's sentence is said.** `plot_refl`: `if self.refl.said: self._say_liqref(self.refl.said)`,
  at INFO: the status bar and the log, no dialog (F17: a warning would open one). `calc_refl`'s LIQREF
  branch makes `self.refl` from `Model.curve(run)`. Run in the window with these rules (V12): nothing of
  `main_gui.py` needs to change.
- **V8. The model's sentences today** (`Model.curve`): `%r is not a run number`; `no sequence is open in the
  model for LIQREF run %s`; `run %s is not in the model's sequence`; `the reduction of the sequence failed:
  %s: %s` (the error's type and text); `the reduction gave no curve for run %s`; and K8's, on a result with
  points: `normalization found no point at or below the normalization limit: the first angle's curve is not
  a number`.
- **V9. K8's sentence infers.** It is said where `Normalize` is the truth value `True`, the angle is
  position 1's and no `R` is finite. K8's own stand-in for it holds a point at `Q` 0.01 under a limit of
  0.012: a point at or below the limit, and the sentence says none was found. The numbers that decide are
  both in the model's hands: the limit and the angle's lowest `Q`.
- **V10. The window's start.** Since K8 the window loads the library's copy when it is made (the review of
  K8): the panel reads its two choice lists in its `__init__`. Run at `6419601` with the lists read at the
  first fill instead: a new window holds no module of the library, both combo boxes are empty until a
  sequence fills the panel, and K8's tests pass as they are.
- **V11. The reference, as counts.** Its 45 rows: 10 hold one run, 35 hold two to five. Scaling between
  angles is on in 20. Every background of its 116 angles is two bands with no zero; 113 lie one band each
  side of the peak. Subtraction is on at every angle. The reference keeps, apart from the rows, a record of
  45 sequences the library refuses, each with the same error; the set `liqref-refused-geometry` is one of
  them (two runs).
- **V12. The base's tests against these rules** (the rules written into a scratch copy of `6419601`;
  `scripts/analyst-k12-plan-values.py --prototype` and `scripts/analyst-k12-window-probe.py` in the ledger).
  The whole suite was run on the base and on the copy: the copy fails what the base fails at this seat, and
  two tests more, each at one assertion, K8's sentence (scope item 6). What K20's test holds of a failed reduction still holds: one
  call for a failure of no run, the same error object raised again, an interrupt not kept, `reductions`
  counted as before. K11's test reads the model's `_kept` as part of a state it compares: the model keeps
  what it kept, and K12's outcome beside it.
- **V13. Not run at this seat.** This seat cannot reduce. What the library does with a run whose file is
  missing, whether its error carries that run, whether the rows reduce with a position's run None and to
  what, and what the refused set does: step 0. One standing test bears on the first: K2's T10 holds, for
  the first run of a made-up recipe in an empty raw directory, that the adapter's error names that run and
  that its cause is the library's `FileNotFoundError`.

- **V14. K7's writer of a curve takes a sentence for "no points".** `table_truth._write` gives back "the
  window's result has no points" for any result whose `said` is not None, and writes nothing. That was true
  of every result before K8. K12's results of an angle that has a curve say something whenever another is
  left out or a setting is dropped, so K12's leg decides by the points (`len(result.Q)`) and writes with
  `program_truth.write_block`. The legs that stand meet no such result on the reference's rows.
- **V15. A recipe's settings may hold the runs as well** (found by the Developer at step 0). K2's adapter
  takes `RBnum` in a recipe's settings only where it equals the recipe's runs, and refuses the recipe
  otherwise, before the library is called and with no run: `the recipe's settings give RBnum another value
  than the adapter sets (it is the recipe's own runs)`. K4's reader leaves the seven names the adapter sets
  out of an opened file's settings, so a sequence a user opens holds none. The gate's recipes hold it: K1's
  `recipe_of` keeps the reference's, and K7's harness gives that recipe to the window's model. Every leg
  reduces such recipes on every row, the two equal.

## Step 0 — before building, on the facility

Five premises cannot be run at this seat. The Developer runs them first and writes the counts to
`plans/liqref-failures-said-step0.md` in the ledger (counts and the library's words; no path, experiment,
run or value). For a row of `n` runs, **`k` is `number % n + 1`**, `number` the manifest row's number from 1.

**(a) A run without a file fails as that run.** For each of the 45 rows, the row's recipe with position
`k`'s run made 1, shown first to have no file in the row's raw directory: K2's `reduce_recipe` raises
`LiqrefError` whose `run` is 1. **Expected: 45 of 45.** Also written: the library's error type, in words,
with the count of rows for each type, and the longest such call in whole seconds. The premise would pass
wrongly on a recipe that fails for another reason: the script asserts that the same recipe with the row's
own run reduces.

**(b) The other angles reduce without it.** For each of the 35 rows of more than one run, the recipe with
position `k`'s run None: `reduce_recipe` gives a result (**35 of 35**), twice to the same bytes for every
angle, each curve written as K1's leg writes one (**35 of 35**). Each angle at a position before `k`, and
every other angle where the row's `AutoScale` is not true, is identical to the reference by K1's comparison
(**every such angle**; the count is written). For the record: of the angles after `k` in rows that scale,
the count that differ from the reference.

**(c) An unknown setting is refused by name.** The row's recipe with `made_up_setting` 1 added:
`LiqrefError`, no run, the text `made_up_setting is not a setting of the library's configuration`.
**Expected: 45 of 45.**

**(d) One band.** Position `k`'s background made its two smallest numbers and two zeros (where those two
reach beyond the peak on both sides: its two largest), shown first not to reach beyond the peak on both
sides. `reduce_recipe`, as the library reduces it: the rows that reduce; among them, the rows where the
mean of that angle's `R` is, in absolute value, below a tenth of the reference's mean for the angle, and the
rows where the angle holds a value below 0. **For the record** (it is the ground of D-4; no count is
expected). Then the background made its smallest and its largest number and two zeros, where that reaches
beyond the peak on both sides: the rows that reduce (**every such row**), and the rows where that ratio of
means lies between 0.8 and 1.2.

**(e) The refused set.** The stored file of the set `liqref-refused-geometry`, at the place where the
reference's recipes name stored files (the script of the ledger holds it): whether K4's reader opens it;
`reduce_recipe` of the opened recipe: the error's type and words, and whether it carries a run of the
sequence; with that position's run None: whether the other run reduces. **Expected: it opens, and the
error carries a run.**

**Stop** where (a) is below 45, (b) is below 35 on either count or an angle that should be identical is
not, (c) is below 45, the second part of (d) does not reduce on a row, or (e) does not open or carries no
run. Write the counts and what the rows that differ have in common. The rules below rest on (a) and (b);
this seat amends the plan.

**Amended at the build.** The first run stopped: (a) 0 of 45 and (b) 0 of 35. The premises were not what
failed. The gate's recipes hold `RBnum` in their settings (V15), the script changed the runs alone, as this
text told it to, and K2's adapter refused each recipe in its own words. On the same rows made as K4's
reader makes a recipe, without the names the adapter sets, the record gives:

- (a) 45 of 45: K2's error carries run 1, its cause the library's `FileNotFoundError`; the longest call 2 s.
- (b) 35 of 35 reduce, and twice to the same bytes. The 52 angles held to the reference are identical. Of
  the 19 angles after `k` in rows that scale, 18 differ from the reference: scaling goes across the gap.
- (c) 45 of 45.
- (d) One band beside the peak: the library reduces all 45 rows; on 39 the angle's mean is below a tenth of
  the reference's, and on all 45 the angle holds a value below 0. One band around the peak: 42 rows, all
  reduce; on 39 the ratio of means lies between 0.8 and 1.2.
- (e) The refused set's stored file opens, and the library's error carries a run. With that run None the
  other run fails the same way: in G1 both angles fail, and the sentence is the one of every angle failing.

B2 and B8 are amended to a recipe whose settings hold the runs. Step 0 is not run again: a recipe whose
`RBnum` equals its runs is reduced by every leg on every row, and the adapter sets the library's `RBnum`
itself from the runs, whatever the settings held.

## 3. Design — behaviours

Two made-up sequences are used. Neither is in the reference; the pixel numbers lie where no row of the
reference holds a peak or a background.

`F`, runs `[7, 8, 9]`, for B1 to B6:

```
DBname ["a.txt", "b.txt", "c.txt"]   useCalcTheta False   Normalize False   Qnorm 0.012   AutoScale False
dqbin 0.024   qmin 0.002   qmax 0.4   DetResFn "gaussian"   DetSigma 0.7   tof_bin 40
RB_Ymin [40, 41, 42]   RB_Ymax [46, 47, 48]   useBS [1, 1, 1]
BkgROI [[20, 30, 55, 65], [21, 31, 56, 66], [22, 32, 57, 67]]
```

`P`, K8's (runs `[7, 8, 9]`; `AutoScale` true; no bands), with K8's window fixture and stand-ins, for the
window (B6's last table) and for K8's own two assertions.

**The stand-in reduction of the tests** gives, for each run that is not None, an angle at its position `p`
with `Q` `[0.01p, 0.012p]` and `R` `[1/p, 0.5/p]`; it counts its calls and keeps each recipe it was given.
Told to fail a run, it raises `LiqrefError("ValueError: made up: the library refused run <run>", run=<run>)`
while the recipe holds that run. Told `first`, position 1's `R` is that list, on `Q` `[0.01, 0.012, 0.02]`
cut to its length. Told `negative`, it raises `LiqrefError("ValueError: 'yerr' must not contain negative
values")` while the recipe's `Normalize` is `True`, as the library does at its last figure. Told to fail
every call, it raises `LiqrefError("made up: the library refused, call <n>")`, `n` the call's number. And
before anything else it refuses, as K2's adapter does, a recipe whose settings hold `RBnum` that is not a
list or a tuple equal to its runs: `LiqrefError("the recipe's settings give RBnum another value than the
adapter sets (it is the recipe's own runs)")`, with no run.

### B1 — a background that is not given to the library

`failures.background_refusal(settings, position)` gives None, or the reason why that position is left out.
In this order:

1. The entry of `BkgROI` at the position is a list or a tuple of four numbers (K7's `sequence.number`: a
   truth value is none). Anything else: None. The library says what it says of it.
2. Subtraction is on at the position: K9's `bands.read(settings, position).subtract` is `True`. Otherwise
   None.
3. One, three or four of the four are 0: the reason of the zeros.
4. Two are 0: the peak is the entries of `RB_Ymin` and `RB_Ymax` at the position, two numbers, the first
   below the second (otherwise None). The other two numbers, sorted, are the band. Where the band's first is
   not below the peak's first, or its second not above the peak's second: the reason of the band.
5. No zero: None.

**Values**, for position 1 of `F` (peak 40 to 46) with its background made:

| Background | Given |
|---|---|
| `[20, 30, 55, 65]`; `[20, 65, 0, 0]`; `[0, 0, 20, 65]`; `[39, 47, 0, 0]` | None, each |
| `[20, 30, 0, 0]` | `its background is one band, 20 to 30, that does not reach beyond the peak (40 to 46) on both sides: the library would take pixels of the peak as background` |
| `[55, 65, 0, 0]`; `[40, 65, 0, 0]`; `[20, 46, 0, 0]`; `[42, 44, 0, 0]`; `[20.0, 30.5, 0, 0]` | the same sentence with `55 to 65`; `40 to 65`; `20 to 46`; `42 to 44`; `20.0 to 30.5` |
| `[0, 30, 55, 65]` | `its background holds 1 zero, and the library takes a background with no zero or with two` |
| `[0, 0, 0, 65]`; `[0, 0, 0, 0]` | `its background holds 3 zeros, and the library takes a background with no zero or with two`; the same with `4 zeros` |
| `[20, 30, 55]`; `"x"`; `[20, 30, 0, True]` | None, each |
| `[20, 30, 0, 0]` with `useBS` `[0, 1, 1]`; with `RB_Ymin` `["x", 41, 42]`; `BkgROI` `[]` | None, each |
| `[20, 30, 0, 0]` with `useBS` not held | the sentence of `20 to 30` (the library then subtracts) |

Position 3 of `F` with `[22, 32, 0, 0]`: the sentence with `22 to 32` and `(42 to 48)`.

A number is written by K7's `sequence.text`. The settings given are not changed.

### B2 — the reduction of what reduces

`failures.reduce_what_reduces(reduce, recipe, unknown=(), limit=None)` gives an
`Outcome(result, error, left, dropped, cause)`; `Left(position, run, reason)`. `reduce` is a function of a
recipe, K2's `reduce_recipe` or a stand-in. In this order:

1. A deep copy of the recipe is worked on. The recipe given is what it was afterwards, in every row of the
   table below.
2. Each name of `unknown` that the copy's settings hold is taken out of them. `dropped` is those names, in
   `unknown`'s order.
3. For each position that holds a run, in the positions' order: where B1 gives a reason, the position is
   left out, `Left(position, run, reason)`, and its run is None in the copy. **None in the copy means two
   places:** the copy's runs, and its settings' `RBnum` where they hold it as a list or a tuple with an
   entry at that position (the entry made None, a tuple made a list). An `RBnum` of another shape is left as
   it is.
4. Where step 3 left out at least one position and the copy holds no run: `reduce` is not called, and the
   error is `LiqrefError("no angle is left to reduce")`.
5. Otherwise `reduce` is called with a deep copy of the copy. A result ends it. An `Exception` (an interrupt
   or an exit passes through): where it is K2's error and carries a run, **exactly one** position of the copy
   holds that run, and the copy holds **more than one** run, that position is left out,
   `Left(position, run, error.message)`, its run is None in the copy (the two places of step 3), and
   `reduce` is called again.
   Otherwise the error ends it, kept as it is (the same object).
6. B3.
7. `left` is in the positions' order; `result` is the last call's, or None with an `error`.

So `reduce` is called at most once for each run the recipe holds, and once more in B3.

**Values**, on `F`:

| The stand-in, and the recipe | Calls, and what each was given | Outcome |
|---|---|---|
| nothing fails | 1: runs `[7, 8, 9]`, the recipe's settings | angles 1, 2, 3; no error; `left` `()`; `dropped` `()`; `cause` None |
| run 8 fails | 2: `[7, 8, 9]`, then `[7, None, 9]`, the settings what they were | angles 1 and 3; `left` `(Left(2, 8, "ValueError: made up: the library refused run 8"),)` |
| runs 7 and 9 fail | 3: `[7, 8, 9]`, `[None, 8, 9]`, `[None, 8, None]` | angle 2; `left` positions 1 and 3 |
| every run fails | 3 | no result; the error is run 9's (`error.run` 9); `left` positions 1 and 2 |
| run 7 fails; the recipe's runs `[7]` | 1 | no result; the error (run 7); `left` `()` |
| it raises `LiqrefError("made up: the library refused")` (no run); or `RuntimeError("made up: another failure")` | 1 | the error is that object; `left` `()` |
| it raises K2's error with run 5 | 1 | the error; `left` `()` |
| run 7 fails; runs `[7, 8, 7]` | 1 | the error (run 7); `left` `()`: which position failed is not known |
| run 9 fails; runs `[7, None, 9]` | 2 | angle 1; `left` position 3 |
| it raises `KeyboardInterrupt` | 1 | the interrupt passes through |
| nothing fails; the settings hold `made_up_setting` 1 and `another` `[2]`; `unknown` `("made_up_setting", "another", "not_held")` | 1: the settings equal `F`'s | `dropped` `("made_up_setting", "another")`; the recipe given still holds both |
| nothing fails; position 2's background `[21, 31, 0, 0]` | 1: runs `[7, None, 9]`; the settings still hold `[21, 31, 0, 0]` | angles 1 and 3; `left` `(Left(2, 8, "its background is one band, 21 to 31, that does not reach beyond the peak (41 to 47) on both sides: the library would take pixels of the peak as background"),)` |
| nothing fails; backgrounds `[20, 30, 0, 0]`, `[21, 31, 0, 0]`, `[0, 32, 57, 67]` | 0 | no result; the error's text `no angle is left to reduce`; `left` positions 1, 2, 3 |
| run 7 fails; position 3's background `[22, 32, 0, 0]` | 2: `[7, 8, None]`, `[None, 8, None]` | angle 2; `left` positions 1 then 3: the positions' order, not the order found |
| run 8 fails; the settings hold `RBnum` `[7, 8, 9]` | 2: the second with runs `[7, None, 9]` and `RBnum` `[7, None, 9]` | angles 1 and 3; `left` position 2; the recipe given still holds `RBnum` `[7, 8, 9]` |
| the same with `RBnum` `(7, 8, 9)` | 2: the second's `RBnum` the list `[7, None, 9]` | angles 1 and 3 |
| nothing fails; `RBnum` `[7, 8, 9]`; position 2's background `[21, 31, 0, 0]` | 1: runs `[7, None, 9]`, `RBnum` `[7, None, 9]` | angles 1 and 3; `left` position 2 |
| run 8 fails; `RBnum` `[7]` | 1 | no result; the stand-in's refusal of the recipe as it was given (no run); `left` `()` |
| run 9 fails; position 1's background `[20, 30, 0, 0]`; `made_up_setting` 1, named in `unknown` | 2: `[None, 8, 9]`, `[None, 8, None]` | angle 2; `left` positions 1 and 3; `dropped` `("made_up_setting",)` |

### B3 — the cause of a failure under normalization

After step 5 of B2, where all of these hold: there is an error; it is not K2's error with a run; the copy's
`Normalize` is the truth value `True`; the copy's first run is not None; `limit` is a number (K7's
`sequence.number`). Then `reduce` is called once more, with a deep copy of the copy whose `Normalize` is
`False`. An `Exception` there: no cause. From its result, the angle at position 1 (none: no cause): the `R`
at the points whose `Q` is at or below `limit`. No such point: no cause. Their mean (the sum of the floats
by their count) not above 0: `cause` is `(limit, mean)`. The error stays the first one.

**Values**, on `F` with `Normalize` `True` and `limit` 0.012 unless said:

| The stand-in | Calls | `cause` |
|---|---|---|
| `negative`, `first` `[-2.0, -1.0, 4.0]` | 2: the first with `Normalize` `True`, the second with `False` | `(0.012, -1.5)` |
| `negative`, `first` `[-1.0, 1.0, 4.0]` | 2 | `(0.012, 0.0)` |
| `negative`, `first` `[2.0, 1.0, 4.0]` | 2 | None |
| `negative`, `first` `[-2.0, -1.0, 4.0]`, `limit` 0.005 | 2 | None (no point at or below the limit) |
| it fails every call | 2 | None; the error's text is `made up: the library refused, call 1` |
| it raises K2's error without a run; `Normalize` 1 | 1 | None |
| it raises K2's error without a run; `Normalize` `False` | 1 | None |
| `negative`, `first` `[-2.0, -1.0]`, `limit` None | 1 | None |
| every run fails | 3 | None (the failure is a run's) |
| `negative`, and run 7 fails | 2: `[7, 8, 9]`, `[None, 8, 9]` | None; no result; `left` position 1 (without position 1 nothing is normalized) |

### B4 — the sentences

Four functions of `failures.py`; each gives text and changes nothing.

- `said_dropped(dropped)`: None for none; one: `the setting <name> is not a setting of this library and was
  not given to it`; more: `the settings <a>, <b> and <c> are not settings of this library and were not given
  to it` (commas between all but the last two, ` and ` between those).
- `said_failed(outcome)`, for an outcome with an error. Its parts, joined by `; `: (1) `the reduction of the
  sequence failed: <the error's type>: <the error's text>`, or, with a `cause`, `the reduction of the
  sequence failed: with normalization on, the mean of the first angle at and below the normalization limit
  <limit> is <mean>, not above 0, and normalization divides by it (the library's message: <type>: <text>)`,
  the limit by `sequence.text`, the mean by `%.4g`; (2) where `left` holds any: `left out before it: ` and,
  joined by `; `, `position <p> (run <run>): <reason>` for each; (3) `said_dropped`, where it gives one.
- `said_left_out(outcome, position, count)`, for the run of a position that is left out while others have
  curves: `run <run> (position <p> of <count>) is left out of the reduction: <reason>`, and `said_dropped`
  after `; ` where it gives one.
- `said_reduced(outcome, settings, not_a_number=None)`, for an angle that has a curve; None where no part
  applies. Its parts, joined by `; `: (1) with `not_a_number` `(limit, lowest)`: `with normalization on, the
  first angle's curve is not a number: the normalization limit is <limit> and the angle's lowest Q is
  <lowest> (normalization divides by the mean of the points at and below the limit)`, the limit by
  `sequence.text`, or the words `not a number above 0` where it is None, the lowest by `%.4g`; (2) where
  `left` holds any: `left out of the reduction: ` and the positions as above; then `scaling between angles
  skips what is left out` where the settings' `AutoScale` is the truth value `True` and an angle of the
  result stands at a position after the first one left out; then `nothing is normalized, as normalization
  acts on position 1` where `Normalize` is the truth value `True` and position 1 is left out; (3)
  `said_dropped`.

**Values** (the outcomes are B2's and B3's, on `F` unless a setting is named):

| What is asked | Given |
|---|---|
| `said_dropped(("a",))` | `the setting a is not a setting of this library and was not given to it` |
| `said_dropped(("a", "b"))`; `(("a", "b", "c"))`; `(())` | `the settings a and b are not settings of this library and were not given to it`; `the settings a, b and c are not settings of this library and were not given to it`; None |
| run 8 fails: `said_left_out(outcome, 2, 3)` | `run 8 (position 2 of 3) is left out of the reduction: ValueError: made up: the library refused run 8` |
| run 8 fails: `said_reduced(outcome, F)` | `left out of the reduction: position 2 (run 8): ValueError: made up: the library refused run 8` |
| the same with `AutoScale` `True` | `left out of the reduction: position 2 (run 8): ValueError: made up: the library refused run 8; scaling between angles skips what is left out` |
| the same with `Normalize` `True` and `AutoScale` `False` | as the row of `F`: position 1 has its curve |
| run 9 fails, `AutoScale` `True` | `left out of the reduction: position 3 (run 9): ValueError: made up: the library refused run 9` (no angle after it) |
| run 7 fails, `AutoScale` `True`, `Normalize` `True` | `left out of the reduction: position 1 (run 7): ValueError: made up: the library refused run 7; scaling between angles skips what is left out; nothing is normalized, as normalization acts on position 1` |
| run 7 fails, `AutoScale` 1, `Normalize` 1 | `left out of the reduction: position 1 (run 7): ValueError: made up: the library refused run 7` |
| nothing fails, `made_up_setting` dropped | `the setting made_up_setting is not a setting of this library and was not given to it` |
| nothing fails, nothing dropped | None |
| B2's last row, `said_reduced` | `left out of the reduction: position 1 (run 7): its background is one band, 20 to 30, that does not reach beyond the peak (40 to 46) on both sides: the library would take pixels of the peak as background; position 3 (run 9): ValueError: made up: the library refused run 9; the setting made_up_setting is not a setting of this library and was not given to it` |
| B2's last row, `said_left_out(outcome, 1, 3)` | `run 7 (position 1 of 3) is left out of the reduction: its background is one band, 20 to 30, that does not reach beyond the peak (40 to 46) on both sides: the library would take pixels of the peak as background; the setting made_up_setting is not a setting of this library and was not given to it` |
| a failure of no run: `said_failed` | `the reduction of the sequence failed: LiqrefError: made up: the library refused`; with the other type: `the reduction of the sequence failed: RuntimeError: made up: another failure` |
| every run fails | `the reduction of the sequence failed: LiqrefError: run 9: ValueError: made up: the library refused run 9; left out before it: position 1 (run 7): ValueError: made up: the library refused run 7; position 2 (run 8): ValueError: made up: the library refused run 8` |
| every background refused (B2) | it starts `the reduction of the sequence failed: LiqrefError: no angle is left to reduce; left out before it: position 1 (run 7): its background is one band, 20 to 30,` and ends `position 3 (run 9): its background holds 1 zero, and the library takes a background with no zero or with two` |
| B3's first row | `the reduction of the sequence failed: with normalization on, the mean of the first angle at and below the normalization limit 0.012 is -1.5, not above 0, and normalization divides by it (the library's message: LiqrefError: ValueError: 'yerr' must not contain negative values)` |
| nothing fails, `not_a_number` `(0.012, 0.02)` | `with normalization on, the first angle's curve is not a number: the normalization limit is 0.012 and the angle's lowest Q is 0.02 (normalization divides by the mean of the points at and below the limit)` |
| nothing fails, `not_a_number` `(None, 0.0123456)` | `with normalization on, the first angle's curve is not a number: the normalization limit is not a number above 0 and the angle's lowest Q is 0.01235 (normalization divides by the mean of the points at and below the limit)` |

### B5 — what the library does not know

`adapter.unknown_settings(settings)` gives the names of the settings that are no attribute of a new
configuration of the library's class and none of `PATH_PROPERTIES`, as a tuple in the settings' order; `()`
for None or for no settings. It asks the configuration's class alone, through K1's copy
(`lr_reduction.nr_reduction_config`), not the class that reduces: the model asks it at every reduction, a
stand-in's too.

**Values.** `F`: `()`. `F` with `made_up_setting` 1: `("made_up_setting",)`. `{"b_made_up": 1, "Qnorm":
0.01, "a_made_up": 2}`: `("b_made_up", "a_made_up")`. `{"Spath": "x"}`: `()` (a path property: the adapter
refuses it in its own words). `{"RBnum": [1]}`: `()`. None: `()`. In a new interpreter, after the call, no
module named `lr_reduction.nr_reduction_calc` is loaded. And for `made_up_setting`, `reduce_recipe` of a
recipe that holds it refuses with `made_up_setting is not a setting of the library's configuration`: the
two agree on what is unknown.

### B6 — the model

`Model.result()`, where it reduces (no result or error is kept for the recipe as it is):

1. `unknown` is `adapter.unknown_settings` of the recipe's settings. `limit` is
   `self.sequence_settings().limit` (K8's) where the recipe's `Normalize` is the truth value `True`, else
   None. An `Exception` while either is asked is the sequence's failure: an outcome with that error and
   nothing else, and `reduce` is not called.
2. Otherwise the outcome is `failures.reduce_what_reduces` of a function that adds one to `reductions` and
   then calls the reduction (the one given to the model, or `reduce_recipe`), the model's recipe, `unknown`
   and `limit`. So `reductions` counts each call as it is started, an interrupted one too.
3. The model keeps the recipe's copy with the outcome's result, or its error, as it kept them before, and
   the outcome beside. `result()` gives the result or raises the kept error, as before.
4. The model's recipe is not changed by a reduction: a name that was dropped and a run that was left out
   are still in it.

`Model.left_out()` gives the outcome's `left`, and `Model.dropped()` its `dropped`: `()` with no recipe and
while the model is `pending`. Neither reduces.

`Model.curve(run)`: its first three sentences as before (V8). Then:

- a kept error: no points, and `failures.said_failed(outcome)`;
- the run's position is left out: no points, and `failures.said_left_out(outcome, position, count)`,
  `count` the recipe's count of positions;
- the result holds no angle for the position: as before, `the reduction gave no curve for run %s`;
- otherwise the angle's curve, and as its sentence `failures.said_reduced(outcome, settings, not_a_number)`,
  where `not_a_number` is `(self.sequence_settings().limit, the lowest of the angle's Q)` under K8's own
  condition (`Normalize` is `True`, the position is 1, `R` holds a value and none is finite), else None.

`curves()`, `combined()` and `factors_used()` are not changed: they read the kept result.

**Values**, a model on `F` with B2's stand-ins:

| Asked | Given |
|---|---|
| run 8 fails: `curve(7)` | 2 points; `said` `left out of the reduction: position 2 (run 8): ValueError: made up: the library refused run 8`; `reductions` 2 |
| then `curve(8)` | no points; `run 8 (position 2 of 3) is left out of the reduction: ValueError: made up: the library refused run 8`; `reductions` still 2 |
| then `left_out()`; `dropped()`; `[c.options["number"] for c in curves()]`; `recipe.runs` | `(Left(2, 8, "ValueError: made up: the library refused run 8"),)`; `()`; `["7", "9"]`; `[7, 8, 9]` |
| then `forget()`: `left_out()`; then `curve(7)`: `reductions` | `()`; 4 |
| then `set_sequence_setting("qbin", 0.016)`: `left_out()` | `()` (pending) |
| a model with no recipe: `left_out()`, `dropped()` | `()`, `()` |
| every run fails: `curve(7).said`, `curve(8).said`, `curve(9).said`; `reductions`; `curves()` | each B4's sentence of every run failing; 3; `[]` |
| `made_up_setting` 1 in the settings: `curve(8)` | 2 points; `the setting made_up_setting is not a setting of this library and was not given to it`; `dropped()` `("made_up_setting",)`; the stand-in was given no such setting; `recipe.settings["made_up_setting"]` 1; `reductions` 1 |
| `Normalize` `True`, the stand-in `negative` with `first` `[-2.0, -1.0, 4.0]`: `curve(7).said` | B4's sentence of B3's first row; `reductions` 2 |
| `Normalize` `True`, `first` `[nan, nan]`: `curve(7).said`; `curve(8).said` | `with normalization on, the first angle's curve is not a number: the normalization limit is 0.012 and the angle's lowest Q is 0.01 (normalization divides by the mean of the points at and below the limit)`; None |
| the same with `Qnorm` 0 | the same sentence with `is not a number above 0` for the limit |
| `adapter.unknown_settings` stood in to raise `RuntimeError("made up: the library is not there")`: `curve(7).said`; `reductions` | `the reduction of the sequence failed: RuntimeError: made up: the library is not there`; 0 |
| the stand-in raises `KeyboardInterrupt`, `curve(7)` asked twice | it passes through each time; `reductions` 2; nothing kept |

K8's own two assertions (scope item 6) hold the sentence of the tenth row: K8's stand-in gives position 1
the `Q` `[0.01, 0.02]` under `P`'s limit of 0.012.

**In the window** (K8's fixture, `P`, the stand-in told to fail run 8; nothing of `main_gui.py` changes):

| Done | Found |
|---|---|
| run 7 looked at, `calc_refl()`, `plot_refl()` | the result has 2 points; said, once: `left out of the reduction: position 2 (run 8): ValueError: made up: the library refused run 8; scaling between angles skips what is left out`; the stand-in called twice; the panel's factors `1, 0.5, 0.25`; no dialog asked for |
| run 8 looked at, the same | no points; said, once: `run 8 (position 2 of 3) is left out of the reduction: ValueError: made up: the library refused run 8`; no dialog |
| run 7 looked at, `0.016` typed into the panel's Q bin, then `plot_refl()` | said: K8's sentence of the change, twice (K7's rule for a change that reduces), then the sentence of the first row; one drawing asked for |
| `P` with `made_up_setting` 1, nothing failing, run 8 looked at, `calc_refl()`, `plot_refl()` | said, once: `the setting made_up_setting is not a setting of this library and was not given to it`; the stand-in called once, and not given the setting; the model's recipe holds it |

### B7 — the panel's two lists, and the window's start

The panel's two combo boxes get their entries at the first `fill` that is given a `Settings`, and not when
the panel is made; a fill does not add them twice, and a blank fill does not take them away.

**Values.** A panel just made: `angles.count()` 0 and `resolution.count()` 0. After `fill` with K8's reading
of `P`: the entries K8's test holds (`off`, `detector_angle`, `sample_angle`; `rectangular`, `gaussian`).
After a second such fill and a blank one: three and two entries still, and nothing chosen. In a new
interpreter, the window made as the tests make it and its delayed trigger ended: no loaded module is named
`lr_reduction` or starts with `lr_reduction.`. K8's tests of the panel pass as they are.

### B8 — the leg `ground-truth-window-failures`

`ORDER = 38`: after K8's leg, before the leak leg. For every row of the manifest, the window made and its
model given the row's recipe by K7's harness (`table_truth.window_row(row, walk, "failures-row-%02d")`),
the walk given K2's `reduce_recipe` as the leg's own call, as K8's leg does. `n` is the row's count of runs,
`k` is `number % n + 1`, the made-up run is 1. A failure names the manifest row, the step and what failed,
never an experiment, a sequence or a run. **The harness's recipes hold `RBnum` (V15): where the leg writes a
run, 1 or None, it writes it in the recipe's runs and in its settings' `RBnum`, and shows first that the two
are equal.**

1. **A run the library cannot reduce.** Shown first: no file stands where the harness names run 1's
   (`path_of(1)`), and the row holds no run 1. The model is given (`set_recipe`) the row's recipe with
   position `k`'s run made 1.
   - `n` above 1: the leg's own call reduces the row's recipe with position `k`'s run None. For each other
     position, `fileOpen` of its run and `calc_refl()`: the window's result has points; `left_out()` is one
     entry, of position `k` and run 1, with a reason that is not empty; the result's sentence holds
     `position <k> (run 1): `; the curve, written by `program_truth.write_block`, is the same bytes as that
     position's angle of the leg's own call, written the same way; and where the row's `AutoScale` is not true, or the position
     is before `k`, it is the reference's by the harness's comparison. `curve(1)` has no points, and its
     sentence starts `run 1 (position <k> of <n>) is left out of the reduction: `. The model reduced twice.
   - `n` is 1: `curve(1)` has no points and its sentence starts `the reduction of the sequence failed:
     LiqrefError: run 1: `; `left_out()` is `()`; the model reduced once.
2. **One band.** The model is given the row's recipe with position `k`'s background made its two smallest
   numbers and two zeros (where those two reach beyond the peak on both sides: its two largest). Shown
   first: the band does not reach beyond the peak on both sides, and K9's reading says subtraction is on.
   - `n` above 1: for each other position, as in step 1: points; `left_out()` one entry, of position `k`
     and the row's run, its reason starting `its background is one band, `; the curve the same bytes as
     step 1's angle of the leg's own call. The model reduced once more.
   - `n` is 1: `fileOpen` of the run and `calc_refl()`: the window's result has no points and its sentence
     starts `the reduction of the sequence failed: LiqrefError: no angle is left to reduce; left out before
     it: position 1 (run `. Not reduced.
3. **A setting the library does not know.** The model is given the row's recipe with `made_up_setting` 1.
   For each position: points; `dropped()` is `("made_up_setting",)`; the result's sentence ends with B4's
   sentence of that setting; the curve is written to `angle-<position>.dat`, which the harness holds to the
   reference. The model reduced once more, and its recipe still holds the setting.
4. No dialog asked for and nothing raised in a slot (the harness holds both).

### The standing sentences these act with, and what holds for each

| Standing sentence or rule | Where it meets K12 | What holds, as a value |
|---|---|---|
| `the reduction of the sequence failed: %s: %s` (K20) | every kept error | unchanged for a failure of no run with nothing left out and nothing dropped: `the reduction of the sequence failed: LiqrefError: made up: the library refused`. K20's test finds its two texts in it, and the same error object raised |
| `the reduction gave no curve for run %s` (K20) | a position without an angle | stands for a position that is not left out; a left-out position says B4's sentence instead (B6's second row) |
| K8's sentence for a first angle that is not a number | the same condition | replaced (D-7): for K8's stand-in, B6's tenth row; K8's two assertions change |
| K7's sentence of a change, said twice where the drawing reduces | a change while an angle is left out | the change twice, then the result's sentence at the drawing (B6's window table, third row) |
| K10's sentences of the opened file's curve; K9's of the bands | not on this path | unchanged |
| `NOT_AVAILABLE` (K20) and its property test | not touched | unchanged: no sentence is added to it |

### Type domains (what each changed path acts on)

- A run: a whole number, or None. Two positions hold the same run where `==` says so.
- A background's entry: four numbers, whole or not, a truth value none; any other shape is left to the
  library.
- `Normalize`, `AutoScale`: the truth value `True` alone turns a clause or B3 on; 1 does not (K8 takes a
  truth value alone).
- An error: K2's with a run, K2's without, another `Exception`, an interrupt: a row of B2's table each.
- `limit`: a number, or None.
- A recipe's settings: without `RBnum` (a user's sequence), with it as a list or a tuple equal to the runs
  (the gate's), with it of another shape or value (refused by the adapter as it was given).

### What this work item does not claim

- Which of two positions that hold the same run failed: the failure is then the sequence's.
- A failure the library raises outside a run's reduction, other than the one B3 names: it stays the
  sequence's, with the library's message.
- That a one-band background which reaches beyond the peak on both sides is reduced rightly: it is reduced
  as the library reduces it (V5's 95 % is the library's own).
- Two bands that overlap the peak: reduced as typed.
- That the curves of the other angles are what they would be with the angle in: under scaling they are
  scaled across the gap, and the sentence says so.
- What a setting the library does not know would have done.
- A mark in the table or in the panel for an angle that is left out (D-8).
- Saving a sequence of which an angle is left out: K6's.
- A run changed in K7's table on a recipe whose settings hold `RBnum`: K7's rule changes the run and not
  `RBnum`, and the adapter then refuses the recipe in its own words. A sequence a user opens holds none
  (V15).

## 4. Files to change

| File | Change |
|---|---|
| `quicknxs/liqref/failures.py` | new: B1 to B4 |
| `quicknxs/liqref/adapter.py` | `unknown_settings`, before `raw_file` (B5) |
| `quicknxs/liqref/model.py` | `__init__`, `result`, `curve`; `left_out`, `dropped` after `factors_used` (B6) |
| `quicknxs/liqref/settings_panel.py` | the two lists at the first fill (B7) |
| `gate/failures_truth.py`, `gate/legs/ground_truth_window_failures.py` | new: B8 |
| `tests/liqref_failures_said_test.py` | new: T1 to T8 |
| `tests/liqref_settings_panel_test.py` | two assertions (D-7) |

## 5. Failure-mode matrix

| Case | Class | What happens |
|---|---|---|
| one angle's run cannot be reduced | common | left out, named with its reason; the others reduced once more and drawn |
| a file written by a newer library holds a setting this copy does not know | common | not given to the library; said at every drawing; kept in the sequence |
| a background of one band on one side of the peak | common in old files | the angle left out before the library is called; the reason says what the band is and what the peak is |
| every angle fails | edge | no curve; one sentence that names each run and its reason; at most one call for each run |
| the first angle is left out under scaling or normalization | edge | said in the sentence of the others |
| the failing run stands at two positions | edge | the sequence's failure, as before K12 |
| the recipe's settings hold the runs as well (`RBnum`) | edge | a run left out is None in both places; one that is not the runs is refused as it was given |
| a failure that names no run (the joining, the figure) | edge | the sequence's failure; under normalization, asked once more, and the cause said where it is the mean |
| the library's configuration cannot be asked | edge | the sequence's failure, kept and said; `reduce` not called |
| the call without normalization fails as well | edge | no cause; the first error stands |
| an interrupt during any call | edge | passes through; nothing kept; `reductions` counted |
| the library changes an error's words | pathological | no rule reads an error's words: the run comes from K2's seam, the cause from the curve |
| a sequence of many angles that each fail slowly | pathological | bounded: one call for each run, each a whole reduction; the sentence then names every one |
| the reduction given changes the recipe it is handed | pathological | every call is given a deep copy |

## 6. Red-Green seed

K8's window fixture and stand-ins are imported from K8's test module, not copied.

| Test | Clause | Holds |
|---|---|---|
| T1 | B1 | each row of B1's table; the settings equal a copy kept before |
| T2 | B2 | each row of B2's table: the calls' count, what each call was given, the outcome; the recipe given equal to a copy kept before |
| T3 | B3 | each row of B3's table |
| T4 | B4 | each row of B4's table, the whole text |
| T5 | B5 | B5's values; the new interpreter |
| T6 | B6 | each row of B6's first table |
| T7 | B6, B7 | each row of B6's window table; B7's values; the new interpreter |
| T8 | B8 | the leg is found, named and ordered (38: after 37, before 40); the walk of one row with a made-up recipe of three runs, the window's reduction and the leg's own call stood in (the stand-in fails run 1, as the library fails a run without a file): it holds; with a reduction for the window that fails the run of the position after `k` instead: step 1 fails, naming the row and the step; with `failures.background_refusal` stood in to give None: step 2 fails; with `adapter.unknown_settings` stood in to give `()`: step 3 fails; with a model that takes the setting out of its recipe when it reduces: step 3 fails; a made-up recipe of one run: it holds |

### On the facility

- Step 0, before building.
- The gate, with the new leg; its seconds are written. `magref` green with no baseline recorded.
- **G1, reported in the request** (no path, no experiment, no run): the set `liqref-refused-geometry`. Its
  stored file opened by "Load Extraction"; each of its runs looked at and drawn (step 0 found that both of
  its angles fail: the sentence expected is the one of every angle failing, naming both runs). Reported: for each
  position, whether it has a curve or is left out; the library's error type and words; whether the
  sentence names each run that failed; that no dialog was asked for and nothing was raised; the seconds of
  the first drawing, to the whole second.
- **G2, reported in the request:** the rows on which K8's step 0 found normalization failing at the
  library's figure (the ledger's record names them). Each opened from its stored file; normalization
  clicked on in K8's panel (for the row that failed with the limit doubled: twice the limit typed first).
  Reported: the count of rows whose sentence starts `the reduction of the sequence failed: with
  normalization on, the mean of the first angle at and below the normalization limit`; that the switch
  clicked off reduces again. No value of a mean.

## 7. Mutate-once gate

Each mutation is made once, alone, and the test named goes red.

| | Clause | Test | The wrong build | The value that shows it |
|---|---|---|---|---|
| M1a | B1 | T1 | the band's start held to the peak's first with "not above" | `[40, 65, 0, 0]`: refused |
| M1b | B1 | T1 | a band above the peak is not looked at | `[55, 65, 0, 0]`: refused |
| M1c | B1 | T1 | subtraction is not asked | `useBS` `[0, 1, 1]`: None |
| M1d | B1 | T1 | any zero refuses | `[20, 65, 0, 0]`: None |
| M1e | B1 | T1 | three zeros are not counted | `[0, 0, 0, 65]`: the sentence of 3 zeros |
| M1f | B1 | T1 | a truth value taken as a number | `[20, 30, 0, True]`: None |
| M1g | B1 | T1 | position 1's peak for every position | position 3: `(42 to 48)` |
| M2a | B2 | T2 | the recipe given is worked on | run 8 fails: the recipe equal to its copy |
| M2b | B2 | T2 | the first position is left out, whatever run failed | run 8 fails: `left` position 2 |
| M2c | B2 | T2 | the last run left is left out as well | every run fails: 3 calls, the error run 9's |
| M2d | B2 | T2 | a failure of no run is called again | 1 call |
| M2e | B2 | T2 | of two positions that hold the run, the first is left out | runs `[7, 8, 7]`: 1 call, the error |
| M2f | B2 | T2 | the unknown names stay in what is reduced | the call's settings equal `F`'s |
| M2g | B2 | T2 | `dropped` holds a name the settings do not hold | `("made_up_setting", "another")` |
| M2h | B2 | T2 | a refused background's position is given to the library | the call's runs `[7, None, 9]` |
| M2i | B2 | T2 | the library is called with no run left | every background refused: 0 calls |
| M2j | B2 | T2 | `left` in the order found | position 3's band, then run 7: positions 1, 3 |
| M2k | B2 | T2 | an interrupt is kept as an error | it passes through |
| M2l | B2 | T2 | the reason is the error's whole text | `Left(2, 8, "ValueError: made up: the library refused run 8")` |
| M2m | B2 | T2 | the settings' `RBnum` is left as it was | run 8 fails, `RBnum` `[7, 8, 9]`: angles 1 and 3 |
| M2n | B2 | T2 | an `RBnum` that is not the runs is made the runs | `RBnum` `[7]`: 1 call, the refusal |
| M3a | B3 | T3 | a mean of 0 is not a cause | `(0.012, 0.0)` |
| M3b | B3 | T3 | the mean of every point | `first` `[-2.0, -1.0, 4.0]`: `(0.012, -1.5)` |
| M3c | B3 | T3 | asked where `Normalize` is 1 | 1 call |
| M3d | B3 | T3 | asked for a run's failure | every run fails: 3 calls |
| M3e | B3 | T3 | the second call still normalizes | the second call's `Normalize` `False` |
| M3f | B3 | T3 | asked with position 1 left out | 2 calls |
| M3g | B3 | T3 | the second call's error becomes the outcome's | it fails every call: the text ends `call 1` |
| M4a | B4 | T4 | one name said in the plural | `the setting a is not a setting of this library and was not given to it` |
| M4b | B4 | T4 | three names joined by ` and ` alone | `a, b and c` |
| M4c | B4 | T4 | a failed sequence does not name what was left out | every run fails: the whole sentence |
| M4d | B4 | T4 | the mean written by `repr` | a `cause` of `(0.012, -1.4999999)`: `is -1.5,` |
| M4e | B4 | T4 | the scaling clause whenever `AutoScale` is `True` | run 9 fails: no clause |
| M4f | B4 | T4 | the normalization clause whenever `Normalize` is `True` | run 8 fails: no clause |
| M4g | B4 | T4 | the two clauses for 1 | `AutoScale` 1, `Normalize` 1: none |
| M4h | B4 | T4 | the empty text for nothing to say | None |
| M4i | B4 | T4 | a limit of None written as `None` | `is not a number above 0` |
| M4j | B4 | T4 | the lowest Q written by `repr` | `0.01235` |
| M4k | B4 | T4 | the run left out said without the count | `(position 2 of 3)` |
| M5a | B5 | T5 | a path property named | `{"Spath": "x"}`: `()` |
| M5b | B5 | T5 | the names sorted | `("b_made_up", "a_made_up")` |
| M5c | B5 | T5 | the class that reduces is loaded | the new interpreter |
| M6a | B6 | T6 | `reductions` counts a `result()` once | run 8 fails: 2 |
| M6b | B6 | T6 | `left_out()` stands while pending | after `forget()`: `()` |
| M6c | B6 | T6 | the dropped name is taken out of the model's recipe | `recipe.settings["made_up_setting"]` 1 |
| M6d | B6 | T6 | a left-out run says that the reduction gave no curve | `curve(8).said` |
| M6e | B6 | T6 | an angle with a curve says nothing of the one left out | `curve(7).said` |
| M6f | B6 | T6 | K8's words kept | the sentence with the two numbers |
| M6g | B6 | T6 | a failure to ask the library leaves `curve` | the sentence; `reductions` 0 |
| M6h | B6 | T6 | `limit` is not given | B3's sentence from the model |
| M6i | B6 | T6 | the limit of the not-a-number sentence taken from the settings' own `Qnorm` | `Qnorm` 0: `is not a number above 0` |
| M7a | B7 | T7 | the lists read when the panel is made | the new interpreter; a new panel's counts 0 |
| M7b | B7 | T7 | the lists added at every fill | three and two entries after the second fill |
| M7c | B6 | T7 | the window says a result's sentence as a warning | no dialog asked for |
| M8a | B8 | T8 | the leg holds the left-out position to `k + 1` | the walk of a made-up row holds |
| M8b | B8 | T8 | step 2 does not ask `left_out()` | `background_refusal` stood in: step 2 fails |
| M8c | B8 | T8 | step 3 does not ask `dropped()` | `unknown_settings` stood in: step 3 fails |
| M8d | B8 | T8 | step 3 does not ask the model's recipe | the model that takes the setting out: step 3 fails |

M7c is made in `main_gui.py`, which the work item does not change: it shows that the test would see a
dialog. For M4d, T4 holds one more value than B4's table: a `cause` of `(0.012, -1.4999999)` says `is -1.5,`.

## 8. Acceptance criteria

1. `pixi run gate` green on the facility, the leg `ground-truth-window-failures` among its legs, 45
   identical; `magref` green with `BASELINE_TREE` what it was; K7's and K8's legs 45 identical.
2. Step 0's counts in the ledger, and no stop of it open.
3. T1 to T8 green; each mutation of section 7 red once, recorded in the mutation ledger.
4. `git diff 6419601 -- quicknxs/liqref/adapter.py` shows one new function and no other line;
   `quicknxs/liqref/model.py` shows `__init__`, `result`, `curve` and the two members after `factors_used`;
   `tests/liqref_settings_panel_test.py` shows two assertions; `quicknxs/main_gui.py`, `sequence.py`,
   `bands.py`, `settings.py`, `results.py`, the existing files of `gate/` and every other existing test file
   are not in the diff.
5. Nothing of the reference in the diff or in the request: the campaign's leak leg, and the request's text
   read once for a path, an experiment, a run or a setting's value.
6. G1 and G2 in the request.

## 9. Decisions

- **D-1. A failed angle is left out by the model, and the rest is reduced again.** K2's adapter stays one
  call that retries nothing: the legs hold the program to it. The price is one whole reduction more for
  each angle that fails. The other way, each angle reduced as a sequence of its own, would undo the scaling
  between angles.
- **D-2. Which position failed is read from the run K2's error carries.** No rule reads an error's words.
  Where the run stands at two positions the failure is the sequence's: said, not guessed.
- **D-3. A setting the library does not know is not given to it, is said at every drawing, and stays in the
  sequence.** The review's failure matrix asks for it ("report the keys, drop them, reduce"). It stays, so
  that a file written from the sequence still holds what a newer library wrote.
- **D-4. A one-band background that does not reach beyond the peak on both sides leaves its angle out.**
  The library would reduce it, and the curve would be the signal with itself subtracted (V5, run). On the
  reference's rows, with one band beside the peak, the library reduces every row; on 39 of 45 the angle's
  mean is below a tenth of what it was, and on all 45 the angle holds a value below 0 (step 0). A curve
  that looks like a measurement and is not one is worse than no curve. The reason says the band and the
  peak, so the user can type a second band or two bounds around the peak in K7's table, or switch the
  subtraction off. **The maintainer can overrule it in the request:** the other way is to reduce as the
  library does and say so.
- **D-5. One, three or four zeros leave the angle out with the reason.** The library fails on them with a
  message that names nothing (V5).
- **D-6. Under normalization a failure that names no run is asked once more without it.** The first
  angle's mean at and below the limit is then in the model's hands, and where it is not above 0 the sentence
  says so, with the library's message after it. One more reduction, on that failure alone.
- **D-7. The sentence for a first angle that is not a number gives the limit and the angle's lowest Q.**
  K8's words inferred that no point was found (V9); the two numbers let the user see it and act.
- **D-8. Said where the result is drawn, for whichever run of the sequence is looked at; nothing is marked
  in the table or the panel.** A mark is a few lines, if the scientists ask.
- **D-9. The panel reads its two lists at the first fill.** From the review of K8: the window, MAGREF's
  too, opened by loading the library's copy. It no longer does.
- **D-10. The leg makes three of the four cases on every row; the refused geometry's real runs are G1.**
  No recipe of the reference names that set's stored file, and the gate holds no place of its own.
- **D-11. K7's harness is used a third time and not moved.** Moving it into the window's truth module
  changes three passed legs' modules; it is named in K8's request for a later item.

## Clause, test, mutation (the table the gate audits)

| Clause | Tests | Mutations |
|---|---|---|
| B1 | T1 | M1a, M1b, M1c, M1d, M1e, M1f, M1g |
| B2 | T2 | M2a, M2b, M2c, M2d, M2e, M2f, M2g, M2h, M2i, M2j, M2k, M2l, M2m, M2n |
| B3 | T3 | M3a, M3b, M3c, M3d, M3e, M3f, M3g |
| B4 | T4 | M4a, M4b, M4c, M4d, M4e, M4f, M4g, M4h, M4i, M4j, M4k |
| B5 | T5 | M5a, M5b, M5c |
| B6 | T6, T7 | M6a, M6b, M6c, M6d, M6e, M6f, M6g, M6h, M6i, M7c |
| B7 | T7 | M7a, M7b |
| B8 | T8 | M8a, M8b, M8c, M8d |

## Revision history

- **Dispatched 2026-12-10 (A-153), attempt 1 of 3.** Written against `6419601`. Before it: draft notes of nine questions (in
  this file's history). How each was settled: the other angles reduce by a second call without the failed
  run (question 1; V1, V2; step 0 holds the premise); the model holds the outcome beside what it kept
  (2); the one-band background is refused where it would take the peak's pixels, on the library's own code
  run with made-up numbers (3; V5; D-4); the refused geometry is step 0 and G1 (4); every sentence goes
  out where the result is drawn, none as a warning (5); the tests and the leg (6); an unknown setting in an
  opened file is dropped at the reduction and kept (7; D-3); normalization's cause from the curve, and the
  two numbers in K8's sentence (8; D-6, D-7); the window's start (9; D-9). **Found at the seal, before
  dispatch:** K7's writer of a curve takes any sentence for "no points", and K12's results with points say
  something, so the leg writes by the block writer (V14); the value for which call's error is kept could
  not tell the two calls apart, and the stand-in now numbers its calls.
- **Amended at the build — 2026-12-10 (A-155), not an attempt:** on the Developer's stop at step 0.
  **Where the dispatched text fell short:** B2 made a left-out run None in the copy's runs. A recipe's
  settings may hold the runs as well, as `RBnum`, and K2's adapter refuses a recipe in which the two differ.
  This seat read the adapter's rule (it is quoted in V4) and did not set it beside its own step, and it
  took a recipe to be what a user opens, which holds no `RBnum`; the gate's recipes hold it, and B8 is built
  on them. Step 0 as written changed the runs alone and so gave 0 of 45 and 0 of 35. **What changes:** B2's
  steps 3 and 5 make the run None in both places; four rows of B2's table and two wrong builds hold it; the
  stand-in refuses as the adapter does; B8 writes a run in both places and shows first that they are
  equal. Step 0's premises hold on recipes as K4's reader makes them (the record's second run, set out
  above) and are not run again. D-4 takes step 0's counts on the reference's rows. **Type domain of the
  changed step:** a recipe's settings without `RBnum`, with it equal to the runs (a list, a tuple), with it
  of another shape or value. **What the miss teaches this seat:** a rule that changes one field of a thing
  is set beside every check the next reader of the thing makes of that field; the prototype ran on recipes
  of one form, and the forms a recipe takes are a type domain like any other.
