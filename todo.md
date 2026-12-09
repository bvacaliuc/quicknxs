# todo — `liqref-export` (K6) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-export`), not a plan revision. Gated commit: `02662ec`
(`qa/liqref-export`), attempt 1 of 3. The work order: the plan at `triage/liqref-export`. Every blocking item cites
the clause it fails; everything else is advisory. Every token below is made up; nothing of the reference.

**Four things block, each small:** one in the code (an `OverflowError` out of K4's reader, from a line a person's file
can hold), and three rows of section 7 whose named wrong build stays green in a plain form (the tests). The saving
itself — what is written, where, and how — holds under every probe the reviews made.

## What v1 got right (verified, not to be redone)

- **Step 0 and the gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3. Step
  0's tally: 45 rows, 30 identical, 15 equal to nine digits. The gate at `02662ec`: exit 0, 865 s; suite 432 passed
  (380.2 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; **ground-truth-saved 45 rows: 30
  identical, 15 equal to nine digits (47.6 s)** (G1); reference-leak 0 findings (250.4 s); the tree unchanged. (A
  first run hung in the suite leg while another seat's suite ran over the same home — the campaign's
  `todo-subject-tests-write-the-real-home.md` — and was stopped; nothing of K6's.) Token check 0. CI on `02662ec`:
  `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **G2 (M8), by the Integrator on the facility** (a scratch clone at `02662ec`, the row function changed for the
  trial and changed back, the leg alone; the four path overrides left in the library's call): (a) one digit of the
  first data line of the saved combined file changed for manifest rows 1 to 3: those three fail at "saved", the
  other 42 pass; (b) the opened recipe's first scale factor x 1.001: rows 1 to 3 fail at "opened again"; (c) the
  library handed a copy whose `# Config:` line has the first scale factor x 1.001: rows 1 to 3 fail at "through the
  library". Each names its manifest row and no experiment, sequence or run.
- **Security:** with an audit hook on every write, link, rename, removal and directory made: 10 names refused before
  the library's `reduce` ran (0 calls) and 0 writes outside the scratch; `save` refused 6 sequence names, 6 suffixes, a
  run whose text is a path and a direct-beam name with a path, 0 writes; `put_files` refused 9 bad names, 0 writes; a
  save that returns, one refused at the look and one failing at its second placing wrote inside the directory given
  only, and the home, the working directory and the temporary directory did not change. B6's twelve cells hold
  (without `overwrite` the link refuses what appeared, its bytes kept; with it a file, a link, a link to nothing or a
  pipe is replaced and never followed, a directory refused and kept); the identity check after an error: 8 of 8. The
  adapter's read-back is K25's bounded reader; its scratch gone in 7 of 7 ways out, an interrupt included. The leg
  hands the library all four path overrides. The reader of the line: nesting to 400000 a note; NaN, ±Infinity, `1e400`,
  a 4301-digit number not taken; one open and one listing; no path it names opened. The scan of what the branch adds:
  0 in every class.
- **Numbers:** every data line of each saved file is the library's, byte for byte, with `nan`, `±inf`, `-0.0`,
  subnormals and 18-digit values; line 11 round-trips byte for byte with NaN, ±Infinity, `-0.0`, `5e-324`, `2**70`,
  non-ASCII and surrogates, every other value bitwise equal, key order kept; the QuickNXS line's runs and `mtime`
  (to `2**53+1`, `5e-324`, `-0.0`) come back bitwise through K4's reader. The fifteen rows that come back "equal to
  nine digits" rather than "identical" are the library's: AutoScale finds a new factor on data already scaled.
- **Tests:** every other named wrong build of M1a–M7f and M9 red at its named assertion (about 90 forms, 85 breaks of
  values); the stand-in saves through the library's own `save_results`; no test is its own oracle; the size-limit,
  mask and import tests 10 of 10, no process left; K2's, K4's, K5's and K25's tests pass as they are.

## Blocking (against a clause of the plan)

### 1. B7 and B9 — an `mtime` that is a very long whole number makes K4's reader raise `OverflowError`

B7: `mtime` "a finite number that is not a truth value, or null"; a line that is not that "is **not taken**: a note
says why … and the file opens as one without the line". B9: one error type. A whole number of 309 digits or more in
`mtime` is a JSON integer; `math.isfinite` on it raises `OverflowError`, which leaves `open_reduced_file` as it is.
A file a person picks can hold it. Reproduced by the Integrator with a made-up combined file whose QuickNXS line is
otherwise well formed:

```
mtime 1e400 (a float)        -> the line not taken (the file then refused for its own lack of runs, as made up)
mtime 1 and 400 zeros (int)  -> ESCAPES: OverflowError int too large to convert to float
mtime 1 and 19 zeros (int)   -> the line read; the file goes on
```

The same in `export.save` (B5): a record whose `mtime` is `10**400` raises `OverflowError` (nothing is written).

**Fix.** An integer is finite: test `math.isfinite` on floats only (or catch `OverflowError` as "a value of another
kind" — the line not taken; in `save`, K2's error). Guard: a value of T7 (`mtime` a 400-digit integer: not taken,
with its note) and of T5 (refused, nothing written).

### 2. Section 7, M4d — "the header's shape not held" stays green when only the count of lines is held

M4d's assertion is the fifteen-line file refused. A check of the count alone (`if count != len(STARTS)`) refuses it
too, so the whole test file passes (`15 passed`); with that build a library header of fourteen lines with one line's
start renamed is saved, where the build at `02662ec` refuses it ("line 8"). That is failure mode 7 and D-8: a later
copy of the library that changes a line of its header must make the save refuse. A check of `count < 14` also passes
(`15 passed`): a fifteenth header line at the end is then saved.

**Fix (tests only).** Values of T4: a header of fourteen lines with one start changed (each refused, its sentence
naming the line); a fifteenth line after the fourteenth (refused).

### 3. Section 7, M7e — "the file opened a second time for the line" stays green when the second open is not the one place

M7e's assertion is K25's test of the one place (one call of `files.open_regular`). A second `os.open` of the path
after `_header`, or a second open with Python's `open`, leaves K4's, K25's and this file's tests green (`24 passed`,
`10 passed`, `15 passed`); only K4's racer fails, after it waits 90 s on a pipe.

**Fix (tests only).** T7 counts every open of the saved combined file while it is opened again — an audit hook on the
`open` event, as K14 and K5 do — one.

### 4. Section 7, M9 — "an error of the system let out of `put_files` as it is" stays green at the look

M9's assertion is K2's error with the system's as its cause. With the look's `except OSError` narrowed (the look's
`os.lstat` error let out), the tests pass (`15 passed`), and `put_files` into a directory without search permission
raises the system's `PermissionError` rather than K2's error (shown by the test review; the build at `02662ec` gives
K2's error).

**Fix (tests only).** A value of T8 (or T6): an error of the system at the look (a directory without search
permission, or an error put into `os.lstat`): K2's error, its cause the system's, nothing written.

## Advisory (no change asked)

- N1: "equal to nine digits" on reading a saved file again is shown on the 45 reference rows, not guaranteed: in the
  library's `calc_scaling_factors`, the branch where the first curve is the longer gives a second factor that is not 1
  on data already scaled (made-up curves: 2.3e-6 to 9.7e-4). The library's, kept by D-2; worth a sentence in "does not
  claim", and R7's general sentence for the human.
- The made-up file's identity is not looked at after a placing that succeeds; every operation goes through a path
  (a party with write on the parent could swap the directory after the look; opening it once and passing `dir_fd`
  would close that); the made-up file's descriptor is closed before the identity is compared; `Opened.records[].path`
  is the file's word, and K5's `tell` opens a record's path (no caller here); duplicate keys in the line: the last
  wins.
- Tests: T2's run values `True`, `-3` and `"7"` are also refused by the `RBnum` check (deleting the run check passes);
  T7's "a JSON list" and "runs empty" are masked by later checks; T6b sets `tempfile.tempdir` but not `TMPDIR`; checks
  with no value (B5's DBname rule; B4's line 11 without an override; B7's beam `mtime`, positions and versions; B6's
  "first cause"); `RBnum` compared as a set passes; in T6's second table two returning cells skip `assert done`; T4
  shows a non-null override first for `_Spath_override` only; T1 checks "nothing made where the name points" for the
  absolute `Sname` only.
