# Plan: `liqref-readers-open-safely` — one place where the LIQREF package opens a file to read it, and both readers on it

**Campaign:** `liqref` · **Leaf:** `liqref-readers-open-safely` (K25; refs `triage/liqref-readers-open-safely-v2`, `feature/liqref-readers-open-safely`, `qa/liqref-readers-open-safely`) ·
**Status:** v2 dispatched 2026-12-09, attempt 2 of 3. v1 was built at `034c76f`: the gate passed, the security and the design review passed, and the review gate rejected it on one item in the tests, with three of the module's own asked beside it (`todo.md` at `64ca252`) ·
**Base:** K4's branch at `7ba3fe9` (K4's passing tip `7521053` with K2's merged branch in it), with K5's branch at `7e8e8bf` merged into it as this branch's first commit, by one regular merge; a merge of the two made without a working tree is clean (2026-12-09). Written against K4 at `7521053` and K5 at `7e8e8bf`; the reader, the module and their tests are the same blobs at the two tips. v2 continues the branch from `64ca252`, the first review's commit. This work item needs K4's reader, K5's module, K2's error type and K1's gate ·
**PR:** draft; stacked on K4's request with K5's merged in; only the human merges ·
**Requirement:** none of R1 to R17 by itself: it closes K4's item at the cap for every reader and the widest limit of K5's module, before a window hands either a file a person picked (the charter's edges K25 → K20, K25 → K15) · **Review domains:** security (block), test (block), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Two new files, and four existing ones in the places named.

1. `quicknxs/liqref/files.py` (new): the one place where the package opens a file to read it (B1 to B5).
2. `tests/liqref_files_test.py` (new): the pins of section 6 for that module.
3. `quicknxs/liqref/reduced_file.py` (K4's): `_header` opens through it and gets a bound on the file's size
   (B6). Nothing else of the reader changes.
4. `quicknxs/liqref/direct_beam.py` (K5's): `_bytes_of` reads through it (B7). Nothing else of the module
   changes.
5. `tests/liqref_reduced_file_test.py` (K4's): new tests for B6. The tests that are there are not changed.
6. `tests/liqref_direct_beam_test.py` (K5's): new tests for B7; and three tests that watch or replace the call
   that opens a file are changed in where they watch or replace it, and in nothing they assert (B7, D-5).

**Out.**

- Every other file. The gate's legs and its machinery are used as they are.
- What `tell` answers for a link that points at nothing, and for a file removed between its look and the read:
  K5's known limits, unchanged here.
- K14's read of the cadmium data: K14 has not passed. The library's own opening of a raw run: the library is
  not changed. Both are named in the campaign's ledger for a later work item (D-6).
- The other limits of K5's module (numbers of numpy's types, a named choice, the hash's case).
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

K4's reader looked at a path and then opened it by its name; a named pipe put there between the two made it
wait for ever. K4's fourth attempt mended that inside the reader: open without blocking, then decide on what
was opened. K5's module does not look at all before it reads: a named pipe given as a direct-beam file makes
it wait, and a link to a device is read until memory runs out (shown at K5's third review under a limit of
memory). The maintainer marked this work item on 2026-12-08: one way of opening a file for the LIQREF readers,
built and reviewed once, before a window hands a reader a file a person picked. The next reader to be written
(K15's, of an ORSO file) starts on it.

### What v2 asks

v1's build passes the gate. The security review found no wait, no escape and no descriptor left open for twelve
kinds of thing at the path, at the look and after it, through six ways in, and in about six million raced calls.
The design review found the scope exact and both readers' results byte for byte the base's. One item blocks,
in the tests (`todo.md` at `64ca252`):

1. **Section 7, M7 and M8: a reader that opens by itself, the safe way, stays green.** Each reader given its own
   exact copy of the opener passes every test. Then only the `git grep` of acceptance 4, run once, keeps the
   readers on the one place, which is what this work item is for.

Three things of the module are asked beside it, while it is open:

2. **The whole bound is asked for in one read,** and the handle makes room for all of it first: a file of ten
   bytes costs 64 MiB for a moment, and under a tight limit of memory raises `MemoryError`.
3. **An error at the close leaves as the system's own:** the close stands outside the handling. For K5's module
   that is a step back from its base, where the same error was K2's.
4. **The descriptor stays non-blocking for the read.** Where a filesystem honours that on a regular file, a
   read that has nothing yet gives no error, and both readers take it for the end of the file: a short read,
   and no error. v1's D-3 took this for a gain; it was inferred, and the review shows the loss.

v2 asks for these four, and for six points of the tests that the review lists. What else it lists is under
"Left as it is in v2".

## 2. Verified facts (2026-12-09; K4's branch at `7521053`, the same at `7ba3fe9` in every file cited; K5's at `7e8e8bf`)

| # | Fact | Where |
|---|---|---|
| V1 | **K4's reader opens one file, in one function.** `_header`: `os.stat` on the path, and a pipe, a socket or a device refused without being opened; `os.open` with `O_RDONLY`, `O_NONBLOCK` and `O_NOCTTY`; `os.fstat` on the descriptor, and a pipe or a device refused; the time of modification from that status; `open(descriptor, "rb", closefd=False)`; the descriptor closed in a `finally`. An `OSError` at any of these is K2's error with it as the cause | `quicknxs/liqref/reduced_file.py:93-131` |
| V2 | **K4's reader does not read a file whole,** and a test pins how much it reads: after the header, at most the bound of a line more. The test wraps `builtins.open` and counts the bytes the handle gives | `reduced_file.py:110-128`; `tests/liqref_reduced_file_test.py`, the test of the header and the name (the count at its end) |
| V3 | **K4's header has no bound on its whole size:** each line is bounded, and the search for data after it; a header of any number of lines is read to its end | `reduced_file.py:110-128`; K4's third review, an advisory |
| V4 | **K5's module reads a file in one function,** `_bytes_of`: `open(path, "rb")`, the whole content, the status from the open handle; an `OSError` or a `ValueError` is K2's error with it as the cause. `read_direct_beam` and `tell` both read through it. `tell` looks first with `os.lstat`, for its answer "gone" | `quicknxs/liqref/direct_beam.py:115-121, 175-180, 196-209` |
| V5 | **K5's module writes in one function,** `stage`, which creates each file exclusively. It is not a reader | `direct_beam.py:271-293` |
| V6 | **Three tests of K5 watch or replace `builtins.open` called with the file's path:** one counts the opens of the file, one lists what is opened, one puts an error into the open. Other tests of K5 count opens with an audit hook, which also sees `os.open` | `tests/liqref_direct_beam_test.py`: `test_the_object_is_what_the_library_reads`, `test_the_two_common_cases_go_on`, and the fourth version's test of the leg with a host's error |
| V7 | **What the system does** (seen on a development host, 2026-12-08 and 2026-12-09): a named pipe without a writer opens at once when opened without blocking; the open of a socket's path is refused by the system; a directory opens, and reading it or wrapping its descriptor raises the system's error and leaves the descriptor open; a device opens | the campaign's ledger, the Analyst's logbook |
| V8 | **The gate's machinery calls an error the host's by a number anywhere in its chain** | `gate/rows.py:132-165` |

## 3. Design — behaviours

"Values" are the values a guard's test takes; each one named is taken by a test.

| # | Behaviour | Values |
|---|---|---|
| B1 | **One module, no window.** `quicknxs/liqref/files.py`. Importing it imports neither Qt, nor `quicknxs.config`, nor Mantid, nor the library, nor pyplot, and creates no file | — |
| B2 | **The one place that opens: `open_regular(path, what)`.** It is K4's fourth attempt's way, lifted out of the reader and not written again. Used in a `with`, it gives the file open for reading in binary, and its status. **The look:** `os.stat` on the path; a named pipe, a socket or a device that stands there is refused and is not opened. **The open:** `os.open` for reading, without blocking and without taking a terminal. **The look at what was opened:** `os.fstat` on the descriptor; a named pipe or a device is refused, and nothing is read from it or written to it; a directory is refused by the system's own error when it is read, as K4's reader refuses one today; a regular file is given to the caller, through Python's `open` on the descriptor without giving the descriptor away, and the descriptor stays non-blocking. **The end:** the descriptor is closed when the `with` ends: after the block, after an error in the block, and after each refusal. `what` is the words the sentences use for the file. Each refusal is K2's error; an error of the system or of the interpreter for the path is its cause. A path that is neither text, nor bytes, nor a path object raises the interpreter's `TypeError` | a regular file: what is read through the handle is the file's bytes, and the status holds its size and its time of modification; at the look, a named pipe, a socket, a device, and a link to each: refused, and `os.open` is not called (the calls are counted, and the count is shown to see an open); after the look (a function stood in the place of `os.stat`, which answers for the regular file and then puts something else at the path): a named pipe without a writer (K2's error within the test's bound; the call runs in a thread, which the test frees by opening the pipe for writing if it must), a named pipe with a writer and bytes in it (refused, the bytes still in the pipe), a link to a device (refused), a directory (the system's error is the cause), a socket (the cause is the system's refusal of the open), nothing (the cause is a `FileNotFoundError`); a path with a NUL character, and one with a lone surrogate (K2's error, the interpreter's as its cause); `3` and `None` (`TypeError`); the number of the process's open descriptors is the same before and after: a block that ends, a block that raises, and each refusal above (the count is shown to see a descriptor) |
| B3 | **The whole content, to a bound: `read_regular(path, bound, what)`.** Through B2. A file whose size is over the bound is refused, and nothing of it is read. Otherwise one more byte than the bound is asked for, and a file that gives more than the bound is refused. It returns the content and the status | an empty file; a file of exactly the bound (returned); of one byte more (refused; no read is made: the reads are counted); a file that has the bound's size when its descriptor is looked at and is longer when it is read (the test appends from inside a function stood in the place of `os.fstat`): refused, and no more than the bound and one byte were asked for; a file of ten times the bound, in a child process whose memory the test limits below the file's size: refused |
| B4 | **A host's error keeps its number.** An error of the system at the look, at the open, at the look at the descriptor or at the read is the cause of K2's error, so the gate's machinery finds its number | an input/output error put into each of the four calls: K1's `rows.describe` of the error raised holds its number, for `open_regular` and for `read_regular`; a stale handle at the read; a file that is not there; a file that may not be read |
| B5 | **The module says what it does not claim:** it does not stop a link from being followed; a file may change after it is read; a read of a regular file that the system makes wait gives the system's error for "would block" (inferred, not shown) | — |
| B6 | **K4's reader on it.** `_header` opens through `open_regular(path, "the file")`; its own look, open, look at the descriptor and close are taken out. Its sentences and its causes are the ones it has today. Its loop gets two checks and no other change: a file whose size is over `FILE_BOUND`, 64 MiB, is refused before a line is read; and a file that gives more than `FILE_BOUND` bytes while its header is read is refused. K4's tests pass as they are; if one of them cannot, the work stops and the campaign's ledger says which and why | K4's test file, unchanged; with the bound set to a small number by the test: a file with a good header and a size over the bound (refused, and the handle gave no byte: counted as K4's test of the bounded search counts); a file with a good header at the look at its descriptor, into which lines of the header are written past the bound before the loop reaches its end (refused); a file of exactly the bound (opened as today) |
| B7 | **K5's module on it.** `_bytes_of` reads through `read_regular(path, FILE_BOUND, "the direct-beam file")`, with `FILE_BOUND` 64 MiB. `read_direct_beam` and `tell` are not changed otherwise: `tell` still looks first with `os.lstat` for its answer "gone". Three tests that watch or replace `builtins.open` called with the file's path (V6) watch or replace `os.open` instead, and assert what they assert today. If another test of K5 cannot pass as it is, the work stops and the campaign's ledger says which and why | through `read_direct_beam`, through `tell` with a record that holds a path, and through `tell` with a record that holds a name, each: a named pipe at the path (K2's error within the test's bound; the module at `7e8e8bf` does not return), a link to a device (refused; the module at `7e8e8bf` reads without end), a socket, a named pipe put there after the look, a file over the bound (the bound set small by the test), an input/output error at the read (its number in the chain); the three tests of V6 pass with their watch on `os.open`; every other test of K5 passes as it is |
| B8 | **The reference is unchanged through both readers.** No leg is added: K4's leg and K5's leg read their copies through the two readers | G1 |

### Behaviours made exact in v2

| Row | What it says now |
|---|---|
| B6, B7 (section 7, M7 and M8) | **Each reader is held to the one place by a test.** `open_regular` and `read_regular` are looked up on the module when they are called. A test of each reader stands a recording function in their place, which calls the real one, and asserts: `_header` calls `open_regular` once, with the path and "the file"; `_bytes_of` calls `read_regular` once, with the path, the module's `FILE_BOUND` and "the direct-beam file", through each of `read_direct_beam`, `tell` by a path and `tell` by a name |
| B2 (the look at what was opened) | **Once the descriptor is seen to be a regular file it is set back to blocking,** before anything is read. v1's "the descriptor stays non-blocking" and its D-3 are taken back: the open is made without blocking so that a pipe cannot hold it; the reads of a regular file are ordinary reads |
| B2 (the end), B4 | **The close is inside the handling.** An error of the system when the descriptor is closed is K2's error with it as the cause, like an error at the look, at the open, at the look at the descriptor and at the read |
| B3 | **The whole content is read in pieces of at most 1 MiB,** and the reading stops as soon as more than the bound is held: the file is then refused. v1's "one more byte than the bound is asked for" is taken back. What a read costs in memory follows the file's size and not the bound |
| B5 | **Said, and not claimed otherwise:** a regular file that another process holds under a write lease is refused at once, with the system's error as the cause, where a plain open would wait for the lease to be given up (seen by the review). v1's sentence on a read that gives "would block" is taken out |

The standing sentences these act with, and what holds for each:

- B2, "The open: `os.open` for reading, without blocking and without taking a terminal": holds.
- B2, "a named pipe or a device is refused, and nothing is read from it or written to it": holds; the
  descriptor is set to blocking only after it is seen to be a regular file.
- B3, "A file whose size is over the bound is refused, and nothing of it is read": holds.
- B3's value "no more than the bound and one byte were asked for": becomes "no piece asked for is larger than
  1 MiB, and no piece is asked for once more than the bound is held".
- B6, "K4's tests pass as they are", and acceptance 3: hold. The new tests are added.
- B7, the three tests whose watch moved in v1: not changed again.

### Left as it is in v2 (the review's advisories that are not taken)

They go into the pull request's text.

- A device or a pipe put at the path after the look is opened, and then refused unread; opening some devices
  has effects. Opening by another way that never opens one is a larger change.
- `open_regular` gives an error of the system that is raised inside the caller's block as "could not be read".
  Both readers read inside that block, so for them the sentence is true; a third reader should know it.
- Two wordings of the descriptions, which v2 corrects as it goes: what "asked for" means (of the handle), and
  that a socket put at the path after the look is never opened while a regular file put there is read.

### Values added in v2 (each belongs to the row named, and is taken by the test named)

| Row | Value | Test | The wrong build it tells apart |
|---|---|---|---|
| B6 | the recording function in the place of `files.open_regular`: after `open_reduced_file` on a good file it holds one call, with the file's path and "the file" | T7 | the reader with its own copy of the opener (the review's build: K4's tests and T7 passed) |
| B7 | the recording function in the place of `files.read_regular`: after `read_direct_beam`, after `tell` with a record that holds a path, and after `tell` with a record that holds a name, it holds one call each, with the file's path, `FILE_BOUND` and "the direct-beam file" | T8 | the module with its own copies of the two functions (the review's build: the module's tests passed) |
| B6, B7 | the bound of each reader is 64 MiB: the number the recording function is handed by K5's module; and for K4's reader, with its bound as it is, a file with a good header that is made 64 MiB long is opened and one made a byte longer is refused (files with a hole, so that nothing of that size is written) | T7, T8 | another number as the bound |
| B6 | with the bound set small by the test: a header that gives exactly the bound in bytes is read; one byte more is refused | T7 | the running count held against the bound one byte early |
| B6 | T7's value for a file over the bound asserts first that its counting handle was made at all (the count would be zero for a handle that was never asked) | T7 | — (the test's own footing) |
| B2 | a status that says "block device" given for the path by a function stood in the place of `os.stat`: refused at the look, `os.open` not called | T2 | the block device left out of the look |
| B2 | after the look at the descriptor has seen a regular file, the descriptor is blocking (`os.get_blocking` inside the `with`); for a pipe put there after the look it is never set so | T3 | the descriptor left non-blocking for the read |
| B2, B4 | an input/output error put into the closing of the descriptor: K2's error with it as the cause, through `open_regular`, `read_regular`, `open_reduced_file` and `read_direct_beam` | T5 | the close outside the handling (this branch at `034c76f`: the system's error as it is) |
| B3 | a file of ten bytes read in a child process whose memory the test limits to less than the bound: its content, and no error | T4 | the whole bound asked for in one read (this branch at `034c76f`: `MemoryError`) |
| B3 | the sizes of the pieces asked for are counted: none is larger than 1 MiB; for a file that grew past the bound, none is asked for once more than the bound is held | T4 | one read of the bound and a byte |

Two points for the tests' own footing, with no value of their own: the tests that bind a socket bind it by a
short relative name from inside the directory, so that a long temporary path does not fail them; and T3's pipe
with a writer fails its assertion, and does not raise, when the bytes are gone.

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/liqref/files.py` (new) | `open_regular`, `read_regular` (B1 to B5) |
| `tests/liqref_files_test.py` (new) | section 6, T1 to T6 |
| `quicknxs/liqref/reduced_file.py` (K4's) | `_header`: the opening through `open_regular`; `FILE_BOUND` and its two checks; the description (B6) |
| `quicknxs/liqref/direct_beam.py` (K5's) | `_bytes_of` through `read_regular`; `FILE_BOUND`; the description (B7) |
| `tests/liqref_reduced_file_test.py` (K4's) | T7, added |
| `tests/liqref_direct_beam_test.py` (K5's) | T8, added; three tests' watch moved (B7) |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a regular file | common | read as today; the 45 rows as they are | B2, B3, B6, B7; G1 |
| 2 | a named pipe, a socket or a device at the path | edge | refused at once, not opened | B2; T2; T7's standing values; T8 |
| 3 | the same put there between the look and the open | pathological | refused; not read; no wait | B2; T3; T8 |
| 4 | a directory at the path, at the look or after it | edge | refused by the system's own error as the cause | B2; T3 |
| 5 | a file larger than the bound | edge | refused without being read whole | B3, B6, B7; T4, T7, T8 |
| 6 | a file that grows while it is read | pathological | refused once it has given more than the bound | B3, B6; T4, T7 |
| 7 | the mount fails at the look, the open or the read | common on the analysis cluster | K2's error with the system's error as its cause; the gate's machinery finds the number | B4; T5; T8 |
| 8 | a descriptor left open after a refusal | pathological | none is left | B2; T6 |
| 9 | a test of K5 that watched `builtins.open` no longer sees the open | certain, by this change | the three tests watch `os.open`; what they assert stays | B7; D-5 |
| 10 | LIQREF cannot be made to work without changing MAGREF | not expected here: no file of MAGREF's path is touched | — | Declared scope |

## 6. Red-Green seed

Every number and every name in the tests is made up.

| Test | Pins |
|---|---|
| T1 `test_import_is_clean` | B1 |
| T2 `test_what_stands_at_the_path_at_the_look` | B2: the regular file, and the refusals at the look, with `os.open` not called |
| T3 `test_what_is_put_at_the_path_after_the_look` | B2: each value after the look; the paths the interpreter cannot take; the two of `TypeError` |
| T4 `test_the_whole_content_to_a_bound` | B3: each value |
| T5 `test_a_hosts_error_keeps_its_number` | B4: each value |
| T6 `test_no_descriptor_is_left_open` | B2: the count, for each way out |
| T7 `test_v5_the_reader_opens_through_the_one_place_and_has_a_bound` (K4's file) | B6: each new value |
| T8 `test_v5_the_module_reads_through_the_one_place` (K5's file) | B7: each new value, through each of the three ways in |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** the gate passes: K4's leg and K5's leg 45 identical each, as on the base.
- **G2** a note in the campaign's ledger, not in the subject: the size of the largest file each reader reads on
  the 45 rows, against its bound.

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M1 | B1 | T1 | the library imported when the module is | T1 |
| M2 | B2 | T2 | the look dropped (a pipe at the path is opened); a socket not refused at the look; a link's own kind looked at and not what it points to | T2, each |
| M3 | B2 | T3 | the path opened by its name with Python's `open` after the look (the call does not return); the look at the descriptor dropped (the pipe's bytes are read); a directory read as an empty file; the cause dropped | T3, each |
| M4 | B3 | T4 | the size not looked at (a file over the bound is read); the read not bounded (a file that grew is read whole); the bound taken one byte low | T4, each |
| M5 | B4 | T5 | the system's error raised as it is; the cause dropped at the read | T5, each |
| M6 | B2 | T6 | the descriptor not closed after a refusal at the look at the descriptor; not closed when the block raises | T6, each |
| M7 | B6 | T7, K4's tests | the reader opening by itself again; the size's check dropped; the running count dropped | T7 or a test of K4's, each |
| M8 | B7 | T8, K5's tests | `_bytes_of` opening by itself again; the bound not passed; `tell`'s first look dropped (a file that is gone is no longer "gone") | T8 or a test of K5's, each |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, each
   leg with its wall time; G1 and G2 are written with the verdict.
2. What this branch adds beyond its base is the two new files and changes in the four named, and no other:
   `git diff --stat <the first commit of this branch, the merge of K5's branch>..HEAD`.
3. `git diff` of `tests/liqref_reduced_file_test.py` against the base adds lines and takes none away. In
   `tests/liqref_direct_beam_test.py` the lines taken away are in the three tests of V6, and each is a line
   that names `builtins.open` or the function put in its place. (Amended at the build, 2026-12-09: and the
   file's import of `builtins`, which the change leaves unused and the lint refuses. The Developer said so at
   delivery; this criterion had not foreseen it.)
4. In `quicknxs/liqref/reduced_file.py` and `quicknxs/liqref/direct_beam.py`, `os.open` and Python's `open`
   for reading are called nowhere: `git grep` shows the two calls in `quicknxs/liqref/files.py` only (K5's
   `stage`, which writes, keeps its own).
5. The suite passes with warnings as errors and lists no fewer tests than its base plus the new ones; ruff is
   clean on the changed files with the repository's configuration.
6. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame, where
   each value of section 3 is taken, and every change without a row.
7. K1's leg for the reference passes on this branch: nothing of the reference is in what any commit adds, in
   the names of its paths, in the commit messages, the branch name or the pull request's text.
8. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
9. The pull request names what is not on the one place (D-6), and the limits of K5's module that stay.
10. No `todo.md` is in the tree at the tag.
11. **(v2)** The builds named in the last column of "Values added in v2" each leave the suite red; the commit
    body says which test. The review's build for M7 and M8, each reader with its own copy of the opener, is one
    of them, and its result is in the commit body.
12. **(v2)** What v2 changes is in `quicknxs/liqref/files.py`, in the three test files, and in the two readers'
    descriptions where they say what v2 changes: `git diff --stat 034c76f..HEAD`. In
    `tests/liqref_reduced_file_test.py` lines are added and none taken away, against `034c76f` too.
13. **(v2)** The pull request names what is left as it is, and that a file under another holder's write lease
    is refused at once.

## 9. Learnings relied on

From K4's cap: a behaviour is written with the way that keeps it true; this plan gives the way step by step,
and it is the way K4's fourth build has, which the review ran against a racer several hundred thousand times. From K5's cap: a
changed clause is written beside the standing ones it acts with. Here they are K4's sentences for each
refusal (kept, through `what`), K4's test of how much the reader reads (V2: kept, which is why the reader is
not made to read the file whole, D-1), and three tests of K5 (V6: their watch moves, D-5). From K1's
learnings: each test that builds a state shows first that it built it (the counts of T2, T4 and T6; the pipe
that stands at the path after T3's swap). A grid is a table: T8 runs each value through each of the three
ways into K5's module.

## 10. Decisions

- **D-1 — one place that opens, and a whole read built on it.** The charter's row says "one function turns a
  path into bytes". K4's reader does not read a file whole, and a test of K4 pins how much it reads (V2).
  Making the reader read whole would change that behaviour and that test. So the one place is the function
  that opens (`open_regular`); `read_regular` is the whole read to a bound, built on it. K4's reader uses the
  first, K5's module the second. `os.open` is called in one place.
- **D-2 — lifted, not written again.** The steps are K4's fourth build's, with its sentences; the words for
  the file come in as `what`, so that each reader's sentences stay its own.
- **D-3 — the descriptor stays non-blocking.** For a regular file on a disk this changes nothing. For a file
  that the system types as regular and on which a read can wait, the read then gives the system's error and
  does not wait (inferred, not shown).
- **D-4 — the bound is 64 MiB for each reader.** G2 measures how far the reference's files are below it.
- **D-5 — three tests of K5 change where they watch, and nothing they assert.** They watch `builtins.open`
  called with the file's path, and after this change the path is opened by `os.open`.
- **D-6 — two readers are not on it yet.** K14's module reads the cadmium data by itself, and K14 has not
  passed. The library opens the raw runs by itself, and the library is not changed. Both are in the
  campaign's ledger for a later work item.
- **D-7 — one error type,** K2's, with the system's or the interpreter's error as its cause.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| one module, clean import | B1 | T1 | M1 |
| what stands at the path at the look is refused and not opened | B2 | T2 | M2 |
| what is put there after the look is refused and not read; no wait | B2 | T3 | M3 |
| the whole content, to a bound | B3 | T4 | M4 |
| a host's error keeps its number | B4 | T5 | M5 |
| no descriptor is left open | B2 | T6 | M6 |
| K4's reader on the one place, with a bound | B6 | T7; K4's tests unchanged | M7 |
| K5's module on the one place | B7 | T8; K5's tests, three with their watch moved | M8 |
| the reference unchanged through both readers | B8 | G1 | — |

## Revision history

- **Amended at the build (2026-12-09, A-88).** Acceptance 3: the import that the three tests' change leaves
  unused is taken away too. No behaviour is changed.
- **v1 — 2026-12-09 (A-80), staged; sealed and dispatched the same day (A-84), attempt 1 of 3.** Written against
  K4's reader at `7521053` (its fourth build, passed) and K5's module at `7e8e8bf` (passed, with the merged base
  in it). Sealed against K4's branch at `7ba3fe9`, which holds the merged base: the reader and its tests are
  the same blobs there, and K5's branch merges into it without a conflict.

### v2 — 2026-12-09, dispatched, attempt 2 of 3: rejected at the review gate on one item in the tests

**The rejection** (`todo.md` at `64ca252`; the gated commit `034c76f`; the gate passed, the four ground-truth
legs 45 identical each; the security review and the design review passed; 66 mutations of the test review, each
named value red):

1. Section 7, M7 and M8: "the reader opening by itself again" stays green when the reader opens by itself the
   safe way, with its own copy of the opener. No test holds a reader to the one place.

Asked beside it, of the module: the whole bound asked for in one read; the close outside the handling; the
descriptor left non-blocking for the read of a regular file.

**What changes in this text.** "What v2 asks"; "Behaviours made exact in v2", five rows, and the standing
sentences they act with; "Left as it is in v2"; "Values added in v2", ten rows; acceptance 11 to 13. D-3 is
taken back. The declared scope names the same six files.

**Where v1's text fell short.** M7 and M8 named a wrong build in words that fit two builds, and the tests took
the plainer one. D-3 kept the descriptor non-blocking on an inference that was not shown, against the way K4's
review had first given (open without blocking, then set it back).

**Type domains** (what each changed path acts on):

- who opens: the one place; a reader's own copy of it;
- the descriptor of a regular file: non-blocking at the open, blocking for the read;
- the close: ending, raising an error of the system;
- a whole read: a file far below the bound under a limit of memory below the bound; a file at the bound, a
  byte over it, grown past it while read; the size of each piece asked for;
- the bound of each reader: its number; a header of exactly the bound and of a byte more;
- what the look is told the path is: a block device.
