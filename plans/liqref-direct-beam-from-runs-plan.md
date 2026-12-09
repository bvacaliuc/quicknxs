# Plan: `liqref-direct-beam-from-runs` — a direct beam is made from one run or from several runs of one angle by the scientists' maker, in memory, and written only where the caller says

**Campaign:** `liqref` · **Leaf:** `liqref-direct-beam-from-runs` (K14; refs `triage/liqref-direct-beam-from-runs-v3`, `feature/liqref-direct-beam-from-runs`, `qa/liqref-direct-beam-from-runs`) ·
**Status:** v3 dispatched 2026-12-09, attempt 3 of 3, the last before the cap. v2 was built at `3ab5de9`: the gate passed, v1's two items are mended and shown mended, and the review gate rejected it on three small items: one in the save's clean-up, two in the tests (`todo.md` at `43b9677`). Before that: v2 dispatched 2026-12-09, attempt 2 of 3. v1 was built at `948a92d`: the gate passed, the making, the numbers, the tests and the machinery's change hold, and the review gate rejected it on two items, both in writing a file (`todo.md` at `2f2f034`) ·
**Base:** K5's branch at `7e8e8bf`: K5's passing tip `a1cfd0d` with K2's merged branch in it, which holds K1's branch and the base with K22 and K23. The feature branch is cut from that commit; v2 continued it from `2f2f034`, the first review's commit; v3 continues it from `43b9677`, the second review's. Written against K5 at `b2203bf`; each file this plan cites is the same at `7e8e8bf`. This work item needs K5's object and its staging, K2's error type and lock, and K1's gate ·
**PR:** draft; stacked on K5's request; only the human merges ·
**Requirement:** R11, its half without a window (the panel that shows a series, "Add direct beam" and "Save as spectrum file" in the window are K18) · **Review domains:** numerical (block), test (block), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files, and one existing file in the one place named.

1. `quicknxs/liqref/beam_maker.py` (new): making a direct beam from runs, and writing it where the caller says
   (B1 to B9).
2. `gate/legs/direct_beam_from_runs.py` and `gate/made_truth.py` (new): the gate's leg and its task (B10).
3. `tests/liqref_beam_maker_test.py` (new): the pins of section 6 that need no facility.
4. `gate/rows.py` (K1's): the part of `run` that tells one row's result becomes a function, `outcome_of`, which
   `run` calls (B11). What `run`, `leg` and `result` return is what they return today.

**Out.**

- Every other file. K5's module is used as it is (`read_direct_beam`, `stage`, its objects, its rule for a
  name). K2's adapter is used as it is: its error type and its lock are imported, and the file is not changed.
  The copied library is not changed.
- The window: the panel that shows a series, "Add direct beam", "Save as spectrum file", and the question
  before a file is written over (K18).
- Writing over a file that is there. This work item refuses it (D-5).
- Runs for which the library's reader finds no attenuator log: the reader raises, and its error is given as
  it is (B8). Runs before 2024 are K16's.
- Three things that are asked of the maintainer and not guessed here: what one run with several slit openings
  is, which runs need the attenuators' values flipped, and whether the detector angle is the angle that must
  agree between runs. This plan takes the caller's word for the second and a proposed bound for the third.
- One scaffold for both kinds of library call (D-3).
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

R11 of the work document: "**The direct beam from runs,** in memory. 'Add direct beam' takes one run, several
runs of the same angle, or a spectrum file made before; no directory is scanned for one. A file is written
only when the user asks, into the directory they point to." Its acceptance: for the cadmium series of the
reference's list of test runs, the spectrum equals, to nine significant digits, the file the library's maker
writes from the same runs into a directory it is given; the file QuickNXS writes into a directory the test
gives equals it too; with no directory given nothing is written; runs of different angles are refused; no
directory is listed and no file opened beyond those named.

