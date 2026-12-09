# Plan: `liqref-direct-beam-file` — a direct beam is an object read from a spectrum file, it knows where it came from, and each way it can fail is noticed

**Campaign:** `liqref` · **Leaf:** `liqref-direct-beam-file` (K5; refs `triage/liqref-direct-beam-file-v5` for the merge of K2's branch, which is not an attempt; `triage/liqref-direct-beam-file-v4`, `feature/liqref-direct-beam-file`, `qa/liqref-direct-beam-file`) ·
**Status:** **passed at its fourth attempt, 2026-12-09 (request #28, head `a1cfd0d`).** v4 was dispatched 2026-12-08, the attempt the maintainer allowed past the cap: narrow, two files, the module not touched ("What v4 asks"). v3 was built at `b2203bf`: the gate passed and the module is exact, and the review gate rejected it on three items, none in the module (`todo.md` at `d46e78b`). Before that: v3 dispatched 2026-12-07, attempt 3 of 3. v2 was built at `aca5f26`: the gate passed, nine of the first review's twelve items and the rule's bounds are answered, and the review gate rejected it on three items in the module and four values whose wrong build still passes (`todo.md` at `a210170`). v2 was dispatched 2026-12-07, attempt 2 of 3. v1 was built at `e05560e`: the gate passed, the leg, the staging and the reading of a well formed file hold, and the review gate rejected it on four behaviours of the module and eight values that no test takes (`todo.md` at `7397fe9`). v1 was dispatched 2026-12-07, attempt 1 of 3. Written against K2's branch at `6e5ca80` and sealed to the tip K2 passed with, `76c8af1`: every file this text cites is the same at both ·
**Base:** K2's branch at its passing tip `76c8af1`, which holds K1's passing tip `c4b04b3`: the feature branch is cut from that commit; v3 continued it from `a210170`, the second review's commit; v4 continues it from `d46e78b`, the third review's. This work item needs K2's adapter and K1's gate. The base is `feature/liqref` once K1 and K2 are merged ·
**PR:** draft; stacked on K2's request; only the human merges ·
**Requirement:** R5, its half without a window (the panel and the dialog are K18; making a direct beam from runs is K14; writing the origin into a reduced file is K6) · **Review domains:** design (block), numerical (block), test (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files and nothing else.

1. `quicknxs/liqref/direct_beam.py`: the object, its origin, the cases of the table, the staging (B1 to B9).
2. `gate/legs/ground_truth_staged_beams.py` and `gate/beam_truth.py`: the gate's leg and its row reduction (B10).
3. `tests/liqref_direct_beam_test.py`: the pins of section 6 that need no facility.

**Out.**

- Every existing file. K2's adapter and K1's and K2's legs are used as they are.
- The window: the panel, "Add direct beam" in its three forms, and the dialog on a direct pixel that disagrees
  (K18). This work item gives that dialog what it will show, and does what is done where nobody can answer.
- Making a direct beam from direct-beam runs, and computing a direct pixel from a run (K14, and the window's
  work items). Where this plan says "a computed direct pixel", it is a value a caller hands in.
- Writing a direct beam's origin into a reduced file and reading it back (K6, K17); reducing the angles that
  have a file when another has none (K12).
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

R5 of the work document: "**The direct beam from a spectrum file,** with its origin: name, path, hash, source
runs. A file that changed, is missing, or lacks the direct pixel is noticed and handled as [the reference's
`02`, section 5] lays out." Its acceptance: "each row of that table is a test; the two common rows proceed
without the user."

Today a reduction names its direct-beam files and nothing else about them; the library opens a file by its
name in one directory. Several files of one name with different contents exist; a file can be written again
under its name; which content a reduction used is known only by the name (the reference's `02`, section 3).
K2's adapter passes the library one directory and checks nothing in it.

### What v2 asks

v1's build reads a well formed file exactly as the library does, stages what it read, and its leg passes on
every row. The review found four places where the module does something else than this plan says, and eight
values that no test takes (`todo.md` at `7397fe9`). v2 asks for both, and makes four sentences of this plan
exact where they left room ("Behaviours made exact in v2", after section 3). For the tests the rule is the
one K21's and K4's reviews taught: **a test is built so that the right outcome and the wrong one differ.**

One of the four is this plan's own doing. B7 took the reference's sentence for when two direct pixels disagree
as it stood, and it can be read two ways for a file without an error; the build could not be held to either.
v2 says which reading it is, and that it is this plan's reading of a rule the scientists have not confirmed.

### What v3 asks

v2's build is exact at the rule's bounds (not one pair wrong on three grids), compares the hash before any
parsing, and refuses what v1 let through. Seven items are left (`todo.md` at `a210170`):

1. **A regression of v2's own reordering.** With the hash compared first, a changed copy that the caller says
   to use goes on before the look for a missing direct pixel or detector angle. Case (5) stops for every
   method; v1 stopped it.
2. **The file's own direct pixel is not checked for being a finite number**; the computed one and both errors
   are.
3. **A copy the system will not look at puts its name into the leg's text** (B10).
4. to 7. Four values whose wrong build still passes: what the "used though changed" and the "changed" answers
   show (T5); the file's error not finite or below zero (T6); the tolerance on the bound for a file without an
   error (T6); the file read once through `tell` as well (T2, T4).

v3 asks for these, with as little new code in the module as they need: it is the last attempt, and item 1 was
a fault that v2's own change brought in. What the same review lists beside them and what the first review
carried go to a list of the module's limits in the ledger, for a later work item; the sentences of this plan
that claimed more than is built are narrowed ("Narrowed in v3").

### What v4 asks

v3's build is exact in the module: the rule for two pixels on each grid tried, a pixel or an angle that is not a
finite number treated as lacking on each path, each file read as the library reads it. The review gate rejected
it on three items, none of them in the module (`todo.md` at `d46e78b`):

1. **The leg turns a host's fault into a verdict against the work.** v3 made the leg catch the error of a row
   whose direct beam cannot be read. The catch takes an error with a host's number too, so K1's machinery never
   sees it: the gate ends with a failed row where v2 ended with a host error and no verdict.
2. **One wrong build of T5 stays green:** the two times exchanged in the text of an answer.
3. **Two cases of T5 that acceptance 10 asks for are not built:** a copy that lacks the direct pixel under a
   recorded hash that matches, and "gone" with the caller's word to use a changed copy.

The maintainer allowed one attempt more on 2026-12-08, the narrow one: the leg and the one test, two files, the
module not touched. A fifth is allowed only if this one fails for a reason that is not functional, such as
lint or documentation.

## 2. Verified facts (2026-12-06; K2's branch at `6e5ca80`, the same at its passing tip `76c8af1` in every file cited; the library's copy at `bb0b41e`)

| # | Fact | Where |
|---|---|---|
| V1 | **The file.** A spectrum file is text: header lines `key = value` behind `#`, then rows of three numbers. The maker writes the keys `Cd attenuator`, `db_runs`, `db_pixel`, `db_pixel_err`, `tthd`, `tthd_err` and a last line that names the columns: wavelength, intensity, error | `quicknxs/liqref_engine/lr_reduction/direct_beam_maker.py:220-236` |
| V2 | **How the library reads it.** `load_db_file(db_dir, db_name)` returns the three columns and the header's entries as texts; a header line without `=` is passed over; the data are read by `np.loadtxt` | `quicknxs/liqref_engine/lr_reduction/nr_tools.py:488-537` |
| V3 | **What the reduction takes from it.** For each angle it loads the file named by `DBname[i]` from `DBpath`, and takes `float(meta['db_pixel'])` and `float(meta['tthd'])` whatever the method: a file without either stops the reduction of that run. `db_runs` and `Cd attenuator` are not read by the reduction | `quicknxs/liqref_engine/lr_reduction/nr_reduction_calc.py:402-408` |
| V4 | **What the direct pixel is for.** With calculated angles the angle is found from the distance of the reflected peak to the direct pixel and from the detector angle less the file's `tthd` | `nr_reduction_calc.py:546-551`; `nr_reduction_config.py:51` (`useCalcTheta`) |
| V5 | **Where the library looks.** `DBpath` is `_DBpath_override` when it is set, else a directory of the experiment. K2's adapter sets `_DBpath_override` to the recipe's one direct-beam directory on every call | `nr_reduction_config.py:131-134`; `quicknxs/liqref/adapter.py:140, 159` |
| V6 | **The table this work item is held to:** nine cases, two common, five edge, two pathological; "Detection is complete in this table: every case is noticed and reported. Only the two common cases proceed without the user." | the reference's `02-direct-beam.md`, section 5, "How it fails, and what the program does" |
| V7 | **Decided by the maintainer** (quoted in the same place): where nobody can answer, the file's direct pixel is used and the choice is logged against the alternative. **Not decided:** what "disagree" is; the proposal there is more than three times the larger of the two errors, and at least one pixel when the file carries no error; it is a question for the scientists | the same section; the reference's `03`, S15 |
| V8 | **A reduced file of today names its direct-beam files and nothing else:** the setting `DBname`, no hash, no source runs | the library's writer, `save_reduced_data.py:48-109`; the reference's `02`, section 3 |
| V9 | **A reference recipe records, for each direct-beam file,** its name, the SHA-1 of its content, its source runs, its direct pixel and its `tthd`; the seat's cache holds a copy of each, verified against that hash | the reference's `reference/README.md`; K1's leg, `gate/truth.py`, `reduce_row` |

Not established by reading, and what the leg of B10 shows: that a reduction given the staged copies of the
objects this module reads reproduces the reference on every row.

## 3. Design — behaviours

"Values" are the values a guard's test takes; each one named is taken by a test, and for each kind the ways
it comes about are listed.

| # | Behaviour | Values |
|---|---|---|
| B1 | **One module, no window.** `quicknxs/liqref/direct_beam.py`. Importing it imports neither Qt, nor `quicknxs.config`, nor Mantid, nor the library, nor pyplot, and creates no file in the user's home or in the working directory | — |
| B2 | **The object.** Reading a spectrum file gives plain data: the wavelength, the intensity and its error as the library's loader returns them; the direct pixel, the detector angle and the error of each, as numbers, or nothing where the header does not hold them; the source runs and the attenuator's line as the header writes them; and the origin of B3. The file is read once: the content that is parsed is the content that is hashed | the header: complete; without `db_pixel`; without `tthd`; without the two errors; with a value that is not a number (refused, the key named); with a line that has no `=` (passed over, as the library does). The rows: three columns; another number of columns (refused); none (refused). The same file read by the library's loader gives the same three arrays and the same header texts |
| B3 | **The origin.** The file's name, its absolute path, the SHA-1 of its content, its size and its time of modification, and the source runs. Two files of one name in two directories are two origins: the path and the hash tell them apart | one file; two files of one name with the same content (the same hash, two paths); two of one name with different content |
| B4 | **What a reduction says about its direct beam** is a record: a name, and where the reduction wrote them also a path, a hash and the source runs. A reduced file of today gives the name only (V8) | a record with the name only; with a hash; with a path; with source runs |
| B5 | **Each case of the table is told apart, and only the two common ones go on by themselves.** One function takes a record and the directory to look in, and answers with one of a closed list of cases. A record with a path is looked for at that path; a record with only a name is looked for in the one directory given, and nowhere else: no directory is scanned. (1) **Verified:** the file is there and its hash is the recorded one: it is used and nothing is said. (2) **Not verified:** the record holds no hash: the file of that name is used and the answer is marked "direct beam not verified". (3) **Changed:** the hash differs: it stops, with the file, both hashes and both times. (4) **Gone:** no file: it stops, and says whether the record holds source runs from which it could be made again. (5) **Lacks the direct pixel or the detector angle:** it stops and says which is lacking and why the reduction needs it (V3) | every case; (1) and (2) by path and by name; (3) with a recorded time and without one; (4) with source runs and without; (5) each of the two lacking, and both; a path that is a directory; a file that cannot be read by its own mode, and one in a directory that cannot be searched (the one error type, the system's error as its cause) |
| B6 | **An answer can be given in the call,** by a caller that has asked someone: to use a changed file all the same. The answer is then "used though changed", and holds what case (3) holds. Without that answer case (3) stops | the answer given; not given |
| B7 | **A direct pixel that disagrees.** When a caller hands in a computed direct pixel with its error, it is compared with the file's: they disagree when they differ by more than three times the larger of the two errors, and by at least one pixel when the file carries no error. The two numbers of this rule are named values of the module, marked as proposed and not confirmed (V7). Where nobody answers, the file's value is used, and the answer records the choice, both values with their errors, and the value that was not taken. A caller can name the choice instead; "the computed one" is recorded as chosen and changes nothing in the object: what the reduction reads is the staged file (B8), and putting another value there is the window's work item | the difference below, at and above three times the larger error; with the file's error larger and with the computed one larger; the file without an error and a difference below, at and above one pixel; no computed value handed in (nothing compared); a choice named |
| B8 | **What is reduced is what was read.** A function writes the content of each object, as it was read, under the object's name into a directory the caller gives, and the recipe's direct-beam directory is that directory (V5). Two objects of one name with different hashes are refused: the library takes a direct beam by its name. Reading, telling the cases apart and staging write into that directory and nowhere else | one object; several of different names; two of one name and one hash (written once); two of one name and two hashes (refused); a directory that holds a file of that name already (refused: nothing is overwritten) |
| B9 | **A sequence's direct beams together.** For the names of a sequence, one for each run, a function answers with each run's case and names the runs whose direct beam stops. It does not reduce anything | every run verified; one run of several stopped; a name used by several runs (read once) |
| B10 | **The gate gets a leg,** `ground-truth-staged-beams`, ordered 28: after K2's leg and before the leak leg. A file under `gate/legs/` and its row reduction in `gate/beam_truth.py`, inside K1's rows machinery, as K2's leg is. For every row of the manifest: each direct-beam file the row's recipe names is read from the copies the seat's cache verified, with the recipe's hash as its record: the case is "verified" for each; the object's direct pixel, detector angle and source runs are the ones the recipe records; the objects are staged into the row's scratch directory; and the reduction through K2's adapter with that directory is held to the recipe's hashes by K1's comparison, written as K2's leg writes. A failure names the manifest row and which of these did not hold, and never an experiment, a run, a file's name or a value | — |

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B5, B10 | **The hash comes first.** When a record holds a hash, the bytes read are hashed and compared before anything of them is parsed. A difference is the case "changed", whatever the bytes hold: a copy that no longer parses is "changed", with both hashes and both times, and not the parser's error. The leg's text for such a row is the case's and holds no file's name and no value |
| D-6 | **One error type, everywhere.** Every refusal of every function of the module is K2's `LiqrefError`, with the system's or the parser's error as its cause: in reading, in telling apart, in staging, in comparing pixels |
| B5 | **A record's name is a name.** A name with a directory in it, relative or absolute, is refused, and nothing is looked at for it. A record with only a name is looked for in the one directory given; when it is not there the case is "gone", and no other directory is looked into |
| B7 | **The rule, exactly.** With the difference `d` between the two pixels, taken without its sign: when the file carries an error, they disagree when `d` is more than three times the larger of the two errors; when the file carries none, they disagree when `d` is more than three times the computed pixel's error **and** at least one pixel. Two numbers closer than a billionth of a pixel are the same number, a third named value of the module: "at three times the error" agrees and "at one pixel" disagrees, also for values that binary numbers do not hold exactly. A pixel or an error that is not a finite number, or an error below zero, is refused. This is this plan's reading of the reference's sentence, which fits two; like the two numbers it is proposed, not confirmed |

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value added | Test | The build that must go red |
|---|---|---|---|
| B5, B10 | a record with a hash, and a copy changed so that it no longer parses (a letter in a row; a fourth column): "changed", with both hashes; the leg's text for a made-up row of that kind | T5; T9 (new, with made-up rows) | the bytes parsed before they are hashed (this branch at `e05560e`) |
| D-6, B2 | a byte that is not UTF-8 in a header; a row that holds text; rows of different lengths; two columns: each refused with K2's error and its cause | T2 | each let through as the system's or the parser's own error |
| D-6, B5 | a NUL character in a record's name: K2's error | T4 | the system's error let through |
| D-6, B8 | staging into a directory that cannot be written; into one that does not exist (refused: no directory is made) | T7 | the system's error let through; the missing directory made |
| D-6, B7 | a file without a direct pixel handed to the comparison: K2's error | T6 | the interpreter's own error let through |
| B5 | a record named `../x`, `a/b`, and by an absolute path: refused, and nothing outside the directory is looked at (the calls are counted) | T4 | the name joined onto the directory as it is |
| B5 | a record with only a name whose file is gone, with a file of that name in a directory beside the one given: "gone"; the calls are counted in this case too | T4, T5 | another directory searched for the name |
| B2 | the file is read once, by any way of opening: counted in a child process by the interpreter's own audit of `open` | T2 | a second read through `io.open`, `pathlib` or numpy |
| B2 | a header without the two errors: both are absent, each asserted | T2 | an absent error read as zero |
| B3 | the time of modification is the file's: its time is set to a made-up past time first | T2 or T3 | the time of the last status change, or the clock |
| B5, B6 | each stop holds what the table says it shows, each field asserted by its value, with a recorded time that is not the file's | T5 | a field left out; the file's time shown as the recorded one; the recorded hash left out |
| B7 | "at" values that binary numbers do not hold exactly: a file's 142.25 with error 0.30 against a computed 143.15 with error 0.10 (agree); a file's 127.01 without an error against a computed 128.01 with error 0 (disagree) | T6 | the bounds compared as binary numbers give them |
| B7 | a file with error 0.1, a computed error 0.1, a difference of 0.5: disagree (the floor is for files without an error) | T6 | the floor applied to every file |
| B7 | a file without an error: a computed error 0.5 and a difference of 1.2 (agree: not more than three times the error); a computed error 0.1 and a difference of 0.5 (agree: below one pixel); a computed error 0.1 and a difference of 1.0 (disagree) | T6 | the floor alone; three times the error alone |
| B7 | an error that is not a finite number; an error below zero: refused | T6 | such an error used as it is |
| B8 | a file of that name already in the staging directory, holding other bytes: refused, and its bytes are as they were | T7 | the file written over and then refused |
| B8 | the sequence "read, tell apart, stage, reduce" includes telling apart: the directory lists as it did before | T7 | a file written beside the one that is told apart |
| B9 | runs and names of different lengths: refused; a name shared by several runs that stops: every one of its runs is named | T8 | the longer list cut short without a word; the first run only named |

### Behaviours made exact in v3

| Row | What it says now |
|---|---|
| B5, B6 | **Case (5) holds on every path.** A file that lacks the direct pixel or the detector angle stops, also when it is a changed copy that the caller says to use: the copy is read first, like any file, and "used though changed" is answered only for a copy that has both. A changed copy that the caller says to use and that cannot be read as a direct-beam file is refused with K2's error, as any such file is |
| B5, B7 | **A pixel is a finite number.** A file whose direct pixel or detector angle is written as a value that is not a finite number lacks it: case (5). The comparison of two pixels refuses a file's pixel that is not finite, as it refuses the computed one |
| B10 | **The leg prints nothing of an error's text.** For a row whose direct beam raises, the leg's failure says that a direct beam could not be read and gives the error's type; the text of the error, which may name a file, is not in it |
| B7 | **The third number is proposed too.** The tolerance of a billionth of a pixel is named beside the two numbers of the rule and marked as they are; the module's description gives the rule as "Behaviours made exact in v2" gives it, and no longer the sentence that reads two ways |

### Narrowed in v3 (sentences of this plan that said more than is built)

- B2 said the file is read "as the library reads" it. It is, for a file whose lines end in a line feed, with
  or without a carriage return before it, and whose header holds no other line separator; a file with other
  line ends is refused, with a sentence that says so. A file with one row of data gives arrays of one entry.
- D-6's "one error type, everywhere" is for what a file, a record and a directory can hold. An argument of
  another type than the ones the functions name (bytes for a directory, a record that is not a record) is
  the caller's error and raises as Python raises it.

### Values added in v3 (each belongs to the row named, and is taken by the test named)

| Row | Value added | Test | The build that must go red |
|---|---|---|---|
| B5 (5), B6 | a record with a hash, a changed copy that lacks the direct pixel, and the caller's word to use it: case (5), and it does not go on; the same for a copy that lacks the detector angle | T5 | "used though changed" answered before the look (this branch at `aca5f26`) |
| B5, B6 | a changed copy that no longer parses, with the caller's word to use it: K2's error | T5 | a case answered for it |
| B5, B7 | a file whose direct pixel is written `nan`, one with `inf`, one whose detector angle is `nan`: case (5) | T5 | such a file going on |
| B7 | the comparison with a file's pixel that is not finite: refused | T6 | the file's pixel used as it is |
| B7 | the file's error `nan`, `inf` and `-0.1`: refused | T6 | the file's error used as it is |
| B7 | a file at 120.02 without an error against a computed 121.04 with error 0.34: they agree (1.02 is three times 0.34) | T6 | the tolerance left out of the bound for a file without an error |
| B5, B6 | what each of "changed" and "used though changed" shows, each field by its value, in the text and in the details: both hashes, the recorded time and the file's time, with a recorded time that is not the file's | T5 | the recorded hash left out; a time left out; the file's time shown as the recorded one, in either answer |
| B2 | the file is read once through `tell` too, by any way of opening, for each answer's path: counted in a child process by the interpreter's own audit of `open` | T4 | a second read through `pathlib` inside `tell` |
| B10 | made-up rows whose copy is in a directory that cannot be searched, and whose copy's directory is a file: the leg's text holds the error's type and no file's name | T9 | the module's text printed by the leg |
| B8 | the staging sequence leaves the directory above the one given as it was, too | T7 | a file written beside the directory given |
| B3 | the fixture's time of access is set apart from its time of modification | T2 or T3 | the time of access taken |
| B2 | a file of four columns in every row (not one long row among three-column rows): refused | T2 | only rows of different lengths refused |

### Behaviours made exact in v4

v3's row for B10 and row 11 of section 5 act on one input: a row whose direct beam raises. v3's row says what
the leg prints; row 11 says who decides whose fault an error is. v4 says how the two go together, and changes
neither.

| Row | What it says now |
|---|---|
| B10, with section 5 row 11 | **A host's fault is the machinery's to tell; another error of a row's direct beam is told by the leg, by its type.** When a row's direct beam raises, the leg reads the error's chain as the machinery reads it (`rows.describe`: the error and what it was raised from, its causes and its contexts). If an error of that chain carries one of the machinery's host numbers, the leg raises K2's error under the message "a direct beam could not be read", which names no file, with the row's error as its cause. The machinery then gives a host error and no verdict, in its own text: the row's label, the error's type and the number's name. If no error of the chain carries a host's number, the leg answers "not as recorded" with the error's type, as v3 does. Nothing of an error's text is printed in either case |

The three kinds, and what becomes of each:

| What the row's direct beam raises | The leg | The gate |
|---|---|---|
| a chain in which an error carries a host's number, also when another error of the chain carries another number | raises K2's error, "a direct beam could not be read", the row's error as its cause | a host error, no verdict |
| a chain with numbers, none of them a host's (v3's two values: a directory that cannot be searched; a directory that is a file) | answers "not as recorded", with the error's type | a failed row |
| a chain without a number (a copy that is not text, recorded under its own hash) | answers "not as recorded", with the error's type | a failed row |

### T5's table (v4)

What `tell` answers, as the module at `b2203bf` is built; v4 does not change the module. T5 runs each line, once
with a record that holds a path and once with a record that holds a name. In the lines "lacks" the copy has no
direct pixel; the other ways of lacking (no detector angle; a pixel or an angle that is not a finite number) are
v3's values and stay.

| The copy | The record's hash | The caller's word to use a changed copy | The answer | Goes on |
|---|---|---|---|---|
| gone | none | not given | gone | no |
| gone | none | given | gone | no |
| gone | recorded | not given | gone | no |
| gone | recorded | given | gone | no |
| whole | none | not given | not verified | yes |
| whole | none | given | not verified | yes |
| whole | equal to the copy's | not given | verified | yes |
| whole | equal to the copy's | given | verified | yes |
| whole | different | not given | changed | no |
| whole | different | given | used though changed | yes |
| lacks | none | not given | lacks the direct pixel or the detector angle | no |
| lacks | none | given | lacks the direct pixel or the detector angle | no |
| lacks | equal to the copy's | not given | lacks the direct pixel or the detector angle | no |
| lacks | equal to the copy's | given | lacks the direct pixel or the detector angle | no |
| lacks | different | not given | changed | no |
| lacks | different | given | lacks the direct pixel or the detector angle | no |
| does not parse | none | not given | K2's error | — |
| does not parse | none | given | K2's error | — |
| does not parse | equal to the copy's | not given | K2's error | — |
| does not parse | equal to the copy's | given | K2's error | — |
| does not parse | different | not given | changed | no |
| does not parse | different | given | K2's error | — |

### Values added in v4 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart |
|---|---|---|---|
| B10, section 5 row 11 | a made-up row whose copy's read raises an error with the number of an input/output error (put into the `open` the module reads a copy with): `reduce_row` raises K2's error; the machinery's reading of what was raised (`rows.describe`, then `rows.classify` with a directory that answers) is "host"; the message of the error raised does not hold the copy's name | T9 | the error caught and answered "not as recorded" (this branch at `b2203bf`) |
| B10, section 5 row 11 | the same, with a chain that holds a permission error and under it an input/output error: raised, and read as "host" | T9 | the first error of the chain looked at and no other |
| B10 | v3's two rows (a directory that cannot be searched; a directory that is a file) and a copy that is not text, recorded under its own hash: each answers "not as recorded" with the error's type, and nothing is raised | T9 | each error of a row raised to the machinery |
| B5, B6 | each line of T5's table, by a record with a path and by a record with a name | T5 | "verified" answered before the look for the direct pixel; "gone" going on with the caller's word |
| B5, B6 | in "changed" and in "used though changed", with two hashes that differ and two times that differ: each of the four values together with the words that stand before it in the text (`its hash is <the copy's>`, `the recorded one <the recorded hash>`, `the file's time is <the copy's>`, `the recorded time <the recorded time>`), and each under its own key in the details | T5 | the two times exchanged in the text; the two hashes exchanged in the text |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/direct_beam.py` (new) | the object, the origin, the record, the cases, the comparison of direct pixels, the staging (B1 to B9) |
| `gate/legs/ground_truth_staged_beams.py` (new) | the leg: `NAME`, `ORDER = 28`, `run(ctx)` (B10) |
| `gate/beam_truth.py` (new) | the leg's row reduction, a function of a module that the machinery's workers import (B10) |
| `tests/liqref_direct_beam_test.py` (new) | section 6 |

## 5. Failure-mode matrix

The first nine rows are the reference's table (V6), in its order.

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | the file named in a loaded reduction exists and has the recorded hash | common | used, nothing said | B5 (1); T4; G1 |
| 2 | a reduction written before hashes were recorded is loaded (all of today's) | common | the file of that name is used; marked "direct beam not verified" | B5 (2); T4 |
| 3 | the file exists and its hash differs from the recorded one | edge | stops, with the file, both hashes and both times; goes on only with the answer "use it all the same", which is recorded | B5 (3), B6; T5 |
| 4 | the file is gone and its source runs are recorded | edge | stops; says that it can be made again from those runs. Making it is K14's | B5 (4); T5 |
| 5 | a file without the direct pixel or the detector angle | edge | stops for every method and says why. **The table accepts it for motor angles; the library as it is reads both for every method (V3), so that half of the row cannot be met without a change to the library (D-3)** | B5 (5); T5 |
| 6 | the direct pixel in the file and a computed one disagree | edge | without an answer the file's value is used and the choice recorded against the other; the dialog is K18's | B7; T6 |
| 7 | one angle has a file and another has none | edge | each run's case is given and the runs that stop are named. Reducing the others is K12's | B9; T8 |
| 8 | two files of one name in two directories | pathological | two origins; a record with a path is looked for at that path, one with a name in the one directory given; never anywhere else | B3, B5; T3, T4 |
| 9 | the library's defaults point into the experiment's directories | pathological | every path is given; reading, telling apart and staging write into the directory given and nowhere else | B8; T7 |
| 10 | a file is written again between its reading and the reduction | pathological | the reduction reads the staged content, which is the content that was hashed | B8; T7 |
| 11 | the mount fails while a file is read | common on the analysis cluster | the one error type with the system's error as its cause; in the gate, the machinery decides whose fault it is | B5; T5; K1's rule |
| 12 | LIQREF cannot be made to work without changing MAGREF | not expected here: no existing file is touched | — | Declared scope |

## 6. Red-Green seed

The fixtures are written by the library's own maker's writer where a header is needed (V1), on made-up arrays.
Every number and every name in them is made up.

| Test | Pins |
|---|---|
| T1 `test_import_is_clean` | B1: in a child process whose home is a scratch directory, importing the module leaves Qt, `quicknxs.config`, `mantid`, the library and pyplot out of the loaded modules and creates no file |
| T2 `test_the_object_is_what_the_library_reads` | B2: every value of B2's row; the arrays and the header texts are the ones the library's `load_db_file` returns for the same file; the hash is that of the file's content |
| T3 `test_the_origin_tells_two_files_apart` | B3: every value of B3's row |
| T4 `test_the_two_common_cases_go_on` | B4, B5 (1), (2): by path and by name; the second is marked; no other directory is listed and no other file opened (the calls are counted) |
| T5 `test_the_cases_that_stop` | B5 (3), (4), (5), B6: every value of their rows; each stop holds what the table says it shows; the answer "use it all the same" is recorded |
| T6 `test_a_direct_pixel_that_disagrees` | B7: every value of B7's row |
| T7 `test_what_is_reduced_is_what_was_read` | B8: every value of B8's row; a file changed on disk after it was read is staged with the content that was read; a directory made to look like an experiment's lists as it did before, after reading, telling apart, staging and a reduction through K2's adapter with a stand-in for the library |
| T8 `test_a_sequence_of_direct_beams` | B9: every value of B9's row |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** the new leg passes on every row of the manifest, and each row's outcome is the one K1's library-direct
  leg gives for that row in the same run of the gate.
- **G2** the leg is shown to fail: in a scratch copy of the cache, one direct-beam copy is changed by one
  character: the leg names that row and says that the case is not "verified".

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.
For every value named in section 3, the guard is broken for that value alone and the test is seen to go red.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M1 | B1 | T1 | the library imported when the module is | T1 |
| M2 | B2 | T2 | the file read twice, once to parse and once to hash; a column swapped; a header value kept as text where a number is asked; a line without `=` refused | T2, each |
| M3 | B3 | T3 | the path left out of the origin; the hash taken of the name | T3, each |
| M4 | B5 | T4 | a record with a path looked for by its name; the parent directory listed; case (2) not marked | T4, each |
| M5 | B5, B6 | T5 | a changed file used without the answer; a gone file reported as changed; a file lacking the direct pixel accepted; the answer not recorded | T5, each |
| M6 | B7 | T6 | the rule's factor changed; the smaller error taken; the one-pixel floor dropped; the choice not recorded; the computed value used where nobody answered | T6, each |
| M7 | B8 | T7 | the file copied from disk at staging time instead of written from what was read; two hashes of one name staged, the second over the first; a file written beside the directory given | T7, each |
| M8 | B9 | T8 | the first stop ends the answer | T8 |
| M9 | B10 | G2 | the leg made to pass over the case and only reduce | G2's second run |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, with
   K1's legs, K2's leg and the new leg, each with its wall time; G1 and G2 are written with the verdict.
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
7. The pull request names the half of the table's fifth row that is not met, and why (D-3).
8. The branch holds K2's passing tip, and with it K1's.
9. **(v2)** The builds named in the last column of "Values added in v2", and the review's twelve (`todo.md` at
   `7397fe9`), each leave the suite red; the commit body says which test. No `todo.md` is in the tree at the
   tag. What v2 changes is in the four declared files.
10. **(v3)** The builds named in the last column of "Values added in v3", and the seven of the second review
    (`todo.md` at `a210170`), each leave the suite red; the commit body says which test. Every case that stopped
    at v1 stops at v3: the cases of T5 are run for a record with a hash and for one without, with and without the
    caller's word to use a changed copy. No `todo.md` is in the tree at the tag.
11. **(v3)** The pull request names the module's limits that are not answered here, as the ledger lists them.
12. **(v4)** The builds named in the last column of "Values added in v4" each leave the suite red; the commit
    body says which test. What v4 changes is in `gate/beam_truth.py` and `tests/liqref_direct_beam_test.py`:
    `git diff --stat b2203bf..HEAD` names those two files and no other, and `quicknxs/liqref/direct_beam.py` is
    byte for byte v3's.
13. **(v4)** T5 holds the 22 lines of "T5's table" and runs each by a path and by a name.
14. **(v4)** No `todo.md` is in the tree at the tag.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`), as they bear here. *A guard that
holds one shape is the defect:* the fixtures carry the header the maker writes, and T2 holds the object to
the library's own loader. *Make the guard's test see the case it claims:* the values of section 3 are each
broken alone (section 7). *A sentence that says every, never, always, cannot or whatever* is pinned by a
named test, or reworded to what a test shows, or marked as inferred. *Run a new guard on the branch it guards
before trusting it:* the leg is run on the facility, on every row, before the `qa/` tag. From K3's stop on
K1's test of the legs: this leg is ordered between K1's `ground-truth` and its `reference-leak`. From K1's
four reviews: where a kind is listed, the ways it comes about are listed with it (B5's row: a file that
cannot be read by its mode and by its directory).

## 10. Decisions

- **D-1 — the object is read by this module and held to the library's loader by a test.** The library's
  loader does not hash and reads the file by a directory and a name. T2 fails if the two ever read a file
  differently.
- **D-2 — the library is handed staged copies, not the directory the files live in.** The library opens a
  direct beam by its name in one directory (V5). Staging what was read makes the reduction read what was
  hashed, lets each run's file come from its own place, and writes nothing where the files live. The
  reference names this a workaround with a date on it, until the library takes a spectrum it is handed; the
  date is the library's.
- **D-3 — a file without the direct pixel or the detector angle stops for every method.** The table accepts
  such a file for motor angles. The library as it is takes both numbers from the file whatever the method
  (V3), and no value is put into a file to make it read. The other half of the row waits for the library;
  the ledger holds the note for the maintainer to route.
- **D-4 — the rule of disagreement is the proposal, as named values.** It is not confirmed by the scientists
  (V7). The test pins the rule as stated; a confirmed rule changes two numbers and their test.
- **D-5 — "the computed one" is recorded and changes nothing here.** Putting another direct pixel before the
  library means writing it into the staged file: that is done where a person chose it, in the window's work
  item, not in a module that runs where nobody answers.
- **D-6 — one error type,** K2's, with the system's error as its cause.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| one module, clean import | B1 | T1 | M1 |
| the object is what the library reads, read once | B2 | T2 | M2 |
| the origin tells files apart | B3 | T3 | M3 |
| the two common cases go on; nothing else is looked at | B4, B5 | T4 | M4 |
| the cases that stop; the answer recorded | B5, B6 | T5 | M5 |
| a direct pixel that disagrees; the file's value where nobody answers | B7 | T6 | M6 |
| what is reduced is what was read; nothing written elsewhere | B8 | T7 | M7 |
| a sequence's direct beams together | B9 | T8 | M8 |
| every reference row reproduces with the files it names | B10, R5 | G1, G2 | M9 |

## The branch takes K2's branch as merged (2026-12-09; work order `triage/liqref-direct-beam-file-v5`)

**This is not an attempt at K5,** and it is not the fifth version that the maintainer allowed for a rejection
that is not functional. K5 has passed at `a1cfd0d` (request #28), and nothing of its scope is built, changed
or reviewed again. The work order is on the bus only because the bus is how the Developer takes work.

**Why.** K22 and K23 are in the base. K1's branch holds the base (`f7ad3c6`, gated), and K2's branch holds K1's
since 2026-12-09 (`a6c4efa`). This branch is cut from K2's, and takes that line by one regular merge before its
own request is merged. The work items cut from this branch then start on that line, K14 first.

**What is done.**

1. On `feature/liqref-direct-beam-file` at `a1cfd0d`: one regular merge of K2's branch at `a6c4efa`. No rebase,
   no squash.
2. **No conflict is expected.** This branch changed none of the files the base brought, and neither
   `pyproject.toml`, `setup.py`, `setup.cfg` nor `pixi.lock`; a merge of the two commits made without a working
   tree (`git merge-tree`) is clean (2026-12-09). **A conflict stops the work:** it is written to the campaign's
   ledger, and nothing is merged by hand.
3. The gate on the merge commit, and the clean-worktree locked install.
4. `qa/liqref-direct-beam-file` at the merge commit.

**Declared scope.** In: the merge commit. Out: every other content of every file; any change to what K5 built.

**Acceptance.**

1. The commit at the tag has two parents: `a1cfd0d` and `a6c4efa`.
2. `git diff a6c4efa..<the tag> --stat` names what this branch added to K2's and no other file; `git diff
   a1cfd0d..<the tag> --stat` names what K2's branch brought: K22's and K23's files, and `pixi.lock`.
3. `pixi.lock` at the tag is byte for byte K1's at `f7ad3c6`.
4. `pixi run gate` returns zero at the tag, each leg with its wall time; the locked install from a clean
   worktree returns zero. The two lines of the base that failed the lint are gone.
5. No `todo.md` is in the tree at the tag.

## Revision history

- **2026-12-09 (A-77): passed at the fourth attempt (I-25); then the branch takes K2's branch as merged,** a work order on the bus (`triage/liqref-direct-beam-file-v5`) that is not an attempt: the section above. The attempts of K5 stay four.
- **v1 — 2026-12-06 (A-32), dispatched 2026-12-07 (A-51), attempt 1 of 3.** Written against K2's branch at `6e5ca80`, which was built
  and not yet passed; the library's copy at `bb0b41e`; and the reference's design for the direct beam with the
  maintainer's decisions in it (V6, V7). Sealed when K2 passed, at `76c8af1`: between the two commits nothing changed in `quicknxs/`, in the rows
  machinery, in the two truth modules, in the runner or in K2's own files. (This line and the heading of
  section 2 were corrected on 2026-12-07, A-53: the sealing of A-51 had meant to change them and did not. No
  clause changed.)

### v2 — 2026-12-07, dispatched, attempt 2 of 3: rejected at the review gate on four behaviours of the module and eight values no test takes

**The rejection** (`todo.md` at `7397fe9`; the gated commit `e05560e`; the gate passed, the new leg 45
identical; 118 mutations, all red):

1. B5 (3), B10: the hash is compared after the file is parsed, so a copy changed in its rows raises the
   parser's error instead of answering "changed", and that error's text reaches the leg's failure.
2. D-6: five inputs leave the module as other errors than the one type.
3. B5: a record's name with a directory in it is looked for outside the directory given.
4. B7: the two boundaries are compared as binary numbers give them, and answer the wrong way for values
   written to two decimals.
5. to 12. Eight values that no test takes: the file read once (T2); an absent second error (T2); the time of
   modification (B3); another directory searched when a name is gone (T4, T5); what each stop shows (T5); the
   floor for files without an error only (T6); telling apart inside T7's sequence; a file already in the
   staging directory with other bytes (T7).

**What changes in this text.** "What v2 asks"; "Behaviours made exact in v2", four rows; "Values added in v2",
eighteen rows: the review's twelve and six from its advisories (two columns; the comparison without a direct
pixel; errors that are not finite or below zero; a staging directory that does not exist; lists of different
lengths; every stopping run named); acceptance 9. The rule for two pixels is now exact for a file without an
error, as this plan's reading; it stays proposed, with the two numbers. The declared scope names the same
four files.

**Type domains** (what each changed path acts on):

- the bytes of a direct-beam file: well formed; a header that is not UTF-8; a row with text; rows of
  different lengths; two, three, four columns; changed since they were recorded and still parsing, changed
  and no longer parsing;
- a record: with a path, with only a name; with a hash, without one; a name that is its own base name, one
  with a directory in it (relative, absolute), one the system cannot take;
- where a file of a name is: in the directory given, gone, in a directory beside it;
- two pixels: the file with an error, without one; the computed error zero, small, large; the difference
  below, at and above each bound, in values binary numbers hold exactly and in values they do not; an error
  that is not finite, or below zero; a file without a pixel;
- a staging directory: there and writable, not writable, not there; empty, holding a file of the name with
  the same bytes, with other bytes;
- runs and names: of one length, of different lengths; a name used by one run, by several.

### v3 — 2026-12-07, dispatched, attempt 3 of 3: rejected at the review gate on three items in the module and four values whose wrong build passes

**The rejection** (`todo.md` at `a210170`; the gated commit `aca5f26`; the gate passed, the leg 45 identical;
128 mutations, all red; the rule exact at its bounds):

1. B5 (5), D-3: with the caller's word to use a changed copy, a copy that lacks the direct pixel goes on (a
   regression of v2's reordering).
2. B7: the file's own direct pixel is not checked for being finite.
3. B10: a copy the system will not look at puts its name into the leg's text.
4. to 7. T5's fields for both answers; the file's error; the tolerance for a file without an error; the file
   read once through `tell`.

**What changes in this text.** "What v3 asks"; "Behaviours made exact in v3", four rows; "Narrowed in v3", two
sentences; "Values added in v3", twelve rows; acceptance 10 and 11. Acceptance 10 asks for the cases of T5 on
every path, because item 1 was a case that stopped at v1 and no longer stopped at v2. The declared scope names
the same four files.

**Left out, on purpose, at the last attempt** (the ledger's list of this module's limits): numbers handed in as
numpy's own types; a named choice that is neither of the two; a named pipe given as a direct-beam file; a link
that points at nothing; a record whose path ends in another name than its own; the hash compared with regard
to case; a file's error written as zero. Each needs new code in the module and none was a blocking item.

**Type domains** (what each changed path acts on):

- a copy and its record: not changed, changed; with the caller's word to use it, without; holding both the
  pixel and the angle, lacking one, holding one that is not finite; parsing, not parsing;
- a number of the rule: the file's pixel, the computed pixel, the file's error, the computed error; each
  finite, `nan`, `inf`, below zero where it is an error;
- a file without an error: the difference below, at and above three times the computed error; below, at and
  above one pixel; within the tolerance of a bound;
- an answer that stops or goes on after a change: its text, its details; each of the two hashes and the two
  times;
- a row of the leg: its copy read; its copy raising an error of the system (a directory that cannot be
  searched; a directory that is a file).

### v4 — 2026-12-08, dispatched, the attempt the maintainer allowed past the cap: rejected at the review gate on three items, none in the module

**The rejection** (`todo.md` at `d46e78b`; the gated commit `b2203bf`; the gate passed, the leg 45 identical;
137 mutations, 136 red and one equivalent; the module exact):

1. B10, section 5 row 11: the leg's new `except` takes a row's error whatever it carries, so a host's number
   never reaches the machinery and a host's fault ends as a failed row.
2. T5: the two times exchanged in the text of an answer stay green.
3. T5, acceptance 10: a copy that lacks the direct pixel under a hash that matches, and "gone" with the
   caller's word, are not built.

**The extension.** The cap of three was reached (`plans/liqref-direct-beam-file-escalate.md`). The maintainer,
2026-12-08: one attempt more, the narrow one; a fifth only if this one fails for a reason that is not
functional, such as lint or documentation.

**What changes in this text.** "What v4 asks"; "Behaviours made exact in v4", one row and the table of its
three kinds; "T5's table"; "Values added in v4", five rows; acceptance 12 to 14. The declared scope names the
same four files; v4 changes two of them.

**The standing rows the amended row acts with,** and what holds for each:

- section 5 row 11 ("in the gate, the machinery decides whose fault it is"): holds, for an error with a
  host's number;
- v3's row for B10 ("the leg prints nothing of an error's text"): holds; the leg's own answer gives the
  error's type, and the machinery's text for a host error gives the type and the number's name;
- v2's row "the hash comes first": not touched; the change is in what the leg does after `tell` has raised.

**Type domains** (what each changed path acts on):

- what a row's direct beam raises: a chain with a host's number; with a host's number under another number;
  with numbers and no host's; without a number;
- a copy against its record, for `tell`: gone, whole, lacking the direct pixel, not parsing; the record's hash
  none, equal, different; the caller's word given, not given; the record with a path, with a name;
- the text and the details of "changed" and of "used though changed": two hashes and two times, each with
  the words before it and under its key.
