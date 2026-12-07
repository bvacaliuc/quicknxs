# todo — `liqref-direct-beam-file` (K5) v1 rejected at the review gate (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-direct-beam-file`), not a plan revision. Gated commit: `e05560e`
(`qa/liqref-direct-beam-file`), attempt 1 of 3. The work order: the plan at `triage/liqref-direct-beam-file`. Every
blocking item cites the clause it fails; everything else is advisory. Every token below is made up; nothing of the
reference.

**Four items are in the module (behaviour); eight are in the tests.** The leg, the staging and the reading of a well
formed file hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 646 s; suite 362 passed (346.2 s);
  ground-truth 45 identical (31.6 s); ground-truth-program 45 identical (28.3 s); **ground-truth-staged-beams 45
  identical (67.3 s)**; reference-leak 0 findings (165.3 s); the tree unchanged.
- **G1:** every row's outcome in the new leg is the library-direct leg's in the same run (45 identical in each).
- **G2:** with a scratch copy of the cache's direct-beam copies: unchanged → PASS, 45 identical (the setup is
  sound); one digit of a row of one copy changed to another digit → FAIL, the one row that uses it alone, "a direct
  beam's case is not verified". With M9 (the leg passing over the case and only reducing) the same change → PASS, 45
  identical: that digit does not move the reduced numbers, so only the case catches the changed copy — G2 catches M9.
- **B2 and B8 hold numerically** (numerical review): for files written the maker's way and hand-written edge files
  (extra spaces, scientific notation, integer header values, trailing blank lines, no final newline, CRLF, `=` in a
  value, duplicate keys, a comment among the rows, nan/inf in the rows) the arrays are bit-identical to
  `load_db_file`'s, the header dicts equal, the numbers parsed as the library parses them, the hash of the bytes
  parsed; a file changed after it was read is staged with the bytes read, and the library reads the staging directory
  as it read the file. The leg compares what B10 says, at K2's precision.
- The diff is the four declared files; it holds K2's `76c8af1`; the lock is K2's; the leg is ordered 28 and runs in
  K1's rows machinery; `FACTOR` and `FLOOR` are named and marked proposed; the cases are a closed list; the file is
  opened once; nothing lists a directory. The leg's token check: 0 unknown. CI on `e05560e`: `test` success,
  `codecov/project` and `codecov/patch` success (`lint`: the base's two lines of `quicknxs/qreduce.py`, which K22
  mends); `pixi run ruff check quicknxs/` (CI's lint): the same two lines.
- Mutations: the Integrator's 118 (K2's rows, which still apply, and W-rows for M1 to M8 and the values beside
  them): all red. The test review re-ran every listed mutation of M1 to M8: each red. The survivors below are
  other forms of those values.

## Blocking — the module (each against a clause of the plan)

### 1. B5 (3) and B10 — the hash is compared after the file is parsed, so a copy changed in its rows is never "changed"

`tell` reads and parses the file (`direct_beam.py:167`) before it compares the hash (`:176`). A copy whose change makes
a row unreadable raises the parser's error instead of answering case (3) ("stops, with the file, both hashes and both
times"); in the leg, that error's text reaches the failure, which B10 says never names a file's name or a value. The
design review, on made-up copies through `rows.leg`:

```
manifest row 1: LiqrefError: the direct-beam file DB_madeup_A.txt does not hold three columns (it holds 5)
manifest row 2: ValueError: could not convert string 'x.<n>e+01' to float64 at row 0, column 2.
manifest row 3: a direct beam's case is not verified        # a header change: as B10 says
```

