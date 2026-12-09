# Plan: `liqref-sequence-table` — the reduction table shows a LIQREF sequence's angles; their settings are typed there, and angles are added, removed and moved

**Campaign:** `liqref` · **Leaf:** `liqref-sequence-table` (K7; refs `triage/liqref-sequence-table`, `feature/liqref-sequence-table`, `qa/liqref-sequence-table`) ·
**Status:** dispatched 2026-12-09, attempt 1 of 3. Staged the same day against K9's first build; sealed against
the tip K9 passed with, `3486569`. **Amended at the build 2026-12-09 on the Developer's three stops (not an
attempt):** the last condition of step 0 and of B11's step 5; the text of K20's sentence (B9); one assertion
of K20's v2 test taken into the scope (item 6). The revision history says where the dispatched text fell
short and what the build does now.
**Base:** `feature/liqref-display-bands` at `3486569` (K9's passing tip; it holds K11's line, K10's, K20's, K25's and K24's) ·
**PR:** draft; stacked on K9's request; only the human merges ·
**Requirement:** R4, R10 · **Review domains:** ui (block), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files, and existing ones in the places named.

1. `quicknxs/liqref/sequence.py` (new): what a sequence holds for each angle, a change of one setting of an
   angle, and the three changes of the sequence's shape (B1 to B3). No Qt, no numpy, no pyplot at import; the
   library's list of methods is read at a call, through K1's copy.
2. `quicknxs/liqref/model.py` (K20's, K10's, K11's, K9's): five new members of `Model`: `angles`,
   `set_angle`, `add_run`, `remove_position`, `move_position` (B4), **as new lines directly after
   `set_bands`**; and the text of one sentence, `NOT_AVAILABLE["reduction table"]` (B9). No other line
   changes.