Today the direct beam of a LIQREF reduction is a file made beforehand with the launcher's maker, which by its
defaults writes into the experiment's directories (the reference's `02`, sections 2 and 5). K5 reads such a
file. No file of `quicknxs/`, `gate/` or `tests/` outside the copied library calls the maker (`git grep` for
`Direct_Beam` and `direct_beam_maker` at `b2203bf`: the copy's list of its files, the gate's list of the
library's modules, and one comment). The maintainer decided on 2026-12-03 that QuickNXS makes these files as
the launcher does, and that this is built first of the two ways to add a direct beam that K5 does not give.

### What v2 asks

v1's build passes the gate; the review found the making byte for byte the library's in six cases, each value of
B2 to B11 and each row of B11's table red, and the change to the machinery exact. Two items block, both in
writing a file (`todo.md` at `2f2f034`):

1. **D-9:** writing the scratch copy of the cadmium data can raise the system's error as it is (a full disk, a
   limit on a file's size).
2. **B9, D-5:** a save that fails part way leaves a cut-off file under the direct beam's name. A second try is
   then refused, and a later reader takes the cut-off file as a direct beam, with no error.

v2 asks for these two, each with its way; for one line on the same path as the second (the name that is used
is checked, also when it is the beam's own); for one sentence of a description; and for four test values that
the review found missing. What the review lists beside them is named under "Left as it is in v2".

### What v3 asks

v2's build passes the gate. Both of v1's items are mended and shown mended: the copy of the cadmium data is held
to the one error type, and a save puts the whole file under the name or nothing, in each way the review tried.
Three items block, each small (`todo.md` at `43b9677`):

1. **D-9: the clean-up of the made-up name lets the system's error out as it is.** Where the file is already
   under the name, a save that has worked is reported as an error of another type. Where the link was refused,
   K2's error is replaced by the clean-up's.
2. **T4: "the lock let go between the reading and the making" stays green** when the lock is let go and taken
   again at another place than the one the test looks at.
3. **T5: "the cadmium file read a second time" stays green** when the second read does not go through Python's
   `open`.

v3 is the last attempt before the cap. It asks for these three, each with its way, and for one sentence of a
description. It takes in nothing else: what the same review lists beside them is under "Left as it is in v3".

## 2. Verified facts (2026-12-07; K5's branch at `b2203bf`, the same at `7e8e8bf` in every file cited; the library's copy at `bb0b41e`)

Paths without a directory are in `quicknxs/liqref_engine/lr_reduction/`.

| # | Fact | Where |
|---|---|---|
| V1 | **The maker.** `Direct_Beam(experiment_id=None, NEXUSpath=None, savepath=None)`: with an experiment it builds both directories under the facility's tree; without one it takes the two it is given. `create_db(run_list, save_name, plot=True, mu_file=None, flip_atten=False, return_traces=False, experiment_id=None)` returns the wavelength, the intensity and the error, and with `return_traces` also each run's wavelength, intensity and number; it raises `ValueError` when either directory is not set | `direct_beam_maker.py:13-32, 72-120, 237-239` |
| V2 | **What it opens.** Each run's file by its name, `REF_L_<run>.nxs.h5` in the directory given: once for the attenuator's log, once to bin it. It lists no directory: `git grep` for `listdir`, `scandir`, `glob`, `walk` and `iterdir` in the maker's module, the reader's and the tools' finds none | `direct_beam_maker.py:123-125, 138-141`; `binary_processing.py:11-60, 143-238` |
| V3 | **The cadmium data.** Without `mu_file` the maker reads the file that the library's settings name for the start time of the first run it takes up (`cd-attenuator-correction-file`: one dated entry, a path in the facility's tree), and reads it once for each run. With `mu_file` it reads that file. The file is not part of the copy | `direct_beam_maker.py:160-168`; `nr_tools.py:565-614`; `settings.json`, the last entry |
| V4 | **The order.** The maker sorts the runs by their cadmium thickness, thinnest first, and trims the last of them with another dead-time threshold than the others | `direct_beam_maker.py:122-135, 171-176` |
| V5 | **The angle.** The header's `tthd` is that of the last run taken up (the last value of the detector arm's readback), rounded to two decimals; its error is the spread of that one number. The maker compares no angles: runs of two angles give a file | `direct_beam_maker.py:220, 241-251`; `binary_processing.py:149` |
| V6 | **The direct pixel** is fitted for each run; the header holds the mean and the spread over the runs, each rounded to two decimals. For one run the spread is zero | `direct_beam_maker.py:147-153, 220, 246-247` |
| V7 | **A call that returns has written the file:** `np.savetxt(Path(save_base, save_name), …)`, after the directory is made if it is not there; no argument turns that off. The header is the one K5 reads (K5's plan, V1). The numbers are written in numpy's default format, 18 decimals of the mantissa, so a number read back is the number written. The file's name is not in its content | `direct_beam_maker.py:222-236` |
| V8 | **What it prints and plots.** Lines on the standard output for each run. With `plot=False` it makes no figure. The module imports pyplot when it is imported | `direct_beam_maker.py:5, 100-101, 129, 165, 192-195, 212-218, 250` |
| V9 | **The attenuators.** The reader takes the attenuator's position from one log, and where that fails from four others; a comment dates the four from 2024-07 and the one from 2026-03. `flip_atten` turns each value over: "earlier runs had an issue in the log files". For which runs is not in the code | `binary_processing.py:203-234`; `direct_beam_maker.py:82, 290-301` |
| V10 | **A multiplier.** The maker reads `scale_multiplier` from each run's log and scales that run's intensity by its square, "to handle slit-scan DBs"; without the log it takes 1 | `direct_beam_maker.py:188-203`; `binary_processing.py:157` |
| V11 | **K5's object and its staging.** `read_direct_beam(path)` gives a `DirectBeam` that holds `content`, the bytes read, and an `Origin(name, path, sha1, size, mtime, db_runs)`. `stage(beams, directory)` writes each object's content under its origin's name into a directory that exists, creates each file exclusively, and refuses a name that is already there. It does not look at the name: K5's `_plain_name` does, for a record | `quicknxs/liqref/direct_beam.py:55-79, 175-188, 271-293` |
| V12 | **K2's scaffold for a library call:** one lock for the process; the standard output kept; a figure the call left closed; a scratch directory of its own, removed; a library error raised as `LiqrefError` with the error as its cause | `quicknxs/liqref/adapter.py:58, 183-214` |
| V13 | **The machinery.** `rows.map_bounded(function, tasks, jobs, bound, probe_task)` runs a module-level function over tasks of any picklable kind in spawned workers, each with a bound, and returns each task's `(status, payload, pid, state)`. Telling that result (a result; a raised error, read through `classify`; a timeout; a dead worker) is written inside `rows.run`, with "manifest row" in its texts, and `run` takes its tasks from the manifest | `gate/rows.py:154-165, 203-216, 288-328` |
| V14 | **A set of the reference's list of test runs** is read by its purpose with K1's `magref_baseline.reference_runs(reference)`. The list holds a set of the purpose `liqref-cadmium-series`: several direct-beam runs of one experiment | `gate/magref_baseline.py:57-66`; the reference's `reference/test-runs.tsv` |
| V15 | **The comparison.** `truth.data_hashes(path)` gives the hash of a file's rows of numbers as written, and at nine digits, with comment and blank lines left out | `gate/truth.py:32-43` |
| V16 | **No open branch changes `gate/rows.py`:** K1's branch and the branches of K2, K3, K4, K5 and K21 hold the same file | the file's blob at `f7ad3c6`, `a6c4efa`, `bef0eca`, `7521053`, `7e8e8bf` and `4222ec2` is one, 2026-12-09 |

Not established by reading:

- That the maker, called as B4 calls it, gives for the set what a direct call of the maker gives, for the
  series and for one run alone. The leg shows it (G1).
- That the pinned maker with its defaults gives, for the set's runs, what the instrument's own file of those
  runs holds. This work item's gate does not show it; acceptance 9 measures it where it can.
- What the maker gives for a run with several slit openings, and which runs need `flip_atten`. Asked.

## 3. Design — behaviours

"Values" are the values a guard's test takes; each one named is taken by a test.

| # | Behaviour | Values |
|---|---|---|
| B1 | **One module, no window.** `quicknxs/liqref/beam_maker.py`. Importing it imports neither Qt, nor `quicknxs.config`, nor Mantid, nor the library, nor pyplot, and creates no file | — |
| B2 | **What is asked.** `make_direct_beam(runs, raw_directory, name=None, attenuation_file=None, flip_attenuators=False)`. Refused before the library is reached, each as K2's error without a cause: (a) no runs; (b) a run that is not a whole number above zero: a Python `int`, or a value that gives one through `operator.index`, and not a `bool`; (c) a run given twice; (d) no raw directory, or one that is not a directory; (e) a run whose file `REF_L_<run>.nxs.h5` is not a file in that directory, the run named, the directory not listed; (f) a name that K5's rule for a name refuses; (g) an attenuation file given that is not a file. A refusal of this row makes no scratch directory | (a) an empty list; (b) `0`, `-1`, `1.0`, `"7"`, `True`, `None` refused, and `numpy.int64(7)` taken; (c) `[7, 8, 7]`; (d) `None`, `""`, a path that is a file; (e) the first run's file absent, and the last run's; (f) `"a/b"`, an absolute path, `".."`, `""`, a name with a NUL; (g) a path that is absent, and one that is a directory |
| B3 | **One angle.** Before the maker is called, each run's detector angle is read with the library's own reader (`get_log_values`, its `tthd`; one reading of a run's logs serves this row and B5). The runs are of one angle when the largest and the smallest of these angles differ by no more than `SAME_ANGLE`, 0.01 degree, the step in which the maker's header writes the angle. A difference closer to that bound than `ANGLE_TOLERANCE`, a billionth of a degree, is at the bound. Otherwise the call is refused, and the error's text holds each run with its angle, in the order the runs were given, as `run <number> at <angle to three decimals>`. An angle that is not a finite number is refused, the run named. One run is of one angle. `SAME_ANGLE` is proposed and not confirmed by the scientists; the module says so (`RULE_STATUS`) | two runs at one angle; at 4.00 and 4.01; at 0.29 and 0.30, whose difference a binary number holds as a little more than 0.01 (taken); at 4.00 and 4.011 (refused; the text holds `run 7 at 4.000` and `run 8 at 4.011`); three runs at 0.000, 0.008 and 0.016 (refused: each neighbour agrees, the ends do not); an angle of `nan`, and of `inf` (refused, the run named); one run; the library's reader asked once for each run |
| B4 | **The call.** The maker is the library's, reached through K1's copy under the library's own name, as K2's adapter reaches the library. It is constructed with the raw directory, a scratch directory of this module's own, and no experiment. It is called once, with: the runs as a list of Python `int`s in the order given; a file name; `plot=False`; `mu_file`, the copy of B5; `flip_atten` as given; `return_traces=True`; no experiment. The reading of the runs' logs (B3, B5) and the maker's call are made in one hold of K2's lock: a making waits while a reduction or another making runs in the process, and a reduction waits for a making | the stand-in records its construction and its call, each argument by its name and its value; a making started while a reduction holds the lock has reached neither the library's reader nor the maker while the reduction is still running, and has reached both when it ended; the same with the two exchanged |
| B5 | **The cadmium data are the bytes that were hashed.** With no attenuation file given, the file is the one the library's settings name for a run's start time: the library's `read_settings` is asked once for each run, with the start time its reader returns. If the runs name more than one file the call is refused, and the text names each. With a file given, it is that file. The file is read once. A copy of the bytes read is written into the scratch directory and is the `mu_file` of B4. The result holds the file's path, the SHA-1 and the size of the bytes read, and whether the caller gave it. A file that cannot be read is K2's error, with the system's error as its cause and a text that says a file can be given | not given, the runs naming one file; not given, two runs naming two files (refused, both in the text); given; the file written again on disk after it was read and before the maker reads it (the stand-in reads `mu_file` and finds the first content; the test shows first that the file on disk did change); absent (the cause is a `FileNotFoundError`); a directory |
| B6 | **The object.** The maker's file is read from the scratch directory with K5's `read_direct_beam`. The result's direct beam is that object with an origin of its own: the name given, or `DB_<run>.txt` for one run and `DB_<lowest run>-<highest run>.txt` for several; no path and no time of modification; the SHA-1 and the size of the content; the source runs as the header writes them. Its content is the maker's file, byte for byte. K2's error, in four cases: the maker leaves no file; it leaves one that K5's reader refuses; one without the direct pixel or the detector angle; one in which either is not a finite number | the name given; not given, for one run (`DB_7.txt`) and for `[9, 7, 8]` (`DB_7-9.txt`); the content equal to the bytes the stand-in wrote; no file; a file with two columns; a file without `db_pixel`, and one without `tthd`; `db_pixel = nan`, and `tthd = inf` |
| B7 | **What the result holds.** Plain data, and no type the library defines: the direct beam (B6); the runs as given; the order the maker took them in, read from its traces; each run's detector angle; each run's trace, its wavelength and its intensity as copies; the record of the cadmium data (B5); `flip_attenuators`; the library's version and the copy's commit; what the library printed | each field by its value, from a stand-in that returns its traces in another order than the runs were given; an array of the stand-in changed after the call, and the result's unchanged |
| B8 | **Errors, the standard output, figures and the scratch directory, as K2's adapter has them.** An exception the library raises, in the reading of a run's logs (the run named) or in the maker, is K2's error with the library's message and the exception as its cause. An interrupt, or an exit of the interpreter, passes through unchanged. What the library prints is in the result and not on the caller's standard output. A figure the call left is closed. The scratch directory is removed when the call returns: after a result, after a refusal of B3, B5 or B6, after an error of the library, and after an interrupt | the maker raising `ValueError`; the maker raising an `OSError` with the number of an input/output error (K1's `rows.describe` of the error raised finds that number in its chain); `KeyboardInterrupt` coming through as itself; the reader raising `KeyError` for the second of two runs (the error's `run` is that run); a line the stand-in prints; a figure the stand-in opens; the scratch directory absent after each of the five ways of returning (the test shows first that it was there during the call) |
| B9 | **Nothing is written but on request, and then one file.** `make_direct_beam` creates, changes and removes no file in the raw directory, in the working directory or in the directory of the attenuation file. `save_direct_beam(made, directory, name=None)` writes the direct beam's content under its name, or under the name given if K5's rule takes it, into a directory that exists, through K5's `stage`, and returns the path of the file. It makes no directory. It writes over nothing: a file, a directory or a link of that name that is already there is refused. The object handed in is not changed | making: the three directories listed with each file's size and time before and after, and equal (the test shows first that the listing differs when a file is added to one of them); saving: the bytes of the file equal the content; under another name; into a directory that does not exist (refused, and still not there); onto a name that is there as a file, as a directory, and as a link that points at nothing; a name with a directory in it |
| B10 | **The gate gets a leg,** `direct-beam-from-runs`, ordered 31: after the other legs that reduce and before the leak leg. A file under `gate/legs/` and its task in `gate/made_truth.py`. The set is the one of the reference's list of test runs with the purpose `liqref-cadmium-series`, read with K1's `reference_runs`; its raw directory is the experiment's under the mount, as K1's legs build it. The task runs in one spawned worker, through `rows.map_bounded`, under the machinery's run conditions and bound, in a scratch directory outside the repository and the mount. It does, for the set's runs and then for the first of them alone: (1) the library's maker is called directly on the runs as whole numbers, with the raw directory, a directory of the scratch, and plotting off; (2) `make_direct_beam` is called on the same runs; (3) `save_direct_beam` writes the result into another directory of the scratch. Then, for each of the two: the rows of numbers of the result's content, of the saved file and of the library's file are compared with `truth.data_hashes`, and identical or equal to nine digits passes; the header's `db_pixel`, `db_pixel_err`, `tthd`, `tthd_err`, `db_runs` and attenuator line are equal as texts in all three. **The task has no `except` of its own.** What it raises goes back to the machinery and is told through `rows.outcome_of` (B11): an error with a host's number anywhere in its chain is a host error and no verdict; another error is a failed set. The texts the task returns name the set by its purpose and say which comparison did not hold; they hold no run, no experiment, no file's name and no number. What the task raises is told with the machinery's rule: numbers of four digits or more and experiments are left out. A reference without the set, or a set without runs, is a leg that cannot run | with a stand-in for the library, on a made-up set under a made-up mount: both forms identical; the stand-in's file differing from the result in one value beyond nine digits (a mismatch whose text says which comparison); differing in the header's `tthd` only; **the maker raising an error that carries the number of an input/output error: the task raises, and the leg's result is a host error; the same with a permission error: a failed set**; a reference without the set (cannot run); each text the task returns read for the made-up run numbers, experiment and file names, and a raised error's text as the leg gives it read for the made-up run numbers and experiment (none found; the test shows first that the raw message held them) |
| B11 | **The machinery tells any task.** In `gate/rows.py`, the part of `run` that turns one row's `(status, payload, pid, state)` into its outcome and its text becomes a function, `outcome_of(label, status, payload, state)`, and `run` calls it for each row with the label it writes today. `run`, `leg` and `result` return what they return today, and `tests/gate_test.py` passes as it is | the table below, each line; K1's tests of `run` unchanged |

**B11's table** (what `outcome_of` answers; it is what `run` answers for a row today):

| Status | The payload | The probe's state | The outcome | Its text |
|---|---|---|---|---|
| a result | a passing outcome, no text | — | that outcome | none |
| a result | another outcome, with a text that holds a number of five digits | — | that outcome | the text with the number left out |
| raised | a chain that holds a host's number | whatever it is (the machinery does not probe then) | host | the label, the error's type and the number's name |
| raised | a chain that holds another number and no host's | whatever it is | failed | the label, the type, the number's name, the message with numbers of four digits or more left out |
| raised | a chain without a number | answers | failed | as the line above, without a number's name |
| raised | a chain without a number | absent; error; silent | host | the label, the type, and what the directory did |
| timeout | the bound | answers | failed | the label, "did not end within" the bound |
| timeout | the bound | absent; error; silent | host | the same, and what the directory did |
| died | an exit code | — | failed | the label, "its worker died", the code |

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B5, B8, D-9 | **Writing the copy of the cadmium data is held to the one error type.** An error of the system when the copy is opened, written or closed is K2's error with it as the cause, and the scratch directory is removed, as B8 says for an error of the library |
| B9, D-5 | **A save puts the whole file under the name, or nothing.** `save_direct_beam` no longer writes through K5's `stage`, which writes straight into the name and leaves what it wrote when a write fails. The way: (1) the name that is used, given or the beam's own, is checked by K5's rule; (2) the directory must be there, and none is made; (3) the content is written to a file of a name the module makes up, in that directory, created exclusively and with the mode a file made by Python's `open` gets; (4) that file is linked to the name with `os.link`, which the system refuses when a file, a directory or a link of that name is there, also a link that points at nothing: then nothing is written over, and the save is refused as v1 refuses it; (5) the made-up name is removed, when the save ends and when it raises. An error of the system at (3) or (4) is K2's error with it as the cause; no file of the name is left by it, and a second try succeeds once the cause is gone. A directory whose filesystem refuses the link is refused in the same way: there is no second way of writing |

The standing sentences these act with, and what holds for each:

- B9, "writes over nothing: a file, a directory or a link of that name that is already there is refused": holds,
  and now also for a name that appears while the save runs (the link is refused by the system at that moment).
- B9, "It makes no directory" and "The object handed in is not changed": hold.
- B9, "through K5's `stage`": taken back, for the reason in the row. D-6 holds: K5's rule for a name is still
  the one rule.
- B9, "Nothing is written but on request, and then one file": holds for what is left. While a save runs, a
  second file stands in the directory under the made-up name; step (5) removes it. If the process is ended
  during a save, that file can stay (inferred, not shown); the name never holds part of a file.
- B8, "The scratch directory is removed when the call returns": holds, and v2 adds the failed copy to its list.

### Left as it is in v2 (the review's advisories that are not taken)

Each is a refusal or a wording, not a wrong number; they go into the pull request's text as limits.

- A detector-angle log stored in single precision: two angles a hundredth of a degree apart can be refused,
  because the difference is then the bound and a little more than the tolerance. The reference's set stores
  double precision.
- Source runs that numpy wraps over two header lines (eleven runs of six digits): K5's reader keeps the first
  line, as the library's does.
- A cadmium file compressed by its suffix, and a direct beam's name that ends in such a suffix: refused.
- At the gate's bound the making's scratch directory stays in the system's temporary directory.
- Arguments of other types than the ones named (an array of runs, a directory as bytes) raise as Python raises
  them: the caller's error.

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart |
|---|---|---|---|
| B5, D-9 | an error of the system put into the opening of the copy, into its writing, and into its closing (the test stands a file in the place of the one the module writes): K2's error each time, the system's error its cause, and no scratch directory afterwards | T8 | the copy written with no handling (this branch at `948a92d`) |
| B5, D-9 | the same with the system itself: in a child process with a limit on a file's size below the cadmium file's size, the signal for it ignored: K2's error, and its cause says that the file is too large | T8 | an error handled at the opening and not at the writing |
| B9 | a save whose writing fails part way (a limit on a file's size below the content's size, in a child process): K2's error with the system's error as its cause; no file of the name in the directory; no other new file in it; then the same save without the limit succeeds, and the file's bytes are the content | T10 | the file written straight into its name (this branch at `948a92d`: a cut-off file stays and the second try is refused) |
| B9 | a file of the name that appears after the content is written and before it is put under the name (the test makes it from inside a function stood in the place of `os.link`, then calls the real one): refused; that file's bytes are what the test wrote; no made-up name is left | T10 | the name looked for first and the file then renamed onto it (the other file is written over) |
| B9 | a filesystem that refuses the link (an error of the system put into `os.link`): K2's error with it as the cause; no file of the name and no made-up name left | T10 | the content then written straight into the name |
| B9 | the mode of the saved file is the mode of a file the test makes with Python's `open` in the same directory | T10 | the file made by a call that gives it to its owner alone |
| B9, D-6 | a result whose direct beam's own name holds a directory (the test builds such a result): refused, and nothing is written in or beside the directory | T10 | the name checked only when it is given |
| B3 | three runs given with the largest angle first and the smallest second (0.016, 0.000, 0.008): refused; two runs given as 8 then 7, at 4.011 and 4.000: the text holds `run 8 at 4.011` before `run 7 at 4.000` | T3 | the last angle held against the first; the runs sorted in the text |
| B4 | `flip_attenuators` given as true reaches the maker as true, and given as false as false | T4 | the value not passed on |
| B4 | after the last run's logs are read and before the maker is called, K2's lock is held: a thread that tries to take it without waiting does not get it | T4 | the lock let go between the reading and the making |
| B5 | the cadmium file is opened once: the opens of its path are counted | T5 | the file read a second time for its hash |

### Behaviours made exact in v3

| Row | What it says now |
|---|---|
| B9 (step 5), D-9 | **Removing the made-up name never raises the system's error as it is.** A made-up name that is not there any more at the removal is no error, as in v2. Where the system refuses to remove it for another reason: (a) if the save was failing already, K2's error for that failure is the one raised, as it would be without the refusal, and its text also says that the made-up file stays, by its name; (b) if the file had been put under the name, K2's error is raised whose text says that the direct beam is saved under its name and that the made-up file beside it stays, by its name, with the system's error as its cause |

The standing sentences this acts with, and what holds for each:

- v2's step (5), "the made-up name is removed, when the save ends and when it raises": holds where the system
  removes it; where it does not, (a) or (b) says so.
- v2, "An error of the system at (3) or (4) is K2's error with it as the cause; no file of the name is left by
  it, and a second try succeeds once the cause is gone": holds; in case (a) the made-up file stays as well, and
  the error names it.
- B9, "returns the path of the file": holds for a save after which nothing is left but the file. In case (b)
  the file is saved and an error is raised; its text says first that the file is saved. A second try is then
  refused, rightly: the name is there.
- D-9, "one error type": this row is what makes it hold at the clean-up.
- v2's rows for the copy of the cadmium data, the name, the mode and the link: not touched.

### Left as it is in v3 (asked or advised by the second review, and not taken at the last attempt)

Each goes into the pull request's text, and into the campaign's ledger for the work item that next writes a
file (the saving of a reduced file), where the writing can be done once for both.

- On a network filesystem the system can report an error for a link that it has made. The save then says that
  a file of the name is there, though it is its own (inferred for a real mount, not shown). Comparing the two
  files' identity before the error is given would settle it.
- Nothing is forced to the disk before the link; after a crash of the host some filesystems can leave a short
  file under the name.
- Three points of the tests: the mask is not set inside the test of the mode; the child of T8 keeps the home
  it inherits; the made-up file's directory is not pinned.

### Values added in v3 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart |
|---|---|---|---|
| B9 (step 5), D-9 | the file put under the name, and then the removal of the made-up name refused (an input/output error put into `os.unlink` for the made-up name alone): K2's error; its text says that the direct beam is saved under its name, and holds the made-up file's name; the system's error is its cause; the name holds the whole content; the made-up file is still there | T10 | the removal's error raised as it is (this branch at `3ab5de9`); the refusal passed over without a word |
| B9 (step 5), D-9 | the link refused because a file of the name is there, and then the removal refused in the same way: K2's error that nothing is written over, with the text it has without the refusal, and after it the made-up file's name; the other file's bytes are what they were | T10 | K2's error replaced by the removal's (this branch at `3ab5de9`) |
| B9 (step 5) | the made-up name gone before the removal (the test removes it from inside a function stood in the place of `os.link`, after the real link): the save returns the path, and the file's bytes are the content | T10 | "not there" at the removal raised as an error |
| B4 | a recording object stood in the place where the module finds K2's lock (`adapter._LOCK`), for one making of two runs with a stand-in library that records too. The record is kept in order. In it the lock is taken once and let go once, and between the two stand every reading of a run's logs, every call of the settings, the maker's construction and the maker's call; none of these stands before the lock is taken or after it is let go. No thread is used | T4 | two holds of the lock, with the gap at each of the three places the review tried: right after the logs; around the check of the angles; right before the maker is called |
| B5 | the opens of the cadmium file's path during one making are counted with an audit hook on the `open` event, which sees Python's `open`, `io`, `os` and `pathlib`; the hook counts only while the test's flag is set. One open | T5 | a second read for the hash through `pathlib`; through `io.open`; through Python's `open` |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/beam_maker.py` (new) | `make_direct_beam`, `save_direct_beam`, the result's types, `SAME_ANGLE`, `ANGLE_TOLERANCE`, `RULE_STATUS` (B1 to B9) |
| `gate/legs/direct_beam_from_runs.py` (new) | the leg: `NAME`, `ORDER = 31`, `run(ctx)` (B10) |
| `gate/made_truth.py` (new) | the leg's task, a function of a module that the machinery's worker imports, and the telling of its result (B10) |
| `gate/rows.py` (K1's) | `outcome_of`, and its call in `run` (B11) |
| `tests/liqref_beam_maker_test.py` (new) | section 6 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | several runs of one angle | common | one direct beam in memory; nothing written | B4 to B7, B9; T4 to T9; G1 |
| 2 | one run | common | the same, from that run | B3, B6; T3, T6; G1 |
| 3 | runs of two angles | edge | refused before the maker is called; each run's angle in the text | B3; T3 |
| 4 | a run's file is not in the directory | edge | refused, the run named; the directory not listed | B2 (e); T2 |
| 5 | a run without the attenuator's log: the library's reader raises | edge | K2's error, the run named, the reader's error as its cause | B8; T8 |
| 6 | no points are left after the maker's cuts: the maker raises | edge | K2's error with the maker's message | B8; T8 |
| 7 | the cadmium data file is not on this host (a workstation without the facility's tree) | edge | K2's error: the file could not be read, and a file can be given | B5; T5 |
| 8 | the runs' dates name two cadmium files | pathological | refused, both named | B5; T5 |
| 9 | the cadmium file is written again while the maker runs | pathological | the maker reads the copy that was hashed | B5; T5 |
| 10 | the maker's defaults write into the experiment's directories | pathological | no experiment is given and both directories are; three directories are listed before and after | B4, B9; T4, T9 |
| 11 | a file of the name is already where the caller points | edge | refused; nothing is written over | B9; T10 |
| 12 | the mount fails while a run is read | common on the analysis cluster | K2's error with the system's error in its chain; in the gate the task raises it and the machinery decides whose fault it is | B8, B10, B11; T8, T11, T12 |
| 13 | a making and a reduction at once in one process | edge (the window) | one waits for the other | B4; T4 |
| 14 | the attenuators' values need flipping for these runs | edge | the caller's `flip_attenuators`, recorded in the result; which runs need it is asked, not guessed | B4, B7; T4, T7 |
| 15 | LIQREF cannot be made to work without changing MAGREF | not expected here: no file of MAGREF's path is touched | — | Declared scope |

## 6. Red-Green seed

The stand-in for the maker stands at the one function through which each module reaches the library, as K2's
tests stand at `adapter._library`. It writes its file with the call of `numpy.savetxt` and the header of V7,
on made-up arrays. Every number and every name is made up.

| Test | Pins |
|---|---|
| T1 `test_import_is_clean` | B1: in a child process whose home is a scratch directory, importing the module leaves Qt, `quicknxs.config`, `mantid`, the library and pyplot out of the loaded modules and creates no file |
| T2 `test_what_is_refused_before_the_library` | B2: each value; the stand-in is neither constructed nor asked for a log; no directory is made under the temporary root; the raw directory is not listed (the calls are counted, and the count is shown to rise when the test lists it) |
| T3 `test_runs_of_one_angle` | B3: each value; for the refused pair the text holds `run 7 at 4.000` and `run 8 at 4.011`, the first before the second |
| T4 `test_the_call_of_the_maker` | B4: each value |
| T5 `test_the_cadmium_data_are_what_was_hashed` | B5: each value |
| T6 `test_the_object_is_the_makers_file` | B6: each value |
| T7 `test_what_the_result_holds` | B7: each value |
| T8 `test_errors_output_figures_scratch` | B8: each value |
| T9 `test_making_writes_nothing` | B9, making: each value |
| T10 `test_saving_writes_one_file_and_over_nothing` | B9, saving: each value |
| T11 `test_the_legs_task_and_its_telling` | B10: each value |
| T12 `test_the_machinery_tells_any_task` | B11: each line of its table, asserted by outcome and by text |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** the new leg passes: the set and its first run alone, each identical or equal to nine digits, the
  outcome of each written.
- **G2** the leg is shown to fail: in a scratch copy of the tree, `make_direct_beam` is made to hand the maker
  `flip_atten=True` where it was asked `False`; the leg names the set and says which comparison did not hold.

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.
For every value named in section 3, the guard is broken for that value alone and the test is seen to go red.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M1 | B1 | T1 | the library imported when the module is | T1 |
| M2 | B2 | T2 | each refusal of (a) to (g) dropped, one at a time; `True` taken as a run; the raw directory listed to find a run's file | T2, each |
| M3 | B3 | T3 | the tolerance dropped; neighbours compared and not the ends; the bound doubled; an angle that is not finite let through; the angles left out of the text; the two angles exchanged in the text | T3, each |
| M4 | B4 | T4 | an experiment given; `plot` left at its default; the runs sorted before the call; `return_traces` dropped; the call made outside the lock | T4, each |
| M5 | B5 | T5 | the file's own path handed to the maker; the hash taken of the path; two files named and the first taken; the settings asked for the first run only | T5, each |
| M6 | B6 | T6 | the origin's path left as the scratch file's; the name built from the first and the last run given; a file without the direct pixel taken; a direct pixel of `nan` taken | T6, each |
| M7 | B7 | T7 | the order taken from the runs as given; the arrays not copied; `flip_attenuators` not recorded | T7, each |
| M8 | B8 | T8 | the library's error raised as it is; the cause dropped; an interrupt raised as K2's error; the scratch directory kept after an error; the printed lines let through | T8, each |
| M9 | B9 | T9, T10 | the maker's directory set to the raw directory; the saving making its directory; the saving writing over a file; a name with a directory in it taken | T9 or T10, each |
| M10 | B10 | T11, G2 | the task catching its maker's error and answering a mismatch; the header's entries not compared; the saved file not compared; a run's number in a text | T11, each; G2's second run |
| M11 | B11 | T12 | in `outcome_of`: a host's number told as failed; no number and a silent directory told as failed; a timeout with a silent directory told as failed | T12, each |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, with
   the legs of the base and the new leg, each with its wall time; G1 and G2 are written with the verdict.
2. What this branch adds beyond K5's branch is the four new files and the change in `gate/rows.py`, and no
   other: `git diff --stat 7e8e8bf..HEAD`. In `gate/rows.py` the change is the
   function of B11 and its call.
3. The suite passes with warnings as errors and lists no fewer tests than its base plus this file's.
   `tests/gate_test.py` is not changed. Ruff is clean on the changed files with the repository's
   configuration.
4. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame, where
   each value of section 3 is taken, and every change without a row.
5. K1's leg for the reference passes on this branch: nothing of the reference is in what any commit adds, in
   the names of its paths, in the commit messages, the branch name or the pull request's text.
6. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
7. The pull request names: the three things asked of the maintainer; that `SAME_ANGLE` is proposed; that
   nothing is written over; that the scaffold of a library call is written a second time (D-3); that the
   cadmium file is read as K5 reads a file.
8. The branch holds `7e8e8bf`: K5's passing tip, and with it K2's branch, K1's and the base with K22 and K23.
9. A note in the campaign's ledger, written before the `qa/` tag and not in the subject: for the set, the
   cadmium thickness the maker prints for each run with the attenuators' values as they are and flipped; and,
   if a direct-beam file of the seat's cache names the set's runs as its source runs, whether its rows of
   numbers equal the made ones at nine digits with either. It fails nothing. It is what the maintainer takes
   to the scientists.
10. No `todo.md` is in the tree at the tag.
11. **(v2)** The builds named in the last column of "Values added in v2" each leave the suite red; the commit
    body says which test. What v2 changes is in `quicknxs/liqref/beam_maker.py` and
    `tests/liqref_beam_maker_test.py`, and in `gate/rows.py` one sentence of a description:
    `git diff --stat 948a92d..HEAD` names those three and no other.
12. **(v2)** The description of `outcome_of` says what the function does with a result's text: a passing
    outcome's text is returned as it is, as `run` returned it before.
13. **(v2)** The pull request names what is left as it is (the five of "Left as it is in v2"), beside v1's list.
14. **(v3)** The builds named in the last column of "Values added in v3" each leave the suite red, each of the
    three places of the lock's gap and each of the three second reads among them; the commit body says which
    test. What v3 changes is in `quicknxs/liqref/beam_maker.py` and `tests/liqref_beam_maker_test.py`:
    `git diff --stat 3ab5de9..HEAD` names those two and no other. In the module the change is in
    `save_direct_beam`: its clean-up and its description.
15. **(v3)** The description of `save_direct_beam` says of the made-up name what B9 says: it is removed when the
    save ends and when it raises; it can stay if the process is ended during a save, or if the system refuses
    to remove it, and then K2's error names it. The pull request names what is left as it is in v3.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`), as they bear here. *Make the
guard's test see the case it claims:* the values of section 3 are each broken alone (section 7), and a test
that builds a state shows first that it built it (T2's count, T5's changed file, T8's scratch directory,
T9's listing). *A sentence that says every, never, always, cannot or whatever* is pinned by a named test, or
reworded to what a test shows, or marked as inferred: B8 lists the five ways a call returns, B9 the three
directories. From K5's third review: a leg that told a row's error by itself told a host's fault as a verdict
against the work, so this leg's task raises and the machinery tells (B10, B11, M10's first mutation). From
K5's first review: a bound compared as binary numbers hold it answers the wrong way for values written to two
decimals, so B3 has a tolerance and a value that needs it. From K4's third review: a behaviour is written
with the way that keeps it true, or left out; what this plan leaves out is named under "Out".

## 10. Decisions

- **D-1 — the object is read from the maker's own file, in a scratch directory.** The maker returns the three
  arrays and not the direct pixel or the angle; its file holds all of them. Reading the file with K5's reader
  gives one way into the object for a file made before and for one made now, and makes the saved file the
  maker's bytes. The reference names the scratch directory a workaround with a date on it, until the maker can
  be called without writing; the date is the library's.
- **D-2 — the angles are compared here, before the maker, because the maker compares none (V5).** The rule is
  this plan's proposal, as named values. A confirmed rule changes one number and its test.
- **D-3 — the scaffold of a library call is written a second time, and K2's file is not changed.** K6 changes
  K2's adapter; one scaffold for the reduction and the making is a later work item's, noted in the ledger. The
  lock is K2's own, imported: with two locks a making and a reduction would take the process's standard output
  from each other.
- **D-4 — the cadmium data are copied into the scratch directory and the copy is handed to the maker,** so that
  what was hashed is what was read (K5's D-2, for a second file).
- **D-5 — nothing is written over.** A direct-beam file is named by the reductions made with it; a file
  written again under its name is K5's case "changed" for each of them. The window's work item asks the
  question; this one refuses.
- **D-6 — K5's rule for a name is called and not written again.** Its function carries an underscore; there is
  one rule for a name in the package.
- **D-7 — the leg's yardstick is the library's maker, called directly in the same worker,** as R11 has it. It
  shows that QuickNXS's way into the maker changes nothing. It does not show that the pinned maker gives what
  the instrument's files hold; acceptance 9 measures that where it can.
- **D-8 — `gate/rows.py` is changed in one place, and the telling of a task's result is not written a second
  time.** The reference's other sets will need the same (K16's leg). A leg that tells results by itself can
  tell a host's fault as a verdict.
- **D-9 — one error type,** K2's, with the library's or the system's error as its cause.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| one module, clean import | B1 | T1 | M1 |
| what is refused before the library is reached | B2 | T2 | M2 |
| runs of one angle; the angles in the refusal | B3 | T3 | M3 |
| the call of the maker; one library call at a time | B4 | T4 | M4 |
| the cadmium data are the bytes that were hashed | B5 | T5 | M5 |
| the object is the maker's file, with an origin of its own | B6 | T6 | M6 |
| what the result holds | B7 | T7 | M7 |
| errors, output, figures, the scratch directory | B8 | T8 | M8 |
| nothing written but on request; nothing written over | B9 | T9, T10 | M9 |
| the set's direct beam equals the library maker's; a host's fault is the machinery's to tell | B10, R11 | T11, G1, G2 | M10 |
| the machinery tells any task | B11 | T12, `tests/gate_test.py` unchanged | M11 |

## Revision history

- **v1 — 2026-12-07 (A-69), staged; read again by this seat on 2026-12-08 (A-72): the lock's hold and two cells of B11's table made exact; sealed and dispatched 2026-12-09 (A-78), attempt 1 of 3.** Written against K5's branch at `b2203bf` (its third
  build, at the cap; the module is the review's "holds"), the library's copy at `bb0b41e`, and the reference's
  design for the direct beam with the maintainer's decisions of 2026-12-03 in it. Sealed on 2026-12-09 against
  `7e8e8bf`, K5's passing tip with the merged base in it: the eleven files this plan cites are each the same
  blob there as at `b2203bf`, and order 31 is free among the legs (10, 20, 25, 28, 40; 27, 29 and 30 are other
  branches').

### v2 — 2026-12-09, dispatched, attempt 2 of 3: rejected at the review gate on two items, both in writing a file

**The rejection** (`todo.md` at `2f2f034`; the gated commit `948a92d`; the gate passed, the new leg 2 identical;
the numerical and the test review passed; the change to `gate/rows.py` exact on 1610 results):

1. D-9: the scratch copy of the cadmium data is written with no handling: a full disk or a limit on a file's
   size leaves as the system's error.
2. B9, D-5: saving goes through K5's `stage`, which writes straight into the name; a write that fails part way
   leaves a cut-off file there, a second try is refused, and the cut-off file reads back as a direct beam.

**What changes in this text.** "What v2 asks"; "Behaviours made exact in v2", two rows, and the standing
sentences they act with; "Left as it is in v2"; "Values added in v2", eleven rows; acceptance 11 to 13. The
declared scope names the same files; v2 changes three of them, one of them in a description only.

**Why the save gets a way of its own.** v1 wrote "through K5's `stage`" so that a direct-beam file is written in
one place. `stage` is made for a scratch directory, where what a failed write leaves does no harm; a save goes
where automated reduction reads. Writing beside the name and linking is the way that never shows a reader part
of a file and never writes over one. The same way will serve the saving of a reduced file (K6), which can then
lift it out.

**Type domains** (what each changed path acts on):

- the write of the cadmium copy: its opening, its writing, its closing; a limit of the system on a file's size;
- a save: the writing ending, failing part way; the name absent, there as a file, as a directory, as a link
  that points at nothing, appearing while the save runs; the directory there, not there; its filesystem taking
  the link, refusing it; the name given, the beam's own; a name with a directory in it;
- the runs and their angles: given in rising order, with the extremes not at the ends, in falling run number;
- `flip_attenuators`: true, false;
- K2's lock: before the logs are read, between the reading and the making, after the making.

### v3 — 2026-12-09, dispatched, attempt 3 of 3, the last before the cap: rejected at the review gate on three small items

**The rejection** (`todo.md` at `43b9677`; the gated commit `3ab5de9`; the gate passed, the new leg 2 identical;
v1's two items mended and shown mended; 13 of the Integrator's 16 mutations red, the three left none of them a
value of the plan):

1. D-9: the clean-up of the made-up name passes over "not there" and lets any other error of the system out
   as it is: a finished save reported as the system's error, or K2's error replaced by it.
2. "Values added in v2", B4, T4: two holds of the lock stay green when the gap is not at the settings call,
   the one place the test looks at.
3. "Values added in v2", B5, T5: a second read of the cadmium file stays green when it goes through `pathlib`
   or `io.open`, because the test counts by replacing Python's `open`.

**What changes in this text.** "What v3 asks"; "Behaviours made exact in v3", one row, and the standing
sentences it acts with; "Left as it is in v3"; "Values added in v3", five rows; acceptance 14 and 15. The
declared scope names the same files; v3 changes two of them.

**Where v2's text fell short.** Its step (5) said that the made-up name "is removed", and gave the removal no
way to fail. Its values for the lock and for the one open each named a wrong build and left the test's way of
seeing it open: a probe at one place, a count of one way of opening. v3 gives each test its way: the whole
order recorded; the system's own event counted.

**Why nothing else is taken in.** This is the last attempt. What the review asks beside the three is not
shown on a real mount or is a point of the tests; each is named, and goes to the work item that next writes a
file.

**Type domains** (what each changed path acts on):

- the removal of the made-up name: done; "not there"; refused by the system, after a link that was made, after
  a link that was refused;
- K2's lock during one making: one hold; two holds, with the gap right after the logs, around the check of
  the angles, right before the maker is called;
- the cadmium file during one making: one open; a second through Python's `open`, through `io`, through
  `pathlib`.