On the facility (G2's scratch cache, the same character changed to a letter instead of a digit), the leg's
row fails as an error and not as "not verified": `manifest row 2: ValueError: could not convert string 'x.<n>e+00' to
float64 at row 0, column 1.` (K1's machinery left out the digits; a value's form is still printed).

**Fix.** When the record holds a hash, hash the bytes read and compare before parsing; a difference is case (3)
whatever the rows hold. **The guard:** T5 with a recorded hash and a copy changed so that it no longer parses (a letter
in a row; a fourth column): case (3) with both hashes; and the leg's text for such a row (B10).

### 2. D-6 "one error type, K2's" (and the module's description "Every refusal is K2's `LiqrefError`") — five inputs escape as other types

Reproduced by the Integrator and the design and numerical reviews, on made-up files:

```
a non-UTF-8 byte in a header          -> UnicodeDecodeError   (direct_beam.py:119)
a row holding text                    -> ValueError           (:130, numpy.loadtxt)
ragged rows (B2 "another number of columns (refused)") -> ValueError (:130)
stage into a directory of mode 500    -> PermissionError      (:216)
a NUL character in a record's name    -> ValueError           (:154)
```

**Fix.** Refuse each as `LiqrefError` with the system's or the parser's error as its cause (the decoding and the
parsing inside one `try`; `stage`'s writes and `tell`'s look inside one). **The guard:** a value of T2 for each of the
first three, of T7 for the fourth, of T4 for the fifth.

### 3. B5 "a record with only a name is looked for in the one directory given, and nowhere else" (§5 row 8) — a name with a directory in it escapes the directory

`path = record.path or os.path.join(directory, record.name)` (`:152`): a record named `../beams/DB_madeup_A.txt`, or an
absolute name, is looked for outside the directory given — the design review got `not verified` with an origin outside
it. `stage` then writes the base name, so the name the reduction looks up no longer names the staged copy (B8).

**Fix.** Refuse a record name that is not its own base name (as K4's reader refuses such a direct-beam name). **The
guard:** T4 with `../x`, `a/b` and an absolute name: refused, nothing looked at outside the directory.

### 4. B7 "the difference below, **at** and above three times the larger error … **at** one pixel" — the boundaries are compared exactly in binary floats and give the opposite answer for two-decimal values

```
file 142.25 ± 0.30, computed 143.15 ± 0.10: 143.15 - 142.25 = 0.9000000000000057 > 3 * 0.3 = 0.8999999999999999
    -> disagree      (B7: "more than three times" -- at exactly 3 sigma they agree)
file 127.01, no error, computed 128.01: 128.01 - 127.01 = 0.9999999999999858
    -> agree         (B7: "at least one pixel" -- at exactly one pixel they disagree)
```

The maker writes the pixel and its error to two decimals; on that grid the numerical review counts 274646 of 571600
exactly-3σ pairs and 96 of 40000 exactly-one-pixel pairs answered wrongly. T6 passes because its "at" values are exact
in binary.

**Fix.** Compare at the precision the file carries (round the difference and the bound to the file's decimals, or a
stated tolerance), and add to T6 "at" values that are not exact in binary (the two above).

## Blocking — the tests (each a value of section 3 or a pin of section 6 that no test takes; each mutant alone leaves the 8 tests green)

5. **T2 / B2 "the file is read once"** — a second read for the hash through `io.open` or `pathlib`, or the rows parsed
   by `numpy.loadtxt(path)`, is not seen: T2 counts `builtins.open` only. Count with an audit hook (`open` events) in
   a child process.
6. **B2 "the header … without the two errors"** — an absent `tthd_err` read as `0.0` passes: T2 asserts only
   `db_pixel_err is None`. Assert both.
7. **B3 "its time of modification"** — `st_ctime` for `st_mtime` passes: the fixture is written just before it is
   read. `os.utime` it to a made-up past time.
8. **B5 "nowhere else", case (4)** — when a name-only record is gone, listing the parent's subdirectories and using a
   file of that name found there passes (a missing file quietly replaced, going on as "not verified"): T4 counts the
   calls only when the file is found, and T5's missing name exists nowhere. Put a file of that name in a sibling
   directory and count the calls in case (4) too.
9. **T5 "each stop holds what the table says it shows"** — case (3) without the file's time; the file's time printed
   as "the recorded time"; B6's answer without the recorded hash: each passes. Assert each field by value, with a
   recorded time different from the file's.
10. **B7, the one-pixel floor "when the file carries no error"** — the floor applied to every file passes: T6's file
    error is 0.5, so three times it already exceeds a pixel. With errors 0.1 and 0.1, a 0.5-pixel difference must
    disagree. Add that value (and, as A5 below, cases where the computed error is not 0.0).
11. **T7 "a directory … lists as it did before, after reading, telling apart, staging and a reduction"** — T7 never
    calls `tell`; `tell` writing `<file>.told` beside the file passes. Call `tell` in T7's sequence.
12. **B8 "a directory that holds a file of that name already (refused: nothing is overwritten)"** — overwriting and
    then refusing passes: the file already there holds the same bytes. Put different bytes there and assert them
    unchanged.

## Advisory (no change asked)

- A value that is not a number is refused and named only for `db_pixel` in the tests; only four columns are tried
  (`shape[1] > 3` passes, and a two-column file then raises `IndexError`).
- `compare_pixel` raises `TypeError` for a file without `db_pixel`; a choice other than the two is recorded but not
  checked against a closed list; `nan` is accepted as a number and `max(nan, x)` is `nan`, so a file error of `nan`
  never disagrees; negative errors are used as given; the maker writes `db_pixel_err = 0.0` when the error rounds
  below 0.005, and such a file counts as carrying an error, so the floor does not apply (a question for D-4).
- The cases where the file has no error always hand in a computed error of `0.0`; the floor alone and both rules
  together cannot be told apart.
- `tell_sequence` uses `zip`: runs and names of different lengths are cut short without a word; when one shared name
  stops, naming only the first of its runs passes.
- `os.makedirs` in `stage` creates missing parents; `lstat` makes a dangling link raise instead of "gone"; a FIFO
  named as a direct-beam file hangs `tell`.
- `str.splitlines` splits where the library's line reading does not (CR-only files; `\x0b`, `\x0c`, `\x85` in a
  header line); a one-row file gives shape `(1,)` where the library gives 0-d arrays.
- `beam_truth.py` repeats `program_truth`'s recipe and comparison code and leaves out `OWNED`, which also drops
  `RBnum` and `experiment_id`, so the adapter's agreement check is skipped (the configuration reduced is the same).
- Dropping `abspath` passes (every fixture passes an absolute path).
- Already in the base: `tests/__init__.py` imports every test module at collection, which looks up facility paths and
  writes `~/.quicknxs`; the eight new tests reach no facility path (strace).