3. `quicknxs/main_gui.py`: `__init__` (what the window keeps for the table, and two actions); `_band_mode`
   and `_commit_bands` (K9's: the table asked again, and the sentence of a change kept; B5, B9, B10);
   `addRefList`, `removeRefList`, `clearRefList`, `reductionTableChanged`, `stripOverlap`, `scaleOnPlot`
   (each at its head, and `clearRefList` at its end too; B7, B8, B10); and new private methods. No other
   function.
4. `gate/table_truth.py` (new) and `gate/legs/ground_truth_window_table.py` (new): the leg (B11). They use
   `gate/window_truth.py`'s functions and change neither that file nor `gate/bands_truth.py`.
5. `tests/liqref_sequence_table_test.py` (new).
6. Existing tests, in these places and no other:
   - `tests/liqref_window_seam_test.py` (K20's): what its table's row `addRefList` asserts, and its test of
     `addRefList` for three LIQREF results: where the dataset looked at is LIQREF's and the model holds a
     sequence, K7's sentence for that state (B8); elsewhere K20's sentence, with its new text (B9).
   - a test of K20's, K10's, K11's or K9's that holds the text of `NOT_AVAILABLE["reduction table"]` as
     written out: that text.
   - **added at the build:** `tests/liqref_window_seam_test.py::test_what_is_not_available_says_so_v2`
     (K20's): the one assertion after its `automaticExtraction`, which held the table to no row, and the
     words of its docstring that say so (B10's values, the seventh).
   Each such change is named in the developer's notes with the line it replaces.

**Out.**

- The sequence's own settings (calculated angles, normalization, scaling between angles, Q bin, detector
  resolution, wavelength limits, time bin): the settings panel's. The direct beams' panel. Saving.
- `quicknxs/default_interface.py`, `quicknxs/docked_interface.py` and the `.ui` files: the table's columns
  and the two new actions are made by the window's code.
- `quicknxs/liqref/bands.py`, `adapter.py`, `reduced_file.py`, `files.py`, `direct_beam.py`,
  `quicknxs/results.py`, `quicknxs/qreduce.py`, `quicknxs/qcalc.py`, `quicknxs/mplwidget.py`, the library's
  copy, `pixi.lock`, the workflows, the other legs. `gate/legs/magref.py`: K7 records no baseline and does
  not change `BASELINE_TREE`.
- The other existing test files: not changed. If one of them goes red, stop and say so in the logbook.

**MAGREF is not changed.** For a dataset that is not LIQREF's the table, its three actions and the window's
drawings are the base's (B5 and B10 give the values). Where a clause below cannot be built without changing
that, stop and say so in the logbook; the campaign's rule for that case is the human's (charter, "MAGREF and
LIQREF at odds").

## 1. Request and symptom

R4: "**The settings a scientist changes.** Per angle: runs, peak band, background bands, low-resolution
range, time-of-flight range, direct-beam file, method, angle offset, scale factor. [...] Add, remove and
reorder angles." The charter's row: "The reduction table that exists, serving LIQREF's angles and their
settings: add, remove, reorder. Its first question: how the window's scale factor and stitching map onto the
library's scaling between angles"; done when "the per-angle settings of R4 can be set and are the ones the
adapter receives; gate green; draft request".

**Today** (V1, V2): a LIQREF sequence comes into the window by "Load Extraction", and the window shows one
run of it at a time. Which runs the sequence holds, in which order, and what each angle is reduced with, is
nowhere on the screen. The reduction table is MAGREF's: for a LIQREF run "Keep Item in List" says that the
table is not available. The peak and the low-resolution range can be set with K9's fields and mouse; the
background's four numbers, the time-of-flight range, the method, the angle offset, the scale factor, the
direct beam's name and the runs themselves cannot be set at all.

**After K7:** while a LIQREF dataset is looked at and a sequence is open, the reduction table shows the
sequence: one row for each angle, one number in each cell. A cell typed changes that setting of that angle;
"Keep Item in List" adds the active run as a new last angle; "Remove" takes the selected angle out; two new
actions move it up and down. Each change is said in one sentence, and the sequence is reduced again at the
next drawing (K10). With a MAGREF file looked at, the table is MAGREF's, as it was.

**The row's first question, answered (D-1).** The window's scale is a power of ten found by a fit against
the list's last entry; the library keeps one linear factor for each angle, `ScaleFactor`, and with scaling
between angles on it multiplies that factor by one it finds itself (V5). The two do not map onto one
another. The table's scale column is the library's `ScaleFactor`: what is asked for that angle. The
window's own stitching stays not available for LIQREF, as K20 says it. The switch of the scaling between
angles, and what the library used, are the settings panel's.

## 2. Verified facts (read on 2026-12-09 at `dd61a4d`, K9's first build, and again at `3486569`, the tip it passed with; "run" = run at the Analyst's seat, headless)

Between the two, K9 changed two methods of the bands' mode in `main_gui.py` (`_band_motion_ends`,
`_leave_band_mode`) and its own test file. No fact below cites either method by line; V8's two are as read.

- **V1 (read).** `reductionTable` is one `QTableWidget` of 13 columns in a tab of its own, in both forms of
  the interface; its rows are `reduction_list`, the old engine's results. Its writers: `addRefList` (a row),
  `reductionTableChanged` (a changed cell, on `itemChanged`), `clearRefList`, `removeRefList` (the row of
  `currentRow()`), `stripOverlap` (column 3 of each row but the last), `scaleOnPlot` (column 1, at the
  wheel over the reflectivity). `_updateInstrumentLabels` sets the tooltip of header 11 once, when the
  window is made.
- **V2 (read).** The actions: `actionAddPlot` ("Keep Item in List"), `actionRemove`, `actionClear` ("Clear
  List"), each in the menu "Reduction" and in the main toolbar, connected in the generated form to
  `addRefList`, `removeRefList`, `clearRefList`. There is no action that moves a row. `clearRefList` is
  also called by `loadExtraction` for a file that is not LIQREF's and by `automaticExtraction`.
- **V3 (read).** K20: `addRefList` returns with the sentence of "reduction table" where the dataset looked
  at is LIQREF's or the window's result is a LIQREF result. K11: a LIQREF file opened by "Load Extraction"
  does not clear MAGREF's lists.
- **V4 (read).** The library's class checks, when it is made: `DBname` not empty and as long as the runs;
  `RB_Ymin`, `RB_Ymax` as long; `LambdaMin`, `LambdaMax` `None` or as long; `method_per_run` empty (then
  `meantheta` for each), of one entry (then that for each), or as long, each lowered and one of the
  library's choices (`reduction_choices.METHOD_CHOICES`: `meanTheta`, `constantQ`, `constantTOF`). Where
  `ThetaShift`, `useBS`, `ScaleFactor`, `tof_min`, `tof_max` are empty it puts 0, 1, 1, 0 and 100000 for
  each run. It reads each of these, and `BkgROI`, by the run's index. A list longer than the runs passes;
  its entries beyond the runs are not read.
- **V5 (read).** An angle's `r` and `dr` are multiplied by `ScaleFactor[i]` as the last thing but the
  normalization, which divides the first angle alone and only where `Normalize` is on. With `AutoScale` on,
  each angle after the first valid one is multiplied by a factor found against the angle before it, and the
  configuration's `ScaleFactor[i]` by the same; K2's adapter gives the library a copy, so the model's recipe
  keeps the factor asked.
- **V6 (run: `scripts/analyst-k7-reference-angle-forms.py`, `scripts/analyst-k7-rows-on-reference.py`;
  counts only).** The reference's 45 recipes, 116 positions: every run a whole number, none at two
  positions; each of the twelve settings read by position is, in each recipe, absent (`LambdaMin` and
  `LambdaMax` in 20) or a list at least as long as the runs; **in 30 recipes at least one of them is longer
  than the runs, and the lists of one recipe are not all of one length** (longer by one, two or three); the
  entries beyond the runs are mostly other values than the runs' own. Every member of B1's row is taken at
  each of the 116 positions; every scale factor is above 0; position 1's is a whole number in 42 recipes and
  a decimal in 3; `Normalize` is off in all 45, `AutoScale` on in 20; `ThetaShift` is 0 everywhere; the
  methods are `meantheta` (150 positions) and `constanttof` (10).
- **V7 (read).** K4's reader completes `tof_min`, `tof_max`, `ThetaShift`, `ScaleFactor` and `useBS` where
  they have at least one entry and fewer than the runs; it changes no other list, and none that is longer.
- **V8 (read).** K9: `_band_mode` decides the bands' mode for the dataset looked at (`active_data[0]`);
  `calcReflParams` asks it first, for every dataset, and its description says that a work item that changes
  the model's recipe asks it again. `_commit_bands` is the one place where K9 writes the model. `Model`
  writes a change of the bands into the kept recipe, not through `set_recipe`: `opened_curve` and
  `opened_said` stand, nothing is reduced, the model is then `pending`.
- **V9 (read).** `_say_liqref` says a sentence at INFO and remembers it only inside a busy scope; the end of
  the outermost scope says the remembered one once more. K10 opens its scope "Reducing LIQREF sequence..."
  in `calc_refl` where `will_reduce` is true for the dataset's run. A sentence said outside a scope is
  cleared from the status bar by the next scope (the campaign's todo, from the review of K9).
- **V10 (run: `scripts/analyst-k7-plan-values.py`).** The rules of B1 to B3 as a reference implementation
  over K9's `bands.py` and K2's error, with every value of B1 to B3 and B6's texts asserted: 23 refusals of
  a changed member, 8 of a changed shape. The library's choices are imported there without numpy, Qt or
  pyplot being loaded.
- **V11 (read).** The gate's window for K9's leg answers the delayed trigger at once; `gate/bands_truth.py`
  walks one row with the window, the positions and two functions (a run's path; whether a written curve is
  the reference's for a position), and K9's T11 runs that walk with stand-ins. The reference's recipe
  holds, for each position, the hash of that angle's curve.
- **V12 (read).** Adding a widget to a container of the generated form at run time makes scroll bars: the
  comment in `__init__` on the off-specular flux control says so of this window. A table's columns and a
  menu's actions are not such a container.
- **V13 (run, no display: `scripts/analyst-k7-table-roundtrip.py` in the ledger).** A table's header items
  and cell items taken out (`takeHorizontalHeaderItem`, `takeItem`), the table given fifteen columns and
  three rows of other items, those removed and the kept ones put back: the same objects, each text in its
  cell, a header's tooltip as it was. An item that is checkable and not editable tells `itemChanged` when
  its check state is set. Two actions put in after `actionRemove`'s place, in each widget that
  `associatedWidgets()` gives for it, stand between "Remove" and "Clear" in the menu and in the toolbar.
- **V14 (read).** `loadExtraction`, for a file that is not LIQREF's, sets the window's result to each parsed
  one in turn and calls `addRefList`; the dataset looked at is then still the one of before, where the file
  names no direct beam.

## Step 0 — before building, on the facility

One premise of the leg cannot be run at this seat. The Developer runs it first and writes the counts to
`plans/liqref-sequence-table-step0.md` in the ledger (counts only).

**(a) The first angle follows its factor.** For each of the 45 manifest rows: K2's `reduce_recipe` with the
row's recipe as it is, and again with `ScaleFactor[0]` twice what it is. Count the rows where the second
call's first angle has `R` and `dR` equal to twice the first call's (within 1e-12 relative), `Q` and `dQ`
equal, and an `R` that is not 0 among them. **Expected: 45 of 45** (V5, V6). The premise would pass wrongly
on an angle whose `R` is 0 throughout, which the last condition excludes.

**Stop** where the count is below 45: write the count and what differs to the ledger and do not build B11's
step 3; the rest of the work order does not depend on it.

**Amended at the build.** As dispatched the last condition read "an `R` above 0 among them". That excluded
more than it was written for: an angle whose `R` is below 0 throughout (a subtracted background can leave
one) follows its factor as tellingly as one above 0, and only an angle that is 0 throughout passes for
nothing. The first run stopped on the condition as dispatched; its record is in the ledger. Step 0 is run
once more with the condition as it reads now, the count is written beside the first, and B11's steps 3 and 5
are built where it is 45.

## 3. Design — behaviours

The made-up sequence the values use, `S`, with the runs `[7, 8, 9]`:

```
DBname          ["a.txt", "b.txt", "c.txt", "d.txt"]          RB_Ymin  [140, 141, 142]      RB_Ymax  [150, 152, 152]
BkgROI          [[133, 137, 153, 157], [134, 138, 154, 158], [135, 139, 155, 159], [136, 140, 156, 160]]
useBS           [1, 1, 0]        ThetaShift  []        ScaleFactor  [1, 0.5, 2.0]
tof_min         [12500, 12600, 12700]                   tof_max  [22500, 22600, 22700]
method_per_run  ["constantTOF"]  LambdaMin   None       LambdaMax    [9.5, 9.6, 9.7]
data_x_range    [50, 200]        AutoScale   True
```

`DBname` and `BkgROI` hold one entry more than the runs; `ThetaShift` and `LambdaMin` are absent;
`method_per_run` is one for all.

### B1 — what a sequence holds for each angle

`quicknxs/liqref/sequence.py`. `BY_POSITION`: the twelve settings the library reads by the run's index:
`DBname`, `RB_Ymin`, `RB_Ymax`, `BkgROI`, `useBS`, `ThetaShift`, `ScaleFactor`, `tof_min`, `tof_max`,
`method_per_run`, `LambdaMin`, `LambdaMax`. A setting is **absent** where the settings do not hold it, or
hold `None` or an empty list: the library's default then stands at every position.

`rows(runs, settings)` gives one `Row` for each position 1 to `len(runs)`: `position`, `run` (the runs'
entry), and eight members, each a value or `None` ("not taken"):

| Member | From | Taken where | Its value |
|---|---|---|---|
| `beam` | `DBname`'s entry | it is one file name: a text, not empty, not `.` or `..`, without a path separator or a zero byte | the text |
| `peak`, `background`, `subtract` | K9's `bands.read(settings, position)` | as K9 takes them | as K9 gives them |
| `tof` | `tof_min`'s and `tof_max`'s entries; 0 and 100000 where the list is absent | both are numbers, the first 0 or more and below the second | `(lo, hi)` as held |
| `method` | `method_per_run`'s entry; `meantheta` where the list is absent; its one entry where it has one and the runs are more | a text whose lower case is one of the library's choices, lowered | the lowered text |
| `shift` | `ThetaShift`'s entry; 0 where absent | a number | as held |
| `scale` | `ScaleFactor`'s entry; 1 where absent | a number | as held |

A number is an `int` or a `float` that is finite; a truth value is none. A list that is not absent and does
not hold the position gives "not taken".

**Values.** `rows([7, 8, 9], S)`:

| position | run | beam | peak | background | subtract | tof | method | shift | scale |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 7 | `a.txt` | (140, 150) | (133, 137, 153, 157) | True | (12500, 22500) | `constanttof` | 0 | 1 |
| 2 | 8 | `b.txt` | (141, 152) | (134, 138, 154, 158) | True | (12600, 22600) | `constanttof` | 0 | 0.5 |
| 3 | 9 | `c.txt` | (142, 152) | (135, 139, 155, 159) | False | (12700, 22700) | `constanttof` | 0 | 2.0 |

With `DBname` `["a.txt", "../b.txt", 3]`: the beams are `a.txt`, None, None. With `tof_min` `[12500, 22600,
"x"]`: the ranges are (12500, 22500), None, None. With `ScaleFactor` `[1, True, nan]`: 1, None, None. With
`ThetaShift` `[0.1]`: 0.1, None, None. With `method_per_run` `["meanTheta", "fastest", "constantq"]`:
`meantheta`, None, `constantq`. With `tof_min` and `tof_max` empty: (0, 100000). With `method_per_run`
empty: `meantheta`. For the one run `[7]` and `method_per_run` `["constantQ"]`: `constantq`.

### B2 — one setting of an angle changed

`changed(runs, settings, position, member, value)` gives `(runs, settings, wrote)`: new objects, the
arguments not changed; as a whole or not at all. In this order: the position is checked (a whole number from
1 to the number of runs, not a truth value); the member is one of `run`, `beam`, `peak`, `background`,
`subtract`, `tof`, `method`, `shift`, `scale`; the value is checked; each list to be written holds the
position; a value equal to what `rows` gives now writes nothing (`wrote` false, and the settings are equal
to what they were, an absent list still absent); otherwise it is written. Each refusal is K2's error.

| Member | The value | What is written |
|---|---|---|
| `run` | a whole number of 1 or more (K9's `bands.whole`), not the run of another position | the runs' entry, as an `int` |
| `beam` | one file name, as B1 takes one | `DBname`'s entry |
| `peak`, `background`, `subtract` | as K9's `bands.changed` checks them | as it writes them |
| `tof` | two numbers, the first 0 or more and below the second | `tof_min`'s and `tof_max`'s entries, as given |
| `method` | a text whose lower case is one of the library's choices, lowered | `method_per_run`'s entry, lowered |
| `shift` | a number | `ThetaShift`'s entry, as given |
| `scale` | a number above 0 | `ScaleFactor`'s entry, as given |

**An absent list is made whole before it is written:** `tof_min`, `tof_max`, `ThetaShift`, `ScaleFactor`
become the library's default for every run (0, 100000, 0, 1); `method_per_run`, absent, becomes `meantheta`
for every run, and of one entry with more runs, that entry for every run, as held.

**Values** (each from `S`; the other settings are what they were).

| Call | Result |
|---|---|
| position 2, `scale`, 2 | `ScaleFactor` `[1, 2, 2.0]`; `wrote` |
| position 2, `scale`, 0.5; position 1, `scale`, 1.0 | nothing written |
| position 3, `shift`, -0.02 | `ThetaShift` `[0, 0, -0.02]` |
| position 3, `shift`, 0 | nothing written; `ThetaShift` is `[]` |
| position 1, `method`, `meanTheta` | `method_per_run` `["meantheta", "constantTOF", "constantTOF"]` |
| position 1, `method`, `ConstantTof` | nothing written; `method_per_run` is `["constantTOF"]` |
| position 2, `tof`, (12000, 22600) | `tof_min` `[12500, 12000, 12700]`; `tof_max` as it was |
| position 2, `tof`, (12600, 22600.0) | nothing written |
| `tof_min` and `tof_max` empty; position 2, `tof`, (0, 50000.5) | `tof_min` `[0, 0, 0]`, `tof_max` `[100000, 50000.5, 100000]` |
| the same; position 2, `tof`, (0, 100000) | nothing written; `tof_max` is `[]` |
| position 2, `beam`, `e.txt` | `DBname` `["a.txt", "e.txt", "c.txt", "d.txt"]` |
| position 2, `run`, 10 | the runs `[7, 10, 9]`; the settings equal `S` |
| position 2, `run`, 8.0 | nothing written |
| position 3, `peak`, (143, 152) | `RB_Ymin` `[140, 141, 143]`, `RB_Ymax` `[150, 152, 152]` |
| position 3, `subtract`, True | `useBS` `[1, 1, 1]` |

**Refusals** (the error's text; after each, the arguments are what they were):

| Call | Text |
|---|---|
| position 0; 4; `True` | `0 is not a position of the sequence (1 to 3)`; `4 is not ...`; `True is not ...` |
| member `colour` | `'colour' is not a setting of an angle` |
| `scale` 0; -1.5; `"2"`; `True`; infinity | `a scale factor is a number above 0, not 0`; `... not -1.5`; `... not '2'`; `... not True`; `... not inf` |
| `ScaleFactor` `[1]`; position 2, `scale`, 2 | `ScaleFactor does not hold position 2` |
| `shift` `"0.1"` | `an angle offset is a number, not '0.1'` |
| `method` `fastest` | `a method is one of meantheta, constantq, constanttof, not 'fastest'` |
| `method_per_run` of two entries; position 3, `method`, `constantq` | `method_per_run does not hold position 3` |
| `tof` (22500, 12500); (-1, 12500) | `a time-of-flight range is two numbers, the first 0 or more and below the second, not (22500, 12500)`; `... not (-1, 12500)` |
| `tof_max` `[22500]`; position 2, `tof`, (0, 1) | `tof_max does not hold position 2` |
| `beam` `../e.txt`; the empty text | `a direct beam is one file name, not '../e.txt'`; `... not ''` |
| `DBname` `["a.txt"]`; position 2, `beam`, `e.txt` | `DBname does not hold position 2` |
| position 2, `run`, 9 | `run 9 is already position 3 of the sequence` |
| `run` 0; 8.5; `True` | `a run is a whole number of 1 or more, not 0`; `... not 8.5`; `... not True` |

### B3 — the sequence's shape

For a change of the shape each setting of `BY_POSITION` is one of: **absent**; **one for all**
(`method_per_run` of one entry with more runs than one); **holding** (a list at least as long as the runs:
its first entries are the positions', the rest its tail); anything else refuses the change, naming the
setting, and nothing is changed. Absent and one-for-all settings are left as they are. The other settings
of the sequence (`data_x_range`, `AutoScale` and the rest) are not touched.

- `removed(runs, settings, position)` gives `(runs, settings)`: the position's entry taken out of the runs
  and out of each holding list; a tail moves down with it. A sequence of one run is refused.
- `moved(runs, settings, position, to)` gives `(runs, settings, wrote)`: the runs' entry taken out and put
  in at `to`, and the same among the first entries of each holding list; **a tail stays where it is.**
  `position == to`: nothing written.
- `added(runs, settings, run)` gives `(runs, settings, own, copied)`: `run` (a whole number of 1 or more,
  not in the sequence) at a new last position. A holding list that has an entry there already keeps it: the
  sequence's own entry for that position (`own` names these lists, in `BY_POSITION`'s order). A holding list
  that ends with the runs gets a copy of the entry of the position before (`copied` names these).

**Values** (from `S`).

| Call | Result |
|---|---|
| `removed(..., 2)` | runs `[7, 9]`; `DBname` `["a.txt", "c.txt", "d.txt"]`; `RB_Ymin` `[140, 142]`; `BkgROI` its first, third and fourth entries; `useBS` `[1, 0]`; `ScaleFactor` `[1, 2.0]`; `tof_min` `[12500, 12700]`; `tof_max` `[22500, 22700]`; `LambdaMax` `[9.5, 9.7]`; `ThetaShift` `[]`; `method_per_run` `["constantTOF"]`; `LambdaMin` None; `data_x_range` and `AutoScale` what they were |
| `moved(..., 3, 1)` | runs `[9, 7, 8]`; `DBname` `["c.txt", "a.txt", "b.txt", "d.txt"]`; `RB_Ymin` `[142, 140, 141]`; `RB_Ymax` `[152, 150, 152]`; `useBS` `[0, 1, 1]`; `ScaleFactor` `[2.0, 1, 0.5]`; `tof_min` `[12700, 12500, 12600]`; `LambdaMax` `[9.7, 9.5, 9.6]`; `BkgROI`'s first entry `[135, 139, 155, 159]` and its fourth `[136, 140, 156, 160]` |
| that result moved 1 to 3 | the runs `[7, 8, 9]` and settings equal to `S` |
| `moved(..., 2, 2)` | nothing written |
| `added(..., 10)` | runs `[7, 8, 9, 10]`; `own` is `("DBname", "BkgROI")`; `copied` is `("RB_Ymin", "RB_Ymax", "useBS", "ScaleFactor", "tof_min", "tof_max", "LambdaMax")`; `DBname` and `BkgROI` as they were; `RB_Ymin` `[140, 141, 142, 142]`; `RB_Ymax` `[150, 152, 152, 152]`; `useBS` `[1, 1, 0, 0]`; `ScaleFactor` `[1, 0.5, 2.0, 2.0]`; `tof_min` `[12500, 12600, 12700, 12700]`; `LambdaMax` `[9.5, 9.6, 9.7, 9.7]`; `ThetaShift`, `method_per_run`, `LambdaMin` as they were; the new row: 4, 10, `d.txt`, (142, 152), (136, 140, 156, 160), False, (12700, 22700), `constanttof`, 0, 2.0 |
| `S` with `BkgROI` of three entries; `added(..., 10)`; then position 4's `background` changed to (130, 134, 150, 154) | `BkgROI`'s fourth entry is the new one and its third is still `[135, 139, 155, 159]`: the copy is a copy |
| the one run `[7]`, `method_per_run` `["constantTOF"]`; `added(..., 8)` | `method_per_run` `["constantTOF", "constantTOF"]` |

**Refusals:** `removed` of the one run `[7]`: `the sequence's only angle is not removed`; `removed(..., 4)`
and `moved(..., 1, 0)`: `4 is not a position of the sequence (1 to 3)`, `0 is not ...`; `RB_Ymax` of two
entries: `RB_Ymax holds 2 entries for 3 runs, so the sequence's shape is not changed`; `LambdaMax` the
number 9.5: `LambdaMax is not a list, so the sequence's shape is not changed`; `added(..., 8)`: `run 8 is
already position 2 of the sequence`; `added(..., "10")`: `a run is a whole number of 1 or more, not '10'`;
`useBS` `[1]`, `added(..., 10)`: `useBS holds 1 entries for 3 runs, so the sequence's shape is not changed`.

### B4 — the model's doors

Five members of `Model`, each reducing nothing; each change written into the kept recipe as K9's
`set_bands` writes (not through `set_recipe`): `opened_curve` and `opened_said` stand, and the model is
`pending` after a change that wrote. With no recipe, `angles()` gives `()` and each of the other four raises
K2's error `no sequence is open in the model`.

| Member | What it does | Gives |
|---|---|---|
| `angles()` | `sequence.rows` of the kept recipe | the rows |
| `set_angle(position, member, value)` | `sequence.changed`; refused or equal: the model is what it was | the position's row as it then is |
| `add_run(run)` | `sequence.added` | `(position, own, copied)` |
| `remove_position(position)` | `sequence.removed` | the run taken out |
| `move_position(position, to)` | `sequence.moved` | whether it wrote |

**A run that comes into the sequence has its file** (`set_angle` of `run` that would write, and `add_run`):
after `sequence`'s own checks and before anything is written, the file K2 reads for that run in the
recipe's raw directory (`adapter.raw_file`) is looked at with `os.path.isfile`; where it is not there:
K2's error `run 11's file is not there: <that path>`, and the model is what it was.

**Values.** A model with a stand-in reduction that counts and keeps the recipe it is given, holding `S` with
a raw directory the test makes, in which run 10's file, as `adapter.raw_file` names it, is an empty file;
`opened_curve` set to a marker;
`result()` asked once (the test shows first: `reductions` 1, `pending` false).

- `set_angle(2, "scale", 2)`: gives row 2 with scale 2; `pending` true; `reductions` 1; `opened_curve` the
  marker. `result()`: `reductions` 2, and the recipe the stand-in was given holds `ScaleFactor` `[1, 2,
  2.0]` and equals `model.recipe`.
- `set_angle(2, "scale", 2.0)` after it: `pending` false, `reductions` 2.
- `set_angle(2, "run", 10)`: the runs `[7, 10, 9]`. `set_angle(2, "run", 11)`: refused with the text above,
  the path the test's own; the runs are what they were.
- `add_run(10)` on a model holding `S`: `(4, ("DBname", "BkgROI"), (the seven of B3))`. `add_run(11)`:
  refused with the text above; the runs are `[7, 8, 9]`.
- `remove_position(2)` gives 8; `move_position(3, 1)` gives true, `move_position(2, 2)` false and `pending`
  what it was.

### B5 — the table's two contents

The widget `reductionTable` shows one of two contents, and one new method decides which, for the dataset
looked at (`active_data[0]`): **the sequence's** where that dataset is LIQREF's and the model holds a
sequence; **MAGREF's** otherwise. It is asked: by `_band_mode`, first, at every call; by `_commit_bands`
after the model wrote; by `clearRefList` at its end; and by B7's and B8's handlers, through `_band_mode`.

**Entered** (from MAGREF's): the window keeps the table's column count, each header item, the row count and
each cell's item, by taking them out of the widget; `actionClear` is disabled and its tooltip is `Clear List
is not available for a LIQREF sequence: Remove takes an angle out.`; the two new actions are visible. Then
the table is filled (B6).

**Stays the sequence's:** it is filled again (B6).

**Left** (from the sequence's, and only then): the sequence's items are removed; the column count, the
header items, the rows and the cells' items that were kept are put back, the same objects; `actionClear` is
enabled and its tooltip is the form's; the two new actions are not visible. Where the table is MAGREF's
already, nothing is done.

Both under `auto_change_active`, put back to what it was.

**The two new actions,** made in `__init__`: `Move Angle Up` and `Move Angle Down`, each put into every
menu and toolbar that holds `actionRemove`, directly after it; not visible until the table is the
sequence's.

**Values.** The test fills MAGREF's table itself, under `auto_change_active`: two rows of 13 cells with the
texts `r0c0` to `r1c12`, and keeps the 13 header texts and the tooltips of header 11 and of `actionClear`.
The model holds `S`.

| Step | The table |
|---|---|
| a made-up LIQREF dataset of run 8 made active | 15 columns with B6's headers, three rows; `actionClear` disabled, its tooltip the sentence; both new actions visible |
| a made-up LIQREF dataset of run 100 made active | the same: 15 columns, three rows |
| the repository's MAGREF file's data made active again, `calcReflParams` | 13 columns, the 13 header texts, header 11's tooltip, the 26 texts each in its cell; `actionClear` enabled, its tooltip the form's; the new actions not visible |
| that again | the same; no item was taken or put (the items are the same objects as after the step before) |
| the model's recipe set to None; the LIQREF dataset of run 8 made active | 13 columns: MAGREF's |

### B6 — the sequence's table, filled

One row for each of `Model.angles()`, fifteen columns, one value in a cell:

| Column | Header | The cell | Member | Can be typed |
|---|---|---|---|---|
| 0 | `Pos` | the position | | no |
| 1 | `Run` | the run; empty where it is None | `run` | yes |
| 2 | `Direct beam` | the name | `beam` | yes |
| 3, 4 | `Peak lo`, `Peak hi` | the peak's two pixels | `peak` | yes |
| 5 to 8 | `Bg 1` to `Bg 4` | the background entry's four numbers, in the entry's order | `background` | yes |
| 9 | `Subtract` | no text; checked where `subtract` is true | `subtract` | checked and unchecked |
| 10, 11 | `TOF min`, `TOF max` | the range's two numbers | `tof` | yes |
| 12 | `Method` | the lowered text | `method` | yes |
| 13 | `Offset` | the number | `shift` | yes |
| 14 | `Scale` | the number | `scale` | yes |

- **A number's text** is the shortest that reads back to it: `str` of a whole number, `repr` of a decimal
  (1 is `1`, 1.0 is `1.0`, 0.5 is `0.5`, 0.8731243 is `0.8731243`).
- **A member that is not taken:** its cells are empty and cannot be typed (the checkbox: not checkable),
  with the tooltip `Not shown: the sequence's settings hold no value the window takes here.`
- Header tooltips: `Scale`: `The factor asked for this angle (ScaleFactor). With scaling between angles on,
  the library multiplies it by the factor it finds against the angle before.`; `Method`: `One of:
  meantheta, constantq, constanttof.` (the library's choices, read when the table is filled); `Bg 1` to `Bg 4`: `The
  background's four bounds, as the sequence holds them: the library sorts them, and puts the peak's ends
  where two are 0.`
- **The row of the run looked at** (the dataset's number is that row's run) has its `Pos` and `Run` cells
  in bold; no other row has.
- **The current cell is kept** over a filling: where its row is still a row of the table, it is the current
  cell again.

Filling is done under `auto_change_active`.

**Values.** `S`, run 8 looked at. Row 0: `1`, `7`, `a.txt`, `140`, `150`, `133`, `137`, `153`, `157`,
checked, `12500`, `22500`, `constanttof`, `0`, `1`. Row 1's last cell `0.5`; row 2's: `2.0`, and its
checkbox not checked. Row 1's first two cells are bold, rows 0's and 2's are not. With `ScaleFactor` `[1,
True, 2.0]`: row 1's last cell is empty, cannot be typed and has the tooltip. The current cell set to (1,
14), then run 9 made active: the current cell is (1, 14), and the bold row is row 2.

### B7 — a cell changed

`reductionTableChanged`, after its own first line (it returns where `auto_change_active` is true): where
the table is the sequence's, it does this and nothing of what it does for MAGREF.

1. The position is the item's row and one; the member is the column's (B6).
2. **The value from the cell.** `Run`, `Peak`, `Bg`, `TOF`, `Offset`, `Scale`: the text without its outer
   spaces, read as a whole number where it is one, else as a decimal that is finite; neither: the change is
   refused with `'<the text>' is not a number`. `Peak lo` typed: the pair of that number and the model's
   upper pixel; `Peak hi`: the model's lower and that number; `Bg k`: the model's entry with its k-th number
   replaced; `TOF min` and `TOF max` likewise. `Direct beam`, `Method`: the text without its outer spaces.
   `Subtract`: whether the item is checked.
3. `Model.set_angle(position, member, value)`.
4. **Taken and written:** the table is decided and filled again and K9's fields and lines follow, by one
   call of `_band_mode`; the sentence of B9 is said, last; `self.trigger('initiateReflectivityPlot',
   False)`.
5. **Taken and equal** (nothing written): the row is filled again; nothing is said and no drawing is asked
   for.
6. **Refused** (K2's error, or step 2's): the row is filled again, so the cell shows what the model holds;
   `LIQREF: position <p> is not changed: <the error>` at INFO through `_say_liqref`, no dialog; no drawing.

**Values.** `S`; a made-up LIQREF dataset of run 8 looked at (position 2); the reduction a stand-in.

| Typed | The model, and the window |
|---|---|
| row 1, `Scale`: `2` | row 2's scale is 2; said: `LIQREF position 2 of 3 (run 8): scale factor 0.5 -> 2.`; the drawing asked for once; the cell `2` |
| then `2.0` in it | nothing written, nothing said, no drawing; the cell `2` |
| row 1, `Scale`: `0` | said: `LIQREF: position 2 is not changed: a scale factor is a number above 0, not 0`; the cell what it was; the model what it was; no drawing |
| row 1, `Scale`: `abc` | said: `LIQREF: position 2 is not changed: 'abc' is not a number` |
| row 1, `Peak lo`: `143` | the peak (143, 152); `refXPos` 147.5 and `refXWidth` 9.0 (K9's fields of that band); said: `LIQREF position 2 of 3 (run 8): peak 141 to 152 -> 143 to 152.` |
| row 1, `Peak hi`: `141`, from `S` | refused with K9's text: `the peak (141, 141) is not two whole pixels within 0 to 303, the first below the second` |
| row 0, `Bg 3`: `154` | position 1's background (133, 137, 154, 157); `refXPos` what it was |
| position 1's entry `[153, 150, 133, 137]`; row 0, `Bg 3`: `134` | the entry `[153, 150, 134, 137]`: a cell's number stands in the entry's own order |
| row 2, `Subtract` checked | `useBS` `[1, 1, 1]`; said: `... (run 9): background subtraction off -> on.` |
| row 1, `TOF min`: `12000` | said: `... time-of-flight range 12600 to 22600 -> 12000 to 22600.` |
| row 0, `Method`: `meanTheta` | `method_per_run` `["meantheta", "constantTOF", "constantTOF"]`; the cell `meantheta`; said: `... (run 7): method constanttof -> meantheta.` |
| row 2, `Offset`: `-0.02` | `ThetaShift` `[0, 0, -0.02]`; said: `... angle offset 0 -> -0.02.` |
| row 1, `Direct beam`: `e.txt` | said: `... direct beam b.txt -> e.txt.` |
| row 1, `Run`: `10` (its file there) | the runs `[7, 10, 9]`; said: `LIQREF position 2 of 3 (run 10): run 8 -> 10.`; the dataset looked at is no run of the sequence now: K9's fields hold the window's own values again; the table is still the sequence's, and no row is bold |

### B8 — an angle added, removed, moved

**Added: `addRefList`.** Before its first line: where the dataset looked at is LIQREF's, the window's
result is a LIQREF result, and the model holds a sequence, `Model.add_run(<the dataset's number>)`, and it
returns. (The second condition keeps the old engine's own loading away from the sequence: V14.) Taken: `_band_mode` (the run is now a
run of the sequence: its row is bold and K9's fields show its bands); the sentence of B9; the drawing asked
for. Refused: `LIQREF: run <n> is not added: <the error>`. In every other case the function goes on as it
does today, K20's sentence included.

**Removed: `removeRefList`.** Before its first line: where the table is the sequence's, the angle of the
current row is taken out with `Model.remove_position`, and it returns. No current row: `LIQREF: no angle is
selected in the table.` Taken: `_band_mode`; the current row is the same row, or the last where that row is
gone; the sentence; the drawing asked for. Refused: `LIQREF: position <p> is not removed: <the error>`.

**Moved: the two new actions.** `Model.move_position(p, p - 1)` or `(p, p + 1)` for the current row's
position `p`. No current row: the sentence above. Taken: `_band_mode`; **the current cell goes with the
angle** (its new row, the same column); the sentence; the drawing asked for. Refused (the first row up, the
last down): `LIQREF: position <p> is not moved: <the error>`.

**Values.** `S`, the raw directory the test's, run 10's file an empty file in it.

| Step | Result |
|---|---|
| a LIQREF dataset of run 10 looked at; `addRefList(do_plot=False)` | the runs `[7, 8, 9, 10]`; four rows, row 3 bold; said: `LIQREF run 10 added as position 4 of 4: DBname, BkgROI as the sequence held them for that position; RB_Ymin, RB_Ymax, useBS, ScaleFactor, tof_min, tof_max, LambdaMax as position 3's.`; `reduction_list` is `[]`; the drawing asked for once |
| run 8 looked at; `addRefList` | said: `LIQREF: run 8 is not added: run 8 is already position 2 of the sequence`; the model what it was |
| a LIQREF dataset of run 11 looked at (no file); `addRefList` | said: `LIQREF: run 11 is not added: run 11's file is not there: <the path>` |
| the model without a sequence; a LIQREF dataset looked at; `addRefList` | K20's sentence, its new text (B9) |
| from `S`, a LIQREF dataset of run 10 looked at (its file there), the window's result set to a made-up object that is no LIQREF result; `addRefList(do_plot=False)` | K20's sentence; the runs `[7, 8, 9]` |
| from `S`, run 7 looked at, the current cell (2, 14); `removeRefList()` | the runs `[7, 8]`; said: `LIQREF position 3 (run 9) removed: 2 angles remain.`; the current row is 1 |
| from `S`, no current cell; `removeRefList()` | said: `LIQREF: no angle is selected in the table.`; the model what it was |
| from `S`, the current cell (2, 14); `Move Angle Up` triggered twice | after the first: `[7, 9, 8]`, the current cell (1, 14), said: `LIQREF run 9 moved from position 3 to position 2 of 3.`; after the second: `[9, 7, 8]`, the current cell (0, 14) |
| then `Move Angle Up` once more | said: `LIQREF: position 1 is not moved: 0 is not a position of the sequence (1 to 3)`; the runs `[9, 7, 8]` |
| the one run `[7]`, the current cell (0, 1); `removeRefList()` | said: `LIQREF: position 1 is not removed: the sequence's only angle is not removed` |

### B9 — what is said, and that it stays

Each sentence at INFO through `_say_liqref`, no dialog.

| When | The sentence |
|---|---|
| a member changed | `LIQREF position <p> of <n> (run <the run now>): <member> <before> -> <after>.` |
| an angle added | `LIQREF run <r> added as position <p> of <n>: <own, joined by ", "> as the sequence held them for that position; <copied> as position <p - 1>'s.` A part without names is left out; with neither, the sentence ends after `<n>` with a full stop |
| an angle removed | `LIQREF position <p> (run <r>) removed: <n> angles remain.` (`1 angle remains.`) |
| an angle moved | `LIQREF run <r> moved from position <p> to position <q> of <n>.` |

The member's word and its value's text: `run` (`none` for None); `direct beam` (the name); `peak` (`141 to
152`); `background` (`133, 137, 153, 157`); `background subtraction` (`on`, `off`); `time-of-flight range`
(`12600 to 22600`); `method`; `angle offset`; `scale factor`. Numbers as B6's cells show them.

**The sentence of a change stays until the drawing it asked for has ended.** After a change the model
wrote, where `Model.will_reduce` is true for the run of the dataset looked at (the drawing will then open
K10's scope), the sentence is remembered as one said inside a busy scope is, so that the scope's end says it
once more. Where `will_reduce` is false it is said once and not remembered. K9's sentence after a change of
the bands (`_commit_bands`) is said the same way.

K20's sentence of "reduction table" becomes, on one line: `The reduction table is not available for LIQREF
without an open sequence: open a sequence's reduced file with Load Extraction first; Keep Item in List then
adds the run looked at as an angle.` (Amended at the build. As dispatched it read `A LIQREF run is kept in
the reduction table as an angle of an open sequence: open the sequence's reduced file with Load Extraction
first.`, which does not hold the words "not available for LIQREF" that K20 asks of every sentence of
`NOT_AVAILABLE`.)

**Values.** After B7's first row, with the window's delayed trigger answered at once: the sentence was said
twice, and the status bar's message is the sentence. With a LIQREF dataset of run 100 looked at (no
position), row 1's `Scale` typed `2`: said once; then `with gui.busy(u'made up'): pass`: still once.

### B10 — MAGREF's writers while the table is the sequence's

| Function | Where the table is the sequence's |
|---|---|
| `addRefList`, past B8's head and K20's sentence | the table is made MAGREF's first (B5, "Left"); then the function goes on as it does today |
| `clearRefList` | the table is made MAGREF's first; the function does what it does today; at its end the table is decided again |
| `stripOverlap` | K20's sentence of "cut points" is said, and it returns: no cell is written |
| `scaleOnPlot` | it returns: no cell is written and nothing is said |
| `_commit_bands` (K9's), after the model wrote | the table is decided and filled again |

**Values.** `S`, run 8 looked at, the table the sequence's.

- `clearRefList()`: after it the table has 15 columns and three rows, and `reduction_list` is `[]`. Then
  the MAGREF file's data made active: 13 columns, no row.
- `reduction_list` given two made-up entries, each with `Q` the array `[3., 2., 1.]` and options `P0` 0
  (the base would write `2` into row 0's column 3): `stripOverlap()`: the model's recipe is what it was
  (`RB_Ymin` `[140, 141, 142]`), the sentence of "cut points" was said, and no cell changed.
- `reduction_list` given one made-up entry with `Q` the array `[1.]` and options `PN` 0 and `scale` 1.0
  (the base would write `1.0233` into row 0's column 1): `scaleOnPlot` with a made-up event of step 1 at
  0.0: nothing was said and no cell changed.
- K9's own gesture on `x_project`, run 8 looked at (its peak 141 to 152): a left press at 146.5, a motion
  to 147.5, the release: row 1's `Peak lo` and `Peak hi` are `142` and `153`.
- The repository's MAGREF file with a direct beam set for it, as K10's test of MAGREF's plot sets one; a
  run of the sequence made active (the test shows first: 15 columns); the MAGREF file's data and its result
  made active by assignment, with no file activation; `addRefList(do_plot=False)`: 13 columns, one row,
  `reduction_list` holds one entry, and the row's first cell is that file's number.
- The repository's MAGREF file active, the table MAGREF's: over five `calcReflParams` no item of the table
  is taken, put or made (the test counts the calls of `setItem`, `takeItem` and `setColumnCount`: none).
- **Added at the build** (K20's v2 test, the scope's item 6; run at the Analyst's seat on the build at
  `bb0c0fb`): `automaticExtraction` given the repository's LIQREF sample, the model holding a recipe of
  three runs: K20's sentence of "automatic extraction" is the status bar's message, as before;
  `reduction_list` is `[]`, as before; the table is the sequence's, 15 columns and three rows, each row's
  `Run` cell that position's run; and the model's runs are the three it was given (the sample is not made
  an angle). The same with no recipe given: 13 columns and no row, as K20 has it.

### B11 — the leg `ground-truth-window-table`

`gate/table_truth.py` and `gate/legs/ground_truth_window_table.py`, `ORDER = 36`: after K9's leg and before
the leak leg. For every row of the manifest, in a worker of K1's rows machinery, the window made and its
model given the row's recipe as K9's leg does, **but its delayed trigger answered by a recorder**: a
drawing asked for is recorded and not made, and the leg reduces where it says, with `calc_refl()`.

1. The first position's run opened with `fileOpen(path, do_plot=False)`: the table has 15 columns and one
   row for each position; **each cell holds the leg's own reading of the recipe** at that position (the
   runs' entry and the lists' entries, read by the leg, not through `quicknxs/liqref/sequence.py`; a
   number's text by B6's rule); the model's recipe is the one given and nothing was reduced. A position with
   a member the window does not take fails, and says which.
2. Where the sequence has two runs or more: the last row made current, `Move Angle Up` triggered: the
   model's runs and each holding list have their last two positions exchanged and nothing else differs (the
   leg's own exchange); `Move Angle Down` triggered: the recipe is the one given (the model's comparison).
3. Position 1's `Scale` cell typed with the text of twice the factor it holds: the recipe differs from the
   one given in `ScaleFactor`'s first entry alone, which is twice what it was; with the first run looked
   at, `calc_refl()`: the model reduced once; the window's result is kept by the leg.
4. That cell typed with the text it held: the recipe is the one given (the model's comparison, each value's
   type included); then for each position `fileOpen`, `calc_refl()`, the curve written and held to the
   reference's hashes by K1's comparison; the model reduced twice in all.
5. The result kept at step 3 has `R` and `dR` twice step 4's first angle's (within 1e-12 relative), `Q` and
   `dQ` equal, and an `R` that is not 0 (amended at the build, as step 0's condition is).
6. No dialog was asked for and nothing was raised in a slot.

A failure names the manifest row, the position and the column, never an experiment, a sequence or a run.
The walk of one row is a function that is given the window, the recipe, the positions and the two functions
that give a run's path and compare a curve, as K9's is, so that a test can run it with stand-ins.

### The standing sentences these act with, and what holds for each

- K20, B5's table: "The reduction table is not available for LIQREF: its recipe is the old engine's
  options." Its text changes (B9); it is still said by `addRefList` where the dataset looked at is LIQREF's
  and no sequence is open, where the window's result is a LIQREF result under another dataset, and where
  the dataset is LIQREF's under a result that is not. **The input on which the old words and B8 meet:** a
  LIQREF dataset looked at, its LIQREF result, and a sequence open: K20's sentence then, an angle added (or
  its refusal said) now.
- K20, and K9's plan after it: each sentence of `NOT_AVAILABLE` "holds 'not available for LIQREF'": holds,
  with B9's text as amended at the build. **The input on which they meet:** K20's own test of the thirteen
  sentences, `tests/liqref_model_test.py::test_the_liqref_result`, which is outside the scope and stays as it
  is: green with the amended text, red with the dispatched one (both run at the Analyst's seat).
- K20 v2: after `automaticExtraction` of a LIQREF file "the table empty": MAGREF's list is empty, as K20 has
  it; where a sequence is open the table is the sequence's (D-3), and the assertion of K20's test that held
  it to no row is the scope's (item 6). **The input on which they meet:** no sequence open: 13 columns and
  no row (B10's seventh value).
- K20: "Cutting points is not available for LIQREF": holds; `stripOverlap` says it too where the table is
  the sequence's (B10).
- K11, B5: "MAGREF's lists are not cleared" by a LIQREF file opened: holds; K7 clears neither list.
- K9, B6: "It is the one place that puts the model's bands into the fields: a later work item that changes
  the recipe calls it": K7 calls it after each change (B7, B8).
- K9, B5: "one equal to what `bands(run)` gives writes nothing": holds, and B2 says the same of each member.
- K9, B7: "`Model.set_bands(run, ...)` with the members that differ": holds; the table is filled again after
  it (B10). **The input on which they meet:** K9's drag of the peak of the run looked at: the fields, the
  lines, the model and the row's two cells hold the same band.
- K9 v2, B6: "Leaving acts only where the mode was the sequence's [...] the four band plots are then drawn
  exactly as often as at the base": holds; B5 says the same of the table, and B10's last value holds it.
- K10, B2: the scope is opened where `will_reduce` is true: holds; B9 asks the same question to decide
  whether a sentence is remembered.
- K2, B2: "A recipe without runs [...] is refused": holds; B3 does not take the only angle out.
- The Declared scope, "MAGREF is not changed": the table for a dataset that is not LIQREF's is what the
  base's functions make it; B5's fourth value and B10's last one hold it.

### Type domains (what each changed path acts on)

- `rows`, `changed`: the settings as K4's reader gives them (V6, V7): each list absent, short, as long as
  the runs or longer; an entry of any type. A run that is None is shown empty and can be typed.
- `removed`, `moved`, `added`: every setting of `BY_POSITION` in each of its four kinds; one run and more.
- A cell's text: any text. A cell's change: the user's, `stripOverlap`'s and `scaleOnPlot`'s writes (B10
  stops these two), and the window's own filling (under `auto_change_active`).
- Deciding the table: no dataset; a dataset that is not LIQREF's; a LIQREF dataset with and without a
  sequence, of a run the sequence holds and of one it does not.

### What this work item does not claim

- A sequence started from a run: a sequence comes from a reduced file (R3); with none open, "Keep Item in
  List" says so.
- "Clear List" for a sequence: it is disabled while the table is the sequence's; another reduced file
  opened replaces the sequence.
- That a direct beam typed here is the right one, or is there: its name reaches the library, which reads
  that file in the sequence's direct-beam directory or says that it cannot. Giving a direct beam with its
  content and its origin is the direct beams' panel's.
- That an added angle's settings are right for it: it starts with what the sequence held for that position
  and, for the rest, with the position before's, its direct beam and its peak among them; the sentence says
  which, and the row shows them.
- The wavelength limits (`LambdaMin`, `LambdaMax`): carried with their angle through a change of the shape,
  not shown: the settings panel's. The low-resolution range: one for the sequence, K9's.
- A member the window does not take: shown empty, and not set here.
- What the library used as a factor with scaling between angles on, and the switch itself: the settings
  panel's. With that switch on, a factor typed for an angle after the first changes nothing of the curve:
  the library scales that angle to the one before.
- The wheel's scaling of an entry over the reflectivity, and the window's stitching: MAGREF's, not offered
  for LIQREF.
- The window's state file and "Reduce": they are the old engine's list's. A sequence is not kept over a
  restart, and saving is the export's.
- The selection of MAGREF's table over a visit of the sequence's: its items are put back, its current cell
  is not.
- "Seen by a scientist": group B's session.

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/sequence.py` (new) | `BY_POSITION`, `Row`, `rows`, `changed`, `removed`, `moved`, `added`, and the two functions of a number's text and a typed number |
| `quicknxs/liqref/model.py` | the five members after `set_bands`; one sentence's text |
| `quicknxs/main_gui.py` | the functions of the Declared scope |
| `gate/table_truth.py` (new), `gate/legs/ground_truth_window_table.py` (new) | the leg, `ORDER = 36` |
| `tests/liqref_sequence_table_test.py` (new) | T1 to T11 |
| `tests/liqref_window_seam_test.py`, and the other of the scope's item 6 | the assertions named there |

## 5. Failure-mode matrix

| Case | What happens | Clause |
|---|---|---|
| common: a number typed into a cell | the setting of that angle changes; one sentence; the sequence reduced again at the drawing | B7, B9 |
| common: the same value typed | nothing written, nothing said, nothing reduced | B2, B7 |
| common: a run opened and kept in the list | a new last angle; the sentence says where its settings came from | B8, B9 |
| common: a MAGREF file | the table, its actions and its drawings are the base's | B5, B10 |
| edge: a text that is no number; a value the setting does not take | the cell shows what the model holds; one sentence; no dialog | B7 |
| edge: one bound of the peak typed past the other | K9's refusal; the user types the other bound first | B7 |
| edge: a list of the settings longer than the runs | its tail stays through a move, moves down at a removal, and gives an added angle its entry | B3 |
| edge: a list shorter than the runs | a change of the shape is refused, naming it; a cell of it that holds the position can still be typed | B2, B3 |
| edge: the run looked at leaves the sequence (typed over, or removed) | K9's fields hold the window's own values; the table stays the sequence's | B7, B8 |
| edge: the first angle moved up, the only angle removed | one sentence; nothing changed | B8 |
| pathological: a run without its file | refused when it is typed or added, with the path | B4 |
| pathological: a direct beam's name with a path in it | refused | B2 |
| pathological: MAGREF's functions called while the sequence is shown | the table is made MAGREF's first, or the function returns | B10 |
| pathological: the reduction fails after a change | K10's sentence of the failed reduction; the settings stay as typed | K10 |

## 6. Red-Green seed

One test file, `tests/liqref_sequence_table_test.py`; the window's tests make the window as K9's do (its
delayed trigger answered at once and recorded, the dialogs stood in, the reduction a stand-in that counts
and keeps the recipe it is given), and a LIQREF dataset is an `LRDataset` made in the test.

| Test | Clause | What it asserts (the values are the clause's own) |
|---|---|---|
| T1 | B1 | B1's table and each value after it |
| T2 | B2 | each row of B2's values; each refusal's text, the arguments equal to a copy kept before; the library's choices are the ones B2's refusal names (read from the library, not written out twice) |
| T3 | B3 | each row of B3's values; each refusal; the arguments equal to a copy kept before |
| T4 | B4 | B4's values; with no recipe, `angles()` is `()` and each of the four raises |
| T5 | B5 | B5's table, step by step |
| T6 | B6 | B6's values; each header's text; the three tooltips; which cells can be typed |
| T7 | B7 | each row of B7's table; after each refusal the model equals a copy kept before |
| T8 | B8 | each row of B8's table |
| T9 | B9 | the two values; K20's sentence's new text |
| T10 | B10 | each of B10's values |
| T11 | B11 | the leg is found, named and ordered (36: after 35, before 40); the walk of one row with the window's reduction stood in and a made-up recipe of three runs: it holds; with a stand-in window whose table shows one wrong cell: it fails naming the row, the position and the column; with a stand-in reduction that ignores `ScaleFactor`: step 5 fails; **added at the build:** with a stand-in reduction whose first angle's `R` is below 0 throughout and follows the factor: the walk holds; with one whose first angle's `R` is 0 throughout: step 5 fails |

### On the facility

- Step 0, before building.
- The gate, with the new leg. `magref` green with no baseline recorded.
- **G1, reported in the request** (no path, no experiment, no run): for the first manifest row that has
  three runs or more, its stored file opened by "Load Extraction": the table's rows and columns; the last
  angle removed with "Remove", and each remaining angle's curve held to the reference by K1's comparison;
  that run's file opened and kept with "Keep Item in List": the sentence, with the settings' names and
  nothing of their values; one reduction after it without an error said; how often the sequence was reduced
  in all; and the seconds one reduction took in the window, to the whole second.

## 7. Mutate-once gate

Each mutation is made once, alone, and the test named goes red.

| # | Clause | Test | Mutation | What goes red |
|---|---|---|---|---|
| M1a | B1 | T1 | the method not lowered | row 1's method: `constanttof` |
| M1b | B1 | T1 | the one entry of `method_per_run` read by position | position 3's method |
| M1c | B1 | T1 | a truth value taken as a number | the scales of `[1, True, nan]` |
| M1d | B1 | T1 | an absent `tof_max` read as not taken | (0, 100000) |
| M2a | B2 | T2 | an equal value makes the absent list whole | `shift` 0 at position 3: `ThetaShift` is `[]` |
| M2b | B2 | T2 | a scale of 0 taken | its refusal |
| M2c | B2 | T2 | the method written as typed | `["meantheta", ...]` |
| M2d | B2 | T2 | a run of another position taken | the runs after `run` 9 at position 2 |
| M2e | B2 | T2 | a name with a separator taken | `../e.txt`'s refusal |
| M2f | B2 | T2 | the settings given are changed | `S` equal to its copy after position 2's `scale` |
| M3a | B3 | T3 | the tail moved with the positions | `DBname` after `moved(..., 3, 1)`: its fourth entry `d.txt` |
| M3b | B3 | T3 | `LambdaMax` left out of the lists | `[9.5, 9.7]` after `removed(..., 2)` |
| M3c | B3 | T3 | an added angle copies though the list holds its entry | the new row's beam: `d.txt` |
| M3d | B3 | T3 | the copied entry is the same object | `BkgROI`'s third entry after the fourth changed |
| M3e | B3 | T3 | the only angle removed | its refusal |
| M4a | B4 | T4 | a change made through `set_recipe` | `opened_curve` |
| M4b | B4 | T4 | a change reduces | `reductions` |
| M4c | B4 | T4 | a typed run's file not looked at | `set_angle(2, "run", 11)`'s refusal |
| M4d | B4 | T4 | the run written before its file is looked at | the runs after that refusal |
| M5a | B5 | T5 | MAGREF's cells not put back | the text of cell (0, 0): `r0c0` |
| M5b | B5 | T5 | the table decided by the model alone | 13 columns with the MAGREF file's data active |
| M5c | B5 | T5 | the table decided by K9's mode | 15 columns for run 100 |
| M5d | B5 | T5 | the new actions visible for MAGREF | their visibility at the third step |
| M5e | B5 | T5 | the items taken and put at every call | the fourth step's objects |
| M6a | B6 | T6 | a decimal shown with four places | row 2's `Scale`: `2.0` |
| M6b | B6 | T6 | the bold row not following the run looked at | the bold row after run 9 |
| M6c | B6 | T6 | the current cell lost at a filling | (1, 14) |
| M7a | B7 | T7 | a refused cell left as typed | the cell after `0`: `0.5` |
| M7b | B7 | T7 | K9's fields not asked again | `refXPos` after `Peak lo` 143: 147.5 |
| M7c | B7 | T7 | an equal value said and drawn | the drawings asked for after `2.0` |
| M7d | B7 | T7 | `Bg 3` written as the third of the sorted bounds | position 1's background after an entry `[153, 150, 133, 137]` and `Bg 3` typed `134`: `[153, 150, 134, 137]` |
| M8a | B8 | T8 | the current cell stays where it was after a move | the runs after two `Move Angle Up`: `[9, 7, 8]` |
| M8b | B8 | T8 | "Remove" takes the run looked at | the runs after it: `[7, 8]` |
| M8c | B8 | T8 | "Keep Item in List" adds to MAGREF's list too | `reduction_list` after it |
| M8d | B8 | T8 | the head acts whatever the window's result is | the runs after the made-up result's `addRefList`: `[7, 8, 9]` |
| M9a | B9 | T9 | the sentence of a change not remembered | said twice |
| M9b | B9 | T9 | remembered where nothing will be reduced | said once after the made-up scope |
| M10a | B10 | T10 | `clearRefList` leaves the table MAGREF's | 15 columns after it |
| M10b | B10 | T10 | `stripOverlap` writes its cell | `RB_Ymin` after it |
| M10c | B10 | T10 | `scaleOnPlot` writes its cell | what was said: nothing |
| M10d | B10 | T10 | the table not filled after K9's drag | row 1's `Peak lo`: `142` |
| M10e | B10 | T10 | `addRefList` writes MAGREF's row into the sequence's table | 13 columns and one row |
| M11a | B11 | T11 | the leg reads the cells through the program's own module | the stand-in window with one wrong cell |
| M11b | B11 | T11 | step 5 not asked | the stand-in reduction that ignores `ScaleFactor` |
| M11c | B11 | T11 | step 5 asks for an `R` above 0 (the condition as dispatched) | the stand-in below 0 throughout: the walk holds |
| M11d | B11 | T11 | step 5 without its last condition | the stand-in that is 0 throughout: step 5 fails |

## 8. Acceptance criteria

1. `pixi run gate` green on the facility, the leg `ground-truth-window-table` among its legs; `magref`
   green with `BASELINE_TREE` what it was.
2. Step 0's count in the ledger, and no stop of it open.
3. T1 to T11 green; each mutation of section 7 red once, recorded in the mutation ledger.
4. `git diff 3486569 -- quicknxs/liqref/model.py` shows the five members after `set_bands` and the one
   sentence; `quicknxs/liqref/bands.py`, `quicknxs/qreduce.py`, `gate/window_truth.py`,
   `gate/bands_truth.py`, `gate/legs/magref.py`, the two interface modules and the `.ui` files are not in
   the diff.
5. The existing tests pass as they are, but for the assertions the Declared scope names.
6. Nothing of the reference in the diff or in the request: the campaign's leak leg, and the request's text
   read once for a path, an experiment or a run.
7. G1 in the request.

## 9. Decisions

Each is this seat's, made for this work order, and is named in the draft request for the human.

- **D-1. The scale column is the library's factor, as asked; the window's stitching stays away from
  LIQREF.** The row's first question (section 1). What the library used, and the switch, are the settings
  panel's.
- **D-2. One number in a cell,** fifteen columns, as the table that exists has one number in a cell. A band
  is two cells and a background four.
- **D-3. The table is the sequence's while a LIQREF dataset is looked at and a sequence is open,** whether
  or not that dataset is a run of it: a run to be added is looked at before it is in the sequence. MAGREF's
  rows are kept as they are and put back.
- **D-4. The window's own actions serve the sequence:** "Keep Item in List" adds the run looked at as the
  last angle, "Remove" takes the current row's angle out, and two new actions move it. A run is replaced by
  typing over it, which keeps the angle's settings.
- **D-5. An added angle takes the sequence's own entry for its position where a list holds one, and the
  position before's elsewhere;** the sentence names both groups. Thirty of the reference's 45 sequences hold
  such entries.
- **D-6. "Clear List" does not close a sequence;** it is disabled while the table is the sequence's. The
  row asks for add, remove and reorder.
- **D-7. A run that comes into the sequence must have its file** in the sequence's raw directory: said when
  it is typed or added, not when the reduction fails.
- **D-8. A member the window does not take is shown empty and is not set here.**
- **D-9. The leg takes every row:** each cell against the leg's own reading, one move there and back, the
  first factor doubled and put back. Adding and removing are tests and G1: on the reference's sequences an
  angle taken out and put in again does not come back to the same settings (D-5).
- **D-10. The sentence of a change is said again when its drawing has ended,** K9's sentence included: it
  is how the window says what a change did.

## Clause, test, mutation (the table the gate audits)

| Clause | Tests | Mutations |
|---|---|---|
| B1 | T1 | M1a, M1b, M1c, M1d |
| B2 | T2 | M2a, M2b, M2c, M2d, M2e, M2f |
| B3 | T3 | M3a, M3b, M3c, M3d, M3e |
| B4 | T4 | M4a, M4b, M4c, M4d |
| B5 | T5 | M5a, M5b, M5c, M5d, M5e |
| B6 | T6 | M6a, M6b, M6c |
| B7 | T7 | M7a, M7b, M7c, M7d |
| B8 | T8 | M8a, M8b, M8c, M8d |
| B9 | T9 | M9a, M9b |
| B10 | T10 | M10a, M10b, M10c, M10d, M10e |
| B11 | T11 | M11a, M11b, M11c, M11d |

## Revision history

- **Draft notes — 2026-12-09 (A-135):** the row, the first question's facts, what was to design.
- **Staged — 2026-12-09 (A-140):** written against K9's first build (`dd61a4d`). The rules of B1 to B3 were
  run as a reference implementation with every value of the text (`scripts/analyst-k7-plan-values.py`, in
  the ledger), and the reference's forms were counted (V6).
- **Sealed and dispatched — 2026-12-09 (A-141), attempt 1 of 3:** read again at `3486569`, the tip K9 passed
  with; the reference implementation run on its tree, every value holding. What the seal settled: K9's
  second attempt changed two methods of the bands' mode and no place this text leans on (section 2's note);
  the widget's calls of B5 were run (V13); **B8's head got a second condition**, the window's result being a
  LIQREF result, after reading how the old engine's own loading calls `addRefList` (V14): without it, a file
  of the old engine loaded while a LIQREF run is looked at would add that run to the sequence. One value and
  one wrong build (M8d) hold it.
- **Amended at the build — 2026-12-09 (A-144), not an attempt:** on the Developer's three stops, each
  reproduced at the Analyst's seat on the build at `bb0c0fb`. **Where the dispatched text fell short:**
  (1) The last condition of step 0 and of B11's step 5, "an `R` above 0", was written to exclude an angle
  that is 0 throughout and excluded more: an angle below 0 throughout, where the relation tells as much. It
  reads "an `R` that is not 0" now, and has a value on each side, which it did not have (T11's two new
  stand-ins; M11c, M11d).
  (2) B9's text of K20's sentence did not hold the words K20's own test asks of every sentence of
  `NOT_AVAILABLE`: a standing sentence this plan did not list. The text holds them now; that test stays as
  it is and outside the scope.
  (3) D-3 changes what K20's v2 test finds in the table after `automaticExtraction` with a sequence open,
  and the scope did not name that assertion. It is named now (item 6), with its values (B10's seventh).
  Nothing else of B1 to B11 changes. **What the build does now:** the sentence's text in `model.py` and
  where K7's own test writes it out; the one assertion of K20's v2 test and its docstring's words; step 0
  once more with the condition as amended, its count beside the first; then B11's steps 3 and 5, T11's two
  new stand-ins, and M11b, M11c and M11d. **Type domains:** step 5's condition: a first angle above 0, one
  below 0 throughout, one 0 throughout; the sentence: the three states in which `addRefList` says it (the
  standing sentences); the assertion of K20's test: a sequence open, and none.
