# Plan: `liqref-display-bands` — the bands of a LIQREF run, drawn on the detector axis the library resolves along and set with the mouse

**Campaign:** `liqref` · **Leaf:** `liqref-display-bands` (K9; refs `triage/liqref-display-bands-v2`, `feature/liqref-display-bands`, `qa/liqref-display-bands`) ·
**Status:** v2 dispatched 2026-12-09, attempt 2 of 3. v1 was built at `dd61a4d`: the gate passed with the new
leg (45 identical), the review held G1 on the facility, and the turn, the bands' arithmetic, the fields, the
drags, the modes, the labels and the lines hold; the review gate rejected it on two small items of the
window's mouse and mode code (`todo.md` at `c2f46f3`). v2 continues from `c2f46f3`. Before that: dispatched
2026-12-09, attempt 1 of 3; amended at the build on the Developer's flag (V2 run; one pin added to T12): not
an attempt.
**Base:** `feature/liqref-open-reduced-file` at `5498d19` (K11's passing tip; it holds K10's line, K20's, K25's and K24's) ·
**PR:** draft; stacked on K11's request; only the human merges ·
**Requirement:** R8, R10 · **Review domains:** ui (block), numerical (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files, and existing ones in the places named: three of the program's, and the tests of
item 7.

1. `quicknxs/qreduce.py`: the class `LRDataset` alone: every dataset it makes is turned (B1). No line of
   `MRDataset`, `NXSData` or another class changes.
2. `quicknxs/liqref/bands.py` (new): the bands of a position read from a sequence's settings, the arithmetic
   between the window's fields and whole pixels, and a change of the bands (B3 to B5). No Qt, no library, no
   pyplot at import.
3. `quicknxs/liqref/model.py` (K20's, K10's, K11's): three new members of `Model`: `position`, `bands`,
   `set_bands` (B5), **as new lines directly after `_position`**; and the text of one sentence,
   `NOT_AVAILABLE["automatic regions"]` (B9). No other line changes.
4. `quicknxs/main_gui.py`: `__init__` (what the window keeps for B6 to B8), `plot_overview`, `plot_xy`,
   `plot_xtof`, `plot_projections` (B2, B10), `calcReflParams` (B6), `changeRegionValues` (B7), `plotPickX`,
   `plotPickY`, `plotPickXY`, `plotPickXToF`, `plotRelese` (B8), `_active_file_role` (B6), and new private
   methods. No other function.
5. `gate/bands_truth.py` (new) and `gate/legs/ground_truth_window_bands.py` (new): the leg (B11). They use
   `gate/window_truth.py`'s functions and do not change that file.
6. `tests/liqref_display_bands_test.py` (new).
7. Existing tests, in these places and no other:
   - `tests/test_event_h5.py`: the two tests that assert the shapes of a REF_L dataset, `test_ref_l_load`
     and `test_legacy_ref_l_histo_still_loads`: the turned shapes (B1).
   - `tests/liqref_window_seam_test.py` (K20's): what its table's row `calcReflParams` asserts (B6, B9).
   - `tests/liqref_model_test.py` (K20's): nothing, unless it holds the sentence's text; then that text.
   - a test of K10's or K11's that holds, as a list, every sentence the window said for a run of a
     sequence: K9's sentence (B9) at its place in that list.
   Each such change is named in the developer's notes with the line it replaces.

**Out.**

- The reduction table and a panel for the sequence's settings (typing the background's four numbers is
  theirs); the direct beams' panel; saving.
- The old engine's search for the peak and the regions (`quicknxs/qcalc.py`), for LIQREF and for MAGREF.
- `quicknxs/default_interface.py`, `quicknxs/docked_interface.py` and the `.ui` files: the texts of B2 are
  set by the window's code.
- `quicknxs/liqref/adapter.py`, `reduced_file.py`, `files.py`, `direct_beam.py`, `quicknxs/results.py`,
  `quicknxs/qio.py`, the library's copy, `pixi.lock`, the workflows, the other legs.
  `gate/legs/magref.py`: K9 records no baseline and does not change `BASELINE_TREE` (V11; step 0, (e)).
- The other existing test files: not changed. If one of them goes red, stop and say so in the logbook.

**MAGREF is not changed.** Where a clause below cannot be built without changing what the window does for a
dataset that is not LIQREF's, stop and say so in the logbook; the campaign's rule for that case is the
human's (charter, "MAGREF and LIQREF at odds").

## 1. Request and symptom

R8: "**The bands where the beam is.** The peak and background bands are drawn on the detector projection
along which LIQREF resolves the reflection, and can be set with the mouse." Done when "a band dragged in the
plot changes the setting; R1 still holds". The charter's row: "The window's band widgets and its projection
on the detector axis LIQREF resolves along, as K20 decided it; set with the mouse"; done when "a band dragged
in the plot changes the setting and R1 still holds; gate green; draft request".

**Today** (V1, V2, V13): for a LIQREF run the window's first detector axis, the one its peak and background
fields and its "X" projection act on, is the axis the library does not resolve along. The six band fields
are "left as they are": they show whatever the last file left, they are drawn as lines over a projection
they do not belong to, and no change of them reaches the sequence. The sequence's own bands, which the
library reduces with, are nowhere on the screen.

**After K9:** a LIQREF dataset is turned in the reader, so that the window's first axis is the one the
library resolves along, and each axis is named as the detector's. For a run of the open sequence the fields
and the lines show that position's bands from the sequence's settings; a band changed by a field or dragged
in a plot changes the setting, in whole pixels, and the sequence is reduced again at the next drawing (K10).
With nothing changed, and with a band changed and put back, the reduction gives the reference's numbers
(the leg of B11).

### What v2 asks

v1's build passes the gate; the review drove the window with matplotlib's own events and held G1 on the
facility. Two items block, each a few lines of the window's mouse and mode code (`todo.md` at `c2f46f3`):

1. **B8, the lost release.** B8 says that a motion with no button held ends a drag whose release did not
   arrive. The build tells "no button held" by `event.button`. Matplotlib gives a motion the button of the
   last press until a release has been processed (V14), so in the window that motion arrives with a button
   and the drag goes on. T8's made-up event did not pass through matplotlib.
2. **The scope's "MAGREF is not changed".** Leaving the bands' mode draws the four band plots at every call,
   also where the window was in its own mode already: a MAGREF file's `calcReflParams` draws four plots
   where the base draws none (V15).

v2 asks for these two, each with its way and its values, and for nothing else. What the review advised and
v2 does not take is under "Left as it is in v2".

## 2. Verified facts (read on 2026-12-09 at `5498d19`; "run" = run at the Analyst's seat, headless)

The runs are by three scripts of the campaign's ledger, on the tree of `5498d19`, with a home of its own
and no display: `scripts/analyst-k9-sample-facts.py`, `scripts/analyst-k9-library-band-facts.py`,
`scripts/analyst-k9-baseline-case-turned.py`. A fourth, `scripts/analyst-k9-plan-values.py`, holds the rules
of B3 and B4 as this text words them and asserts every number of B3, B4, B6, B7, B8 and B10 by them: a
reference for the arithmetic, not code for the subject. A fifth, `scripts/analyst-k9-pixel-numbering.py`, is
V2's run.

- **V1 (read).** The reader bins a file's events as `[x, y, time of flight]` with `x = id // n_y` and
  `y = id % n_y` (`MRDataset.devide_bin`: the counts of the pixel numbers, reshaped to the two dimensions it
  is given), `(n_x, n_y)` being `(256, 304)` for a REF_L file of the new format. A dataset's `xydata` is
  that array summed over time and transposed (`[y, x]`), its `xtofdata` the array summed over `y`; `xdata`
  is the mean of `xydata` over its first axis (a profile along `x`) and `ydata` over its second. The window
  draws `xdata` as its "X" projection and puts the peak and background lines on it.
- **V2 (read; the numbering run).** The library takes `xvals = event_id // n_y` and `yvals = event_id % n_y`
  (`binary_processing.py`, `get_y_tof`); its low-resolution range is on `x`, both ends in
  (`(xvals >= lowres[0]) & (xvals <= lowres[1])`); it bins `y` against time of flight. It then turns that
  array over and numbers its rows from `n_y - 1` down to 0 (`np.flipud`; `ypix = np.linspace(n - 1, 0, n)`),
  so a row's number is the file's `y` of that row. The peak band is `(ypix >= RB_Ymin[i]) & (ypix <=
  RB_Ymax[i])`. **Run** with made-up events at one pixel, x 100 and y 40, far from the middle of both axes:
  the library's binning holds them in row 40; with its rows turned over and numbered as its reduction numbers
  them, the row's number is 40, the band 38 to 42 holds all of them and the mirrored band 261 to 265 none.
  The window's reader (`MRDataset.bin_events`) holds the same events at index 40 along `y` and 100 along `x`,
  and turned as B1 says at index 40 of the first axis. The library's pixel number is the reader's index.
- **V3 (run).** That mask for 140 and 150 holds eleven pixels, 140 to 150. The library finds a bound's row by
  equality (`nr_tools.find_pixel_index`): 140 and 140.0 are found; 139.7, 304 and -1 raise `IndexError`. It
  asks so for `RB_Ymin` and `RB_Ymax` where the background is not subtracted, and for the outermost two of
  the background's numbers where it is.
- **V4 (run).** The library's sorter of a background entry (`NR_Reduction._background_roi_sorter(entry,
  ymin, ymax)`), with the peak 140 to 150:

  | entry | what it gives |
  |---|---|
  | `[133, 137, 153, 157]` | `[133, 137, 153, 157]`: two bands, 133 to 137 and 153 to 157 |
  | `[153, 150, 133, 137]` | `[133, 137, 150, 153]`: sorted |
  | `[137, 153, 0, 0]` and `[0, 0, 137, 153]` | `[137, 140, 150, 153]`: the two zeros are replaced by the peak's ends |
  | `[130, 135, 0, 0]` | `[130, 135, 140, 150]`: the second "background" band is the peak band itself |
  | `[137, 0, 153, 157]`, `[0, 0, 0, 0]` | `None` (the reduction then fails on it) |
  | `[137, 153]` | `[137, 153]` (the reduction then fails where it asks for the fourth) |

  Each band's ends are in (`(ypix >= b[0]) & (ypix <= b[1])`).
- **V5 (read, the literals run).** `data_x_range` is one pair for the sequence; `useBS` that is empty is
  made a list of ones (`if not self.config.useBS`); `RB_Ymin` or `RB_Ymax` shorter than the runs is refused.
  The library's class calls its binning with the literals `n_y=304` and `n_x=256`.
- **V6 (read).** The six band fields are `QDoubleSpinBox`es of one decimal: `refXWidth` 1.0 to 304.0,
  `refYWidth` 1.0 to 400.0, the four others 0 to 400.0. Each one's `valueChanged`, and the checkbox's
  `released`, goes to `changeRegionValues`. The old engine takes a band as the pixels
  `round(pos - width/2)` to `round(pos + width/2)`, both in; the lines stand at `pos -/+ width/2`.
- **V7 (read).** `changeRegionValues` asks for the reflectivity's drawing through the delayed trigger (a
  quarter of a second after the last change); for a LIQREF run the model then reduces where it is `pending`
  (K10). The four pick handlers answer a press and each motion with a button held; `plotRelese` answers the
  release.
- **V8 (read).** `plot_projections` sets the two projections' labels only where it makes the figures: where
  there was none, or the number of pixels of the first axis changed. A MAGREF file's first axis and a turned
  LIQREF file's of the new format both have 304.
- **V9 (read).** `_active_file_role` compares the active file's number, as text, with the keys of `ref_norm`
  and the numbers of `reduction_list`; `_applyRoleRegion` puts a role's kept region into the six fields when
  the role changes; `changeRegionValues` keeps the fields as the role's region. None of the three asks
  whether the dataset is LIQREF's. A file of the same role as the last one keeps what the fields hold.
- **V10 (run).** The repository's LIQREF sample, `tests/test_refl_histo.nxs` (the old format), as the base
  reads it: `data` `(304, 256, 2001)`, `xydata` `(256, 304)`, `xtofdata` `(304, 2001)`, `det_size_x` 0.2128,
  `det_size_y` 0.1792. With its first two axes exchanged: `data` `(256, 304, 2001)`; its sum over the second
  axis equals the file's `bank1/data_y_time_of_flight`; the transposed `xydata` equals the file's
  `bank1/data_x_y` as it stands. The profile along the file's `y` (256 pixels) has its largest value at 129
  and six pixels above a tenth of it; the one along `x` (304 pixels) has it at 150 and 36 such pixels: the
  narrow one is along `y`. The MAGREF sample, `tests/test1_histo.nxs`: `(304, 256, 114)`, `(256, 304)`,
  `(304, 114)`.
- **V11 (run).** The `magref` leg's fifth case, the LIQREF sample (`gate/magref_baseline.py`, `reduce_case`),
  with the dataset turned as B1 says: it raises `NotAvailable` with the same sentence, at the same place
  (`qio.py`, `extract_reflectivity`), as it does at the base. The old engine's two results that the case
  makes first are made without an error on the turned arrays.
- **V12 (run).** For the fields 130.2 and 5.4 the lower end is 127.5. By whole twentieths of a pixel, a tie
  taken upward: 128. By binary fractions (`math.floor(130.2 - 5.4/2 + 0.5)`) and by Python's `round`: 127.
- **V13 (read).** K20: `calcReflParams`, for a LIQREF dataset, says the sentence of "automatic regions",
  sets `y_bg` to 0 and returns; its test asserts that the search is not called and the six fields are what
  they were.
- **V14 (run for v2; matplotlib 3.10.8, the locked one, on a Qt canvas, events sent through
  `MouseEvent(...)._process()` as the canvas's own `mousePressEvent` and `mouseMoveEvent` send them).** What
  a handler receives:

  | Event | `event.button` | `event.buttons` |
  |---|---|---|
  | a press of the left button | 1 | `None` |
  | a motion, the left button held (`buttons={MouseButton.LEFT}`, as the canvas gives it) | 1 | the set of the left button |
  | a motion, no button held, no release before it (`buttons=set()`) | 1, the last press's | the empty set |
  | a motion made without `buttons` | 1 | the empty set: matplotlib puts it there for every motion |
  | a release of the left button | 1 | `None` |
  | a motion after the release | `None` | the empty set |

  The canvas gives a motion `buttons` from the toolkit's own state at that moment; it gives a press none.
- **V15 (run for v2, at `5498d19` and at `dd61a4d`).** The repository's MAGREF file active: over five
  `calcReflParams`, the calls of `draw` on `x_project`, `y_project`, `xy_overview` and `xtof_overview` are
  none at `5498d19` and five of each at `dd61a4d`; over one more `fileOpen` of that file, one of each at
  `5498d19` and two of each at `dd61a4d`. At `dd61a4d`, in sequence mode with the projections drawn, the
  MAGREF file's data made active again: the `calcReflParams` that leaves the mode draws each of the four
  once and the two lines more are then not visible; the next `calcReflParams` draws each once again; a
  LIQREF dataset of no sequence made active after that, and five `calcReflParams` more: six of each.

## Step 0 — before building, on the facility

This seat has no facility data and cannot run the library's class. B1 rests on the recipes' pixel numbers
being indices of the file's `y` as the base's reader counts it. With a script of the campaign's ledger
(`scripts/developer-k9-step0.py`), on the tree of `5498d19`, for each position of each manifest row, the
run read by the base's reader (`NXSData(path, use_caching=False)[0]`):

- (a) `P = ydata` (today's profile along the file's `y`); `lo`, `hi` the recipe's peak band at the position;
  `s0 <= s1 <= s2 <= s3` its background entry as V4's sorter gives it. Does the largest value of
  `P[s0 .. s3]` lie at an index within `lo .. hi`? Counted: yes, no.
- (b) the same asked of `P` read backwards (`P[::-1]`). Counted.
- (c) `X = xdata` and the recipe's `data_x_range`, `x0 .. x1`: does the largest value of `X` lie within?
  Counted.
- (d) for each of the four groups of B3, the positions it takes and the positions it does not; and, of the
  background entries, how many hold no zero and how many two.
- (e) the `magref` leg's fifth case, by this seat's script (`scripts/analyst-k9-baseline-case-turned.py`
  of the ledger, which makes the case as the recorder does, as it is and with B1's turn put on in its own
  process): the two outcomes, and whether each is the outcome the baseline's record holds for that case.

The counts go to `plans/liqref-display-bands-step0.md` in the ledger: no path, no experiment, no run.
**If (a) holds for fewer than nine positions in ten, or (b) holds for as many as (a), or one of (e)'s two
outcomes is not the record's: stop, and say so in the logbook before building.** The axis, its direction or
V11 is then not what this text says, and this text is amended. A position that (d) finds not taken is not a stop: it is
counted, and B11 says what the leg does with its row.

**What step 0 could not tell** (the Developer's flag at the build, 2026-12-09). On this instrument every
peak's centre lies within ten pixels of the detector's middle, so the profile read backwards keeps its
largest value inside most peak bands: (a) and (b) nearly agree, and the data tells the direction only
weakly. The direction is V2's, run with made-up events far from the middle, and pinned by T12.

## 3. Design — behaviours

Words used below, each with the test that decides it. **A LIQREF dataset:** `results.is_liqref(dataset)`.
**The dataset looked at:** the active file's first channel (K20's rule in `_not_for_liqref`); **its run:**
that dataset's `number`. **A run of the sequence:** `Model.position(run)` is not None (B5). **Sequence
mode:** the dataset looked at is a LIQREF dataset and its run is a run of the window's model's sequence;
**window mode:** every other case, no file included. **The resolved axis:** the file's `y` (V2); **the
other axis:** the file's `x`. **A whole pixel:** an `int` that is not a `bool`, or a `float` whose
`is_integer()` is true. **`RESOLVED` = 304, `ACROSS` = 256:** the library's own two numbers (V5), constants
of `bands.py`. **The model is what it was:** its recipe, what it keeps for it (the kept result,
`reductions`), `opened_curve` and `opened_said` are what they were before the call.

### B1 — a LIQREF dataset is turned in the reader

Every dataset `LRDataset.from_histogram`, `LRDataset.from_event` and `LRDataset.from_event_h5` return is
turned, once, by one function of the class, after everything else those constructors do (the dead-time
correction of `from_event_h5` included); `None` stays `None`.

| Member | Turned |
|---|---|
| `data` | its first two axes exchanged: `[file y, file x, time of flight]` |
| `xydata` | `data` summed over time, transposed: `[file x, file y]` |
| `xtofdata` | `data` summed over its second axis: `[file y, time of flight]` |
| `det_size_x`, `det_size_y` | exchanged |
| the two active areas (what `_active_area_x` and `_active_area_y` hold, `None` included) | exchanged |

Nothing else of the dataset changes: `dpix`, the angles, the logs, the counts, the charge, `tof_edges`. The
index along the first axis is the file's `y`, counted as the file counts it: not reversed.

**Values (V10).** The sample: `data.shape == (256, 304, 2001)`, `xydata.shape == (304, 256)`,
`xtofdata.shape == (256, 2001)`; `xtofdata` equals the file's `bank1/data_y_time_of_flight`, `xydata` the
file's `bank1/data_x_y` as it stands, `data` the file's `bank1/data` with its first two axes exchanged;
`(det_size_x, det_size_y) == (0.1792, 0.2128)`; the largest value of `xdata` is at 129. The MAGREF sample:
the three shapes of V10, and `(det_size_x, det_size_y) == (0.2128, 0.1792)`.

**Wrong builds, named.** `xtofdata` left as the parent made it: `(304, 2001)` for the sample. The sizes not
exchanged: `det_size_x / xydata.shape[1]` is 0.2128/256 for the sample, not 0.0007. The turn in
`from_histogram` alone: a dataset from `from_event` or `from_event_h5` keeps the parent's axes. A dataset
of `from_event_h5` turned twice, once where the parent's result comes back and once more after the
correction: the parent's axes again. The first axis reversed: the sample's largest value at 126, not 129.

### B2 — each axis is named as the detector's

For a LIQREF dataset the window names the detector's axis wherever it names an axis in pixels. The texts
for a dataset that is not LIQREF's are the ones it has.

| Where | Not LIQREF (as it is) | LIQREF |
|---|---|---|
| `xy_overview` and each plot of the "X vs Y" tab: x label | `x [pix]` | `detector y [pix]` |
| the same plots: y label | `y [pix]` | `detector x [pix]` |
| `xtof_overview` and each plot of the "X vs ToF" tab: y label | `x [pix]` | `detector y [pix]` |
| `x_project`: x label | `x [pix]` | `detector y [pix]` |
| `y_project`: x label | `y [pix]` | `detector x [pix]` |
| `label_4`, the row of `refXPos` and `refXWidth`: text; tooltip | `X`; `X Pixel Window` | `Det Y`; `Detector Y pixel window: the axis LIQREF resolves along` |
| `label_3`, the row of `refYPos` and `refYWidth`: text; tooltip | `Y`; `Y Pixel Window` | `Det X`; `Detector X pixel window: LIQREF's low-resolution range` |
| the checkbox `bgActive`: text | `BG X` | `BG Det Y` |

With the angles' option (`tthPhi`) the two labels of an X-Y plot are the angles', as they are. The plots'
labels are set at each drawing, and the three texts of the form each time a file becomes active: not only
where a figure is made (V8).

**Value.** A MAGREF file, then a made-up LIQREF dataset whose first axis has 304 pixels, then the MAGREF
file again: `x_project`'s label is `x [pix]`, `detector y [pix]`, `x [pix]`; `label_4`'s text `X`, `Det Y`,
`X`. A build that sets the label where the figure is made shows `x [pix]` three times.

### B3 — the bands of a position, read from the settings

`bands.read(settings, position)` gives a `Bands` of four members, each a value or `None` ("not taken").
`position` is a whole number of 1 or more (else K2's `LiqrefError`); "the entry" of a list is the one at
`position - 1`. Numbers are given as `int`s.

| Member | Taken where | Value |
|---|---|---|
| `peak` | `RB_Ymin` and `RB_Ymax` are lists (or tuples) that hold the position; the two entries are whole pixels `lo`, `hi` with `0 <= lo < hi <= 303` | `(lo, hi)` |
| `background` | `BkgROI` is a list that holds the position; its entry is a list (or tuple) of exactly four whole pixels, each within 0 to 303; none of them is 0, or exactly two are | the four, in the entry's order |
| `subtract` | `useBS` is absent, `None` or an empty list: `True` (V5). `useBS` is a list that holds the position and its entry is a `bool` or an `int`: the entry's truth | `True` or `False` |
| `low_resolution` | `data_x_range` is a list (or tuple) of exactly two whole pixels `x0`, `x1` with `0 <= x0 < x1 <= 255` | `(x0, x1)` |

`bands.bounds(background, peak)` gives the four numbers the library's sorter gives (V4): the four sorted,
where none is 0; where two are 0, the two that are not and the peak's two ends, sorted; `None` where
`background` is `None`, or two are 0 and `peak` is `None`.

**Values.** With `RB_Ymin = [140, 141.0]`, `RB_Ymax = [150, 151]`, `BkgROI = [[153, 150, 133, 137], [137,
153, 0, 0]]`, `useBS = [1, 0]`, `data_x_range = [50, 200]`: position 1: `(140, 150)`, `(153, 150, 133,
137)`, `True`, `(50, 200)`, bounds `(133, 137, 150, 153)`; position 2: `(141, 151)` (both `int`), `(137,
153, 0, 0)`, `False`, `(50, 200)`, bounds `(137, 141, 151, 153)`; position 3: `None`, `None`, `None`, `(50,
200)`. Not taken, each alone: `RB_Ymin` entry `140.5`; `True`; `150` with `RB_Ymax` entry `150` (not below);
`RB_Ymax` entry `304`; a `BkgROI` entry `[137, 153]`, `[137, 0, 153, 157]`, `[0, 0, 0, 0]`, `[133, 137, 153,
304]`, `[133.5, 137, 153, 157]`; `useBS` entry `"1"` or `1.0`; `data_x_range` `[50, 256]`, `[200, 50]`,
`[50, 200, 0]`, absent.

### B4 — between the fields and whole pixels

`bands.ends(center, width, last)` gives `(lo, hi)`, the band a pair of fields holds:

1. `center` and `width` are taken to the tenth nearest to each (`P = round(center * 10)`, `W = round(width
   * 10)`: the fields hold one decimal);
2. `lo = (2*P - W + 10) // 20` and `hi = (2*P + W + 10) // 20`, in whole-number arithmetic: the whole pixel
   nearest to `center -/+ width/2`, a tie taken upward;
3. held to the axis: `lo = min(max(lo, 0), last - 1)`, then `hi = min(max(hi, lo + 1), last)`.

`bands.fields(lo, hi)` gives `((lo + hi) / 2, hi - lo)`. `bands.bound(x, last)` gives a background's bound
from a place on the axis: `min(max(floor(x + 0.5), 1), last)`: never 0, which the library reads as "no
number here" (V4). `last` is 303 on the resolved axis and 255 on the other.

| `center`, `width` (`last` 303) | `ends` | `fields` of it |
|---|---|---|
| 145.0, 10.0 | 140, 150 | 145.0, 10.0 |
| 145.0, 11.0 | 140, 151 | 145.5, 11.0 |
| 145.3, 10.0 | 140, 150 | 145.0, 10.0 |
| 145.5, 10.0 | 141, 151 | 146.0, 10.0 |
| 130.2, 5.4 | 128, 133 | 130.5, 5.0 |
| 2.0, 10.0 | 0, 7 | 3.5, 7.0 |
| 301.0, 10.0 | 296, 303 | 299.5, 7.0 |
| 350.0, 10.0 | 302, 303 | 302.5, 1.0 |
| 0.2, 1.0 | 0, 1 | 0.5, 1.0 |

`bound`: 0.2 gives 1; -3.2 gives 1; 153.4 gives 153; 155.5 gives 156; 400.0 gives 303.

**Wrong builds, named.** Python's `round` for the ends (ties to the even number): 145.0 and 11.0 give 140
and 150. Binary fractions: 130.2 and 5.4 give 127 (V12). No hold to the axis: 301.0 and 10.0 give 306, which
the library does not find (V3). A background's bound of 0.

A line stands on the centre of a band's end pixel, as the base's lines do, and both end pixels are in the
band (V3: 140 to 150 are eleven pixels).

### B5 — the model: a position's bands, and a change of them

New members of `Model`, directly after `_position`:

- `position(run)`: what `_position(run)` gives. It reduces nothing.
- `bands(run)`: `bands.read` of the kept recipe's settings at `position(run)`; `None` where `run` is not a
  run of the sequence (no recipe included). It reduces nothing and does not raise for a run.
- `set_bands(run, peak=None, background=None, subtract=None, low_resolution=None)`: the bands of the first
  position that holds `run` are changed, as a whole or not at all; it returns `bands(run)` as it then is.

`set_bands`, in this order:

1. no recipe, or `run` not a run of the sequence: K2's `LiqrefError`; the model is what it was.
2. Each argument that is not `None` is checked, all of them before anything is changed. A refusal is K2's
   error, names the argument, and leaves the model what it was.

   | Argument | Taken where | Written |
   |---|---|---|
   | `peak=(lo, hi)` | two whole pixels, `0 <= lo < hi <= 303`; `RB_Ymin` and `RB_Ymax` are lists that hold the position | the two entries, as `int`s |
   | `background=(a, b, c, d)` | four whole pixels, each within 0 to 303, none of them 0 or exactly two; `BkgROI` is a list that holds the position | the entry: a list of the four `int`s, in the order given |
   | `subtract` | a `bool`; `useBS` is absent, `None` or empty (it is then made `[1] * len(runs)` first), or a list that holds the position | the entry: `1` or `0` |
   | `low_resolution=(x0, x1)` | two whole pixels, `0 <= x0 < x1 <= 255` | `data_x_range`: `[x0, x1]`, added where the settings do not hold it |

3. An argument equal (`==`) to what `bands(run)` gives now for its member writes nothing.
4. What is written is written into the kept recipe's settings; a setting no written argument names is equal
   to what it was and of the same types (the model's own comparison of two recipes). The recipe's runs,
   experiment and two directories are what they were. `opened_curve` and `opened_said` are what they were
   (the recipe is not set through `set_recipe`). Nothing is reduced: `reductions` is what it was.
5. After a call that wrote something the model is `pending`. After a call that wrote nothing, the kept
   result is still the recipe's: `pending` is what it was.

**Values.** The recipe of B3's values, reduced once (a stand-in), then: `set_bands(run1, peak=(141, 151))`:
`RB_Ymin == [141, 141.0]` and its second entry is still a `float`; `BkgROI`, `useBS`, `data_x_range`
equal and of the same types; `pending`; `reductions == 1`. Then `set_bands(run1, peak=(140, 150))`: the
recipe is the first one again by the model's comparison. `set_bands(run2, peak=(141, 151))` on the first
recipe, reduced: nothing written (`141 == 141.0`), the entry still a `float`, not `pending`. `set_bands(run2,
subtract=True)`: `useBS == [1, 1]`. With `useBS` absent and three runs, `set_bands(run2, subtract=False)`:
`[1, 0, 1]`. `set_bands(run1, peak=(141, 151), background=(133, 137, 153, 0))`: refused for the background
(one zero), and the peak is not written: `RB_Ymin[0]` is still 140. `set_bands(run1, low_resolution=(60,
190))`: `data_x_range == [60, 190]`, and `bands(run2)` gives it too (it is one for the sequence).

### B6 — sequence mode, entered and left

The window decides the mode in one new method; `calcReflParams` calls it first, for every dataset. It is
the one place that puts the model's bands into the fields: a later work item that changes the recipe calls
it.

**Entered** (from window mode). The window keeps what the six fields `refXPos`, `refXWidth`, `refYPos`,
`refYWidth`, `bgCenter`, `bgWidth` and the checkbox `bgActive` hold: the window's own values.

**In it,** each time a run of the sequence becomes active:

- `refXPos`, `refXWidth`, `refYPos` and `refYWidth` do not track the keyboard (`keyboardTracking` false): a
  typed value is taken when it is entered;
- `bgCenter` and `bgWidth` are disabled. Their tooltip: `LIQREF's background is two bands: 133 to 137 and
  153 to 157. Drag a bound on the projection.` with the four numbers of `bounds`; where there are none:
  `LIQREF's background is not shown for this run.`;
- under `auto_change_active`: `refXPos`, `refXWidth` hold `fields(lo, hi)` of the peak; `refYPos`,
  `refYWidth` hold `fields(x0, x1)` of the low-resolution range; `bgActive` is checked where `subtract` is
  true;
- a member that is not taken: its fields (the checkbox, for `subtract`) are disabled and hold what they
  held;
- the sentence of B9 is said;
- `y_bg` is 0, the old engine's search is not called, and `calcReflParams` returns (K20's B5, as it is).

Becoming active writes nothing to the model: its recipe is what it was, and nothing is reduced by it.

**Left** (the dataset looked at is no run of the sequence; or the model refused a change, B7). Before
anything else `calcReflParams` does: the four fields track the keyboard again; the six fields and the
checkbox are enabled; the two tooltips are the form's own (`Center of region used for extraction`, `Width of
region used for extraction`); the window's own values are put back under `auto_change_active`; the lines
that only sequence mode draws are not visible (B10). From one run of the sequence to another the mode is not
left in between.

For a LIQREF dataset, in either mode, `_active_file_role` gives `None`: the window's two role regions are
neither read nor written for it (V9).

**Values.** Fields 101.5, 17.0, 120.0, 55.0, 30.0, 8.0 and the checkbox not checked. A run of a sequence
with peak 140 to 150, low-resolution range 50 to 200, `subtract` true becomes active: 145.0, 10.0, 125.0,
150.0; `bgCenter` 30.0 and `bgWidth` 8.0, disabled; checked. A second run of it, peak 141 to 152: 146.5,
11.0. Then a LIQREF dataset of no sequence: 101.5, 17.0, 120.0, 55.0, 30.0, 8.0, not checked, all enabled,
the four tracking the keyboard, and K20's sentence. With `ref_norm` holding the first run's number as a key
and `region_db` a region of other numbers: the fields are the sequence's as above, and `region_db` is what
it was.

**Wrong build, named.** The window's own values not kept: the fourth step shows 146.5 and 11.0, and a MAGREF
file of the role the last one had is then reduced with LIQREF's bands (V9).

### B7 — a field changed in sequence mode

`changeRegionValues`, where `auto_change_active` is false and the mode is the sequence's, does this and
nothing of what it does in window mode (the lines exist or not):

1. the peak's ends are `ends(refXPos, refXWidth, 303)`, the low-resolution range's `ends(refYPos,
   refYWidth, 255)`, `subtract` is the checkbox's state; a member that is not taken is not read;
2. the four fields are written again with `fields` of those ends, under `auto_change_active`: what they
   show is what is taken;
3. the lines are moved (B10);
4. unless a band is being dragged (B8): one `Model.set_bands(run, ...)` with the members that differ from
   the model's, and no call where none differs; where the model wrote something, the sentence of B9;
5. unless a band is being dragged: `self.trigger('initiateReflectivityPlot', False)`, as the base does. K10
   reduces at that drawing where the model is `pending`, under its own scope (R10).

Where the model refuses (K2's error): the sentence `LIQREF: the bands are not changed: <the error>` at INFO
through `_say_liqref`, no dialog; then the mode is decided again (B6).

**Values.** Peak 140 to 150. `refXPos.setValue(145.3)`: the field holds 145.0, the model's recipe is what it
was, the drawing is asked for once, `reductions` is what it was. `refXPos.setValue(146.0)`: the model's peak
is 141 to 151, once; the drawing is asked for; `reductions` grows by one at it. `refXWidth.setValue(11.0)`
from 145.0 and 10.0: 140 to 151, and `refXPos` holds 145.5. The keys `1`, `4`, `1` typed into `refXPos`: the
model is what it was after each; the Return key: one change. In window mode the same keys change the
field's value at each key, as they do today.

### B8 — the mouse in sequence mode

The four handlers act through the fields with the arithmetic they have (the peak's centre by the left
button and its width by the right; the nearer end of the other axis's band), and B7 takes what the fields
then hold. Three things differ in sequence mode.

**(a) The background's bounds.** The bounds that can be taken are the entry's numbers that are not 0: four,
or two. On `x_project` (by `event.xdata`) and on `xtof_overview` (by `event.ydata`) a left press takes the
nearest of the peak's centre `(lo + hi) / 2` and each such bound; at equal distance the centre, then the
bounds in the entry's order. What is taken is held until the release. A bound that is held follows the
mouse as `bound(x, 303)`; the entry's other numbers are what they were. Where `background` is not taken, a
left press takes the centre.

**(b) A drag changes the model once.** While a button is held, the fields, the shown bands and the lines
follow the mouse; `Model.set_bands` is not called and the reflectivity's drawing is not asked for. At the
release (`plotRelese`): one `Model.set_bands` with the members that differ from the model's, the sentence
of B9, and `self.trigger('initiateReflectivityPlot', False)`; where nothing differs, neither. A motion with
no button held, after a drag whose release did not arrive, ends the drag as the release does.

**(c)** A member that is not taken is not moved by the mouse.

**Values.** Peak 140 to 150, background `[133, 137, 153, 157]`, low-resolution range 50 to 200.

| Gesture | During it | At the release |
|---|---|---|
| `x_project`: left press at 152.6, motions to 154.4 and 155.5 | the bound 153 is held (distances: centre 7.6; 133: 19.6; 137: 15.6; 153: 0.4; 157: 4.4); shown: 154, then 156; `set_bands` not called; no drawing asked for | `set_bands(run, background=(133, 137, 156, 157))`, once; the drawing asked for once; `reductions` grows by one |
| `x_project`: left press at 146.0, motion to 147.2 | the centre is held; the fields hold 147.0 and 10.0 | `set_bands(run, peak=(142, 152))` |
| `x_project`: right press at 151.0 | the fields hold 145.0 and 12.0 | `set_bands(run, peak=(139, 151))` |
| `xtof_overview`: left press with `ydata` 137.3, motion to 135.8 | the bound 137 is held; shown: 136 | `set_bands(run, background=(133, 136, 153, 157))` |
| `y_project`: left press at 52.2, motion to 60.4 | the fields hold 130.0 and 140.0 | `set_bands(run, low_resolution=(60, 200))` |
| `x_project`: left press at 145.0 and a release, nothing moved | the fields hold 145.0 and 10.0 | no call, no drawing asked for |
| a press and a motion on `x_project`, then a motion with no button, no release | | at that motion: as a release |

With the entry `[137, 153, 0, 0]`: the bounds that can be taken are 137 and 153; the lines stand at 137,
140, 150 and 153; the peak moved to 141 to 151 moves the two inner lines, and the entry is not written.

### B9 — what is said

One sentence at INFO through `_say_liqref` when a run of the sequence becomes active, and after each change
the model wrote: `LIQREF run <run>, position <p> of <n>: `, then three parts joined by `; ` (the peak; the
background with whether it is subtracted; the low-resolution range), then a full stop. `<n>` is the number
of the sequence's runs.

| Part | Its text |
|---|---|
| the peak | taken: `peak 140 to 150`. Not taken: `peak not shown (RB_Ymin and RB_Ymax hold no two whole pixels within 0 to 303 at this position, the first below the second)` |
| the background | `bounds` gives four numbers: `background 133 to 137 and 153 to 157`. The background is not taken: `background not shown (BkgROI holds no four whole pixels within 0 to 303 at this position, none of them 0 or two of them 0)`. It is taken, two of its numbers are 0 and the peak is not taken: `background not shown (it lies against the peak band, which is not shown)` |
| whether it is subtracted, written directly after the background's text | `, subtracted`; `, not subtracted`; where `subtract` is not taken: `, useBS at this position is neither a truth value nor a whole number` |
| the low-resolution range | taken: `low-resolution range 50 to 200, one for the sequence`. Not taken: `low-resolution range not shown (data_x_range holds no two whole pixels within 0 to 255, the first below the second)` |

**Value.** `LIQREF run 7, position 1 of 3: peak 140 to 150; background 133 to 137 and 153 to 157,
subtracted; low-resolution range 50 to 200, one for the sequence.`

For a LIQREF dataset of no sequence, K20's sentence of "automatic regions" is said as it is today, and its
text becomes: `The automatic search for the peak and the regions is not available for LIQREF: a LIQREF
run's bands are its sequence's settings; for a run of no sequence the band widgets are left as they are.`
For a run of a sequence that sentence is not said: K9's is.

### B10 — the lines

In sequence mode every band line stands at a number of the shown bands (the model's; during a drag, what the
mouse holds), and none at a value of `bgCenter` or `bgWidth`.

| Plot | The visible lines that are not its curve or image |
|---|---|
| `x_project` | vertical: the centre `(lo + hi) / 2`, `lo`, `hi`, and the four numbers of `bounds` |
| `y_project` | vertical: `x0`, `x1`; horizontal: the base's level line, at `y_bg` |
| `xy_overview` (pixels, not angles) | vertical: `lo`, `hi`; horizontal: `x0`, `x1` |
| `xtof_overview` | horizontal: `lo`, `hi`, and the four numbers of `bounds` |

Each line has the colour the base gives its kind on that plot; the two lines more that the background needs
on `x_project` and on `xtof_overview` have the colour of the base's background lines there. A member that is
not taken has no visible line. In window mode the lines are the base's, at the fields' values, and the two
lines more that sequence mode draws on `x_project` and on `xtof_overview` are not visible.

**Value.** Peak 140 to 150, background `[133, 137, 153, 157]`, range 50 to 200: `x_project`'s visible
vertical lines stand at 133, 137, 140, 145, 150, 153, 157; `xtof_overview`'s horizontal ones at 133, 137,
140, 150, 153, 157. Then a LIQREF dataset of no sequence, the fields 101.5, 17.0, 30.0, 8.0: `x_project`'s
at 26, 34, 93, 101.5, 110.

### B11 — the leg `ground-truth-window-bands`

`gate/legs/ground_truth_window_bands.py`, `ORDER = 35`: after K11's leg (33), before the leak leg (40). Its
row function is in `gate/bands_truth.py` and uses `gate/window_truth.py`'s functions as they are. For every
manifest row, the window made and its model given the row's recipe as K20's leg does:

1. for each position, in the sequence's order: `fileOpen(path, do_plot=False)`. Then: the model's recipe is
   the one given (the model's own comparison) and `reductions == 0`; `refXPos` and `refXWidth` hold
   `fields` of the recipe's peak at the position, `refYPos` and `refYWidth` of its `data_x_range`, and
   `bgActive` its `useBS`.
2. with the last position's run active and its peak `lo` to `hi`: the peak is moved by one pixel through
   the window's own handler: `plotPickX` with a made event of the left button at `(lo + hi) / 2`, then one
   at `(lo + hi) / 2 + 1` (`- 1` where `hi` is 303), then `plotRelese`. Then: the model's recipe differs
   from the one given in `RB_Ymin` and `RB_Ymax` at that position, each by that one pixel, and in nothing
   else. `calc_refl()`: `reductions == 1`, and that position's curve, written as K2's leg writes a curve, is
   **not** the reference's by K1's comparison.
3. the peak is moved back the same way: the recipe is the one given. Then for each position:
   `fileOpen(path, do_plot=False)`, `calc_refl()`, the curve held to the reference's hashes by K1's
   comparison; `reductions == 2`.
4. No dialog was asked for and nothing was raised in a slot, as K20's leg holds it.

A row with a position whose peak, low-resolution range or `subtract` B3 does not take fails and says which
member, by the manifest row and the position. A failure names the manifest row and the position, never an
experiment, a sequence or a run. The leg reduces each row twice.

### The standing sentences these act with, and what holds for each

| The standing sentence | What holds |
|---|---|
| K20, D-1: "a LIQREF dataset is turned in the reader, so that the axis the reflection is resolved along is the window's first axis ... The change is local to the reader of LIQREF files, and no class of MAGREF's is touched ... the axes' labels must say which detector axis each is; and the reader's tests of shapes change there" | built here: B1, B2, and the two tests of `tests/test_event_h5.py` |
| K20, B5: for a LIQREF dataset "the band widgets are left as they are" | holds for a LIQREF dataset of no sequence. For a run of a sequence the fields show its bands (B6). **The input on which the two meet:** a LIQREF run that is active when its sequence is closed or replaced by one that does not hold it. At the next file that becomes active the mode is left and the window's own values are put back |
| K20: `calcReflParams` for a LIQREF dataset does not call the old engine's search, and sets `y_bg` to 0 | holds, in both modes |
| K20: `NOT_AVAILABLE` is "the closed list of the sentences"; each holds "not available for LIQREF" | holds: one sentence's reason is changed, its key and the list are what they were |
| K20: a LIQREF sentence is said "at INFO: the status bar, no dialog"; inside a busy scope the last one is said once more when the scope ends | holds: K9's sentences are said through `_say_liqref`. **The input on which K9's meets K10's and K11's:** a file opened by "Load Extraction". K9's sentence is said when the first run becomes active, K10's where the result has no points, K11's summary last: the status bar ends on K11's, and each is a line of the log |
| K10, D-2: "the scope is opened where a reduction will run, and nowhere else" | holds: K9 opens no scope. A changed band makes the model `pending`; K10's scope opens at the drawing |
| K10, B1: `pending` "reduces nothing"; a kept result stands until the recipe changes | holds. **The input on which it meets B5:** a band set to the value it has. Nothing is written, `pending` is what it was, nothing is reduced |
| K10, B3: "`set_recipe` empties both" (the opened file's curve and its sentence) | holds for `set_recipe`. A change of the bands is not one: the opened file's curve stays, and the new curve is drawn over it |
| K20, K10: a run is taken at "the first position of the sequence that holds" it | holds: the bands shown and changed are that position's |
| K11, B6: an opened sequence's first run is opened by `fileOpen` | holds, and is what makes the opened sequence's bands appear: the run becomes active |
| the base, `changeRegionValues`: "a subsequent change can occur without several replots" (the delayed trigger) | holds for a field. A drag asks for no drawing until its release: a LIQREF drawing reduces the sequence |
| the base, `_applyRoleRegion`: "reloading a file of the same role leaves user-tuned / auto-fit values intact" | holds for MAGREF across a LIQREF sequence: the window's own values are kept and put back (B6) |
| R10: "A LIQREF reduction is acknowledged at once" | holds by K10's scope; K9 adds no reduction outside it |

### Type domains (what each changed path acts on)

- the dataset looked at: none; MAGREF's; LIQREF's of no sequence; a run of the sequence, at one position;
  at two (the first is taken); several files summed (its number is a list: window mode).
- a file's format, for B1: the old histogram format; the old event format; the new format.
- each of the four members at the position: taken; not taken, each form of B3's values.
- a background entry: four numbers, sorted or not; two numbers and two zeros.
- a field's value: on a whole pixel's centre; between two; a tie; beyond the axis.
- how a field changes: `setValue` by the window; a typed key; the Return key; the step buttons.
- the mouse: each of the four plots; the left button and the right; a press alone; a drag; a release that
  does not arrive; a toolbar mode that is on (the handlers then do nothing, as today).
- the model at a change: holds the run; does not (refused, and the mode decided again).
- the recipe's numbers: `int`s; `float`s without a fraction (kept where not written).

### What this work item does not claim

- That the background's four numbers can be typed: the two background fields are disabled in sequence mode,
  and the table of the sequence's settings is a later work item's.
- That one end of the peak band can be taken alone with the mouse: the base's gestures stand, the centre by
  the left button and the width by the right.
- That the window judges the bands: a background band over the peak band, or an entry of two numbers and two
  zeros whose numbers lie on one side of the peak (V4, fourth row), is drawn as the library will use it and
  is not refused.
- A recipe without `data_x_range`: its range is not shown and cannot be set here. The library's own default
  is then used by the reduction.
- That the profile drawn is the one the library sums: `x_project` is the mean over every pixel of the other
  axis, not over the low-resolution range.
- The old engine's search for a LIQREF run, and its failure where it finds no peak (the campaign's todo
  stands).
- The file database's record of a LIQREF file: its peak position and angle are computed from the turned
  arrays from now on; a record made before holds the old numbers. Nothing of LIQREF reads them.
- The X-ToF image's own registration: the base draws `n` rows over 0 to `n - 1`, so pixel `k`'s centre is
  drawn at `(k + 0.5) * (n - 1) / n`: 150.005 for pixel 150 of 304, and half a pixel off at the two ends.
  MAGREF's too; not changed here.
- Live data: it is not an `LRDataset` and is not turned.
- A LIQREF file of the old format in a sequence: the library reads the new format only; its bands would be
  drawn in the library's pixels over an image of other dimensions.
- "Seen by a scientist": group B's session.

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B8 (b), whether a button is held at an event | In sequence mode the four handlers ask one question of an event before anything else, in one place: **is a button held?** The first of these two that applies answers it, and nothing else does: (1) the event has `buttons` and it is not `None` (matplotlib's set of the buttons held, which it gives every motion): a button is held where that set is not empty; (2) otherwise (a press; a made-up event without `buttons`): a button is held where `event.button` is not `None` |
| B8 (b), an event at which no button is held | It takes nothing and moves nothing. Where a band is held from a drag, the drag ends as the release ends it: one `Model.set_bands` with the members that differ from the model's, the sentence of B9 and the drawing asked for; where nothing differs, neither |
| B8 (b), an event at which a button is held | As dispatched: the first one takes (by `event.button`: the left button the nearest, the right one the width), and each later one moves what is held |
| B6, left | **Leaving acts only where the mode was the sequence's.** Where the window is in its own mode already, deciding the mode changes no field, no tooltip, no enabled state and no line, and asks for no drawing. For a dataset that is no run of the sequence the four band plots are then drawn exactly as often as at the base |

The standing sentences these act with, and what holds for each:

- B8 (b) as dispatched, "A motion with no button held, after a drag whose release did not arrive, ends the
  drag as the release does": holds; the first two rows say how it is told. The input on which the build at
  `dd61a4d` and these words meet: after a press of the left button, a motion that matplotlib has processed
  with no button held: `event.button` is 1 and `event.buttons` is the empty set (V14, third row). By
  `event.button` a button is held; by the rule none is.
- B8 (a), "What is taken is held until the release": holds; the drag ends at the release event, or at the
  first event at which no button is held.
- B8's table as dispatched, its seven rows sent as made-up events that have no `buttons`: each holds by (2),
  as it is.
- B7, "unless a band is being dragged": holds; a drag that a motion ended is over before B7's next change.
- B6 as dispatched, "Left (the dataset looked at is no run of the sequence; or the model refused a change,
  B7). Before anything else `calcReflParams` does: [...] the lines that only sequence mode draws are not
  visible (B10)": holds where the mode was the sequence's; the last row says that elsewhere nothing is done.
  The input on which they meet: the repository's MAGREF file, active, the window in its own mode, and
  `calcReflParams`: four drawings at `dd61a4d`, none now (V15).
- B10, "In window mode the lines are the base's, at the fields' values, and the two lines more [...] are not
  visible": holds; they were made not visible when the mode was left, and in window mode nothing shows them.
- The Declared scope, "MAGREF is not changed": holds; B6's row is what makes it hold for the drawings. In
  window mode the base's four handlers read `event.button` as they do today, and a lost release there
  behaves as at the base: not changed, by the same sentence.

### Left as it is in v2 (advised by the review, and not taken)

Each goes into the pull request's text.

- D-2's consequence: a width's arrow up and then down moves the peak by one pixel (140 to 150; 140 to 151;
  141 to 151). The tie goes upward both times.
- The sentence after a change is said outside a busy scope; the reduction's scope, which opens at the
  drawing a quarter of a second later, clears the status bar. The sentence stays in the log.
- A MAGREF file opened first, then the repository's LIQREF sample of the old format: the X-Y image is drawn
  in the extent of the first image that plot drew. The base has the fault for files of the new format; the
  turn brings the old format to it.
- Carried from K20: after a LIQREF gesture the indicator's "Complete" is not painted.

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart, and the assertion |
|---|---|---|---|
| B8 (b) | **Through matplotlib's own processing** (`MouseEvent(name, canvas, x, y, ...)._process()` on `x_project`'s canvas, `x` and `y` the pixels of the data place, the test's own conversion). Peak 140 to 150. A press of the left button at 146.0, sent without `buttons`. A motion to 147.2 sent with `buttons={MouseButton.LEFT}`: the centre is held, the fields hold 147.0 and 10.0, `set_bands` is not called. A motion to 150.0 sent with `buttons=set()` and no release before it: the test shows first that the event the handler received has `button == 1` and `buttons == frozenset()`; at it `set_bands(run, peak=(142, 152))` is called, once, and the drawing is asked for once. A second such motion, to 152.0, and a third, to 152.4: after each, `set_bands` has still been called once and `x_project`'s visible lines stand at 133, 137, 142, 147, 152, 153, 157 | T8 | the build at `dd61a4d`: after the first such motion `set_bands` has been called once (there: not at all, and `refXPos` holds 150.0). A build that ends the drag and takes again at the next event: after the second motion the lines are those seven (there the bound 153 is taken, nearest to 152.0, and its line stands at 152); after the third `set_bands` has been called once (there: twice) |
| B8 (b) | a press of the left button at 145.0, the peak's centre, then a motion to 147.2 sent **without** `buttons`: the handler receives `buttons == frozenset()` (the test asserts it); the fields hold 145.0 and 10.0 and `set_bands` is not called: that motion held no button, so it moved nothing and ended a drag in which nothing had moved. A test that means a held motion sends its `buttons` | T8 | — (what the test's own event is, shown) |
| B8 (b) | B8's table as dispatched, its seven rows sent as made-up events without `buttons`: each as it is | T8 | a build that reads `buttons` alone and takes an event without it as "none held": the first row's `set_bands` at the release |
| B6 | the repository's MAGREF file active, the window in its own mode (the test shows first that it is): over five `calcReflParams` the calls of `draw` on `x_project`, `y_project`, `xy_overview` and `xtof_overview` are none; over one more `fileOpen` of that file, one of each (both are the base's counts, V15, with the delayed trigger answered as this test file's window answers it) | T6 | the build at `dd61a4d`: none (there: five of each); one of each (there: two) |
| B6 | a made-up LIQREF dataset of no sequence, active after that file: over five `calcReflParams`, no `draw` of the four | T6 | a build that still draws for a LIQREF dataset in window mode: none |
| B6, B10 | the MAGREF file opened, `plot_projections()`, a run of the sequence made active, `plot_projections()` (the test shows first that `x_project`'s two lines more are visible); the MAGREF file's data made active again: at the `calcReflParams` that leaves the mode, `draw` is called once on each of the four and the two lines more are not visible; at the next `calcReflParams`, on none | T6, T10 | a build that no longer draws at the leaving: once on each. The build at `dd61a4d`: none at the next call (there: one of each) |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/qreduce.py` | `LRDataset`: the one function that turns, and the three constructors that pass their result through it |
| `quicknxs/liqref/bands.py` (new) | `RESOLVED`, `ACROSS`, `Bands`, `read`, `bounds`, `ends`, `fields`, `bound`, and the change of B5's table |
| `quicknxs/liqref/model.py` | `position`, `bands`, `set_bands` after `_position`; one sentence's text |
| `quicknxs/main_gui.py` | the functions of the Declared scope |
| `gate/bands_truth.py` (new), `gate/legs/ground_truth_window_bands.py` (new) | the leg, `ORDER = 35` |
| `tests/liqref_display_bands_test.py` (new) | T1 to T12 |
| `tests/test_event_h5.py`, `tests/liqref_window_seam_test.py`, and the others of the scope's item 7 | the assertions named there |

## 5. Failure-mode matrix

| Case | What the user sees | Clause |
|---|---|---|
| common: a sequence opened, its first run active | the fields and lines show that position's bands; the sentence | B6, B9, B10 |
| common: the peak dragged | the lines follow; one reduction at the release | B8 |
| common: a typed value between two pixels | the field shows the whole pixels taken | B4, B7 |
| edge: a value beyond the detector | held to the axis; the field shows it | B4 |
| edge: a background bound dragged to pixel 0 | 1 | B4 |
| edge: a member the mapping does not take | its fields disabled, no line, the sentence says which and why | B3, B6, B9 |
| edge: a band set to what it is | nothing written, nothing reduced | B5 |
| edge: MAGREF after LIQREF | the fields hold what they held before LIQREF; the labels are MAGREF's | B2, B6 |
| edge: a LIQREF run of no sequence | K20's sentence; the fields are the window's own | B6, B9 |
| pathological: the release does not arrive | the next motion without a button ends the drag | B8 |
| pathological: the model no longer holds the run at a change | one sentence at INFO; the mode decided again | B7 |
| pathological: a LIQREF run whose number is a key of the direct beams' list | the role regions are not read or written | B6 |
| pathological: the reduction fails after a change | K10's sentence of the failed reduction; the bands stay as set | K10 |

## 6. Red-Green seed

One test file, `tests/liqref_display_bands_test.py`; the window's tests make the window as K20's and K10's
do (its delayed trigger answered at once, the dialogs stood in, the reduction a stand-in that counts), and a
LIQREF dataset is an `LRDataset` made in the test, but for T1.

| Test | Clause | What it asserts (the values are the clause's own) |
|---|---|---|
| T1 | B1 | the sample through `NXSData`: B1's values; the MAGREF sample: its values; `from_event` and `from_event_h5`, the parent's constructor stood in by one that returns a small `LRDataset` of shape `(2, 3, 4)` holding `arange(24)`: the returned `data` has shape `(3, 2, 4)` and `data[i, j, t]` is the stand-in's `[j, i, t]`, `xydata` and `xtofdata` are its sums, the sizes exchanged; for `from_event_h5` the correction stood in by `[1, 2, 1, 1]`: `data[:, :, 1]` is twice the stand-in's; a parent that returns `None`: `None` |
| T2 | B2 | B2's value, and each row of its table in both columns; the angles' option |
| T3 | B3 | B3's values, each form |
| T4 | B4 | each row of B4's table; `bound`'s five values |
| T5 | B5 | B5's values; each refusal leaves the model what it was |
| T6 | B6 | B6's values, step by step; `keyboardTracking`, the enabled states and the tooltips at each step; becoming active leaves the recipe and `reductions` what they were |
| T7 | B7 | B7's values; a member not taken is not written; a change of `refScale` asks for the drawing and writes nothing; the refusal's sentence and the mode after it |
| T8 | B8 | each row of B8's table, with made events; the entry of two zeros |
| T9 | B9 | the value; each "not taken" part alone; K20's sentence for a run of no sequence, and not for a run of one |
| T10 | B10 | B10's values, read from the plots' own lines (the visible ones that are not the curve or the image) |
| T11 | B11 | the leg is found, named and ordered (35: after 33, before 40); the walk of one row (a function of `gate/bands_truth.py` that is given the window, the positions and the two functions that give a run's path and compare a curve) with the window's reduction stood in: a recipe of three positions passes; one whose stand-in gives the same curve after the move fails at step 2; one whose `RB_Ymin` entry is `140.5` fails naming the member; each detail holds the manifest row and the position and no number of four digits or more |
| T12 | V2 to V5 | `bands.bounds` against the library's own sorter for each taken form of V4's table; the library's mask for 140 and 150 holds eleven pixels; `RESOLVED` and `ACROSS` are the literals of the library's class (its source holds `n_y=304` and `n_x=256`); the library's `get_y_tof` and the reader's `bin_events`, given the same made-up events at x 100 and y 40, hold them at the same number, 40 (the library's rows turned over and numbered 303 down to 0, as its reduction numbers them), and the band 261 to 265 holds none; the source of the library's `_load_and_extract_lambda` holds the two lines that turn and number its rows. Where the library changes one of these, this says so |

### On the facility

- Step 0, before building.
- The gate, with the new leg. `magref` green with no baseline recorded.
- **G1, reported in the request** (no path, no experiment, no run): for the first manifest row, its stored
  file opened by "Load Extraction": the sentence said; the four fields; one background bound dragged by two
  pixels with made events and dragged back; how often the sequence was reduced; and the seconds one
  reduction of that sequence took in the window, to the whole second.

## 7. Mutate-once gate

Each mutation is made once, alone, and the test named goes red.

| # | Clause | Test | Mutation | What goes red |
|---|---|---|---|---|
| M1a | B1 | T1 | `xtofdata` left as the parent made it | its shape, and the file's `data_y_time_of_flight` |
| M1b | B1 | T1 | the sizes not exchanged | `(det_size_x, det_size_y)` |
| M1c | B1 | T1 | `from_event_h5` not turned | the stand-in's shape |
| M1d | B1 | T1 | the first axis reversed | the sample's largest value at 129 |
| M2a | B2 | T2 | the projection's label set where the figure is made | the second label of B2's value |
| M2b | B2 | T2 | the form's texts not put back | the third `label_4` text |
| M3a | B3 | T3 | a `bool` taken as a whole pixel | `RB_Ymin` entry `True` |
| M3b | B3 | T3 | one zero taken | `[137, 0, 153, 157]` |
| M4a | B4 | T4 | Python's `round` | 145.0, 11.0 |
| M4b | B4 | T4 | binary fractions | 130.2, 5.4 |
| M4c | B4 | T4 | no hold to the axis | 301.0, 10.0 |
| M4d | B4 | T4 | a bound of 0 | `bound(0.2, 303)` |
| M5a | B5 | T5 | the peak written before the background is checked | the refused pair's peak |
| M5b | B5 | T5 | an equal value written | `141 == 141.0`: the entry's type, and `pending` |
| M5c | B5 | T5 | the change made through `set_recipe` | `opened_curve` |
| M5d | B5 | T5 | `set_bands` reduces | `reductions` |
| M6a | B6 | T6 | the window's own values not kept | the fourth step's fields |
| M6b | B6 | T6 | the keyboard's tracking not put back | the fourth step's `keyboardTracking` |
| M6c | B6 | T6 | becoming active writes the fields' ends to the model | the recipe, and `pending` |
| M6d | B6 | T6 | the role asked for a LIQREF dataset | the fields with `ref_norm` holding the run |
| M7a | B7 | T7 | the fields not written again | `refXPos` after 145.3 |
| M7b | B7 | T7 | every member written at each change | the `float` entry's type after a change of the other axis's band |
| M7c | B7 | T7 | the four fields track the keyboard | the model after the first typed key |
| M8a | B8 | T8 | the model changed at each motion | the count of `set_bands` during the drag |
| M8b | B8 | T8 | the drawing asked for during a drag | `reductions` before the release |
| M8c | B8 | T8 | the nearest taken among the fields' background values | the bound held in the first row |
| M8d | B8 | T8 | the lost release not ended | the last row |
| M9a | B9 | T9 | K20's sentence said for a run of a sequence | what was said |
| M10a | B10 | T10 | the background lines at the two fields' values | `x_project`'s lines |
| M10b | B10 | T10 | sequence mode's two lines more left visible | the lines after the mode is left |
| M11a | B11 | T11 | the leg does not ask that the moved curve differs | the stand-in that gives the same curve |
| M8e | B8 (v2) | T8 | "no button held" told by `event.button` (the build at `dd61a4d`) | through matplotlib: `set_bands` called once after the motion sent with `buttons=set()` |
| M8f | B8 (v2) | T8 | an event at which no button is held, with nothing held, takes a band | `x_project`'s lines after the second such motion (the bound 153 at 152), and the count of `set_bands` after the third |
| M8g | B8 (v2) | T8 | `buttons` read alone, an event without it "none held" | the first row of B8's table, sent made-up |
| M6e | B6 (v2) | T6 | leaving draws where the mode was the window's (the build at `dd61a4d`) | the MAGREF file's five `calcReflParams`: no `draw` |
| M6f | B6 (v2) | T6 | no drawing at the leaving | the leaving call: `draw` once on each of the four |

## 8. Acceptance criteria

1. `pixi run gate` green on the facility, the leg `ground-truth-window-bands` among its legs; `magref`
   green with `BASELINE_TREE` what it was.
2. Step 0's counts in the ledger, and no stop of it open.
3. T1 to T12 green; each mutation of section 7 red once, recorded in the mutation ledger.
4. `git diff 5498d19 -- quicknxs/qreduce.py` shows changes inside `class LRDataset` only; `git diff 5498d19
   -- quicknxs/liqref/model.py` shows the new members after `_position` and the one sentence;
   `gate/window_truth.py`, `gate/legs/magref.py`, `quicknxs/qcalc.py`, the two interface modules and the
   `.ui` files are not in the diff.
5. The existing tests pass as they are, but for the assertions the Declared scope names.
6. Nothing of the reference in the diff or in the request: the campaign's leak leg, and the request's text
   read once for a path, an experiment or a run.
7. G1 in the request.
8. (v2) T8 sends the values of "Values added in v2", first and second rows, through matplotlib's own
   processing, and shows the event the handler received before it asserts what the handler did.
9. (v2) T6 holds the three counts of drawings; the two that are the base's are written out as numbers.
10. (v2) M8e, M8f, M8g, M6e and M6f red once each, recorded in the mutation ledger; the 31 of v1 are not
    made again. `git diff dd61a4d -- quicknxs/` shows changes in `quicknxs/main_gui.py` alone, inside the
    functions the Declared scope names and the private methods v1 added.

## 9. Decisions

Each is this seat's, made for this work order, and is named in the draft request for the human.

- **D-1. The background is set with the mouse, not typed.** The window has one background band in two
  fields; the library has two bands in four numbers. In sequence mode the two fields are disabled, the four
  bounds are drawn and dragged, and the tooltip and the sentence give their numbers. Typing them is the
  later table's.
- **D-2. Whole pixels, a tie upward, and the fields show what was taken.** The library finds a bound by
  equality (V3): a number between two pixels fails there.
- **D-3. A drag reduces once, at its release; a typed value is taken when it is entered.** A LIQREF drawing
  reduces the whole sequence.
- **D-4. The window's own band values are kept across a LIQREF sequence and put back.** MAGREF reuses what
  the fields hold from file to file (V9).
- **D-5. The low-resolution range is one for the sequence** (the library's setting): the two fields of the
  other axis change it for every angle, and the sentence says so.
- **D-6. The detector's names for the axes,** in the plots and in the form (K20's D-1 asks it).
- **D-7. The old engine's search stays away from LIQREF;** its sentence gives the reason that is true after
  the turn.
- **D-8. The leg takes every row and reduces each twice:** once with a band moved, where the curve must
  differ, and once with it put back, where R1 must hold.
- **D-9. A line stands on the centre of the band's end pixel,** as the base's lines do; both end pixels are
  in the band.

## Clause, test, mutation (the table the gate audits)

| Clause | Tests | Mutations |
|---|---|---|
| B1 | T1, T12 | M1a, M1b, M1c, M1d |
| B2 | T2 | M2a, M2b |
| B3 | T3, T12 | M3a, M3b |
| B4 | T4 | M4a, M4b, M4c, M4d |
| B5 | T5 | M5a, M5b, M5c, M5d |
| B6 | T6 | M6a, M6b, M6c, M6d, M6e, M6f |
| B7 | T7 | M7a, M7b, M7c |
| B8 | T8 | M8a, M8b, M8c, M8d, M8e, M8f, M8g |
| B9 | T9 | M9a |
| B10 | T10 | M10a, M10b |
| B11 | T11 | M11a |

## Revision history

### v1 — 2026-12-09

First text. Written against `5498d19`. It builds K20's D-1 (the turn and the axes' names) and R8 (the bands
shown and set). What this seat could run, it ran (section 2); what it could not, the recipes' pixel numbers
against real runs and the `magref` leg, is step 0.

### v1, amended at the build — 2026-12-09 (not an attempt)

On the Developer's flag. **Where v1's text fell short:** its step 0 asked the data for the direction of the
axis, and on this instrument the data cannot tell it: every peak lies near the detector's middle, where the
axis read backwards looks the same. And V2, the ground the direction then rests on, was read and not run.
**What changes:** V2 is run with made-up events far from the middle (its numbers are in section 2); T12
holds the library's numbering to the reader's index and pins the two lines of the library that make it; a
note under step 0 says what it could not tell. Nothing of B1 to B11 changes. **Type domain of the new
check:** made-up events at one pixel off the middle of both axes; the library's binning and the reader's.

### v2 — 2026-12-09, dispatched, attempt 2 of 3: rejected at the review gate on two small items

**The rejection** (`todo.md` at `c2f46f3`; the gated commit `dd61a4d`; the gate passed, the new leg 45
identical; G1 held by the review on the facility; the turn, the arithmetic, the fields, the drags, the modes,
the labels and the lines hold):

1. B8's seventh row: with matplotlib's own events a motion with no button held, after a press, arrives with
   the last press's button; the drag whose release was lost goes on.
2. The Declared scope's "MAGREF is not changed": leaving the bands' mode draws four plots at every call, so a
   MAGREF file's `calcReflParams` draws where the base does not.

**What changes in this text.** The header; "What v2 asks"; V14 and V15; "Behaviours made exact in v2", four
rows, and the standing sentences they act with; "Left as it is in v2"; "Values added in v2", six rows; five
wrong builds in section 7; acceptance 8 to 10. Nothing of B1 to B5, B7, B9 and B11 changes.

**Where v1's text fell short.** B8 named a state of the world, "no button held", and not the field of the
event that tells it; its value was a made-up event, and the test could send it without the toolkit that
fills an event in the window. B6 said what leaving does and not that it is done at the leaving alone; the
scope's sentence on MAGREF had no value of its own for the drawings. Both are this seat's: a clause that
rests on what a toolkit fills in gets its value through the toolkit, and what a change of state does is
written at the change, with a value for the path that never changes state.

**Type domains** (what each changed path acts on):

- "is a button held": every event the four handlers receive in sequence mode: matplotlib's press (`buttons`
  `None`), its motion (`buttons` a set, empty or not), and a made-up object with `button` and no `buttons`.
  A release goes to `plotRelese`, not to them.
- an event at which no button is held: with a band held (ends the drag), and with none held (nothing).
- deciding the mode: a dataset that is not LIQREF's; a LIQREF dataset of no sequence; a run of the sequence
  after a run of it; a run of the sequence after another dataset; another dataset after a run of the
  sequence (the one leaving).

