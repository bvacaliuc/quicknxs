# Plan: `liqref-recipe-from-reduced-file` — a reduced file of the new workflow opens as a recipe, and what its header lacks is made good in the open

**Campaign:** `liqref` · **Leaf:** `liqref-recipe-from-reduced-file` (K4; refs `triage/liqref-recipe-from-reduced-file-v5` for the merge of K2's branch, which is not an attempt; `triage/liqref-recipe-from-reduced-file-v4`, `feature/liqref-recipe-from-reduced-file`, `qa/liqref-recipe-from-reduced-file`) ·
**Status:** **passed at its fourth attempt, 2026-12-09 (request #29, head `7521053`).** v4 was dispatched 2026-12-08, the attempt the maintainer allowed past the cap: narrow, one function of the reader with its tests, and four corrections ("What v4 asks"). v3 was built at `cf3aa11`: the gate passed, and the review gate rejected it on one item (`todo.md` at `e313475`). Before that: v3 dispatched 2026-12-07, attempt 3 of 3. v2 was built at `1e3743d`: the gate passed, every item of v1's review and all but two rows of v2's table are answered, and the review gate rejected it on two items in the reader and those two rows (`todo.md` at `19784fa`). v2 was dispatched 2026-12-07, attempt 2 of 3. v1 was built at `22cbf6c`: the gate passed, the leg and the facility's checks hold, and the review gate rejected it on one item in the reader and seven values that no test takes (`todo.md` at `75daa28`). v1 was dispatched 2026-12-07, attempt 1 of 3. Written against K2's branch at `6e5ca80` and sealed to the tip K2 passed with, `76c8af1`: every file this text cites is the same at both ·
**Base:** K2's branch at its passing tip `76c8af1`, which holds K1's passing tip `c4b04b3`: the feature branch is cut from that commit; v3 continued it from `19784fa`, the second review's commit; v4 continues it from `e313475`, the third review's. This work item needs K2's adapter and K1's gate. The base is `feature/liqref` once K1 and K2 are merged ·
**PR:** draft; stacked on K2's request; only the human merges ·
**Requirement:** R3, its half without a window (the window's half is K11) · **Review domains:** design (block), test (block), security (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files and nothing else.

1. `quicknxs/liqref/reduced_file.py`: the reader (B1 to B10).
2. `gate/legs/ground_truth_from_file.py` and `gate/file_truth.py`: the gate's leg and its row reduction (B11).
3. `tests/liqref_reduced_file_test.py`: the pins of section 6 that need no facility.

**Out.**

- Every existing file. The parser of QuickNXS's own reduced files (`quicknxs/qio.py`, `HeaderParser`) is the
  MAGREF path and is not changed, read or called. K1's and K2's legs, their comparison and the rows machinery are
  used as they are.
- The window: which reader a file goes to, where the notes are shown, what a user answers (K11).
- What is inside a direct-beam file: its hash, its source runs, its direct pixel, a file that changed (K5).
  This work item only says whether a file of the name is there.
- Writing a reduced file, and reading back what QuickNXS will write (K6, K17).
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

R3 of the work document: "**A reduced file is a recipe.** Opening `REFL_<sequence>_combined…dat`, automated or
made by hand, fills the sequence and the settings from its header. The four gaps … are bridged in the open:
runs from the per-angle files beside it; a short per-angle list completed and marked; the direct beam found by
name; the writing version noted." Its acceptance: "for each reference sequence: open, reduce, and R1 holds with
nothing typed."

Today K2's adapter reduces a recipe, and nothing makes a recipe from a file: the runs and the settings of a
stored sequence would be typed. The base opens a reduced file as a recipe only for QuickNXS's own format, whose
header is not the new workflow's (the backlog map, F12).

### What v2 asks

v1's build does what the plan's behaviours say on every row of the reference: its leg passes, and the review
found the reader clean but for one thing. A settings object nested deeper than the parser goes, in a line that
is inside the reader's bound, leaves the reader as the parser's own error and not as the one error type (B9).
The other seven items are values of this plan that no test takes: each is a way a wrong build passes
(`todo.md` at `75daa28`). v2 asks for the one line in the reader and for the tests, by the rule K21's second
review taught: **a test is built so that the right outcome and the wrong one differ.** Where a fixture makes
the two the same (the runs rise with their positions; the header's directory is the file's own; the header's
runs are the per-angle files' runs), the value is not taken.

The values are in the table "Values added in v2", after section 3: each belongs to the row it names and is
taken by the test it names. Some come from the same review's advisories, where the plan's own list was short
or a check was looser than its sentence; they are marked.

### What v3 asks

v2's build answers all eight items of the first review and twelve of the fourteen rows of v2's table. Four
items are left (`todo.md` at `19784fa`):

1. **A per-angle file with a very large position** makes the reader list every missing position before it
   refuses, and the interpreter runs out of memory first (B3, B9). On a shared host that is everyone's memory.
2. **A path the system cannot take** (a NUL character, a lone surrogate) leaves the reader as the system's own
   error (B9).
3. **The position in another script's digits** is a value of v2's table that no test takes.
4. **The header's direct-beam directory used for the lookup** of B6 is not seen: the test of v2 looks at the
   recipe's directories only.

B9 said "every refusal is K2's error". Each of three reviews found one more input that left the reader as
another error: a sentence that says "every" has no last case. v3 takes the sentence back and puts a closed
list in its place ("B9, exact", after section 3): what is on it is refused with the one error type, and the
list says what is not claimed. Two advisories that the reviews carried twice are on it, with the fix the
review itself names: a named pipe given as the file, and a search for data that has no bound.

### What v4 asks

v3's build passes the gate, and each row of v3's table is red but the one that could not be run as written.
One item blocks (`todo.md` at `e313475`):

1. **A named pipe put in the file's place between the reader's look and its open makes the reader wait for
   ever.** The reader looks at the path, refuses a pipe, a socket or a device, and then opens the path by its
   name. What stands at the path can change between the two.

Beside it, four corrections that the same review lists: two sentences of earlier commit bodies; what the
reader's description says it reads after the header; the value of T8 for a time no date holds; the
description's "Every refusal".

The maintainer allowed one attempt more on 2026-12-08, the narrow one: one function of the reader, its tests,
and these four. A fifth is allowed only if this one fails for a reason that is not functional, such as lint or
documentation.

## 2. Verified facts (2026-12-06; K2's branch at `6e5ca80`, the same at its passing tip `76c8af1` in every file cited; the library's copy at `bb0b41e`; the base `fbd8672`; V10 on 2026-12-07)

| # | Fact | Where |
|---|---|---|
| V1 | **The header the new workflow writes.** `save_results` writes the data with `np.savetxt(…, header=head, delimiter='\t')`, so every header line starts with `# `. The header holds, between two rule lines, one line `Config: <JSON>`: the whole configuration, made safe for JSON. It holds no line that names the release that wrote it | `quicknxs/liqref_engine/lr_reduction/save_reduced_data.py:10-46, 48-109, 113` |
| V2 | **How the library itself reads it.** `load_from_file` takes the first line that starts with `# Config:` and parses what follows `# Config: ` as JSON; `json_to_config` sets each entry on a fresh configuration and raises on a name the configuration does not have | `quicknxs/liqref_engine/lr_reduction/new_reduction_from_file.py:441-476` |
| V3 | **The names.** A sequence's combined file is `REFL_<sequence>_combined<subname>.dat` and each angle's file `REFL_<sequence>_<position>_<run><subname>.dat`, positions from 1; the eight-column variants end `_8col.dat`. `<subname>` is a setting (`subname`) | `new_reduction_from_file.py:64, 105-107, 114-119`; `save_reduced_data.py:36-43` |
| V4 | **K2's adapter, as built.** `Recipe(runs, settings, experiment, raw_directory, direct_beam_directory)`; `reduce_recipe(recipe)` returns a `Result`; one error type, `LiqrefError(message, run=None)`. The adapter sets seven settings on every call (`OWNED`: `RBnum`, `experiment_id`, `plotON` and the four path settings) and refuses a recipe whose settings give one of them another value, a path property, or a name the configuration does not have. Importing the module imports neither the library, nor pyplot, nor Qt | `quicknxs/liqref/adapter.py:1-43, 54-58, 61-78, 128-162, 183` |
| V5 | **What the reference did with the same files** to make its recipes: the runs from the per-angle files beside the stored file; no path from the header; five per-run lists (`tof_min`, `tof_max`, `ThetaShift`, `ScaleFactor`, `useBS`) completed with their last value where they are shorter than the sequence, and recorded; lists that define the reduction never completed; the release that reduced recorded, because the header names none. A sequence is taken only if its per-angle files form the positions 1 to n, each once | the reference's `01-ground-truth.md`, section 2 ("One repair of the recipe") and section 3; its `scripts/ground_truth_replay.py`, the description at its head |
| V6 | **A reference recipe names its source:** the path of the stored file its settings were read from, the runs, the settings as replayed with the four path settings empty, and the completions that were made | the reference's `reference/README.md`, the table of files |
| V7 | **The base's own parser** of QuickNXS's reduced files is `HeaderParser`; it is the MAGREF path and reads another header | `quicknxs/qio.py:360` at `fbd8672` |
| V8 | **K2's leg** makes a recipe from each reference recipe, reduces it through the adapter, writes each curve as the library writes a data block (`write_block`) and holds it to the recipe's hashes with K1's comparison, inside K1's rows machinery (`rows.leg(ctx, reduce)`, a function of a module) | `gate/program_truth.py`, `gate/legs/ground_truth_program.py` at `6e5ca80` |
| V9 | **K1's test of the legs,** after K2's and K3's one-line edit, asserts that K1's three legs are among those found, with `suite` and `ground-truth` first and `reference-leak` last: a leg ordered between 20 and 40 keeps it | `tests/gate_test.py`, `test_gate_runs_the_legs_it_finds`, on K2's branch |
| V10 | **`subname` names files and nothing else.** The library uses it in the names of the files it writes and in the pattern by which it finds per-angle files, and nowhere in what it computes; K2's adapter writes no file. The reference's recipes carry a `subname` that the reference's own tool wrote, and the stored files hold another; on the 45 rows no other setting differs (the leg's first run) | `nr_reduction_calc.py:45-51, 196-218, 242`; `new_reduction_from_file.py:105-125, 234`; `nr_reduction_config.py:37`; the Developer's delivery |

Not established by reading, and what the leg of B11 shows: that a stored file opened by this reader and reduced
through the adapter gives the reference's numbers on every row.

## 3. Design — behaviours

"Values" are the values a guard's test takes; each one named is taken by a test, and for each kind the ways
it comes about are listed.

| # | Behaviour | Values |
|---|---|---|
| B1 | **One module, one function, no window.** `quicknxs/liqref/reduced_file.py` offers one function that takes the path of a combined file, the directory of the raw runs, the directory of the direct-beam files and, if the caller has one, the experiment; it returns what was opened as plain data: K2's `Recipe`, the sequence, the suffix of the file's name, and the notes of B8. Importing the module imports neither Qt, nor `quicknxs.config`, nor Mantid, nor the library, nor pyplot, and creates no file in the user's home or in the working directory. The function reads the file it is given and lists that file's directory; it opens no other file and writes nothing | — |
| B2 | **What is a file of the new workflow.** Its name is `REFL_<digits>_combined<suffix>.dat`; among its header lines (those before the first line that does not start with `#`) one starts with `# Config:`, and what follows is a JSON object. The first such line is taken, as the library takes it (V2). Anything else is refused with a sentence that says what is wrong, and a file without that line is said not to be a file of the new workflow | the name: with a suffix, without one, with a suffix that holds characters a pattern would read (`.`, `+`, `(`), a name of another form. The line: absent; twice (the first wins); not JSON; JSON that is a list, a number, a string; the same file read by the library's own loader gives the same object. The header: no data line after it; a header line longer than the reader's bound; an empty file |
| B3 | **The runs come from the per-angle files beside it:** the files of the same directory named `REFL_<sequence>_<position>_<run><suffix>.dat`, with the opened file's own sequence and suffix. Positions 1 to n, each once, give the runs in the order of their positions. A missing position or one that two files claim is refused, with the positions named. When no such file is beside it, the header's own list of runs is taken if it is as long as its list of direct-beam names, and refused if it is shorter. When both are there and differ, the per-angle files' runs are taken and the difference is a note | per-angle files: forming 1 to n; a gap; a position twice; files of another sequence, of another suffix and eight-column files beside them (not counted); none. The header's list: as long as the direct-beam names, shorter, absent, not a list. Both: equal, different |
| B4 | **The settings are the header's, but for what the adapter sets.** Every entry of the object goes into the recipe's settings, except the seven the adapter sets on every call (V4): those are left out, and a note names the ones that were there. The experiment is the caller's if one is given, else the header's; with neither the file is refused. No directory is taken from the header: the two directories are the caller's, and the header's own, where it holds them, are a note and are not used. Whether each setting is one the library has is not looked at here: the adapter refuses an unknown one at reduction | the seven: each present, all absent. The experiment: in the header only, from the caller only, both (the caller's wins), neither. The header's directories: present, empty, absent |
| B5 | **A short list is completed and marked.** For `tof_min`, `tof_max`, `ThetaShift`, `ScaleFactor` and `useBS`: a list with at least one entry and fewer entries than there are runs is completed with its last entry, and each completion is a note that names the setting and its length before and after. No other setting is changed: a list that defines the reduction and is too short stays as it is, and the library refuses it at reduction (V5) | each of the five; a length of 0, of 1, of one less than the runs, of as many, of one more; a value that is not a list; another per-run list too short (unchanged) |
| B6 | **The direct beam is found by name.** Each different name among the header's direct-beam names for the runs is looked for in the direct-beam directory given, and a note says for each whether a file of that name is there. The reader does not open those files. A name that is not found is a note and not a refusal: a caller can mend it, and a reduction without the file ends in the adapter's error | every name found; one missing; a name used by several angles (looked for once); the list absent or not a list (refused); a name that is a path with a directory in it (refused: a name is a file's name) |
| B7 | **The writer is noted.** The header names no release (V1): a note says that the file does not say which release wrote it, and gives the file's time of modification | — |
| B8 | **The notes are plain data of a closed list of kinds:** runs taken from the per-angle files; runs taken from the header; runs that differ from the header's; a list completed; settings left to the adapter; the header's directories not used; a direct-beam file found; a direct-beam file missing; the writer not stated. Each note holds its kind, what it is about (a setting or a name) and a sentence. Nothing else is returned beside B1's | every kind is produced by a test |
| B9 | **One error type.** Every refusal is K2's `LiqrefError`. An error of the system while the file is read or its directory listed is raised as that type too, with the system's error as its cause, so that a caller which reads causes can tell a host's fault | the file: absent; a directory; unreadable by its own mode; in a directory that cannot be searched; in a directory that cannot be listed |
| B10 | **Nothing of the file is run, and nothing it names is opened.** The object is parsed as JSON and by nothing else. No path that the header holds is opened or listed. Only the opened file's own directory is listed, and names in it are compared whole: the suffix is text, not a pattern | a setting whose text would do something if it were evaluated (it is data in the recipe); a header whose directories point at another directory (not listed: the listing calls are counted); a suffix with pattern characters |
| B11 | **The gate gets a leg,** `ground-truth-from-file`, ordered 27: after K2's leg and before the leak leg (V9). A file under `gate/legs/` and its row reduction in `gate/file_truth.py`, inside K1's rows machinery, as K2's leg is (V8). For every row of the manifest it opens the stored file that the row's recipe names as its source, read under the gate's data root, with the raw directory of the row's experiment and the direct-beam copies the seat's cache verified, and nothing else given. It then holds: the runs opened to the recipe's runs; the lists completed to the completions the recipe records, none where it records none; the settings opened to the recipe's settings, but for those the adapter sets and for `subname` (V10, D-7); and the reduction of the opened recipe through the adapter to the recipe's hashes, by K1's comparison, written as K2's leg writes. A row whose stored file gives other runs, completions or settings than its recipe fails as "differs from the recipe", naming the manifest row and which of the three, and no value. A failure never holds an experiment, a sequence or a run | — |

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value added | Test | The build that must go red |
|---|---|---|---|
| B2, B9 | a `# Config:` object nested deeper than the parser goes, in a line inside the bound: refused with K2's error, as a line that does not hold a JSON object | T3 | the parser's own error let through (this branch at `22cbf6c`) |
| B2 | a name that holds the form and then more after `.dat` (`.dat.orig`, `.dat~`): refused | T3 | the name's pattern not held to its end |
| B2, B3 | the digits of the name are `0` to `9`; a name whose sequence, position or run is written in the digits of another script is not such a name (advisory, taken) | T3, T4 | any digit of any script accepted |
| B2, B10 | a suffix that holds `.`, `+` or `(`, each in turn, with per-angle files whose runs are not the header's runs: the per-angle files' runs are taken, and the note says so | T3, T10 | the suffix read as a pattern for all but `.` |
| B3 | runs that do not rise with their positions (positions 1, 2, 3 holding runs in another order): the order of the positions | T1 or T4 | the runs sorted by their numbers |
| B3 | a gap at position 1; a file of position 0: refused, the positions named (advisory, taken) | T4 | positions counted from 0, or the first gap passed over |
| B4 | a header with each of the four directory settings naming another made-up directory: the recipe's two directories are the caller's, and each of the four has its note, by its name | T5 | the header's direct-beam directory taken; one of the four left out of the notes |
| B6 | no direct-beam file is opened, by any way of opening: counted in a child process by the interpreter's own audit of `open`, or the made-up files made unreadable for the test and given back after | T7 | a file opened by `os.open`, `io.open`, `pathlib` or numpy |
| B7 | the note's time is the file's time of modification: the made-up file's time is set to a fixed past time first | T8 | the clock used |
| B7, B8 | the nine kinds of note are pinned by their names as the test writes them, not read from the module (advisory, taken) | T8 | a tenth kind added; a kind renamed |
| B5 | the sentence of a completion has the form the leg reads the counts from (advisory, taken) | T6 | the sentence reworded |
| B10 | a header whose save and binary folders name another directory that holds per-angle files of the same sequence and suffix: the runs are those of the file's own directory, and the other directory is not listed | T10 | a directory of the header listed for the per-angle files |
| B2, V2 | the object the reader takes equals the library's, compared as text with the keys in order, so that `1` and `1.0`, `true` and `1` are told apart (advisory, taken) | T11 | a number read as another type |
| B11 | a direct-beam copy in the seat's cache that is missing or is not the recorded one: the row cannot run, as K1's and K2's legs say, and is not a failure of the subject (advisory, taken) | T13 (new, with made-up rows) | the copies taken without a look |

The reader's description no longer says "creates no file" without setting apart the interpreter's own bytecode
cache (the wording corrected, as for K2's adapter).

### B9, exact (v3): what the reader refuses with the one error type, as a closed list

The cause is carried where the system or a parser raised one.

| Of | Refused |
|---|---|
| the path | not text (bytes); text the system cannot take: a NUL character, a lone surrogate |
| the file | not there; not a regular file: a directory, or a named pipe, which is refused promptly and neither read nor written to; unreadable by its mode; in a directory that cannot be searched or listed |
| the header | bytes that are not UTF-8; a line longer than the bound; no `# Config:` line; what follows it not JSON, not an object, or nested deeper than the parser goes; no data after the header: the first line that is not blank must come within the bound after the header's end, and the reader reads no further to find one |
| the name | the values of B2's row, with those added in v2 and v3 |
| the per-angle files | a gap; a position twice; a position 0; **a position larger than the number of per-angle files found: refused at once, without a list of what is missing.** A refusal for missing positions names at most ten of them and says how many more there are |
| the header's values | the values of B4's, B5's and B6's rows that are refusals |

Not claimed: what the interpreter raises when the two directories or the experiment are handed in as something
that is not text (the caller's error). The same holds for a path that is neither text, nor bytes, nor a path object (a
number, `None`, a list): the interpreter's `TypeError` (said in v4). A time of modification that no date holds is not a refusal: the note
says so and gives the seconds.

### Values added in v3 (each belongs to the row named, and is taken by the test named)

| Row | Value added | Test | The build that must go red |
|---|---|---|---|
| B3, B9 | a per-angle file whose position is `10**8`, and one whose position is `10**30`, beside the opened file: refused with K2's error, promptly, in a child process whose memory the test limits | T4 | the missing positions listed one by one (this branch at `1e3743d`) |
| B3 | a gap of more than ten positions: the refusal names ten and says how many more | T4 | every missing position named |
| B9 | a path with a NUL character; with a lone surrogate; given as bytes: K2's error | T9 | the system's or the interpreter's own error let through |
| B9 | a named pipe given as the file: K2's error, promptly (the test runs under a time limit and shows first that the path is a pipe); nothing is read from it | T9 | the pipe opened as a file |
| B9, B2 | a header followed by more blank lines than the bound holds: refused as holding no data; the reader's reads stop at the bound (counted) | T3 | the rest of the file read to find a line |
| B2, B3 | a per-angle file whose position is written in the digits of another script, beside three files that form 1 to 3: three runs, and that file is not one of the sequence's | T4 | any digit accepted for the position |
| B4, B6 | a header whose direct-beam directory names another, empty directory, with both direct-beam files in the caller's directory: both names are noted as found | T5 | the header's directory used for the lookup |
| B3 | the per-angle files written in another order than their positions: the order of the positions (advisory, taken) | T1 or T4 | the order of the directory's listing |
| B2 | a name with a line end after `.dat`: refused (advisory, taken) | T3 | the end of the name matched before a line end |
| B7 | the file's time of access set apart from its time of modification: the note gives the time of modification (advisory, taken) | T8 | the time of access used |
| B7 | a time of modification that no date holds: the note says so and gives the seconds. Where the filesystem does not take such a time, the test says so and the value is counted as not run | T8 | the interpreter's error let through |
| B11 | T13 gains the row that goes on (both copies there, the recorded ones) and a row with two copies of which the second is not the recorded one (advisory, taken) | T13 | "cannot" for every row; the first copy only looked at |

The next commit's body corrects the two sentences of earlier bodies that the review found untrue (`08fa066`:
"refused on arrival"; `1e3743d`: "unchanged but for the directories' note").

### B9's row for the file, with its way (v4)

B9 says of a named pipe that it "is refused promptly and neither read nor written to". v3 wrote what must
happen and not how; the build looked at the path and then opened it by its name. v4 gives the way, in one
function of the reader, `_header`:

| Step | What the reader does |
|---|---|
| the look | `os.stat` on the path, as v3 does: a named pipe, a socket or a device that stands there is refused and is not opened |
| the open | the path is opened for reading without blocking and without taking a terminal (`os.open` with `O_RDONLY`, `O_NONBLOCK` and `O_NOCTTY`), so the open returns at once, whatever stands at the path by then. Where the system refuses the open (a socket put there; a file that is gone), that is K2's error with the system's error as its cause, as v3 gives it |
| the look at what was opened | `os.fstat` on the descriptor. A named pipe or a device is refused as a file that is not a regular file, in a sentence that says it was put at the path after the look, opened without blocking and not read; nothing is read from it or written to it. (Amended at the build, 2026-12-08: this cell first said "with the sentence of the look". That sentence ends "it is not opened", which would be untrue of what was opened; the Developer said so at delivery, and acceptance 12 asks the description to tell the two cases apart.) A directory is refused as v3 refuses one, by the system's own error as the cause. A regular file is read through that descriptor, with v3's bounds, and its time of modification is the descriptor's |
| the end | the descriptor is closed when the function returns and when it raises, also when the system's error for a directory comes from wrapping the descriptor (Python leaves it open then) |

The standing sentences this acts with, and what holds for each:

- B9, "refused promptly and neither read nor written to": holds, for a pipe that stands at the path at the
  look and for one put there after it.
- The reader's description at `cf3aa11`, "refused without being opened": holds for what stands at the path at
  the look. What is put there afterwards is opened without blocking and not read. The description says both.
- "A directory is refused by the system's own error": holds, at the look and after it.
- v3's bounds on a header line and on the search for data, and every other row of B9: not touched.
- v3's value of T9, a pipe given as the file: stays.

### Values added in v4 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart |
|---|---|---|---|
| B9 | the look answers for a regular file, and when the reader opens the path a named pipe **without a writer** stands there. The test puts it there from inside the look: it stands a function in the place of the `os.stat` the reader calls, which takes the real answer, moves the pipe onto the path and returns that answer. Expected: K2's error with the sentence for a file that is not a regular file, within the test's bound. The test shows first that it built the state: the function was called for the path, and a pipe stands at the path afterwards. The call runs in a thread; if it has not returned at the bound the test fails, and it frees the thread by opening the pipe for writing | T9 | the path opened by its name after the look (this branch at `cf3aa11`): the call does not return |
| B9 | the same, with a pipe that **has a writer** and holds a header with a `# Config:` line and a row of data, written by the test: K2's error with the same sentence, and the bytes are still in the pipe afterwards (the test reads them back and compares) | T9 | the pipe opened without blocking and read as a file |
| B9 | the same swap with a directory: K2's error with the system's error as its cause, as for a directory that stands there at the look | T9 | a directory read as an empty file; the cause dropped |
| B9 | the review's racer: a second process puts the file and a pipe at the path in turn, as fast as it can, while the reader is called at least 200 times. Each call returns a result or raises K2's error. The calls run in a child process, which the test ends at its bound, failing. The test shows first that the racer runs: before the first call it sees a pipe at the path, and a regular file at the path | T9 | the path opened by its name after the look |
| B9 | no descriptor is left open: the number of the process's open descriptors is the same before and after a file is read, a pipe is refused at the look, a pipe is refused after the open, a directory is refused, and a header is refused for having no `# Config:` line. The test shows first that its count sees a descriptor: the count is one higher while the test holds a file open | T9 | the descriptor left open on a refusal |
| B7 | a time of modification that the filesystem keeps and that no date holds (seconds beyond the year 9999): the note says so and gives the seconds. The test sets the time on a file in its own directory and, where that filesystem does not keep it, on a file in the host's shared-memory directory, which it removes; the value is skipped only where `os.stat` shows that neither kept the time, and the skip says that. It takes the place of v3's value, which no host can run | T8 | the interpreter's error for such a time let through |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/reduced_file.py` (new) | the reader: the function, the notes (B1 to B10) |
| `gate/legs/ground_truth_from_file.py` (new) | the leg: `NAME`, `ORDER = 27`, `run(ctx)` (B11) |
| `gate/file_truth.py` (new) | the leg's row reduction, a function of a module that the machinery's workers import (B11) |
| `tests/liqref_reduced_file_test.py` (new) | section 6 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a stored file of the automated reduction, its per-angle files beside it | common | opened; the runs from the per-angle files; notes for what was left to the adapter and for the writer | B1 to B8; T1; G1 |
| 2 | the header's per-run lists are shorter than the sequence | edge, seen in the reference | the five lists completed and marked; another short list left for the library to refuse | B5; T6; G3 |
| 3 | the per-angle files do not form the positions 1 to n | edge, seen in the reference | refused, the positions named | B3; T4 |
| 4 | a combined file copied alone, without its per-angle files | edge | the header's runs if they are complete; refused otherwise | B3; T4 |
| 5 | a file of QuickNXS's own format, or any other text file | common once the window offers both | refused: not a file of the new workflow | B2; T3 |
| 6 | a direct-beam file of the header is not in the directory given | common | a note; the reduction, if a caller asks for it, ends in the adapter's error | B6; T7 |
| 7 | the header was edited by hand and its JSON is broken | edge | refused, with the parser's sentence | B2; T3 |
| 8 | the header's settings name a setting the library does not have (another release wrote it) | edge | opened; the adapter refuses at reduction and names the setting | B4; T12; K2's B2 |
| 9 | the file or its directory cannot be read, or the mount fails | common on the analysis cluster | the reader's error with the system's as its cause; in the gate, the machinery decides whose fault it is | B9; T9; K1's rule |
| 10 | a header holds text meant to be run | pathological | it is data; nothing runs | B10; T10 |
| 11 | the stored file of a reference row was written again after the reference was made | edge | the leg's row "differs from the recipe"; the reference is the maintainer's to rebuild; never a pass | B11; G2 |
| 12 | LIQREF cannot be made to work without changing MAGREF | not expected here: no existing file is touched | — | Declared scope |

## 6. Red-Green seed

The fixtures are written by the library's own writer (V1) on made-up arrays, so that they carry the header's
real shape. Every number in them is made up.

| Test | Pins |
|---|---|
| T1 `test_opens_a_sequence` | B1, B3, B4, B8: a made-up sequence of three angles, written by the library's writer: the recipe holds the three runs in the order of the positions, the settings but for the seven, the header's experiment and the caller's two directories; the sequence and the suffix are the name's |
| T2 `test_import_is_clean` | B1: in a child process whose home is a scratch directory, importing the reader leaves Qt, `quicknxs.config`, `mantid`, the library and pyplot out of the loaded modules and creates no file |
| T3 `test_what_is_not_such_a_file_is_refused` | B2: every value of B2's row; each refusal is the one error type and says what is wrong |
| T4 `test_runs_from_the_per_angle_files` | B3: every value of B3's row |
| T5 `test_settings_experiment_and_directories` | B4: every value of B4's row; the notes name the settings left out and the directories not used |
| T6 `test_a_short_list_is_completed_and_marked` | B5: every value of B5's row |
| T7 `test_direct_beams_are_found_by_name` | B6: every value of B6's row; no direct-beam file is opened (the opening calls are counted) |
| T8 `test_notes_are_a_closed_list` | B7, B8: each kind is produced; a note holds its kind, what it is about and a sentence; the writer's note gives the file's time of modification |
| T9 `test_system_errors_carry_their_cause` | B9: every value of B9's row: the one error type, with the system's error as its cause |
| T10 `test_nothing_of_the_file_is_run_or_followed` | B10: every value of B10's row |
| T11 `test_reads_what_the_library_reads` | B2, V2: for a file written by the library's writer, the object the reader takes is the one the library's own loader returns |
| T12 `test_the_adapter_takes_what_was_opened` | B4, V4: the opened recipe is taken by K2's adapter with a stand-in for the library, as K2's suite has one: no setting is refused; a header with a setting the stand-in's configuration does not have is opened, and refused by the adapter |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** the new leg passes on every row of the manifest, and each row's outcome is the one K1's library-direct
  leg gives for that row in the same run of the gate.
- **G2** the leg is shown to fail: in a scratch copy of the reference, one row's recipe is pointed at a scratch
  copy of its stored file's directory with one per-angle file taken away, then with one setting of the header
  changed; each time the leg names that row and says which of runs, completions or settings differs.
- **G3** every row whose recipe records a completion is reported by the leg with the same completions.

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.
For every value named in section 3, the guard is broken for that value alone and the test is seen to go red.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M1 | B2 | T3, T11 | the last `# Config:` line taken; the line found anywhere in the file, not in the header; a list accepted as the object | T3, each; T11 |
| M2 | B2 | T3 | the name's form not checked; the suffix used as a pattern | T3, T10 |
| M3 | B3 | T4 | a gap passed over; a doubled position taken once; files of another suffix counted; the header's runs preferred to the per-angle files' | T4, each |
| M4 | B4 | T5, T12 | one of the seven carried into the settings, each in turn; the header's directory used; the header's experiment preferred to the caller's | T5, T12, each |
| M5 | B5 | T6 | one of the five not completed, each in turn; a list of length 0 completed; a list that defines the reduction completed; a completion without its note | T6, each |
| M6 | B6 | T7 | a missing name refused; a name looked for once per angle; a direct-beam file opened | T7, each |
| M7 | B7, B8 | T8 | a kind of note dropped, each in turn | T8, each |
| M8 | B9 | T9 | the system's error raised as it is; the cause dropped | T9, each |
| M9 | B10 | T10 | the object evaluated instead of parsed; the header's directory listed | T10, each |
| M10 | B1 | T2 | the library imported when the module is | T2 |
| M11 | B11 | G2 | the leg made to compare the runs only | G2's second run |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, with
   K1's legs, K2's leg and the new leg, each with its wall time; G1, G2 and G3 are written with the verdict.
2. What this branch adds beyond K2's branch is the four new files and no other: `git diff --stat <K2's commit
   that this branch holds>..HEAD`.
3. The suite passes with warnings as errors and lists no fewer tests than its base plus this file's; ruff is
   clean on the new files with the repository's configuration.
4. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame, where
   each value of section 3 is taken, and every change without a row.
5. K1's leg for the reference passes on this branch: nothing of the reference is in what any commit adds, in
   the names of its paths, in the commit messages, the branch name or the pull request's text.
6. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
7. The branch holds K2's passing tip, and with it K1's.
8. **(v2)** The builds named in the last column of "Values added in v2", and the review's eight (`todo.md` at
   `75daa28`), each leave the suite red; the commit body says which test. No `todo.md` is in the tree at the
   tag. What v2 changes is in the four declared files.
9. **(v3)** The builds named in the last column of "Values added in v3", and the two builds the second review
   left green (`todo.md` at `19784fa`, items 3 and 4), each leave the suite red; the commit body says which
   test. The test of the large position passes under the memory limit it sets. No `todo.md` is in the tree at
   the tag. What v3 changes is in the reader and its test file.
10. **(v4)** The builds named in the last column of "Values added in v4" each leave the suite red, the first
    by not returning within the test's bound; the commit body says which test.
11. **(v4)** A commit body of v4 corrects two sentences of earlier bodies: `08fa066`'s "refused on arrival" (at
    that commit the reader said that the file could not be read, with a `FileNotFoundError`), and `1e3743d`'s
    "unchanged but for the directories' note" (both patterns for a name and the `except` changed there too).
12. **(v4)** The reader's description says: what is read after the header (after a first line that is not
    blank, of at most the bound and one byte, at most the bound more); that what stands at the path at the look
    is refused without being opened, and that what is put there afterwards is opened without blocking and not
    read; that the refusals of B9's closed list are K2's error, and that a path which is neither text, nor
    bytes, nor a path object raises the interpreter's `TypeError`.
13. **(v4)** What v4 changes is in `quicknxs/liqref/reduced_file.py` and `tests/liqref_reduced_file_test.py`:
    `git diff --stat cf3aa11..HEAD` names those two files and no other. In the reader the change is in
    `_header` and in descriptions. No `todo.md` is in the tree at the tag.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`), as they bear here. *A guard that
holds one shape is the defect:* the fixtures are written by the library's own writer, and T11 holds the reader
to the library's own loader, so that the header's real shape is what is read. *Make the guard's test see the
case it claims:* the values of section 3 are each broken alone (section 7). *A sentence that says every, never,
always, cannot or whatever* is pinned by a named test, or reworded to what a test shows, or marked as inferred.
*Run a new guard on the branch it guards before trusting it:* the leg is run on the facility, on every row,
before the `qa/` tag. From K3's stop on K1's test of the legs: this leg is ordered between K1's `ground-truth`
and its `reference-leak` (V9). From K1's four reviews: where a kind is listed, the ways it comes about are
listed with it (B9's row).

## 10. Decisions

- **D-1 — the reader parses the one line itself, and is held to the library's loader by a test.** The library's
  loader lives in a module that imports pyplot and reads the whole data block. Two lines of reading do not
  need that, and T11 fails if the two ever read a file differently.
- **D-2 — the runs are the per-angle files' first.** That is what the reference did (V5) and what R3 says. The
  header's list is the answer only when no per-angle file is beside the file and the list is complete.
- **D-3 — a refusal for what makes the file not a recipe, a note for what a user can mend.** A broken header,
  a gap in the positions and a missing experiment are refusals. A direct-beam file that is not in the
  directory, a list that was completed and directories that were not used are notes: the window (K11) shows
  them, and the gate compares them.
- **D-4 — the leg holds the opened settings to the recipe's, and looks at no clock.** A stored file written
  again after the reference was made shows as settings that differ, with no time zone between the seat and
  the reference.
- **D-5 — one error type,** K2's. R9's cases in a user's hands are K12's.
- **D-6 — the leg reduces again,** though K2's leg already reduces the same recipes: R3's acceptance is "open,
  reduce, and R1 holds", and a reader that drops or changes a setting the comparison of settings does not
  look at would show only there.
- **D-7 — `subname` is left out of the leg's comparison of settings** (amended at build). It is the one setting
  the reference's own tool put into its recipes for its own files' names, as it put the four the adapter sets.
  It names output files and changes no number (V10). The reader itself still returns it with the settings,
  as the file has it: only the leg's comparison leaves it out.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| one module, clean import, reads one file and one directory | B1 | T1, T2, T7, T10 | M10 |
| what is a file of the new workflow, read as the library reads it | B2 | T3, T11 | M1, M2 |
| the runs from the per-angle files | B3 | T4 | M3 |
| the settings but for the adapter's; the experiment; no directory from the header | B4 | T5, T12 | M4 |
| a short list completed and marked | B5 | T6, G3 | M5 |
| the direct beam found by name, not opened | B6 | T7 | M6 |
| the writer noted; the notes a closed list | B7, B8 | T8 | M7 |
| one error type with the system's cause | B9 | T9 | M8 |
| nothing run, nothing followed | B10 | T10 | M9 |
| a stored file opens as its recipe and reduces to the reference | B11, R3 | G1, G2 | M11 |

## The branch takes K2's branch as merged (2026-12-09; work order `triage/liqref-recipe-from-reduced-file-v5`)

**This is not an attempt at K4,** and it is not the fifth version that the maintainer allowed for a rejection
that is not functional. K4 has passed at `7521053` (request #29), and nothing of its scope is built, changed
or reviewed again. The work order is on the bus only because the bus is how the Developer takes work.

**Why.** K22 and K23 are in the base. K1's branch holds the base (`f7ad3c6`, gated), and K2's branch holds K1's
since 2026-12-09 (`a6c4efa`). This branch is cut from K2's, and takes that line by one regular merge before its
own request is merged. The work items cut from this branch then start on that line.

**What is done.**

1. On `feature/liqref-recipe-from-reduced-file` at `7521053`: one regular merge of K2's branch at `a6c4efa`. No
   rebase, no squash.
2. **No conflict is expected.** This branch changed none of the files the base brought, and neither
   `pyproject.toml`, `setup.py`, `setup.cfg` nor `pixi.lock`; a merge of the two commits made without a working
   tree (`git merge-tree`) is clean (2026-12-09). **A conflict stops the work:** it is written to the campaign's
   ledger, and nothing is merged by hand.
3. The gate on the merge commit, and the clean-worktree locked install.
4. `qa/liqref-recipe-from-reduced-file` at the merge commit.

**Declared scope.** In: the merge commit. Out: every other content of every file; any change to what K4 built.

**Acceptance.**

1. The commit at the tag has two parents: `7521053` and `a6c4efa`.
2. `git diff a6c4efa..<the tag> --stat` names what this branch added to K2's and no other file; `git diff
   7521053..<the tag> --stat` names what K2's branch brought: K22's and K23's files, and `pixi.lock`.
3. `pixi.lock` at the tag is byte for byte K1's at `f7ad3c6`.
4. `pixi run gate` returns zero at the tag, each leg with its wall time; the locked install from a clean
   worktree returns zero. The two lines of the base that failed the lint are gone.
5. No `todo.md` is in the tree at the tag.

## Revision history

- **2026-12-09 (A-79): passed at the fourth attempt (I-26); then the branch takes K2's branch as merged,** a work order on the bus (`triage/liqref-recipe-from-reduced-file-v5`) that is not an attempt: the section above. The attempts of K4 stay four.
- **v1 — 2026-12-06 (A-30), dispatched 2026-12-07 (A-51), attempt 1 of 3.** Written against K2's branch at `6e5ca80`, which was built
  and not yet passed; the library's copy at `bb0b41e`; the base `fbd8672`; and the reference's account of how
  its own recipes were made from the same kind of file (V5, V6). Sealed when K2 passed, at `76c8af1`: between the two commits nothing changed in `quicknxs/`, in the rows
  machinery, in the two truth modules, in the runner or in K2's own files; what moved is K1's leak leg, its test
  file and its document, which this text does not cite by line.
- **v1 amended at build — 2026-12-07 (A-53).** B11's exception gains `subname` (V10, D-7). The leg's first run
  found every row's settings different from its recipe in that one setting; the Developer left it out of the
  comparison, said so in the leg and in its commit, and flagged it. The text follows the build. Still v1,
  attempt 1 of 3: nothing was gated. The same commit corrects this history's first line and the heading of
  section 2, which the sealing of A-51 had meant to change and did not.

### v2 — 2026-12-07, dispatched, attempt 2 of 3: rejected at the review gate on one item in the reader and seven values no test takes

**The rejection** (`todo.md` at `75daa28`; the gated commit `22cbf6c`; the gate passed, the new leg 45
identical; 120 mutations, 119 red):

1. B9, B2: a settings object nested deeper than the parser goes leaves the reader as the parser's own error.
2. to 8. Seven values of the plan that no test takes: the header's direct-beam directory (T5); a header's
   save folder listed (T10); a suffix with `+` or `(` (T3, T10); the runs' order (T1); a direct-beam file
   opened by another way than the one counted (T7); the clock for the time of modification (T8); a name with
   more after `.dat` (T3).

**What changes in this text.** "What v2 asks"; the table "Values added in v2", fourteen rows: the review's
eight and six taken from its advisories; acceptance 8; the corrected wording on files created. The declared
scope names the same four files. No behaviour of v1 is taken back; `subname` stays out of the leg's
comparison (D-7).

**Type domains** (what each added value acts on):

- the settings line: an object the parser reads; one nested past its depth; inside the bound, past it;
- a file's name: the form; the form and more after it; digits `0` to `9`, digits of another script;
- a suffix: plain text; text with `.`, `+`, `(`;
- the runs of a sequence: rising with their positions, not rising; the per-angle files' runs equal to the
  header's, different from them; positions 1 to n, a gap at 1, at 2, a position 0;
- a directory named by the header: the file's own, another one; holding per-angle files, holding none; each of
  the four settings;
- a way of opening a file: the built-in `open`, `os.open`, `io.open`, `pathlib`, numpy;
- a time: the file's time of modification, the clock;
- a direct-beam copy in the cache: there and the recorded one, missing, another content.

### v3 — 2026-12-07, dispatched, attempt 3 of 3: rejected at the review gate on two items in the reader and two rows of v2's table

**The rejection** (`todo.md` at `19784fa`; the gated commit `1e3743d`; the gate passed, the leg 45 identical;
124 mutations, all red; all eight items of the first review red):

1. B3, B9: a per-angle file with a very large position: the interpreter runs out of memory before any
   refusal.
2. B9: a path with a NUL character or a lone surrogate leaves as the system's own error.
3. A row of v2's table: the position in another script's digits, which no test takes.
4. A row of v2's table: the header's direct-beam directory used for the lookup, which the test does not see.

**What changes in this text.** "What v3 asks"; **B9 as a closed list**, in place of "every refusal"; "Values
added in v3", twelve rows: the review's four, two for the two advisories carried since the first review (a
named pipe; a search for data without a bound), one for a path given as bytes, and five from this review's
advisories; acceptance 9. The declared scope names the same four files; v3 touches two of them.

**Type domains** (what each added value acts on):

- a per-angle file's position: 1 to n; 0; a gap of one, of more than ten; larger than the number of files
  found by a little, by eight digits, by thirty; in the digits `0` to `9`, in another script's;
- the path handed in: text; text with a NUL character, with a lone surrogate; bytes;
- what the path names: a regular file; a directory; a named pipe; nothing;
- what follows the header: a line of data; blank lines within the bound and then data; more blank lines than
  the bound holds;
- where a direct-beam file is: in the caller's directory, in the header's, in neither;
- the order the per-angle files were written in: that of their positions, another;
- a file's times: modification and access equal, set apart; a time a date holds, one it does not.

### v4 — 2026-12-08, dispatched, the attempt the maintainer allowed past the cap: rejected at the review gate on one item in the reader

**The rejection** (`todo.md` at `e313475`; the gated commit `cf3aa11`; the gate passed, the leg 45 identical;
135 mutations, 134 red; each row of v3's table red but the one that could not be run):

1. B9: between the reader's look at the path and its open by name, a named pipe put in the file's place makes
   the open wait for ever (shown with a second process that puts the file and a pipe there in turn).

Beside it, not blocking: two sentences of earlier commit bodies that v3 was asked to correct and did not; the
description's "reads at most the bound" after the header, where the code reads up to twice the bound and one
byte; T8's value for a time no date holds, which no host can run; the description's "Every refusal".

**The extension.** The cap of three was reached (`plans/liqref-recipe-from-reduced-file-escalate.md`). The
maintainer, 2026-12-08: one attempt more, the narrow one; a fifth only if this one fails for a reason that is
not functional, such as lint or documentation.

**What changes in this text.** "What v4 asks"; "B9's row for the file, with its way", four steps and the
standing sentences they act with; "Values added in v4", six rows; one sentence under B9's "Not claimed";
acceptance 10 to 13. The declared scope names the same four files; v4 changes two of them.

**Amended at the build (2026-12-08).** One cell of the step table: the sentence of the refusal after the open. No behaviour is changed by it; the build at `7521053` does what the cell now says.

**Why the way is written this time.** v3 took the named pipe in from two reviews' advisories and wrote what
must happen, not how. Both reviews had named the way: open without blocking, then decide on what was opened.

**Type domains** (what each changed path acts on):

- what stands at the path: at the look, a regular file, a named pipe; at the open, a regular file, a named
  pipe without a writer, a named pipe with a writer and bytes in it, a directory; the file and a pipe in turn
  while the reader is called. A socket put there after the look is not a value: the system refuses its open
  (seen on a development host, 2026-12-08), and v3's rows for a file the system will not open cover it;
- the descriptor: after a result; after a refusal at the look, after the open, of a directory, of a header;
- a file's time of modification: one a date holds; one the filesystem keeps and no date holds; one the
  filesystem does not keep.
