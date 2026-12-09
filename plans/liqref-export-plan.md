# Plan: `liqref-export` — a reduction is saved as the files the library itself wrote, with one line more that lets it be repeated, and nothing is written anywhere else

**Campaign:** `liqref` · **Leaf:** `liqref-export` (K6; refs `triage/liqref-export-v3`, `feature/liqref-export`, `qa/liqref-export`) ·
**Status:** v3 dispatched 2026-12-09, attempt 3 of 3, the last before the cap. v2 was built at `86074a4`: the gate passed, v1's four items are mended and shown mended, and the review gate rejected it on two items of one line each (`todo.md` at `09c8ca2`). v3 continues from `09c8ca2`. Before that: v2 dispatched 2026-12-09, attempt 2 of 3. v1 was built at `02662ec`: step 0 held, the gate passed, the new leg passed on the 45 rows, and the review found the saving to hold under each of its probes; the review gate rejected it on four small items, one in the code and three in the tests (`todo.md` at `cda8f7a`). v2 continues from `cda8f7a`. Before that: dispatched 2026-12-09, attempt 1 of 3. Staged on 2026-12-07; sealed again on 2026-12-09 against the tip K25 passed with, `eedfc7d`, which holds K4's passing tip `7ba3fe9` and K5's `7e8e8bf` ·
**Base:** `feature/liqref-readers-open-safely` at `eedfc7d`. K6 changes one file of K2's and one of K4's, as K25 left them, and uses K5's record ·
**PR:** draft; stacked on K25's request; only the human merges ·
**Requirement:** R7 · **Review domains:** test (block), security (block), numerical (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files, and two existing ones in the places named.

1. `quicknxs/liqref/export.py` (new): `save` and `put_files` (B2 to B6, B9).
2. `gate/legs/ground_truth_saved.py` and `gate/saved_truth.py` (new): the gate's leg and its row function (B8).
3. `tests/liqref_export_test.py` (new): the tests of section 6, those of B1 and B7 among them.
4. `quicknxs/liqref/adapter.py` (K2's): the option `keep_files` of `reduce_recipe`, the type `Kept`, the field
   `Result.files`, and the module's description where it speaks of saving (B1). Without the option the adapter
   does what it does today.
5. `quicknxs/liqref/reduced_file.py` (K4's): it reads the one line a file saved by QuickNXS carries; `Opened`
   gains two fields; a second closed list of note kinds; the module's description where it speaks of the runs
   and of the writer (B7). A file without that line opens as it does today.

**Out.**

- Every other file, and every other part of those two. `quicknxs/liqref/files.py` and
  `quicknxs/liqref/direct_beam.py` are used as they are. K1's, K2's, K4's and K5's legs, K1's comparison and
  the rows machinery are used as they are.
- K2's, K4's, K5's and K25's test files: not changed.
- K5's `stage`, and the saving of a made direct beam (another work item, not in this branch): each keeps its
  own way of writing. A later work item can move them onto this module's `put_files`.
- The window and its Save action: which directory, which suffix, the question before a file is written over.
- The eight-column variants; ORSO (K15); the settings file for automated reduction (K17).
- Writing anything into a directory the caller did not give.
- `pyproject.toml` and the lock: the new modules belong to a package that is already installed.
- Any change to the library; Mantid; anything of the reference.

## 0. Before anything is built: the premise is shown (step 0)

R7 asks that a saved file, opened again, "reduces to the same data blocks", and the backlog's row asks that the
library's `reduce_from_file` reproduces the reduction from it. Both reduce a second time, from the settings the
first reduction ended with. V13 says why that need not give the same numbers where automatic scaling is on. It
is read in the code and was not run. So it is run first.

**The step.** At the branch's base, before a line of K6 is written. For every manifest row, through K1's rows
machinery:

1. reduce the row's recipe through K2's adapter, as K2's leg does (`program_truth.recipe_of`);
2. make a second recipe that differs from the first in its settings alone: they are the first result's
   `settings` without the seven the adapter sets (`adapter.OWNED`);
3. reduce it;
4. hold the second result's combined curve and each of its angles to the row's hashes by K1's comparison
   (`truth.compare_row`), as K2's leg holds the first.

- **Every row holds** ("identical" or "equal to nine digits"): the premise stands. Go on with the build. The
  tally goes into the first commit's body and into the verdict (acceptance 1).
- **A row does not hold:** build nothing more and make no `qa/` tag. Write into the campaign's ledger, in the
  Developer's logbook and its notes for this work item (not into the subject): the manifest rows by their
  numbers; for each, whether its recipe has `AutoScale` on, how many angles it has, and what K1's comparison
  gave. Whether R7's sentence stands for such rows is not the Developer's to settle, nor this plan's: the
  Analyst puts it to the human the same day.

The script of the step is kept in the ledger beside those notes.

## 1. Request and symptom

R7 of the work document: "**Save a file that can be repeated.** The new workflow's combined and per-angle
files. The header holds every run of the sequence, not only the last; the 55 settings; the direct beam's
origin; the library's version and QuickNXS's." Its acceptance: "a file saved by QuickNXS opens under R3 and
reduces to the same data blocks, by R1's rule of nine digits. A test asserts that reducing and saving write
nothing outside the directory the user chose." The backlog's row adds: the library's `reduce_from_file`, given
the saved file as its settings file, reproduces the reduction at nine digits. And the maintainer: the library
must read the files QuickNXS saves, and nothing saved breaks the launcher or automated reduction.

Today K2's adapter reduces and keeps nothing; K4's reader opens a file the library wrote; K5 knows where a
direct beam came from. Nothing saves a reduction.

### What v2 asks

v1's build passes the gate, and the review found the saving to hold under each of its probes: what is written,
where, and how. Four items block, each small (`todo.md` at `cda8f7a`):

1. **B7, B9: a line of QuickNXS whose `mtime` is a whole number of some hundreds of digits makes K4's reader
   raise the interpreter's `OverflowError`.** The same number in a record makes `save` raise it.
2. **M4d: "the header's shape not held" stays green** for a build that holds the number of lines alone.
3. **M7e: "the file opened a second time" stays green** when the second open does not go through the
   package's one place.
4. **M9: "an error of the system let out of `put_files`" stays green** when the error is the look's.

v2 asks for these four, each with its way, and for one sentence more in what the module does not claim. What
the review lists beside them is under "Left as it is in v2".

### What v3 asks

v2's build passes the gate, and v1's four items are mended and shown mended. Two items block, each of one line
(`todo.md` at `09c8ca2`):

1. **B5 and B9: the sentence `save` builds for a refused `mtime` can itself raise.** It puts the value's own
   text into the sentence, and Python refuses to write a whole number of more than 4300 digits as text: the
   interpreter's `ValueError` leaves `save` before K2's error is made. A subclass of `float` whose conversion
   raises `ValueError` passes the check too.
2. **M9: "an error of the system let out of `put_files`" stays green at one more step:** the look at the name
   after a placing the system refused.

Both are of one kind: an exception that is not K2's finds a way out of `save` or `put_files`. The first review
found one such way, the second two more. **v3 is the last attempt before the cap. It closes the kind, not the
two instances alone:** one rule at the boundary of the two functions, the two fixes the review asks for, and a
value for each call of the system in `put_files`. It takes in nothing the review advised beside them.

## 2. Verified facts (read again on 2026-12-09 at `eedfc7d`; the library's copy at `bb0b41e`, under `quicknxs/liqref_engine/lr_reduction/`)

| # | Fact | Where |
|---|---|---|
| V1 | **The library's writer.** `output_file = config_header.Spath / f"{sname}"`, then `.dat`; `numpy.savetxt(output_file, array, header=head, delimiter='\t')`: four columns Q, R, dR, dQ; numpy puts `# ` before each header line | `save_reduced_data.py`, `save_results` |
| V2 | **Its header, fourteen lines,** in this order: `NR_runs = `, `Run Title: `, `DB = `, `Method = `, `Normalize = `, `Autoscale = `, `Scaling factors = `, `Lambda Range = `, `Angles: `, a rule of dashes, `Config: <JSON>`, a rule, `columns = Q, R, dR, dQ (sigma)`, a rule. The JSON is `json.dumps` of the configuration object's own dictionary, made safe for JSON: one line, ASCII. The `Lambda Range` line holds the character U+212B; numpy writes the file in the process's own text encoding | `save_reduced_data.py`, `_build_header` |
| V3 | **When the library saves, and under which names.** The constructor of its class settles `subname`: None or empty becomes the empty text; text that does not start with `_` gets one in front. In `reduce(save=True, save_all=True, ...)`: with `save_all`, each angle is saved as `f"{Sname}_{i+1}_{rb_num}{subname}"` with the configuration as it stands at that angle (its scale factors are changed as the angles go) and the angles' values so far; with `save` or `save_all`, the combined curve as `f"{Sname}_combined{subname}"` at the end. Where the settings' `save8col` is true, each is also saved as `..._8col.dat` | `nr_reduction_calc.py`, `__init__` and `reduce` |
| V4 | **The library's loader** takes the first line that starts with `# Config:` and parses what follows `# Config: ` as JSON; then `numpy.loadtxt` reads the rest, where `#` lines are comments. Every key must be an attribute of its configuration, or it raises `AttributeError` | `new_reduction_from_file.py`, `load_from_file`, `json_to_config` |
| V5 | **The four paths** of a configuration are properties: an override if it is set, else a place under the experiment's own directory. The dictionary that is written into a file holds the four overrides as they were | `nr_reduction_config.py` |
| V6 | **`reduce_from_file`** takes a settings file, loads it for each group of runs, sets the runs, the experiment, `Sname = f"REFL_{sequence}"` and the plotting switch, then the caller's `override_params`, reduces, and saves into the configuration's save folder. K1's leg calls it with the four overrides under the seat's scratch and cache, `subname` and `plotON`, and with `plot=False, save_json=False, check_for_prior=False, save_pdf_summary=False`, and compares the files it wrote | `new_reduction_from_file.py`, `reduce_from_file`; `gate/truth.py`, `reduce_row` |
| V7 | **The launcher's batch tab** takes a `.json` or a reduced `.dat` as its settings file and calls the same `reduce_from_file` with four paths of its own; its overplot reads `.dat` files as columns | the reference's review of the launcher |
| V8 | **K2's adapter** calls `reduce(save=False, save_all=False, plot=False, save_pdf_summary=False)` with a scratch directory of its own for the save and binary folders, removes the scratch, and returns `Result(angles, combined, settings, version, commit, printed)`. K2's own test holds that `save` and `save_all` are false | `quicknxs/liqref/adapter.py`; `tests/liqref_adapter_test.py`, `test_what_the_library_is_given` |
| V9 | **K4's reader** returns `Opened(recipe, sequence, suffix, notes)`. It reads the header in one pass, through `files.open_regular`, takes the first `# Config:` line, and asks that each header line is UTF-8. The runs come from the per-angle files beside the combined file. Its notes are of a closed list of nine kinds, `KINDS`, and K4's own test holds `KINDS` to those nine | `quicknxs/liqref/reduced_file.py`; `tests/liqref_reduced_file_test.py` |
| V10 | **K5's `Record`** is what a reduction says about its direct beam: `Record(name, path=None, sha1=None, db_runs=None, mtime=None)`. `_plain_name` refuses a name that is not a file's name | `quicknxs/liqref/direct_beam.py` |
| V11 | **The library makes a file's path from settings.** `Spath / f"{sname}"`: a `Sname` that is an absolute path, or that holds a separator and `..`, takes the write out of the save folder. Read in the code; not run | `save_reduced_data.py`, `save_results` |
| V12 | **Not every header line is escaped.** `Normalize`, `Autoscale`, `Lambda Range`, `DB`, `Method` and `NR_runs` are written with Python's own text of the value. A setting that is text with a line break gives more header lines, and one of them can start with `Config:`. Read in the code; not run | `save_reduced_data.py`, `_build_header` |
| V13 | **A reduction repeated from the settings it ended with.** With `AutoScale` on, the library multiplies an angle's `ScaleFactor` by the factor it finds in the overlap with the angle before. A second reduction, from those settings, looks for a factor again. The factor is a weighted mean of ratios, and for data that is already scaled it is 1, but for one branch: where the earlier angle has more points in the overlap than the later one (`len(y1) > len(y2)`), the later angle's errors are interpolated and their square root is taken, and there the second factor need not be 1. **Read in the code; not run: the Analyst's seat has no facility data.** 20 of the 45 manifest rows have `AutoScale` on, 16 of them with more than one angle. Step 0 runs it | `nr_reduction_calc.py`, `reduce`; `nr_tools.py`, `calc_scaling_factors`, `weighted_mean` |
| V14 | One manifest row has `save8col` true | the reference's recipes |
| V15 | **Linking.** `os.link` onto a name that is there raises `FileExistsError`, for a file, a directory and a link that points at nothing. A file created exclusively has the mode a plain `open` gives. Shown on the campaign's hosts in another work item's build and reviews | the campaign's ledger |

## 3. Design — behaviours

"Values" are the values a guard's test takes. Each one named is taken by the test named in section 6, and a test
that builds a state shows first that it built it.

### B1 — the adapter can keep the files the library writes

`reduce_recipe(recipe, keep_files=False)`. Without the option the call is what it is today. With it:

1. the library's class is made as today; its constructor settles `subname` (V3);
2. **before `reduce` is called,** the names the library will write under its save folder are made as the library
   makes them (V3): for each position `p` whose run is not None, `"%s_%d_%s%s.dat" % (Sname, p, run, subname)`;
   and `"%s_combined%s.dat" % (Sname, subname)`. Each must be a file's name and no more: text that is not empty,
   is not `.` or `..`, and holds no `/`, no `os.sep` and no NUL. If one is not, the call is refused with K2's
   error, and `reduce` is not called (V11);
3. `reduce(save=True, save_all=True, plot=False, save_pdf_summary=False)`: the library saves each angle and the
   combined curve into the adapter's scratch, as it does by itself;
4. each of those names is read from the scratch's save folder, whole, through `files.read_regular`, with the
   bound `KEPT_BOUND` (64 MiB) and the words "a file the library wrote". That module is imported inside the
   call, as the library is: it imports this one;
5. `Result.files` is a tuple of `Kept(position, run, content)`: one for each angle, in the order of
   `Result.angles`, with that angle's position and run; then one for the combined curve, whose position and
   run are None. `content` is the bytes read. Another file the library left in the scratch (the eight-column
   variants where `save8col` is true) is not kept;
6. the scratch is removed, as today.

An angle that fails, or a file of step 4 that is not there or is over the bound: K2's error, and no result.
`Result` gains the field `files`, its last, `()` by default.

**Values (T1).** With the option: three angles (three `Kept` with positions 1, 2, 3 and their runs, then the
combined one; each content equal, byte for byte, to what the library's writer wrote into the scratch, which the
stand-in records as it writes); one angle; a sequence whose second position has no run (the files of positions
1 and 3, and the combined one); `save8col` true (the test shows first that eight files were written for three
angles; four are kept); an angle that fails (K2's error; the scratch is gone); a kept file over the bound (the
bound set small for the test); the library is given `save` and `save_all` true. Names, each refused, with
`reduce` not called (the stand-in counts its calls: none) and no file made where the name points: `Sname` an
absolute path under the test's directory; `Sname` `../../made-up`; `subname` `_a/b`; a run that is the text
`7/8`; `Sname` with a NUL in it. Without the option: `files == ()`.

### B2 — what is saved, and under which names

`export.save(result, directory, records=(), suffix=None, overwrite=False)` writes one file for each angle,
`REFL_<sequence>_<position>_<run><suffix>.dat`, and the combined file, `REFL_<sequence>_combined<suffix>.dat`,
into the directory given, through one call of `put_files` (B6): the angles' files in the angles' order, then
the combined file. It returns their paths in that order.

Refused before anything is written, each with a sentence that says which:

- a result whose `files` is empty: it was reduced without its files kept;
- `files` that are not one for each angle of `Result.angles`, in their order and with their positions and runs,
  and then one for the combined curve;
- a `Sname` in the result's settings that is not text of the form `REFL_<digits>` (`[0-9]+`): K4's reader opens
  no other name;
- an angle's run that is not an integer, or is negative, or is a truth value;
- an `RBnum` in the result's settings that is not a list of integers and None, or whose runs are not the
  angles': position `p` holds the run of the angle at position `p`, and a position that holds None has no
  angle;
- the suffix: the one given, or, where None is given, the settings' `subname`. It must be text that is empty or
  starts with `_` (the form the library's constructor leaves, V3: another would not come back from the library
  as it was written), and holds no `/`, no `os.sep` and no NUL;
- `records` that B5 refuses;
- a kept file that B4 refuses.

**Values (T2).** Saved: three angles; one angle; a second position without a run; no suffix given (the
settings' `subname`); the suffix `_second`; the empty suffix. Refused, nothing written: a result without files;
its files in another order; one file too few; `Sname` `made_up`; `Sname` `REFL_12x`; a run `True`; a run `-3`;
a run `"7"`; an `RBnum` that names another run than the angle's; the suffixes `second`, `_a/b`, a suffix with a
NUL, the number 2.

### B3 — the data block is the library's, byte for byte

In each file saved, every line that does not start with `#` is as the library wrote it, and so is the order of
the lines. **Values (T3):** each file of a sequence of three angles.

### B4 — the header is the library's, line for line, but for five settings in its `Config` line

The header of a kept file is its lines that start with `#`, before the first that does not.

1. **It must be the library's fourteen lines** (V2): line `n` starts with the `n`-th of `# NR_runs = `,
   `# Run Title: `, `# DB = `, `# Method = `, `# Normalize = `, `# Autoscale = `, `# Scaling factors = `,
   `# Lambda Range = `, `# Angles: `, `# ---`, `# Config: `, `# ---`, `# columns = `, `# ---`. A kept file with
   more or fewer header lines, or with a line of another start, is not saved: K2's error says which file and
   which line, and nothing is written (V12).
2. **Line 11,** after `# Config: `, must be a JSON object that holds `_Spath_override`, `_BINpath_override`,
   `_NEXUSpathRB_override`, `_DBpath_override` and `subname`. Otherwise the file is not saved.
3. **Line 11 is written again** as `# Config: ` and `json.dumps` of that object with five values changed: the
   four overrides are null, so that a reader of the file takes the library's own places and never the adapter's
   scratch (V5); `subname` is the suffix written. The keys and their order are as they were, and each other
   value. Each kept file's own line is taken: an angle's file holds the settings as they stood at that angle
   (V3).
4. **Each other header line** is as the library wrote it, byte for byte.

**Values (T4).** For the combined file and for each angle's file of a sequence of three angles: each of the
four overrides (a path of the scratch in the library's file, which the test shows first; null in the saved
one); `subname` with no suffix given and with one given; each other key, and the order of the keys (the test
shows first that `json.dumps(json.loads(...))` gives back the library's own line, so that what follows is a
comparison of bytes); each of the thirteen other header lines. The library's own `load_from_file` and
`json_to_config` take each saved file. Refused, nothing written: a kept file of fifteen header lines (made
through the library's own writer with `Normalize` set to the text `True` followed by a line break and
`Config: {}`; the test shows first that the library wrote fifteen); one of thirteen; a line 11 that is not
JSON; one whose object lacks `subname`.

### B5 — one line more, QuickNXS's own

After line 14 of each file's header, and so the header's last line: `# QuickNXS: ` and `json.dumps` of an
object with these keys, in this order, and no other:

| Key | Value |
|---|---|
| `format` | the number 1 |
| `runs` | `RBnum` as the result's settings hold it: every run of the sequence in the order of its positions, null where a position has none |
| `direct_beams` | one object for each angle, in the angles' order, with these keys and no other: `position`; `name`, the direct-beam name the settings give for that position (`DBname[position - 1]`); `path`, `sha1`, `db_runs`, `mtime`, the record's, or null |
| `quicknxs` | `quicknxs.version.str_version` |
| `library` | an object of `version` and `commit`, the result's |

The line is the same in each file of one save. It holds no time of day of the save and nothing of the host,
the user or the directory: a result saved twice gives the same bytes.

`records` is empty, or holds one of K5's `Record` for each angle, in the angles' order. Refused before anything
is written: another count than the angles'; a record whose `name` is not the name the settings give for its
angle; a `DBname` that is not a list, or is too short for a position, or whose name for an angle is not a
file's name by K5's rule (`direct_beam._plain_name`); a record's `path`, `sha1` or `db_runs` that is neither
text nor None; a `mtime` that is neither a number nor None, or is a truth value, or is not finite (made exact
in v2).

**Values (T5).** Three angles with three records: one with its five fields, one with a name and a hash, one
with a name alone. No records given (each entry holds the name the settings give; the rest null). The same
result saved twice, into two directories: equal bytes, file by file. The line is the fifteenth and last of the
header, in each file. Refused, nothing written: two records for three angles; a record that names another
file; a `DBname` shorter than the positions; a `mtime` of `True`; a `mtime` that is not finite; a `path` that
is a number.

### B6 — the files are put whole, and nothing is written anywhere else

`export.put_files(directory, named, overwrite=False)` is the one function of the module that writes. `named` is
a sequence of `(name, content)`, `content` bytes. It returns the paths in the order given. Its way:

1. **The names.** Each must be text that is not empty, is not `.` or `..`, and holds no `/`, no `os.sep` and no
   NUL; no name is given twice. Otherwise refused.
2. **The directory** must be there (`os.path.isdir`). No directory is made.
3. **The look** at each name (`os.lstat`), before anything is written: the first table below.
4. **The writing.** For each pair, in the order given: a made-up name, `.quicknxs-saving-<16 hex digits>`, in
   the directory given; created exclusively, with the mode Python's `open` gives (`open(path, "xb")`); the
   content written whole; forced to the disk (`os.fsync`); the file's device and inode taken from its
   descriptor (`os.fstat`); closed. An error of the system here is K2's error, with it as the cause; no file
   has been put under a name of the save by then.
5. **The placing,** once each of the contents is written and closed, in the order given: without `overwrite`,
   `os.link(made_up, target)`; with it, `os.replace(made_up, target)`. If the system reports an error for
   either, the name is looked at (`os.lstat`): where it holds the very file that was written (the device and
   inode of step 4), the file counts as put, and the placing goes on (a network filesystem can report an error
   for a link or a rename it has made; inferred for a real mount, shown with a stand-in). Otherwise K2's
   error: for `FileExistsError`, that a file of the name appeared in the directory and nothing is written
   over; for another, that the file could not be put under its name, with the system's error as the cause.
6. **A failure at the placing of the `k`-th file.** The files put before it stay under their names; the `k`-th
   and those after it are not put; K2's error names both lists. No file that was put is taken away again.
7. **The end,** whether the call returns or raises: each made-up name that is still there is removed. One that
   is not there (a replacement took it) is no error. Where the system refuses to remove one, K2's error says
   that the made-up file stays, by its name: if the save was failing, it is K2's error for that failure, with
   its first cause, and the leftover named after it; if each file had been put, its text says first that the
   files are saved. After an interrupt, the interrupt stands.

What stands at a name of the save, and what is done:

| At the name, at the look | without `overwrite` | with `overwrite` |
|---|---|---|
| nothing | written | written |
| a regular file | refused; nothing written | replaced |
| a directory | refused; nothing written | refused; nothing written |
| a link, to a file, to a directory or to nothing | refused; nothing written | refused; nothing written |
| a named pipe | refused; nothing written | refused; nothing written |

| Put at the name after the look | without `overwrite` | with `overwrite` |
|---|---|---|
| a regular file | refused by the link: "appeared"; its bytes are kept | replaced |
| a link | refused by the link; the link is kept | the link is replaced, not what it points to |
| a directory | refused by the link | refused by the system's error; the directory is kept |

**And nothing anywhere else.** When `save` returns or raises, the directory given holds what it held, the
files of the save that were put, and no other name (but a made-up file the system refused to remove, which the
error names). The user's home, the working directory and the system's temporary directory hold what they held.

**Values (T6, `put_files`).** Each cell of the two tables, for a save of three files with the case at the
second name; in each refused cell, the listing of the directory and the bytes of what stood there are what
they were. A name with a separator; the same name twice; a directory that does not exist. An error put into
the open, the write, the `fsync` and the close of the second made-up file (nothing under a name; no made-up
name left; a second try puts the three). An error put into the second placing, for `os.link` and for
`os.replace` (the first file is under its name with its whole content; the second and third are not; no
made-up name is left; K2's error names the first as put and the two as not put). A limit on a file's size,
below the second content's size, in a child process with the signal ignored (the test shows first that a plain
write under the limit fails; no file under a name; no made-up name left). The link made and an error then
reported, `FileExistsError` and an input/output error (the save returns; each name holds its content). An
error reported with another file at the name (refused; the other file's bytes are kept). The same two for
`os.replace`. The removal of a made-up name refused, after each file was put (K2's error; its text says first
that the files are saved, and holds the made-up file's name), and after a refused link (K2's error for the
refusal, and the made-up file's name after it). `os.fsync` called once on each made-up file's descriptor
before its close. The mode of each saved file, with the mask set inside the test to 022, 077 and 002.

**Values (T6b, `save`).** For a save that returns, one that is refused at the look, and one that fails at its
second placing: the listings of the directory given, of a home, of a working directory and of a temporary
directory that the test made and set for the call, before and after. The test shows first that a file written
into each of the three would be seen.

### B7 — K4's reader reads QuickNXS's line where there is one

- **Which line.** QuickNXS's line is the header's last line, where that line starts with `# QuickNXS: `. It is
  read in the one pass over the header: the file is opened once, as today. A line of that start that is not
  the header's last is a comment like another.
- **Taken or not.** What follows `# QuickNXS: ` must be a JSON object with the keys of B5 and no other, each
  value of its kind: `format` the number 1 and not a truth value; `runs` a list, each entry an integer that is
  not negative and not a truth value, or null, and at least one an integer; `direct_beams` a list of objects of
  B5's six keys, one for each run of `runs` that is not null, in rising order of `position`, each `position`
  that run's, each `name` a file's name by K5's rule, `path`, `sha1` and `db_runs` text or null, `mtime` a
  finite number that is not a truth value, or null; `quicknxs` text; `library` an object of `version` and
  `commit`, both text. A line that is not that is **not taken**: a note says why (not JSON; nested deeper than
  the parser goes; not the keys; a `format` this reader does not know; a value of another kind), and the file
  opens as one without the line.
- **Taken.** The recipe's runs are the line's. `Opened.records` is a tuple of K5's `Record`, one for each entry
  of `direct_beams`, in order. `Opened.written_by` is `Writer(quicknxs, library_version, library_commit)`. A
  note says that the runs are the line's; the note that the writer is not stated is not given, and one that
  names both versions is. The per-angle files beside the file are listed as today, once, and compared: where
  they do not give the line's runs at the line's positions (another run, a position missing, one claimed
  twice, a position the line does not have, or no per-angle file at all), a note says so and the line's runs
  stand. K4's refusals for per-angle files that do not form the positions 1 to n do not apply to a file whose
  line is taken.
- **The notes.** K4's `KINDS` stays its nine. The kinds only a file with QuickNXS's line can give are a second
  closed list, `KINDS_SAVED`: "runs from QuickNXS's line", "per-angle files that differ from QuickNXS's line",
  "the writer stated", "QuickNXS's line not taken".
- **`Opened`** gains `records`, `()` by default, and `written_by`, None by default, after its four fields.
- A file without the line opens as it does today: the same recipe, the same notes.

**Values (T7).** A file saved by `save`, opened: the runs, the records and both versions come back as they were
saved, and its notes are of the two lists. A saved sequence whose second position has no run (the runs come back
with their null; K4's own reader refuses the same files once the line is taken out of the combined file, which
the test shows). The per-angle files beside it: as saved (no note of a difference); one renamed to another run;
one removed; all removed; one more, at a position the line does not have. The line not taken, each with its note
and the file opening as one without the line: not JSON; a JSON list; a key missing; a key more; `format` 2;
`format` `true`; `runs` empty; a run that is text; a run that is negative; a direct beam whose name holds a
separator; an object nested deeper than the parser goes. A line of that start in the middle of the header and
not at its end (no note; opens as one without the line). Two lines of that start, the second the header's last:
the second is taken. A file of the library's own, without the line: `records == ()`, `written_by is None`, each
note is of `KINDS`, and the note that the writer is not stated is there (K4's own tests hold the rest,
unchanged).

### B8 — the gate gets a leg

`ground-truth-saved`, ordered 29: after K5's leg (28) and before the leak leg (40). A file under `gate/legs/`
and its row function in `gate/saved_truth.py`, inside K1's rows machinery. For every row of the manifest:

1. the row's direct-beam copies are held to the recipe's hashes, as K4's leg holds them;
2. the row's recipe (`program_truth.recipe_of`) is reduced through the adapter with its files kept;
3. `export.save` writes them into a directory made for it under the row's scratch; the directory's listing is
   then the names returned, and no other;
4. **saved:** the saved combined file and each saved angle's file are held to the row's hashes by K1's
   comparison;
5. **opened again:** the saved combined file is opened by K4's reader with the row's raw directory and the
   cache's direct-beam copies; its runs are the row's and its writer is stated; what was opened is reduced
   through the adapter, and each curve is written and held to the row's hashes as K4's leg does;
6. **through the library:** the saved combined file is handed to the library's `reduce_from_file` as its
   settings file, with the row's runs and experiment, the four switches off as K1's leg has them, and the
   overrides `saved_truth.overrides(out, beams, nexus)` gives: the four path settings (the save folder and the
   binary folder are `out`, a directory under the row's scratch that is not the one saved into), `subname` and
   `plotON`, as K1's leg gives them. The files it writes are held to the row's hashes;
7. the listing of the directory saved into is still the names of step 3.

A row's outcome is the first of the three comparisons that does not pass, and its detail says which ("saved",
"opened again", "through the library") after the manifest row; else the weaker of the passing outcomes. A
failure names no experiment, sequence or run.

### B9 — one error type

K2's `LiqrefError`, for each refusal of B1 to B7 and for an error of the system while a file is written, put
under its name or removed, with the system's error as its cause. **Values (T8):** a refusal of B2, of B4, of
B5, of B6's look; the system's error for a directory that cannot be written; an interrupt during the writing
passes through as it is, and no made-up name is left.

### The standing sentences these act with, and what holds for each

On the adapter's path (its description at `eedfc7d`):

- B2, "The two output paths point into a scratch directory of the adapter's own, which is removed when the
  call returns": holds with and without the option. B1's step 2 is what keeps the library's writes inside it
  for the names of the files kept.
- B3, "The library's class is called with the runs as given, nothing saved and nothing plotted
  (`reduce(save=False, save_all=False, plot=False)`)": holds for `keep_files=False`, and K2's own test of it
  stays as it is. For `keep_files=True` the library saves into the scratch; the description says both.
- B5, "A `Result` is plain data ... no part of a result is of a type the library defines": holds; `files` are
  bytes, integers and None in a type of this module.
- B6, "The scratch directory is removed": holds in both.
- B8, "One error type": holds; B1's refusals are of it.

On the reader's path (its description at `eedfc7d`):

- B3, "The runs come from the per-angle files beside it ... a missing position or one two files claim is
  refused": holds for a file without QuickNXS's line, and for one whose line is not taken. For a file whose
  line is taken, the runs are the line's and the per-angle files are compared. The value on which the two
  meet: a saved sequence whose second position has no run, with and without its line (T7).
- B7, B8, "A note says that the file does not name the release that wrote it" and "Notes are ... of the closed
  list `KINDS`": the first holds for a file without a taken line; `KINDS` stays the nine, and `KINDS_SAVED`
  stands beside it.
- B10, "The header's object is parsed as JSON and by nothing else; no path the header holds is opened or
  listed": holds, and for QuickNXS's line too: the reader gives the records back as data, and opens and lists
  nothing they name.
- "The function reads the file it is given and lists that file's directory": holds: one open, one listing.
- K25's, that the reader opens through `files.open_regular` once: holds.

### What this work item does not claim

- **(v2)** That a saved file, reduced again, gives the same numbers to nine digits is shown on the 45
  reference rows and is not claimed beyond them: with automatic scaling on, the library can find a second
  factor that is not 1 on data it has already scaled (the review saw it on made-up curves).

- A filesystem that makes no hard links refuses a save that writes over nothing; with `overwrite` the save
  works there. Inferred, not shown.
- The directory's own entry is not forced to the disk.
- Two saves at once into one directory, under the same names: without `overwrite` the link refuses the second
  file by file; with it the last replacement stands, file by file. Inferred, not shown.
- QuickNXS's line says what the writer said. It is no proof: a file made by hand can say anything.
- The settings that name the library's other files under its binary folder are not checked here; they are
  K2's as it stands.

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B5 (`save`, a record's `mtime`) and B7 (the reader, a direct beam's `mtime`) | **One rule for both: `mtime` is None, or a number that `float` turns into a finite float.** That is: an integer or a float, not a truth value, for which `float(mtime)` raises nothing and gives a finite number. A whole number too large for a float, NaN and the two infinities are not that. In `save` a record with such a value is refused with K2's error, before anything is written. In the reader the line is not taken, with its note (a value of another kind), and the file opens as one without the line |
| B9 | **The look is named too:** an error of the system at the look at a name (`os.lstat`), other than that nothing is there, is K2's error with it as its cause; nothing is written |

The standing sentences these act with, and what holds for each:

- B5, "a `mtime` that is neither a number nor None, or is a truth value, or is not finite", and B7, "`mtime` a
  finite number that is not a truth value, or null": hold; "finite" has its test now. The input on which the
  old words and the new meet: a whole number of 400 digits. v1's words did not say how finiteness is asked,
  and `math.isfinite` asked of that integer raises. Now it is refused in `save` and not taken in the reader.
  A whole number of 20 digits is taken, as at v1.
- B9, "One error type": holds. The first row is what makes it hold for such a number; the second says what
  the build at `02662ec` already does at the look.
- B6 (3), "The look at each name (`os.lstat`), before anything is written": holds. That nothing is there is
  told by the system's own error for it; each other error of the system ends the call.
- B4 (1), the fourteen lines, and B7, "the file is opened once, as today": not touched. They get the values
  below.

### Left as it is in v2 (advised by the review, and not taken)

Each goes into the pull request's text.

- The files are reached through paths. A party that can write in the parent of the directory given could put
  another directory there after the look; opening the directory once and working through its descriptor
  would close that. With it: the made-up file's identity is not looked at after a placing that worked, and
  its descriptor is closed before the identity is compared. These go to the work item that gives the package
  one way of writing (the campaign's ledger has it).
- `Opened.records` hold the file's own word for a path, and K5's `tell` opens a record's path. No caller does
  so in this branch. It goes to the work item that first hands an opened file's records to `tell`.
- A key that stands twice in QuickNXS's line: the last one is taken.
- The points of the tests the review lists: values that another check refuses too; checks without a value of
  their own; a temporary directory set in one of its two ways.

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart, and the assertion |
|---|---|---|---|
| B7, B9 | a saved set whose combined file's QuickNXS line holds, for one direct beam, an `mtime` that is a whole number of 400 digits (the test writes the line; the per-angle files are beside the file; the test shows first that `json.loads` gives an integer for it): `open_reduced_file` returns; the note that the line is not taken is there; `records == ()`; the runs are the per-angle files' | T7 | `math.isfinite` asked of the integer (the build at `02662ec`): the call returns, and raises nothing. The error caught and the number taken: the note is there and `records == ()`. The file refused for it: the call returns |
| B7 | the same with a whole number of 20 digits: the line is taken, and that record's `mtime` is the number | T7 | each large whole number turned away: `written_by` is there |
| B5, B9 | a record whose `mtime` is a whole number of 400 digits: `save` raises K2's error, and the directory's listing is what it was | T5 | the interpreter's error let out: the error's type is K2's |
| B4 (1) | for each of the fourteen lines in turn, a kept file whose header has that line's start changed and still has fourteen lines (the test builds it from the library's bytes, and shows first that it has fourteen header lines): refused with K2's error, whose sentence holds that line's number; nothing written | T4 | the number of lines held alone: each of the fourteen raises |
| B4 (1) | a kept file whose header has a fifteenth line after the library's fourteen, which are as the library wrote them: refused; nothing written | T4 | fewer than fourteen lines refused alone; the first fourteen held and more let through: the call raises |
| B7 | while a saved combined file is opened again, the opens of its path are counted with an audit hook on the `open` event, which sees `os.open`, Python's `open`, `io` and `pathlib`; the hook counts while the test's flag is set, and counts an event whose path is the file's: one | T7 | a second open through `os.open`; a second through Python's `open`: the count is 1 |
| B6 (3), B9 | an error of the system put into `os.lstat` for the second of three names (`PermissionError`; each other call goes through to the system): K2's error, its cause that error; no made-up name in the directory; the directory's listing is what it was | T6 | the look's error let out as it is: the error's type is K2's. The look's error taken as "nothing there": K2's error is raised, and the listing is what it was |

### Behaviours made exact in v3

| Row | What it says now |
|---|---|
| B9, the boundary | **K2's error is the only `Exception` that leaves `save` and `put_files`.** An exception of another type raised inside either one, by a check, by the building of a file's content or of a sentence, or by a call of the system, is raised as K2's error with it as its cause. Where it came before the writing, nothing is written. Where it came in the writing or the placing, B6's steps 6 and 7 hold for it as for K2's own: what was put stays and is named, each made-up name is removed, and a made-up file the system refuses to remove is named. K2's own errors pass as they are, each with its sentence and its cause. An interrupt and an exit of the interpreter pass through |
| B5, the sentence for a refused `mtime` | It names the value's type and, for a whole number, its bit length. It holds no text made from the value |
| B5 and B7, what a time is | None; or an integer or a float, not a truth value, that `float` turns into a finite float. Where `float` raises for it, `OverflowError`, `ValueError` or `TypeError`, it is not a time |
| B6 (5), the look after a refused placing | Where the system refuses that look too, the name does not hold the very file as far as this function can tell: K2's error for the placing, with the placing's own error as its cause |

The standing sentences these act with, and what holds for each:

- B9 as dispatched, "K2's `LiqrefError`, for each refusal of B1 to B7 and for an error of the system while a
  file is written, put under its name or removed", and v2's "The look is named too": hold, each refusal with
  its own sentence and cause. The boundary adds the cases none of them names. The input on which the old words
  and the new meet: a value no check names, such as an angle's run that is a whole number of 5000 digits. By
  the old words nothing says what leaves `save`; now it is K2's error, and nothing is written.
- T8's value, "an interrupt during the writing passes through as it is, and no made-up name is left": holds.
- v2's row for `mtime`, "for which `float(mtime)` raises nothing": holds; "raises nothing" names the three
  errors a conversion can raise.
- B6 (5), "If the system reports an error for either, the name is looked at ...: where it holds the very file
  ..., the file counts as put ... Otherwise K2's error": holds; "otherwise" includes a look the system
  refuses.
- B2's list of what is refused before anything is written: holds as it stands; no check is added to it.
- The adapter's B1: not touched; its names are made inside the adapter's own handling.

### Each call of the system in `put_files`, and the value that holds it

M9's row is general. This is its whole list at v3: an error of the system put into that call alone gives K2's
error with the cause named, and the state named.

| Step | Call | The value | Since |
|---|---|---|---|
| 3, the look | `os.lstat` of a name | K2's error, its cause that error; nothing written | v2 |
| 4, the writing | the exclusive `open`; the write; `os.fsync`; the close | K2's error, its cause that error; no file under a name; no made-up name left | v1 |
| 4, the writing | `os.fstat` of the made-up file's descriptor | the same | v3 |
| 5, the placing | `os.link`; `os.replace` | K2's error, its cause that error; the files put before it stay; no made-up name left | v1 |
| 5, the look after a refused placing | `os.lstat` of the name | K2's error, its cause the placing's error; nothing under that name | v3 |
| 7, the end | `os.unlink` of a made-up name | K2's error that names the made-up file that stays | v1 |

### Left as it is in v3 (advised by the second review, and not taken at the last attempt)

Each goes into the pull request's text.

- A second open of the file through the directory's descriptor is not counted by T7's hook.
- A check of the first characters of a header line's start, and a fifteenth line put before the first, pass
  T4.
- The infinities and text as an `mtime` are refused by the build and have no value of their own in a test.

### Values added in v3 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart, and the assertion |
|---|---|---|---|
| B5, B9 | a record whose `mtime` is the whole number `10**5000`: `save` raises K2's error; the directory's listing is what it was | T5 | the value's text put into the sentence (the build at `86074a4`): the error's type is K2's |
| B5, B9 | a record whose `mtime` is an instance of a subclass of `float` whose `__float__` raises `ValueError`: K2's error; the listing is what it was | T5 | `OverflowError` taken alone where the time is asked: the error's type is K2's |
| B9, the boundary of `save` | a result with an angle whose run is the whole number `10**5000` (the test shows first that making its text raises `ValueError`): K2's error, its cause that `ValueError`; the listing is what it was | T8 | no handling at `save`'s boundary: the error's type is K2's |
| B9, the boundary of `put_files` | a name that is `10**5000`; a content that is text; a directory given as bytes: each K2's error whose cause is the interpreter's own error. For the content: no made-up name is left, and no file is under a name; and with the removal of its made-up name refused as well (an error put into `os.unlink` for it), K2's error holds the made-up file's name | T8 | no handling at `put_files`' boundary, or a sentence made from the value: the error's type is K2's. The cause dropped: the cause is the interpreter's error. The clean-up left out: the listing is what it was. The leftover not named where the failure was not K2's: the sentence holds the made-up file's name |
| B9, the boundary | an interrupt raised while the contents are built (a stand-in for `json.dumps` raises `KeyboardInterrupt`): it passes through `save` as it is | T8 | each `BaseException` taken at the boundary: the error raised is the interrupt |
| B6 (5), B9 | the link of the second of three names refused with an input/output error, and the look after it refused with another (errors put into `os.link` and `os.lstat` for that name alone; each other call goes through to the system): K2's error whose cause is the link's error, the same object; the first file is under its name; nothing is under the second name; no made-up name is left | T6 | the look's handling narrowed to "nothing there": the cause is the link's error. The look's error taken as "the file is put": K2's error is raised, and nothing is under the second name |
| B6 (4), B9 | an input/output error put into `os.fstat` for the second made-up file's descriptor: K2's error, its cause that error; no file under a name; no made-up name left | T6 | `os.fstat` outside the handling: the cause is that error, and no made-up name is left |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/export.py` (new) | `save`, `put_files`, `FORMAT`, the header's fourteen starts (B2 to B6, B9); a description that says what the module does and what it does not claim |
| `gate/legs/ground_truth_saved.py` (new) | the leg: `NAME`, `ORDER = 29`, `run(ctx)` (B8) |
| `gate/saved_truth.py` (new) | `reduce_row`, a function of the module, as K1's machinery asks; `overrides`; `run_leg` |
| `tests/liqref_export_test.py` (new) | T0 to T9 |
| `quicknxs/liqref/adapter.py` | `keep_files`, `Kept`, `Result.files`, `KEPT_BOUND`; the description (B1) |
| `quicknxs/liqref/reduced_file.py` | QuickNXS's line read; `Opened.records`, `Opened.written_by`, `Writer`, `KINDS_SAVED`; the description (B7) |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | automated reduction or the launcher is handed a file saved by QuickNXS | common: it is what the file is for | the library's loader takes its settings; no key it does not know; no path of the adapter's scratch in it | B4, B5; T4; the leg's third comparison |
| 2 | a user saves into the experiment's shared directory, where files of the same names are | common | refused before anything is written, unless the caller says to write over; the window asks (out of scope) | B6; T6 |
| 3 | the save fails part way (the disk is full, the mount drops) | edge | while the contents are written: no file under a name of the save. At the placing: what was put stays, and the error names it. No made-up name is left, or the error names it | B6; T6 |
| 4 | the result was reduced without its files | common in tests and in the legs that do not save | refused, with a sentence | B2; T2 |
| 5 | the saved file is opened again and its per-angle files were moved away | common | the runs are the line's; a note | B7; T7 |
| 6 | a later QuickNXS writes a line this reader does not know | edge | a note; the file opens as one without the line | B7; T7 |
| 7 | the library's writer changes in a later copy | edge | the fourteen starts no longer hold: the save refuses, and T3 and T4 fail when the copy moves | B4; T3, T4 |
| 8 | the library's call in the leg writes where it should not | pathological: `reduce_from_file` saves into the configuration's save folder | each path it writes to is given under the row's scratch; the saved file's own are null; the directory saved into is listed after the call | B8; T9; B4 |
| 9 | a suffix, a `Sname` or a run that would leave the directory | pathological | refused: by the adapter before the library writes, by `save` before anything is written | B1, B2; T1, T2 |
| 10 | a setting that is text with a line break puts lines into the library's header | pathological | the header is not the fourteen lines: not saved | B4; T4 |
| 11 | a file of the name appears between the look and the placing | edge | without `overwrite` the link refuses it and its bytes are kept; with it, replaced | B6; T6 |
| 12 | a network filesystem reports an error for a link or a rename it has made | edge | the name is looked at; the very file that was written counts as put | B6; T6 |
| 13 | a reduction repeated from the settings it ended with does not give the same numbers | not known before step 0 | step 0 stops the build, and the question goes to the human | section 0; V13 |
| 14 | MAGREF | not touched | — | Declared scope |

## 6. Red-Green seed

Every token in the tests is made up. The fixtures need no facility: a stand-in for the library's class makes
made-up curves and saves them with the library's own `save_results`, at the moments and under the names the
library's `reduce` saves (V3), so that the bytes are the library's.

| Test | Pins |
|---|---|
| T0 `test_import_is_clean` | importing `quicknxs.liqref.export` in a fresh interpreter imports neither Qt, nor `quicknxs.config`, nor Mantid, nor the library, nor pyplot, and creates no file in a home, a working directory and a temporary directory made for the test |
| T1 `test_the_adapter_keeps_the_files_the_library_writes` | B1: each value of its list |
| T2 `test_what_is_saved_and_under_which_names` | B2: each value of its list |
| T3 `test_the_data_block_is_the_librarys` | B3: for each file, the lines without `#` equal the library's, byte for byte, in the library's order |
| T4 `test_the_header_is_the_librarys_but_for_five_settings` | B4: each value of its list |
| T5 `test_quicknxs_own_line` | B5: each value of its list |
| T6 `test_files_are_put_whole` | B6: each value of the list for `put_files` |
| T6b `test_nothing_is_written_anywhere_else` | B6: each value of the list for `save` |
| T7 `test_a_saved_file_opens_again` | B7: each value of its list, through K4's `open_reduced_file` |
| T8 `test_one_error_type` | B9: each value of its list |
| T9 `test_the_leg_is_found_and_ordered` | B8: the leg is found under its name, ordered after 28 and before 40. `saved_truth.overrides(out, beams, nexus)` has the four path settings, `subname` and `plotON` and no other key, and its save folder and binary folder are `out`. The detail the row function makes for a failing comparison of a made-up row holds the manifest row and which comparison, and no number of four digits or more |

On the facility: **G0** is step 0. **G1:** each manifest row passes its three comparisons. **G2:** each of the
three comparisons is shown to compare (M8).

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time, at the assertion named. Where a wrong build is named,
the assertion that tells it apart is named with it.

| # | Clause | Test | The wrong build | The assertion that goes red |
|---|---|---|---|---|
| M1a | B1 | K2's own | the library asked to save when the option is off | K2's test of what the library is given: `save` and `save_all` false |
| M1b | B1 | T1 | the names not checked before `reduce` (checked after it, or not at all) | for each refused name, the stand-in's count of `reduce` calls is 0 |
| M1c | B1 | T1 | `Sname` checked alone | the same count, for `subname` `_a/b` and for the run `7/8` |
| M1d | B1 | T1 | the eight-column files kept too | `len(result.files)` is the angles and one |
| M1e | B1 | T1 | the scratch not removed where files are kept | the save folder the stand-in was given is gone after the call, after a result and after a failing angle |
| M2a | B2 | T2 | a result without files saved as no files | the call raises K2's error |
| M2b | B2 | T2 | the suffix not checked | each refused suffix raises, and the directory's listing is what it was |
| M2c | B2 | T2 | an angle's name without its position | the names returned equal the list the test wrote out |
| M2d | B2 | T2 | `RBnum` not held to the angles | the value of that name raises |
| M3 | B3 | T3 | the data written again with QuickNXS's own formatting | the data lines are compared as bytes; the fixture holds a number whose text has more digits than a default formatting gives |
| M4a | B4 | T4 | one of the four overrides left as it was (each in turn) | that key of the saved object is None |
| M4b | B4 | T4 | `subname` left as it was | with a suffix given, the saved object's `subname` is the suffix |
| M4c | B4 | T4 | a key added to the object; the keys sorted | the saved line equals, as bytes, `# Config: ` and `json.dumps` of the object the test built from the library's |
| M4d | B4 | T4 | the header's shape not held | the file of fifteen header lines raises, and nothing is written |
| M4e | B4 | T4 | each angle's file given the combined file's line | each angle's saved object equals its own kept object but for the five; the test shows first that the kept objects differ between two angles (the scale factors) |
| M5a | B5 | T5 | `runs` the last run alone | `runs` equals the list of the sequence |
| M5b | B5 | T5 | a time or a path of the directory written | the object's keys are the five and no other, and two saves into two directories give equal bytes |
| M5c | B5 | T5 | the line not the header's last; the line in the combined file alone | in each file, line 15 is the line and line 16 does not start with `#` |
| M5d | B5 | T5 | a record's name not held to the settings | the value of that name raises |
| M6a | B6 | T6 | written straight under the name | under the limit on a file's size, no file is under the name |
| M6b | B6 | T6 | a rename or a replacement where nothing may be written over | a file put at the name after the look keeps its bytes, and K2's error is raised |
| M6c | B6 | T6 | a refused link, then written straight | the same assertion |
| M6d | B6 | T6 | a link where the caller said to write over | the cell "a regular file, with `overwrite`": the name holds the new content |
| M6e | B6 | T6 | with `overwrite`, a link at the name written over | the cell "a link, with `overwrite`": K2's error, the link is what it was, and what it points to has its bytes |
| M6f | B6 | T6 | the look left out | a refused case at the second of three names: the directory's listing is what it was (a build without the look has put the first file by then) |
| M6g | B6 | T6 | each file put as soon as it is written | an error in the writing of the second made-up file: no file under a name of the save |
| M6h | B6 | T6 | a made-up name left, after a save and after a failure | the listing holds no name that starts with `.quicknxs-saving-` |
| M6i | B6 | T6 | the removal's error raised as it is; the refusal passed over without a word | the error's type is K2's, and its text holds the made-up file's name |
| M6j | B6 | T6 | the name not looked at after an error of the link | the link made and `FileExistsError` then reported: the save returns |
| M6k | B6 | T6 | each error taken as "put" where the name is there | an error reported with another file at the name: K2's error, and the other file's bytes are kept |
| M6l | B6 | T6 | no `os.fsync` | the count of `os.fsync` calls on the made-up files' descriptors is the number of files |
| M6m | B6 | T6 | the made-up file given to its owner alone | under the mask 022 the saved file's mode is `0o644` |
| M6n | B6 | T6 | the made-up file made in the system's temporary directory | the first argument of each link and each replacement is a path in the directory given |
| M6o | B6 | T6 | a file that was put taken away again after a later failure | an error in the second placing: the first name holds its whole content |
| M7a | B7 | T7 | the per-angle files preferred to the line | one per-angle file renamed to another run: the recipe's runs are the line's |
| M7b | B7 | T7 | a line that is not taken refused | each such value opens, with the note |
| M7c | B7 | T7 | the first line of that start taken | two lines of that start, the second the header's last: the records are the second's |
| M7d | B7 | K4's own | the new kinds put into `KINDS` | K4's test of the notes: the reader's `KINDS` are its nine |
| M7e | B7 | K25's own | the file opened a second time for the line | K25's test of the one place: one open |
| M7f | B7 | T7 | K4's refusal kept for a file whose line is taken | the saved sequence whose second position has no run opens |
| M8 | B8 | G2 | on the facility, for the first three manifest rows, the row function changed for the trial and changed back: (a) one digit of the first data line of the saved combined file changed before the first comparison; (b) the opened recipe's first scale factor multiplied by 1.001 before it is reduced; (c) the library handed a copy of the saved file whose first scale factor in line 11 is multiplied by 1.001 | (a) each row fails at "saved"; (b) at "opened again"; (c) at "through the library"; each names its manifest row |
| M9 | B9 | T8 | an error of the system let out of `put_files` as it is | the error's type is K2's and its cause is the system's |

**Not tried, on purpose:** no mutation takes one of the four paths out of the library's call in the leg. On the
facility that call would then write under the experiment's own directory. That the four are given is held by
T9, which reads them without calling the library.

## 8. Acceptance criteria

1. Step 0's tally is written with the verdict. Then, from the repository root on the facility, with the
   charter's exports: `pixi run gate` returns zero, with each leg of the base and the new one, each with its
   wall time; G1 and G2 are written with the verdict.
2. `git diff --stat eedfc7d..HEAD` names the four new files and the two changed ones, and no other.
3. `git diff --stat eedfc7d..HEAD -- tests/` names `tests/liqref_export_test.py` alone. K2's, K4's, K5's and
   K25's tests pass as they are, and K1's, K2's, K4's and K5's legs give what they gave at the base.
4. The suite passes with warnings as errors and lists no fewer tests than its base plus this file's; ruff is
   clean on the new and changed files with the repository's configuration.
5. Each row of section 7 has its observed result in a commit body; the mutation ledger lists where each value
   of section 3 is taken.
6. Each sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request is
   checked by the command that would falsify it, with the observation, or marked as inferred.
7. The branch holds `eedfc7d`.
8. The descriptions of the two changed modules say what the option and the line do, beside the standing
   sentences section 3 lists; `export.py`'s says what the module does not claim, as section 3 lists it.
9. The pull request says: what a saved file holds that the library's own does not (one line); what it holds
   differently (five settings); that the eight-column variants are not written; and the list of "does not
   claim".
10. No test and no trial on the facility takes one of the four paths out of the library's call.
11. **(v2)** Each wrong build named in the last column of "Values added in v2" leaves the suite red at the
    assertion named with it; the commit body says which test.
12. **(v2)** What v2 changes is in `quicknxs/liqref/reduced_file.py`, `quicknxs/liqref/export.py` and
    `tests/liqref_export_test.py`: `git diff --stat 02662ec..HEAD` names those three and no other. In the two
    modules the change is the rule for `mtime`, and in `export.py`'s description the sentence of acceptance
    13.
13. **(v2)** `export.py`'s description and the pull request say, in what the module does not claim, the
    sentence on a saved file reduced again that section 3 has now. The pull request names what is left as it
    is in v2.
14. **(v3)** Each wrong build named in the last column of "Values added in v3" leaves the suite red at the
    assertion named with it; the commit body says which test.
15. **(v3)** What v3 changes is in `quicknxs/liqref/export.py`, `quicknxs/liqref/reduced_file.py` and
    `tests/liqref_export_test.py`: `git diff --stat 86074a4..HEAD` names those three and no other. In
    `reduced_file.py` the change is the rule for what a time is, and no other line.
16. **(v3)** The description of `export.py` says B9's sentence on the boundary. The pull request names what is
    left as it is in v3.

## 9. Learnings relied on

K1's (the ledger's `plans/liqref-engine-environment-learning.md`): *a guard that holds one shape is the defect*
(the values of each behaviour are lists, with the ways each comes about); *make the guard's test see the case
it claims*, and from K21's second review its other half: a test that builds a state shows that it built it.
From K4: the suffix is text, never a pattern; what stands at a path at the look is one case and what is put
there after it is another. From K23's work: a claim of "byte for byte" is held against the bytes of the thing
itself, here the library's own files (T3, T4). From the three reviews of the saving of a made direct beam: a
save that fails must not leave part of a file under the name; the clean-up's own error is K2's too; a test's
way of seeing is part of the value (the whole order recorded, the system's own event counted). From K25: one
place for one act; a wrong build named in words must fit one build, so section 7 names the assertion.

## 10. Decisions

- **D-1 — the library writes the files; QuickNXS does not write them again.** The library saves each angle
  with its configuration as it stands at that angle, which changes as the angles go (V3); from outside, that
  state is gone when the reduction returns. So the adapter lets the library save, at the moment it would by
  itself, and keeps the bytes. Saving then needs no raw data and no second reduction, and the file is the
  library's by construction.
- **D-2 — five settings are written otherwise, and no key is added.** A file that named the adapter's scratch
  as its save folder would send automated reduction there. The four overrides are written as null, which the
  library reads as its own places (V5). `subname` follows the names written. `Sname` must already have the
  form the names need, so it is not changed (the staged text counted it as a sixth). Nothing is added to the
  object: the library's loader refuses a key it does not know (V4), and the maintainer's word is that the
  library reads what QuickNXS saves.
- **D-3 — what R7 asks beyond the library's header goes into one line of QuickNXS's own.** The runs, each
  direct beam's record, both versions. It is a comment to each reader of the library's (V4, V7).
- **D-4 — no time of day in the file.** "A file that can be repeated" is also a file that is the same when it
  is saved again; the file's own time of modification says when.
- **D-5 — a file that is there is not written over without a word.** The directory may be the experiment's,
  with the files automated reduction left. Asking is the window's; refusing by default is this module's.
- **D-6 — the option is off by default.** K2's legs and tests ask for no files and get none.
- **D-7 — the leg's third comparison is the row's own done-line,** and the launcher's path (V7). Its paths
  are given as K1's leg gives them: that call writes, and it is not left to the file to say where.
- **D-8 — the header is held to the library's fourteen lines.** A reader takes the first `# Config:` line
  (V4). A header with a line more can carry one before the library's (V12). Refusing a header that is not the
  fourteen closes that without a rule for each setting, and it fails loudly when a later copy of the library
  changes its header.
- **D-9 — QuickNXS's line is the header's last, and the reader takes no other.** The library's lines come
  before it, so nothing a setting puts into them can stand in its place.
- **D-10 — the names are checked before the library writes** (V11). With its files kept, the library writes
  under names made from the recipe's settings. The check is on the names as the library will make them, after
  its constructor: one finite rule for `Sname`, `subname` and the runs.
- **D-11 — the contents are written beside their names first, all of them, and then put.** A full disk is met
  before a name appears. A file is put by a link where nothing may be written over: the system refuses a name
  that is there, also one that appeared after the look. It is put by a replacement where the caller said so.
  What was put stays: taking a file away again would be a second way to lose one.
- **D-12 — the error names what is left, also after a save that worked.** A whole copy under a hidden name is
  not left unsaid. It is the rule the saving of a made direct beam has.
- **D-13 — the writer lives in `export.py`.** K5's `stage` and the saving of a made direct beam keep their own
  way in this branch. One way of writing for the three is a later work item's, the step K25 was for reading.
- **D-14 — a second closed list of note kinds.** K4's own test holds `KINDS` to its nine, and K4's tests are
  not changed here.
- **D-15 — step 0.** A premise that was read in the code and not run is run before the build that rests on it.
- **D-16 — the leg has three comparisons, not two.** What is saved is held to the row's hashes by itself, so
  that a failure says whether the saving, the opening or the library's reading is at fault.
- **D-17 — a suffix is empty or starts with `_`.** It is the form the library's constructor leaves, so the
  `subname` written comes back from the library as it was written.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| the premise: a reduction repeated from the settings it ended with | section 0 | G0 | — |
| the adapter keeps the files the library writes, on request, and the library writes under no other name | B1 | T1 | M1a to M1e |
| what is saved, and its names | B2 | T2 | M2a to M2d |
| the data block is the library's | B3 | T3 | M3 |
| the header is the library's fourteen lines but for five settings | B4 | T4 | M4a to M4e |
| one line more, QuickNXS's own | B5 | T5 | M5a to M5d |
| the files are put whole, and nothing is written anywhere else | B6 | T6, T6b | M6a to M6o |
| a saved file opens again with what it holds | B7 | T7 | M7a to M7f |
| the leg: saved, opened again, through the library | B8 | T9, G1, G2 | M8 |
| one error type | B9 | T8 | M9 |
| importing the module is clean | section 4 | T0 | — |

## Type domains (what each changed path acts on)

- `reduce_recipe`'s `keep_files`: false; true. With true: `Sname` a plain name, an absolute path, text with a
  separator, text with a NUL, a number; `subname` None, empty, text with and without `_` in front, text with a
  separator; a run an integer, None, text; `save8col` false, true.
- `Result.files`: empty; one for each angle and one for the combined curve; in another order; too few.
- `save`'s `suffix`: None; empty; text that starts with `_`; text that does not; text with a separator; text
  with a NUL; not text.
- `save`'s `records`: empty; one for each angle; another count; a name that is not the settings'; a field of
  another kind.
- `save`'s `overwrite`, and what stands at a name: the two tables of B6.
- a kept file's header: the fourteen lines; more; fewer; line 11 not JSON; its object without one of the five
  keys.
- the header's last line, for the reader: not of QuickNXS's start; of it and taken; of it and not taken, for
  each reason B7 lists.
- the per-angle files beside a file whose line is taken: as saved; another run; one missing; none; one more.

## Revision history

- **Staged — 2026-12-07 (A-57):** written against K2's passing tip `76c8af1`, K4's branch at `22cbf6c` and
  K5's at `e05560e`, both built and at QA then; not dispatched.
- **Sealed again and dispatched — 2026-12-09 (A-96), attempt 1 of 3:** read again, line by line, at `eedfc7d`,
  the tip K25 passed with. What the seal changed in the staged text:
  - **Step 0 is new.** The staged text took it as given that a saved file reduces to the same numbers. V13
    says why that is not certain; it is shown before the build.
  - **B1 gains its guard on the names** (V11) and says what is kept where the library also writes the
    eight-column files (V3, V14).
  - **B4 holds the header to the library's fourteen lines** (V12), and counts five settings, not six.
  - **B5 says where the line stands** (the last of the header, in each file) and what `records` are held to.
  - **B6 has its way,** step by step, with the two tables. The staged text said "written under another name
    in the same directory and moved into place". The three reviews of the saving of a made direct beam showed
    what such a sentence leaves open, and what they left to the next work item that writes a file is taken in
    here: the look at the name after an error of the link, and the forcing to the disk.
  - **B7 says which line is QuickNXS's,** what makes it taken, and that K4's list of kinds stays as it is.
  - **B8 has three comparisons,** and no trial takes a path out of the library's call.
  - Section 7 names, for each wrong build, the assertion that tells it apart.

### v2 — 2026-12-09, dispatched, attempt 2 of 3: rejected at the review gate on four small items

**The rejection** (`todo.md` at `cda8f7a`; the gated commit `02662ec`; step 0 and the gate passed; the new leg
passed on the 45 rows, and each of its three comparisons was shown to compare by the Integrator on the
facility; the security, the numbers and the tests held but for the four):

1. B7, B9: an `mtime` that is a whole number of 309 digits or more is a JSON integer; `math.isfinite` asked of
   it raises `OverflowError`, which leaves K4's reader as it is. The same in `save`, for a record.
2. Section 7, M4d: a build that holds the number of header lines alone passes the tests.
3. Section 7, M7e: a second open of the file that is not the package's one place passes the tests.
4. Section 7, M9: the look's error of the system, let out as it is, passes the tests.

**What changes in this text.** "What v2 asks"; "Behaviours made exact in v2", two rows, and the standing
sentences they act with; "Left as it is in v2"; "Values added in v2", seven rows; one sentence in "does not
claim"; acceptance 11 to 13. The declared scope names the same files; v2 changes three of them.

**Where v1's text fell short.** B5 and B7 said "finite" and gave it no test: the plainest one raises for a
whole number that no float holds. Section 7 named one assertion for each wrong build, and a wrong build has
more than one plain form: the same guard held by a weaker check (M4d: the count for the starts), the same act
done another way (M7e: an open that is not the one place), the same error at another step (M9: the look).
"Values added in v2" names the forms.

**Why no more is taken in.** What the review advises beside the four is not shown as a harm in this branch.
Each is named, with the work item it goes to.

**Type domains** (what each changed path acts on):

- a direct beam's `mtime`, in a record and in the line: None; a finite float; NaN; an infinity; a whole
  number a float holds; a whole number of 400 digits; a truth value; text.
- a kept file's header: the library's fourteen lines; fourteen with the start of the n-th changed, for n
  from 1 to 14; fifteen with the extra line among them; fifteen with it at the end; thirteen.
- the opens of a saved file while it is opened again: one; two, through `os.open`, through Python's `open`.
- the look at a name: nothing there; something there (B6's first table); an error of the system.

### v3 — 2026-12-09, dispatched, attempt 3 of 3, the last before the cap: rejected at the review gate on two items of one line each

**The rejection** (`todo.md` at `09c8ca2`; the gated commit `86074a4`; the gate passed; v1's four items mended
and shown mended, their plain forms red; the numbers byte for byte as at v1):

1. B5's v2 row and B9: `save` builds its refusal of an `mtime` from the value's own text; for a whole number
   of more than 4300 digits that raises `ValueError` before K2's error is made. A subclass of `float` whose
   conversion raises `ValueError` passes `is_time`, which takes `OverflowError` alone.
2. Section 7, M9: with the handling of the look after a refused placing narrowed to "nothing there", the
   tests pass; where the link and the look both fail, that build raises the system's error with no cause.

**What changes in this text.** "What v3 asks"; "Behaviours made exact in v3", four rows, and the standing
sentences they act with; the list of each call of the system in `put_files` with its value; "Left as it is in
v3"; "Values added in v3", seven rows; acceptance 14 to 16. The declared scope names the same files; v3
changes three of them.

**Where v2's text fell short.** It mended an instance where the review had shown a kind. v1's item was a
conversion that raises for a whole number no float holds; v2 gave the rule for the conversion and did not ask
what else in `save` turns such a number into text. M9 was a general row with one value at v1 and a second at
v2; v3 writes its whole list.

**Why nothing else is taken in.** This is the last attempt. What the second review advises beside the two
has no harm shown; each is named and goes into the pull request.

**Type domains** (what each changed path acts on):

- what leaves `save` and `put_files`: a return; K2's error for a refusal; K2's error for an error of the
  system; K2's error for another exception raised inside; an interrupt.
- a direct beam's `mtime`: None; a finite float; NaN; an infinity; a whole number a float holds; a whole
  number of 400 digits; one of 5000 digits; a truth value; text; an instance of a subclass of `float` whose
  conversion raises.
- what `put_files` is given: a name that is text, and one that is not; a content that is bytes, and one that
  is not; a directory that is text, a path object, bytes.
- the look after a refused placing: the very file; another file; nothing there; refused by the system.
