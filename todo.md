# todo — `liqref-recipe-from-reduced-file` (K4) v1 rejected at the review gate (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-recipe-from-reduced-file`), not a plan revision. Gated commit: `22cbf6c`
(`qa/liqref-recipe-from-reduced-file`), attempt 1 of 3. The work order: the plan at
`triage/liqref-recipe-from-reduced-file`. Every blocking item cites the clause it fails; everything else is advisory.
Every token below is made up; nothing of the reference.

**One item is in the reader (a one-line fix and a test value); seven are in the tests.** The leg and the facility
checks hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 599 s; suite 366 passed (347.0 s);
  ground-truth 45 identical (30.6 s); ground-truth-program 45 identical (25.2 s); **ground-truth-from-file 45
  identical (24.9 s)**; reference-leak 0 findings (168.7 s); the tree unchanged.
- **G1:** every row's outcome in the new leg is the library-direct leg's in the same run (45 identical in each).
- **G2:** in a scratch copy of the reference with one row pointed at a scratch copy of its stored file's directory:
  unchanged → PASS, 45 identical (the setup is sound); the last per-angle file taken away → FAIL, that row alone,
  "differs from the recipe in its runs"; one numeric setting of the header changed → FAIL, that row alone, "differs
  from the recipe in its settings". With M11 (the leg comparing the runs only) the same change fails as a numbers
  mismatch on that row and no longer names the settings: G2 catches M11.
- **G3:** the one row whose recipe records completions is reported with the same completions; on all 45 rows the
  reader's completions equal the recipe's.
- The diff is the four declared files; it holds K2's `76c8af1`; the lock is K2's. The leg's token check: 0 unknown;
  the security review's scan of what the branch adds: 0 in every class. CI on `22cbf6c`: `test` success,
  `codecov/project` and `codecov/patch` success (`lint`: the base's two lines of `quicknxs/qreduce.py`, which K22
  mends). The reader imports cleanly (T2 and an audit hook: one `open`, the file; one `listdir`, its directory; the
  header's directories never opened or listed; JSON only). The legs are ordered 10/20/25/27/40.
- Mutations: the Integrator's 120 (K2's rows, which still apply, and S-rows for M1 to M10): 119 red, one survivor
  (item 8). The test review ran about 70 variants of M1 to M10: red except items 2 to 7. `pixi run ruff check
  quicknxs/` (CI's lint): the base's two lines only.

## Blocking (each against a clause of the plan)

### 1. B9 "every refusal is K2's `LiqrefError`" (and B2 "refused with a sentence") — a deeply nested `# Config:` object escapes as `RecursionError`

A header line inside the reader's bound (`LINE_BOUND`, 1 MiB) holding valid JSON nested deeper than the parser can
go raises `RecursionError` out of `open_reduced_file`. A caller that catches `LiqrefError` (the window, K11) crashes.
Found by the design and the security reviews, reproduced by the Integrator:

```
# made-up REFL_11_combined.dat: '# Config: {"a": ' + '['*N + ']'*N + '}' and one data line
N = 2000:    LiqrefError: no per-angle file is beside it, and its header's RBnum is absent
N = 200000:  RecursionError (not LiqrefError) -- the header line is 400018 bytes, inside the bound
```

**Fix (reader).** `reduced_file.py:105`: catch `RecursionError` with `ValueError` and refuse as "does not hold
JSON" (or a sentence of its own). **The guard:** a value of T3 — a `# Config:` object nested past the parser's
depth, inside the bound — refused as `LiqrefError`.

### 2. B4 "No directory is taken from the header" (T5: every value of B4's row; M4 "the header's directory used") — the direct-beam directory from the header is not seen

`direct_beam_directory = config.get("_DBpath_override") or direct_beam_directory` leaves all 12 tests green: no test
checks `recipe.direct_beam_directory` against a header whose `_DBpath_override` names another, non-empty directory.
The recipe would then point at a path the file names, not the caller's verified copies.

**Fix (tests).** In T5, a header with each of the four directory settings set to another made-up directory; assert
the recipe's two directories are the caller's.

### 3. B10 "a header whose directories point at another directory (not listed)" (T10; M9 "the header's directory listed") — every fixture sets `_Spath_override` to the file's own directory

Listing `_Spath_override` (or `_BINpath_override`) for the per-angle files instead of the file's own directory leaves
all tests green, because the writer's fixtures set `_Spath_override` to that same directory and T10 points only the raw
and direct-beam directories elsewhere. Made-up probe: a file whose own per-angle runs are `[86461, 86462, 86463]`, with
`_Spath_override` naming a directory holding `[86471, 86472, 86473]`: the mutant returns the latter — a wrong recipe.

**Fix (tests).** In T10, point `_Spath_override` and `_BINpath_override` at another directory holding per-angle files
of the same sequence and suffix; assert the runs are the file's own directory's and that the other is not listed.

### 4. B2 / B10 "a suffix that holds characters a pattern would read (`.`, `+`, `(`)" (T3, T10; M2 "the suffix used as a pattern") — only `.` is taken

A mutant that escapes `.` alone leaves every test green: T3 cannot see whether the per-angle files matched, because
falling back to the header's runs gives the same runs; T10 tests `.` only. With a suffix `_a+b` the per-angle files are
not matched, and the header's runs are taken (wrong when they differ; a false refusal when the header's list is short).

