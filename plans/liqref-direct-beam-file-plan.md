# Plan: `liqref-direct-beam-file` — a direct beam is an object read from a spectrum file, it knows where it came from, and each way it can fail is noticed

**Campaign:** `liqref` · **Leaf:** `liqref-direct-beam-file` (K5; refs `triage/liqref-direct-beam-file`, `feature/liqref-direct-beam-file`, `qa/liqref-direct-beam-file`) ·
**Status:** dispatched 2026-12-07 as v1, attempt 1 of 3. Written against K2's branch at `6e5ca80` and sealed to the tip K2 passed with, `76c8af1`: every file this text cites is the same at both ·
**Base:** K2's branch at its passing tip `76c8af1`, which holds K1's passing tip `c4b04b3`: the feature branch is cut from that commit. This work item needs K2's adapter and K1's gate. The base is `feature/liqref` once K1 and K2 are merged ·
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

## Revision history

- **v1 — 2026-12-06 (A-32), dispatched 2026-12-07 (A-51), attempt 1 of 3.** Written against K2's branch at `6e5ca80`, which was built
  and not yet passed; the library's copy at `bb0b41e`; and the reference's design for the direct beam with the
  maintainer's decisions in it (V6, V7). Sealed when K2 passed, at `76c8af1`: between the two commits nothing changed in `quicknxs/`, in the rows
  machinery, in the two truth modules, in the runner or in K2's own files. (This line and the heading of
  section 2 were corrected on 2026-12-07, A-53: the sealing of A-51 had meant to change them and did not. No
  clause changed.)
