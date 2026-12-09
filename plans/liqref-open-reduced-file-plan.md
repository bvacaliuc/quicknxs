# Plan: `liqref-open-reduced-file` — a reduced file of the new workflow opened in the window, as a whole or not at all

**Campaign:** `liqref` · **Leaf:** `liqref-open-reduced-file` (K11; refs `triage/liqref-open-reduced-file`, `feature/liqref-open-reduced-file`, `qa/liqref-open-reduced-file`) ·
**Status:** dispatched 2026-12-09, attempt 1 of 3.
**Base:** `feature/liqref-reduce-and-plot` at `01ab218` (K10's passing tip; it holds K20's line, K25's and K24's) ·
**PR:** draft; stacked on K10's request; only the human merges ·
**Requirement:** R3, R10 · **Review domains:** ui (block), test (advise); security (advise), added by this seat for B2 ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Two new files, and six existing ones in the places named.

1. `quicknxs/liqref/reduced_file.py` (K4's): one new function, `look`, and the type of what it gives,
   `Looked`. **New lines only, between `_at_most_ten` and `_beams`.** No existing line is changed, the
   module's description at its top included.
2. `quicknxs/liqref/adapter.py` (K2's): two new functions, `default_directories` and `raw_file`. **New lines
   only, after `_library` and before `_same`.** No existing line is changed, the description included.
3. `quicknxs/liqref/model.py` (K20's, K10's): `Model(reduce=None, directories=None)`; `Model.open_file`; and
   in `Model.open` the reads of one open are of one file (B3). Its other members are what they are.
4. `quicknxs/main_gui.py`: `loadExtraction`, at the top of its busy scope (B5); one new method for what the
   window does with an opened sequence and with a refusal (B6, B7). No other function.
5. `gate/window_truth.py` (K20's): the row function takes the way the sequence reaches the window (B10).
6. `gate/legs/ground_truth_window_from_file.py` (new).
7. `tests/liqref_open_reduced_file_test.py` (new).
8. `tests/responsiveness_test.py`: additions only (B9's test).

Why "new lines only" in items 1 and 2, and why at those places: a branch that is not merged (the export work
item's) changes these two files elsewhere: the reader's description, constants and types, `_header` and
`open_reduced_file`; the adapter's description, `Result`, `_result` and `reduce_recipe` (V11). New lines at
the places named meet none of its changes, and `look` does not depend on how many values `_header` returns.

**Out.**

- A widget that shows the sequence or its settings, or lets the user change them; the direct beams' panel
  and every check of a direct-beam file's content; a dialog that asks the user for a directory. Each is a
  later work item's.
- Saving; the band widgets; the reduction table; a second thread (K10's D-1 stands).
- `quicknxs/qio.py` (`HeaderParser`), `quicknxs/qreduce.py`, `quicknxs/results.py`,
  `quicknxs/liqref/files.py`, `quicknxs/liqref/direct_beam.py`; the `.ui` files; the other legs.
  `gate/legs/magref.py`: K11 records no baseline and does not change `BASELINE_TREE`.
- The other existing test files: not changed. If one of them goes red, stop and say so in the logbook.

## 1. Request and symptom

R3: "**A reduced file is a recipe.** Opening `REFL_<sequence>_combined…dat`, automated or made by hand, fills
the sequence and the settings from its header." Done when "for each reference sequence: open, reduce, and R1
holds with nothing typed". The charter's row: "K4 in the window"; done when "a reference row opened in the
window fills the sequence and settings and reduces with nothing typed; opening a QuickNXS file works as
before; gate green; draft request".

**Today** (V1): "File → Load Extraction…" with a file of the new workflow gives one dialog, "Could not
evaluate header information, probably the wrong format", and nothing is loaded. K4 reads such a file without
a window; K20 gave the window a model that can hold its sequence; K10 reduces and draws it. No gesture
reaches them.

**After K11:** the same gesture, and a `.dat` file given on the command line, with a file of the new
workflow: the sequence is the window's, its first run is opened, the reduction runs and is drawn over the
file's own curve. Nothing is typed. A file the window cannot open so is not half opened: one dialog says why,
and the window is what it was. A file of QuickNXS's own format opens as before.

## 2. Verified facts (read on 2026-12-09 at `01ab218`; "run" = run at the Analyst's seat, headless)

The runs are by `scripts/analyst-k11-open-extraction-today.py` of the campaign's ledger, on the tree of
`01ab218`, with a home of its own and no display.

- **V1 (run).** `MainGUI.loadExtraction(path)` with a made-up file of the new workflow: one
  `QMessageBox.warning`, whose text starts "Could not evaluate header information, probably the wrong
  format" and holds "Error Message:" and `OSError: This is no file created by QuickNXS`; nothing is raised in
  a slot; the reduction list stays empty; the model's recipe stays None; the indicator ends on "Complete".
- **V2 (run).** The reader's own look at a header, `reduced_file._header(path)`, returns a tuple of two, the
  header's object first. It refuses a file of QuickNXS's own format ("not a file of the new workflow: its
  header has no line that starts with '# Config:'"), a path that is not there and a directory ("the file
  could not be read (…)"), each with K2's error.
- **V3 (read).** `loadExtraction(filename=None)`: a value that is not text is taken as None; with no file
  name and no pending header a file dialog asks; an empty answer returns. Then, inside
  `with self.busy(u'Loading extraction...')`: `clearRefList`, `clearNormList`; the header is read from the
  file with a plain `open`, or taken from `self._pending_header` (the session's restore); `HeaderParser`; a
  failure there is `warning(..., exc_info=True)`. The command line gives a `.dat` argument to this function.
- **V4 (read).** K4's reader, `open_reduced_file(path, raw_directory, direct_beam_directory,
  experiment=None)`: the experiment is the caller's if given, else the header's `experiment_id`; both
  directories are the caller's and are needed when it is called (the direct-beam names are looked for in the
  second); the header's own directories are not used. Its first check is the file's name.
- **V5 (run).** The repository's LIQREF file, `tests/test_refl_histo.nxs`, copied into another directory
  under the name the library reads, is read as a LIQREF dataset of the same run, a whole number; the
  window's `fileOpen` of it asks no dialog, raises nothing, and makes that directory the active folder.
- **V6 (read; the last sentence run).** The library's configuration class: its constructor assigns
  attributes and does nothing else. Its properties `NEXUSpathRB` and `DBpath` give, where no override is set,
  a directory under a root that is written in the library's own code, joined with `experiment_id`. Joining a
  path with an absolute name gives that name; with a name that starts with `..`, a path outside the root;
  with an empty name, the root itself.
- **V7 (read).** The library reads a run from its raw directory under the name `REF_L_<run>.nxs.h5`
  (`lr_reduction/nr_reduction_calc.py`); `gate/window_truth.py` (`raw_path`) names it so too.
- **V8 (read in the campaign's reference, counted, no value taken from it).** For each of the 45 reference
  rows: the header's experiment is the row's; the four directory settings of the row's recipe are empty; the
  row's raw runs and its direct-beam files are in the library's own two places for that experiment. That this
  holds on the host that runs the gate is step 0's.
- **V9 (read).** `_say_liqref(sentence)` says at INFO and, inside a busy scope, remembers the last sentence;
  `_activity_end` says it once more after "Complete". At each LIQREF file opened, `calcReflParams` says the
  sentence for "automatic regions" (K20), before the plot; `plot_refl` says a LIQREF result's own sentence
  where it has no points.
- **V10 (read).** `gui_logging.QtHandler`: an INFO record is shown in the status bar for five seconds
  (`showMessage(record.msg, 5000)`); a WARNING record is `QMessageBox.warning(window, title, record.msg)`,
  with "Error Message:" and the exception added where the record carries one.
- **V11 (read).** The export work item's branch, against K25's tip, changes in `reduced_file.py`: the
  description, an import, the constants after `KINDS`, a type after `Note`, the end of `Opened`, three places
  of `_header` (its return becomes three values), new functions after `_header`, and `open_reduced_file`.
  `_runs`, `_at_most_ten` and `_beams` are untouched. In `adapter.py` it changes the description, a constant
  after `PATH_PROPERTIES`, a type after `Angle`, `Result`, and everything from `_copy` to the end;
  `_library` and `_same` are untouched. It changes neither `model.py` nor `main_gui.py`.
- **V12 (read).** `Model.open` at `01ab218`: the reader; then `set_recipe`; then `_data_block(path)`, a
  second read of the file through `files.read_regular`, whose status is dropped. K10's review advised tying
  the two reads; K10's plan sent it here.
- **V13 (read).** The tests of `loadExtraction` that exist: in `tests/main_gui_test.py` the cancelled
  dialog, the boolean argument, and `LoadExtractionRoundTrip` (a file of QuickNXS's own format made by the
  exporter; the pending header); in `tests/responsiveness_test.py`,
  `test_loadextraction_announces_immediately`, which reads the indicator at `clearRefList` for a path that
  is not there.

## Step 0 — before building, on the facility

This seat has no facility data. B2 rests on V8 holding on the host that runs the gate. With a script of the
campaign's ledger (`scripts/developer-k11-step0.py`), on the tree of `01ab218`, for each manifest row:

- (a) the two directories the library's configuration gives for the row's experiment (the class asked as in
  B2, no override set) are directories;
- (b) the first is the directory the gate reads the row's runs from (`os.path.samefile`), and the file of the
  row's first run, under the name of V7, is a file in it;
- (c) each direct-beam file the row's recipe names is a file in the second; and whether its hash is the
  recorded one.

The counts go to `plans/liqref-open-reduced-file-step0.md` in the ledger: no path, no experiment, no run.
**If (a) or (b) fails for a row, or (c) finds a file missing: stop, and say so in the logbook before
building.** B2's premise then does not hold on that host, and this text is amended. A hash that differs in
(c) is not a stop: it is counted, and G1 reports it.

## 3. Design — behaviours

Words used below, each with the test that decides it. **Text:** an instance of `str`. **One name** (of an
experiment): text that is not empty, holds no `/`, no `os.sep`, no `os.altsep` where the system has one and
no NUL character, and is neither `.` nor `..`. **A whole number** (a run): an instance of `int` that is not
an instance of `bool` (K10's test for a run). **Is a directory / is a file:** `os.path.isdir` /
`os.path.isfile`. **The four numbers** (of a file): `st_dev`, `st_ino`, `st_size`, `st_mtime_ns`. **The
model is what it was:** its recipe, what it keeps for it (the kept result, `reductions`), `opened_curve` and
`opened_said` are what they were before the call.

### B1 — the look: which files go the LIQREF way

`reduced_file.look(path)` gives None, or a `Looked`: a frozen data class with one field, `experiment`.

| The reader's own look at the header, `_header(path)` | `look(path)` |
|---|---|
| raises K2's error, whatever the reason (the file is not read as a regular file within the bounds; it is empty; a header line is too long or is not UTF-8 text; no header line starts with `# Config:`; that line holds no JSON object; no data follows the header) | None |
| raises `ValueError` or `UnicodeError` (a path the system cannot take: a NUL character, text it cannot encode) | None |
| returns | `Looked(experiment)`: the `experiment_id` of the object it returned first, where that is text and not empty; else `Looked(None)` |

`look` reads through `_header` and through nothing else: it makes no scan of its own, opens no file itself
and lists nothing. It takes the first of what `_header` returns, however many values that is. A path that is
neither text, nor bytes, nor a path object raises the interpreter's `TypeError`, as the reader's.

### B2 — the library's own two directories for an experiment, and the name of a run's file

`adapter.default_directories(experiment)` gives `(raw_directory, direct_beam_directory)`, each as text.

- An experiment that is not one name is refused with K2's error **before the library is asked**.
- Otherwise a configuration of the library's class is made (through `_library()`), its `experiment_id` is
  set to the experiment and nothing else is set; the two are its `NEXUSpathRB` and its `DBpath`
  (`os.fspath`), in that order. QuickNXS writes no place of its own.
- An `Exception` raised while the library is imported or asked is raised as K2's error, with it as the
  cause. An interrupt passes through.

`adapter.raw_file(raw_directory, run)`, for a run that is a whole number, gives
`os.path.join(os.fspath(raw_directory), "REF_L_%d.nxs.h5" % run)`: the name under which the library reads a
run (V7).

### B3 — the reads of one open are of one file

For `Model.open` and for `Model.open_file`. Before the first read of an open (in `open`: before the reader;
in `open_file`: before the look) the model looks at the path with `os.stat` and keeps the four numbers; where
that look raises `OSError` it keeps none, and the reads go on and refuse in their own way. The data block is
read as K10 reads it, **before the model is changed**, and the four numbers of the status under which it was
read are compared with those kept.

| The data block's read | The four numbers | The open |
|---|---|---|
| raises K2's error | not compared | stands: no curve, `opened_said` says why (K10, B3) |
| returns | differ from those kept, or none were kept | refused with K2's error ("the file changed while it was opened"); the model is what it was |
| returns | the same | stands: the curve, or `opened_said` where its lines are not read as columns (K10, B3) |

### B4 — `Model.open_file(path)`: a file is opened as a whole or not at all

`Model(reduce=None, directories=None)`: `directories`, where given, is a function of the experiment that
gives the two directories, the raw runs' first; where it is not given, `adapter.default_directories` is
asked. The function is asked once, with the experiment; what it gives is taken as two paths (`os.fspath`);
what it raises is the caller's and passes through.

The steps, in this order. Each refusal is K2's error and leaves the model what it was.

| # | Step | Where it does not go on |
|---|---|---|
| 1 | the four numbers of B3 are kept; then `reduced_file.look(path)` | the look gives None: `open_file` returns None, and nothing else is read or looked at |
| 2 | the experiment is the look's | it is None: refused, "the file names no experiment" |
| 3 | the two directories are asked for that experiment | `default_directories` refuses: its error |
| 4 | each of the two is a directory | one is not: refused; the sentence says which of the two, and its path |
| 5 | K4's reader: `open_reduced_file(path, raw_directory, direct_beam_directory, experiment)` | it refuses: its error |
| 6 | the first run: the first entry of the recipe's runs that is a whole number | there is none: refused |
| 7 | the first run's file, `adapter.raw_file(raw_directory, run)`, is a file | it is not: refused; the sentence names the file |
| 8 | the data block is read and the four numbers are compared (B3) | they differ: refused |
| 9 | the model takes the recipe, and the curve or `opened_said`, as `open` does | — |

It returns the pair `(opened, raw_file)`: K4's `Opened`, and the path of step 7. It reduces nothing: after
step 9 the model is `pending` (K10).

### B5 — "Load Extraction" chooses the reader

In `loadExtraction`, inside its busy scope and before the first thing it does there today (`clearRefList`):
where the file is to be read (`self._pending_header is None`), the window asks
`self.liqref.open_file(filename)`.

| `open_file` | `loadExtraction` |
|---|---|
| returns None | goes on as it does today: every line after is what it was |
| raises K2's error | B7, and returns |
| returns the pair | B6, and returns |

In the last two the base's way is not tried, and nothing of MAGREF's is cleared: `clearRefList` and
`clearNormList` are not called, and the reduction list and the normalization list are what they were. With a
pending header, and where the dialog is cancelled, `open_file` is not asked.

### B6 — what the window does with an opened sequence

Inside the same scope, in this order:

1. each note of `opened.notes`, in the reader's order: its sentence at INFO (`info`), one record for each;
2. the first run's file is opened with the window's own `fileOpen(raw_file)`, with its plot: the run becomes
   the active data, and K10 reduces (its own scope, nested) and draws;
3. where the active data is then a LIQREF dataset of the first run and the window's result is a LIQREF result
   with points: the summary, through `_say_liqref`, so that it is the sentence said once more when the scope
   ends (V9). Otherwise K11 says nothing more: what the file's open or the reduction said stays.

The summary is `LIQREF sequence <sequence> of <experiment> opened: <n> runs.`, with `<n>` the number of the
recipe's runs; and, where the reader gave notes, a space and `Notes: <kinds>.` after it: the notes' kinds in
the order of their first note, each once, joined by `; `, and a kind of more than one note followed by a
space and its count in brackets. For three runs with their per-angle files beside the file and three
direct-beam files found:

`LIQREF sequence <sequence> of <experiment> opened: 3 runs. Notes: runs from the per-angle files; settings left to the adapter; a direct-beam file found (3); the writer not stated.`

### B7 — a refusal is said once, as a warning

`warning(u'LIQREF: %s is not opened: %s' % (os.path.basename(filename), error))`, with no `exc_info`: one
dialog, and its text is that sentence (V10). The model is what it was (B4). K11 changes nothing else of the
window then: `fileOpen` is not called, and the active data and MAGREF's two lists are what they were. The
scope is left as every scope is: "Complete", the cursor released.

### B8 — MAGREF's way is what it was

For a file the look does not take, `loadExtraction` does what it did. `git diff 01ab218..HEAD --
quicknxs/main_gui.py` shows, inside `loadExtraction`, added lines only. The tests of V13 are not changed and
pass.

### B9 — the open is acknowledged at once (R10)

Everything of B5 to B7 runs inside `loadExtraction`'s own scope: where `open_file` is asked, the indicator's
text is `Loading extraction...` and the scope's depth is 1. K11 opens no scope of its own. When
`loadExtraction` returns: the depth is 0, no cursor is set, the indicator's text is "Complete", and the
outermost scope was entered once (`_activity_begin` was called once at depth 0). How often "Complete" is
shown is not claimed: the base's scan of a folder shows one of its own after a pause (`busy_until_idle`).

### B10 — the leg `ground-truth-window-from-file`

Each reference row's stored file, opened by the window's own action, gives the reference's numbers. Found by
the gate under that name; `ORDER = 33` (after K20's leg, before the leak leg).

For every row, K20's row function with the way the sequence reaches the window changed: the direct-beam
copies are held to the recipe's hashes; the window is made and every dialog stood in, as K20's leg does; the
window is given a model made with the row's two directories, `Model(directories=...)`, giving the row's raw
directory and the cache's direct-beam copies (`gui.liqref` and `results.use`); then
`gui.loadExtraction(path)`, the path being the row's stored file under the gate's mount (as
`gate/file_truth.py` reaches it). Then: no dialog was asked and nothing was raised in a slot; the model's
runs are the row's; the active data is the first run's. Then, for each run of the row in the sequence's
order: `fileOpen(path, do_plot=False)`, `calc_refl()`, and the result's four arrays held to that angle's
hashes, as K20's leg holds them. The model reduced the sequence once.

A failure names the manifest row and the position, never an experiment, a sequence or a run. K20's leg is
what it was: it still gives the recipe to the model.

The leg does not ask the library for its own directories: G1 does.

### The standing sentences these act with, and what holds for each

| The standing sentence | What holds |
|---|---|
| K4, B4: "The experiment is the caller's if given, else the header's `experiment_id` ... the two directories are the caller's" | holds: the model gives the look's experiment, which is the header's, and the directories asked for it |
| K4, B10: "no path the header holds is opened or listed" | holds. The header's experiment is a name, not a path, and B2 takes it only as one name. **The input on which the two meet:** a header whose `experiment_id` is an absolute path, or starts with `..`. `default_directories` refuses it; the reader is not called; no directory is looked at |
| K20: "`open(...)` opens a reduced file with K4's reader and makes its recipe the model's; if the reader refuses, the model is what it was" | holds; and the model is what it was where the file changed (B3) |
| K10, B3: "a data block that cannot be read leaves the open standing" | holds where the read raises K2's error, and where its lines are not read as columns. **The input on which it meets B3:** a file that changed while it was opened and whose new data block has a line of three columns. The four numbers are compared first: refused |
| K10, B3: the opened file "is opened only through K25's one place" | holds: `look` reads through `_header`; the look of B3 is `os.stat`, which opens nothing |
| K10, D-2: "the scope is opened where a reduction will run, and nowhere else" | holds: K11 opens no scope; K10's own scope opens inside `loadExtraction`'s when the first run is drawn |
| K20: a LIQREF sentence of what is not available, and a result's own, are said "at INFO: the status bar, no dialog" | holds. A refusal of an open is neither: it answers a gesture that asked for a file, and the base answers that gesture's failure with a dialog (V1). **The input on which the two meet:** a file that opens and whose reduction then fails. The open stood: the result's own sentence, at INFO, and no dialog |
| the base, in `loadExtraction`: "Announce the action the instant it starts" | holds: the look is inside the scope (B9) |
| K2: the adapter is QuickNXS's "one way into the library" | holds: `default_directories` is the adapter's, and reaches the library through `_library()` |
| K25: the package's readers open a file through `files.py` | holds: K11 adds no `open` |

### Type domains (what each changed path acts on)

- the file given to `loadExtraction`: of the new workflow; of QuickNXS's own format; neither; not a regular
  file; not there. The call: with a file name; with a pending header; with nothing, and the dialog cancelled.
- the header's `experiment_id`: one name; absent; empty; not text; an absolute path; a name with a separator
  or a NUL character; `.`; `..`.
- each of the two directories: a directory; not one. Given at construction; the library's own.
- the recipe's runs: whole numbers; none that is a whole number. The first run's file: a file; not there.
- the file while it is opened: not changed; put in its place by another (other numbers of device and inode);
  written again in its place (another size or time).
- the reduction after the open: gives points; fails.

### What this work item does not claim

- That a widget shows the sequence or its settings. "Fills the sequence and settings" is, here, the model
  holding them and the reduction using them.
- That the direct-beam files are the ones the stored file was reduced with. Their content is not checked
  here; a file that changed gives other numbers, drawn over the opened file's own curve (K10). G1 counts
  such rows.
- That the user can point to another directory. Where a directory is not there, the open is refused and
  says which.
- That the summary fits the status bar's width, or stays longer than the program's five seconds for an INFO
  message. Each note is its own line in the log.
- Anything for a file the look does not take: a named pipe given to "Load Extraction" is opened by the base's
  own way, as before.
- A file changed and changed back, with the same four numbers, within one open.
- A raw file that is there and cannot be read as data: the base's own "Failed to load file", and the
  sequence stays open in the model.
- A stalled mount: the looks of B3 and B4 are not bounded in time.
- "Seen by a scientist": group A's session.

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/reduced_file.py` | `look`, `Looked`: new lines between `_at_most_ten` and `_beams` |
| `quicknxs/liqref/adapter.py` | `default_directories`, `raw_file`: new lines after `_library` |
| `quicknxs/liqref/model.py` | `Model(reduce=None, directories=None)`; `open_file`; `open` with B3 |
| `quicknxs/main_gui.py` | `loadExtraction` (B5); one new method (B6, B7) |
| `gate/window_truth.py` | the row function takes the way the sequence reaches the window |
| `gate/legs/ground_truth_window_from_file.py` (new) | the leg, `ORDER = 33` |
| `tests/liqref_open_reduced_file_test.py` (new) | T1 to T7, T9 |
| `tests/responsiveness_test.py` | T8, added |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a file of the new workflow, its experiment's directories and its first run there | common | the sequence is the window's, the first run is active, the reduction is drawn; the summary | B4 to B6; T4, T6; the leg; G1 |
| 2 | a file of QuickNXS's own format | common | as before | B5, B8; T5; V13's tests |
| 3 | the session's restore (a pending header); the dialog cancelled | common | as before; the model is not asked | B5; T5 |
| 4 | a directory of the experiment is not there, or the first run's file is not | edge | one dialog that names it; the window is what it was | B4, B7; T4, T7 |
| 5 | the header names no experiment, or one that is not one name | edge | one dialog; nothing is looked at for it | B2, B4; T2, T4, T7 |
| 6 | the reader refuses (the file's name, its per-angle files, its direct-beam names) | edge | one dialog with the reader's sentence | B4, B7; T7 |
| 7 | a direct-beam file is missing | edge | the open stands and its note says so; where the reduction then fails, its own sentence stays (K20, K10) | B6; T6 |
| 8 | the file is written again while it is opened (by automated reduction, for one) | edge | refused: "the file changed while it was opened"; open it again | B3; T3 |
| 9 | a header that names a path as its experiment | pathological | refused before the library is asked | B2; T2 |
| 10 | a file whose look refuses (not regular, too large, not text) | pathological | the base's way, as before | B1, B5; T1, T5 |
| 11 | the library's own places are not this host's | not known before step 0 | step 0 stops | step 0 |
| 12 | the window's own open raises for a real row | not known before the leg and G1 | the leg fails and names the manifest row | B10; G1 |

## 6. Red-Green seed

Every token in the tests is made up, but the run of the repository's own LIQREF file. No test needs the
facility. A test that builds a state shows first that it built it.

| Test | Pins |
|---|---|
| T1 `test_the_look` | B1 |
| T2 `test_the_librarys_own_directories` | B2 |
| T3 `test_the_reads_of_an_open_are_of_one_file` | B3 |
| T4 `test_a_file_is_opened_as_a_whole_or_not_at_all` | B4 |
| T5 `test_load_extraction_chooses_the_reader` | B5, B8 |
| T6 `test_an_opened_sequence_is_shown` | B6 |
| T7 `test_a_refusal_is_said_once` | B7 |
| T8 `test_liqref_open_is_acknowledged_at_once` (in `tests/responsiveness_test.py`) | B9 |
| T9 `test_the_leg_is_found_and_ordered` | B10 |

### Values (each belongs to the row named, and is taken by the test named)

| Row | Value | Test |
|---|---|---|
| B1 | a combined file written by the library's own writer (as K4's tests write theirs): `Looked` with its experiment | T1 |
| B1 | the same file with its `experiment_id` taken out, made empty, made the number 7: `Looked(None)`, each | T1 |
| B1 | None, each: a text of QuickNXS's own format; an empty file; a path that is not there; a directory; a `# Config:` line that holds no JSON; a named pipe (the call returns: the test has a timeout); a path with a NUL character; a path the system cannot encode | T1 |
| B1 | `_header` stood in: returning `({"experiment_id": "E"}, 0.0)` gives `Looked("E")`; returning `({"experiment_id": "E"}, 0.0, None)` gives `Looked("E")`; raising K2's error gives None. It was called once, with the path, and with it stood in `files.open_regular` was not called | T1 |
| B2 | for a made-up experiment that is one name: the pair equals `(os.fspath(c.NEXUSpathRB), os.fspath(c.DBpath))` of a configuration `c` the test makes of the library's class with that `experiment_id`; both are text; they differ; the experiment is one of the parts of each path | T2 |
| B2 | `_library` stood in with a made-up configuration class whose two properties give made-up paths that hold the experiment it was given: the pair is those two paths | T2 |
| B2 | refused with K2's error, `_library` not called, each: `"/tmp/x"`, `"../x"`, `"a/b"`, `""`, `"."`, `".."`, `"a\x00b"`, `None`, `7`, `b"E"` | T2 |
| B2 | `_library` stood in to raise `ImportError`: K2's error, whose cause it is | T2 |
| B2 | `raw_file("/made/up", 7)` is `os.path.join("/made/up", "REF_L_7.nxs.h5")`; and the text `REF_L_{rb_num}.nxs.h5` is in the library's copy, in `nr_reduction_calc.py` (when the library names a run's file otherwise, this says so) | T2 |
| B3 | the model holds a sequence, a kept result and an opened curve (shown first). Inside a stand-in for the reader, **after the real reader has returned**, the file is put aside and another is renamed into its place, of the same size and the same time of modification (`os.utime`) and other data: `open` raises K2's error, and the model is what it was | T3 |
| B3 | the same, the file written again in its place with one data line more: the same outcome | T3 |
| B3 | the file not changed: the open stands and the curve is its columns. The model's own read of the data block raising K2's error: the open stands, no curve, `opened_said` | T3 |
| B4 | the model holds a sequence, a kept result and an opened curve (shown first), and the two directories and the first run's file are there. For each of rows 2 to 8 in turn the one thing is made wrong (no experiment; `default_directories` stood in to refuse; each directory in turn not there; the per-angle files claiming a position twice; a header's runs with no whole number and no per-angle file; the first run's file not there; the file changed inside a stand-in for the reader): K2's error, and the model is what it was | T4 |
| B4 | in rows 2 to 4 the reader was not called; in row 4 the sentence holds the path of the directory that is not there, and says which of the two it is | T4 |
| B4 | row 1: a text of QuickNXS's own format: None; the function given at construction was not asked, and the reader was not called | T4 |
| B4 | row 9: the pair; the model's recipe holds the experiment, the two directories the function gave and the runs; the function was asked once, with the recipe's experiment; `raw_file` is `adapter.raw_file` of the raw directory and the sequence's first run; `opened_curve` is the file's columns; `pending` is true and `reductions` is what it was | T4 |
| B4 | no function given at construction: `adapter.default_directories` (stood in) was asked once, with the experiment | T4 |
| B5 | a file of QuickNXS's own format, made as `LoadExtractionRoundTrip` makes one: `open_file` was asked once; the reduction list holds entries; the model's recipe is None | T5 |
| B5 | a pending header: `open_file` was not asked. The dialog cancelled: not asked | T5 |
| B5 | a MAGREF extraction is loaded (both lists hold entries, shown first); then a file of the new workflow: `clearRefList`, `clearNormList` and `HeaderParser` were not called, and both lists hold what they held | T5 |
| B5 | a file of the new workflow under the name `renamed.dat`: the LIQREF way (one dialog, with the reader's sentence about the name; `HeaderParser` not called). A text of QuickNXS's own format under the name `REFL_1_combined.dat`: the base's way (`HeaderParser` called) | T5 |
| B6 | a made-up sequence of three runs with their per-angle files, its first run the repository's LIQREF file under `adapter.raw_file`'s name (V5), three direct-beam files there, the reduction stood in. After `loadExtraction(path)`: `fileOpen` was called once, with `raw_file`; neither `openByNumber` nor `locate_file` was called; the active data is a LIQREF dataset of the first run; the model reduced once; the window's result has points; no dialog; nothing raised in a slot | T6 |
| B6 | the INFO records, in order, hold each note's sentence in the reader's order, all before `fileOpen` was called | T6 |
| B6 | the status bar's message when `loadExtraction` has returned is the summary, written out in the test for that sequence: four kinds, "a direct-beam file found (3)" among them | T6 |
| B6 | `open_file` stood in to give an `Opened` without notes: the summary ends after "runs." | T6 |
| B6 | the reduction stood in to raise K2's error: the status bar's message is the result's own sentence, and the summary was not said | T6 |
| B6 | a direct-beam file not there: the open stands; the INFO records hold its note | T6 |
| B7 | each in turn: the reader refusing (a position claimed twice); the first run's file not there; a directory not there. One `QMessageBox.warning`, whose text is `LIQREF: <the file's name> is not opened: <the error's sentence>` and holds neither "Error Message" nor "Traceback"; the model is what it was; the active data and both MAGREF lists are what they were (a MAGREF extraction loaded first, shown); the depth is 0, no cursor is set, the indicator's text is "Complete"; `fileOpen` was not called | T7 |
| B9 | inside a stand-in for `open_file`: the indicator's text is `Loading extraction...` and the depth is 1. When `loadExtraction` has returned for a sequence that opens and reduces: the depth is 0, no cursor is set, the indicator's text is "Complete", and `_activity_begin` was called once at depth 0 | T8 |
| B10 | the leg is found under its name; its `ORDER` is over K20's leg's and under the leak leg's; the detail the row function makes for a failing position of a made-up row holds the manifest row and the position, and no number of four digits or more | T9 |

### On the facility

**The leg** (B10), in the gate.

**G1**, a script of the campaign's ledger (`scripts/developer-k11-g1.py`), not a leg: for each manifest row,
in a worker with the window made without a display and its own model, **nothing given**:
`gui.loadExtraction(path)` of the row's stored file. For every row: no dialog was asked and nothing was
raised in a slot; the model's runs are the row's; the active data is the first run's; the plot has an entry
for each angle, "combined" and "opened file"; the model reduced once. For every row whose direct-beam files
in the library's own place have the recorded hashes: each angle's result is held to the row's hashes, as the
leg holds it. The other rows are counted. The verdict goes to the Developer's notes: rows opened and drawn;
rows held to their hashes; rows whose direct-beam files changed. No path, experiment or run.

## 7. Mutate-once gate

| # | Clause | Test | The wrong build | The assertion that goes red |
|---|---|---|---|---|
| M1a | B1 | T1 | `look` scans the header itself | with `_header` stood in to raise, `look` gives None for a real file of the new workflow |
| M1b | B1 | T1 | `look` unpacks two values | the stand-in that returns three gives `Looked("E")` |
| M1c | B1 | T1 | an experiment that is not text is taken | `Looked(None)` for the number 7 |
| M1d | B1 | T1 | a path the system cannot take raises | None for the path with a NUL character |
| M2a | B2 | T2 | the two directories in the other order | the pair equals the class's two properties, the raw runs' first |
| M2b | B2 | T2 | only an absolute experiment refused | `"../x"` is refused |
| M2c | B2 | T2 | only `os.path.basename` compared | `"."`, `".."` and `""` are refused |
| M2d | B2 | T2 | the directories joined by hand from a root | with the made-up class stood in, the pair is its two paths |
| M2e | B2 | T2 | the experiment checked after the library is asked | `_library` was not called for `"/tmp/x"` |
| M3a | B3 | T3 | the reads not tied | K2's error for the file put in its place |
| M3b | B3 | T3 | the four numbers taken after the reader's read | the same assertion: the file is changed after the real reader has returned |
| M3c | B3 | T3 | size and time compared, not device and inode | K2's error for the file renamed into its place with the same size and time |
| M3d | B3 | T3 | device and inode compared, not size and time | K2's error for the file written again in its place |
| M3e | B3 | T3 | the model changed before the numbers are compared | after the refusal the model is what it was |
| M4a | B4 | T4 | the model changed before the first run's file is looked at | after row 7 the model is what it was |
| M4b | B4 | T4 | the reader called before the directories are looked at | in row 4 the reader was not called |
| M4c | B4 | T4 | the directories asked for another experiment than the recipe's | the function was asked with the recipe's experiment |
| M4d | B4 | T4 | the last run taken for the first | `raw_file` names the sequence's first run |
| M4e | B4 | T4 | a refusal for a file the look does not take | row 1 gives None |
| M5a | B5 | T5 | the LIQREF way tried after `clearRefList` | both MAGREF lists hold what they held, and `clearRefList` was not called |
| M5b | B5 | T5 | the model asked for a pending header | `open_file` was not asked |
| M5c | B5 | T5 | the base's way tried after a refusal | `HeaderParser` was not called, and one dialog |
| M5d | B5 | T5 | the reader chosen by the file's name | the own-format text named `REFL_1_combined.dat` goes the base's way; the new-workflow file named `renamed.dat` the LIQREF way |
| M6a | B6 | T6 | the summary said before the file is opened | the status bar's message at the end is the summary |
| M6b | B6 | T6 | the summary said over a failed reduction | the message is the result's own sentence |
| M6c | B6 | T6 | the notes not said | the INFO records hold each note's sentence |
| M6d | B6 | T6 | the run opened through the search by number | `fileOpen` was called once with `raw_file`; `openByNumber` and `locate_file` were not called |
| M6e | B6 | T6 | each note of a kind named again in the summary | the summary written out: "a direct-beam file found (3)" once |
| M7a | B7 | T7 | the refusal said at INFO alone | one `QMessageBox.warning` |
| M7b | B7 | T7 | the exception given to the record | the text holds no "Error Message" |
| M7c | B7 | T7 | the first run's file opened after a refusal | `fileOpen` was not called |
| M8a | B9 | T8 | the model asked before the scope is entered | inside the stand-in the depth is 1 and the text is the message |
| M8b | B9 | T8 | a scope of K11's own after the base's | `_activity_begin` was called once at depth 0 |
| M9 | B10 | T9 | the leg ordered after the leak leg | its `ORDER` is under the leak leg's |

## 8. Acceptance criteria

1. Step 0's counts are in the ledger before the first commit of the build.
2. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, each
   leg with its wall time, the new leg among them with 45 rows identical; G1 is written with the verdict.
3. `git diff --stat 01ab218..HEAD` names the two new files and the six changed ones, and no other.
4. `git diff 01ab218..HEAD -- quicknxs/liqref/reduced_file.py quicknxs/liqref/adapter.py
   tests/responsiveness_test.py` shows additions only; in the first two, at the places the scope names.
5. `git diff 01ab218..HEAD -- quicknxs/main_gui.py` shows, inside `loadExtraction`, added lines only.
6. The suite passes with warnings as errors; ruff is clean on the new and changed files.
7. The `magref` leg passes with the baseline as it is; `gate/legs/magref.py` is not changed. K20's leg
   passes as it was.
8. Each row of section 7 has its observed result in a commit body; the mutation ledger lists where each
   value of section 6 is taken.
9. Each sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, or marked as inferred.
10. The pull request says: what R3 asks that is not done here (no widget shows the settings); the decisions
    D-1 to D-7; the list of "does not claim"; step 0's and G1's counts.

## 9. Decisions

- **D-1 — the reader is chosen by the reader's own look, and by nothing of the window's.** One function
  decides what a file of the new workflow is; the window does not decide it a second time, by a name or by
  a scan of its own. A file the look does not take goes the base's way, unchanged, a damaged file of the
  new workflow among them: it gets the base's own dialog, as today.
- **D-2 — the two directories are the library's own for the header's experiment.** For each reference row
  they are where the runs and the direct-beam files are (V8); by the campaign's reference it is also where
  automated reduction looks for a direct beam.
  QuickNXS writes no place of its own, and the header's experiment is taken only as one name. A caller can
  give the directories (`Model(directories=...)`), as the leg does. No dialog asks for one here: the panels
  of the later work items are where the user will choose.
- **D-3 — all or nothing.** The model is changed only when the file is read, the directories are there and
  the first run's file is there. A refusal leaves the window what it was.
- **D-4 — a file that changes while it is opened is not taken.** A stored file can be written again while
  the window reads it (automated reduction writes a sequence's file again as its runs arrive: inferred from
  the campaign's reference, not run here); a recipe from one writing and a curve from another would be drawn
  as one.
- **D-5 — a refusal is a dialog; the notes and the summary are INFO.** The gesture asked for a file; today
  its failure is a dialog (V1). What is not available for LIQREF, and a result's own sentence, stay at INFO
  (K20).
- **D-6 — a LIQREF open does not clear MAGREF's lists.** They are another instrument's work, and the LIQREF
  plot does not draw them.
- **D-7 — a leg, and G1 beside it.** The leg holds the window's own open to the reference's numbers at every
  gate, with the directories given, since a direct-beam file on the facility may have changed. G1 shows,
  once, the open with nothing given.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| the look: which files go the LIQREF way | B1 | T1 | M1a to M1d |
| the library's own two directories, and a run's file | B2 | T2 | M2a to M2e |
| the reads of one open are of one file | B3 | T3 | M3a to M3e |
| a file is opened as a whole or not at all | B4 | T4 | M4a to M4e |
| "Load Extraction" chooses the reader | B5 | T5 | M5a to M5d |
| what the window does with an opened sequence | B6 | T6 | M6a to M6e |
| a refusal is said once, as a warning | B7 | T7 | M7a to M7c |
| MAGREF's way is what it was | B8 | T5; V13's tests | M5a, M5c |
| the open is acknowledged at once | B9 | T8 | M8a, M8b |
| the window's own open gives the reference's numbers | B10 | T9; the leg | M9 |
| the open with nothing given, on the facility | section 6 | G1 | — |

## Revision history

- **Draft notes — 2026-12-09 (A-120, A-121):** the row, the facts read, the direction; ledger only.
- **Sealed and dispatched — 2026-12-09 (A-123), attempt 1 of 3:** written against `01ab218`, the tip K10
  passed with. What the seal settled: the reader is chosen by the reader's own look (D-1); the directories
  are the library's own for the header's experiment, taken as one name (D-2, V6, V8); the open is all or
  nothing in the model (D-3); the reads of one open are tied (D-4; sent here by K10's plan); a refusal is a
  dialog (D-5); new lines only in the two files the export work item's branch changes (V11); a leg, and G1
  with nothing given (D-7); step 0 before building.