**Fix (tests).** For each of `.`, `+`, `(`: per-angle files whose runs differ from the header's `RBnum`, so that the
outcome shows which were taken; assert the per-angle files' runs (and the note "runs from the per-angle files").

### 5. T1 "the recipe holds the three runs in the order of the positions" (B3) — the fixture's runs rise with position

`runs = sorted(...)` (by run number) leaves every test green, because the made-up runs ascend with their positions.
With positions 1, 2, 3 holding runs `[86463, 86461, 86462]`, the mutant gives `[86461, 86462, 86463]`: each run paired
with another angle's settings.

**Fix (tests).** In T1 (or T4), runs that do not ascend with position.

### 6. T7 "no direct-beam file is opened (the opening calls are counted)" (B6; M6 "a direct-beam file opened") — only `builtins.open` is counted

Opening a direct-beam file by `os.open`, `io.open`, `pathlib.Path.read_bytes` or `numpy.loadtxt` leaves T7 green:
the test replaces `builtins.open` only.

**Fix (tests).** Count with an audit hook (`sys.addaudithook`, event `open`) in a child process, or make the made-up
direct-beam files unreadable (mode 000, given back after) so that any opening fails.

### 7. T8 "the writer's note gives the file's time of modification" (B7) — the test compares a date on a file just written

Using the clock instead of the file's `st_mtime` leaves T8 green: the file was written seconds before and the test
compares the date only.

**Fix (tests).** `os.utime` the made-up file to a fixed past time; assert the note's time is that time.

### 8. T3 "every value of B2's row": "a name of another form" (M2 "the name's form not checked") — a name with text after `.dat` is not taken

With the name's pattern not anchored at its end (`\Z` dropped from `_NAME`), T3 stays green (the Integrator's battery,
row S2a: `1 passed`): a name such as `REFL_7_combined.dat.orig` or an editor's `REFL_7_combined.dat~` would be opened
as a file of the new workflow, with an empty suffix.

**Fix (tests).** In T3, names that hold the form and then more after `.dat` (`.dat.orig`, `.dat~`), refused.

## Advisory (no change asked)

- `gate/file_truth.py` does not re-check each cached direct-beam copy against its recorded hash before the row, as
  K1's and K2's legs do; a stale copy shows here as a failure or a numbers mismatch, not as "cannot". Its description
  says "verified copies". B11 as worded is not violated; G1 holds.
- `file_truth.completions` reads the counts back out of the reader's sentence (`had N entries for M runs`); no test off
  the facility ties that sentence to the pattern. Assert the sentence's form in T6.
- `file_truth.py` repeats `program_truth.py`'s writing and comparison of a row; the scope required it. Extract later.
- The kinds of note are repeated as string literals; `Note("made-up kind", …)` constructs without complaint. T8's
  oracle is `reader.KINDS` itself, so an added tenth kind passes; pin the nine names as literals.
- The refusal for an experiment that is not text says "the caller gives none … is empty"; `_header`'s description names
  three values and the function returns two.
- A FIFO named as the file blocks `open` until a writer appears (in the gate the row's bound ends it); a blank first
  data line makes the reader read the rest of the file without a bound. Open with `O_NONBLOCK` and refuse anything
  `fstat` does not show as a regular file; bound the scan for data.
- `\d` in the name patterns matches digits of other scripts; `[0-9]` is what B2 and B3 mean.
- B3: a gap at position 1 and a file of position 0 are refused today, but only a gap at position 2 is tested.
- B4: dropping `_NEXUSpathRB_override` or `_DBpath_override` from `DIRECTORIES` survives (the always-set
  `_Spath_override` produces the note anyway; `about` is not checked).
- T11 compares with `==`, so an int read as a float, or `true` as `1`, passes; compare `json.dumps(sort_keys=True)`.
- `stored_file` joins the recipe's source onto the mount without confining it (`..`); the source is the trusted
  reference's.
- The description's "creates no file" does not set apart the interpreter's `__pycache__/` (T2 runs with the bytecode
  cache off) — the same wording as K2's adapter (#26).
