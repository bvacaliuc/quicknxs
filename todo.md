# todo — `liqref-direct-beam-file` (K5) v2 rejected at the review gate (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-direct-beam-file`), not a plan revision. Gated commit: `aca5f26`
(`qa/liqref-direct-beam-file`), **attempt 2 of 3: the next is the last before the cap.** The work order: the plan at
`triage/liqref-direct-beam-file-v2`. Every blocking item cites the clause it fails; everything else is advisory.
Every token below is made up; nothing of the reference.

**Three items are in the module (one a regression of v2's reordering); four are values whose named build stays
green.** Most of v1's twelve items are done and red.

## What v2 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 890 s (the host loaded); suite 369 passed
  (374.5 s); ground-truth 45 identical (296.7 s); ground-truth-program 45 identical (23.4 s); **ground-truth-staged-beams
  45 identical (21.1 s)**; reference-leak 0 findings (172.0 s); the tree unchanged. **G1** holds (45 identical in
  each); the leg's only change is making its row's staging directory, so v1's G2 (which caught M9) stands.
- **B7 is exact at its bounds** (numerical review): every exactly-3σ and exactly-one-pixel pair, and one step below and
  above, with either error the larger — two-decimal grid 0 of 571600 wrong, three-decimal 0 of 552616, integers 0 of
  10250 (with the tolerance set to zero the same grid gives v1's 274646 wrong); 0.9e-9 above a bound agrees, 2e-9
  disagrees; a non-finite or negative computed pixel or error is refused.
- **B2, B8, B10 hold numerically:** arrays bit-identical to `load_db_file` for 41 maker-written and 18 edge files; in
  `tell` the bytes hashed are the bytes parsed; a letter in a row gives "changed" with both hashes and the recorded
  time; staged bytes equal the bytes read (also for a file changed after it was read), and the library reads the
  staged copy as it read the original (59 of 59). The leg compares the case, the header texts, the source runs and the
  curves at K2's precision.
- **Of v1's twelve items, 1–3, 6–8 and 10–12 are red**, and of "Values added in v2" every build is red but those
  below (the test review: 75 single mutations, each on a copy restored by its hash). The hash comes before any
  parsing; a name with a directory, absolute, or with a NUL is refused; `stage` makes no directory; the four escapes of
  v1 are `LiqrefError` now; v1's other inputs come back as `LiqrefError`.
- The diff is the four declared files; it holds K2's `76c8af1`; the lock is K2's. Token check: 0 unknown. CI on
  `aca5f26`: `test` success, `codecov/project` and `codecov/patch` success (`lint`: the base's two lines, which K22
  mends).
- Mutations: the Integrator's 128 (K2's rows, and X-rows for M1 to M8, v1's twelve items and "Values added in
  v2"): all red. The survivors below are other forms of those values. `pixi run ruff check quicknxs/` (CI's
  lint): the base's two lines only.

## Blocking — the module (each against a clause of the plan)

### 1. B5 (5) and D-3 — with the answer "use it all the same", a changed file that lacks the direct pixel goes on (a regression of v2)

Since v2 compares the hash first, `tell(..., use_changed=True)` returns "used though changed" (`direct_beam.py:209-211`)
before the check for a missing direct pixel or detector angle (`:214`). B5's case (5) stops "for every method"; v1
stopped it. Design review, made-up files:

```
v2  tell(changed, lacks db_pixel, use_changed=True): used though changed   goes_on=True  db_pixel=None
v1  the same:                                        lacks the direct pixel or the detector angle   goes_on=False
```

**Fix.** On the "use it all the same" path, parse and apply case (5) before answering "used though changed". **The
guard:** T5 with that file and that answer.

### 2. B7 (v2) "A pixel or an error that is not a finite number … is refused" — the file's own direct pixel is not checked

`compare_pixel` checks the computed pixel and both errors with `_finite`, but not `beam.db_pixel`. Numerical, design and
test reviews, made-up files:

```
file db_pixel = nan: tell -> 'verified' (or 'not verified', going on); compare_pixel(143.0 +- 0.1) -> disagree=False, used=nan
file db_pixel = inf: tell -> 'verified'; compare_pixel(143.0 +- 0.1) -> disagree=True, used=inf
```

The GREEN commit's "a pixel … not finite … refused" is therefore untrue for the file's pixel. **Fix.**
`_finite(beam.db_pixel, "file's direct pixel")` in `compare_pixel`. **The guard:** T6 values with the file's pixel
`nan` and `inf`.

### 3. B10 "a failure … never an experiment, a run, a file's name or a value" — a copy the system will not look at puts its name in the leg's text

`tell`'s refusal when `lstat` fails (`:193`) names `record.name`, and K1's machinery prints what a row raised. Design
review, through `rows.leg` with made-up rows:

```
manifest row 3: LiqrefError (EACCES): the direct-beam file DB_madeup_C.txt could not be looked at (PermissionError)
manifest row 4: LiqrefError (ENOTDIR): the direct-beam file DB_madeup_D.txt could not be looked at (NotADirectoryError)
```

(Rows whose copies no longer parse correctly say "a direct beam's case is not verified".) Present in v1 too. **Fix.**
Leave the name out of that refusal, as `_bytes_of`'s already does; or have the leg say what did not hold for a row
that raised, without the module's text. **The guard:** T9 with a copy whose directory cannot be searched and one whose
parent is a file.

## Blocking — values whose named build stays green (each alone leaves the 15 tests green)

4. **v1 item 9; B5/B6 "the recorded hash left out", "the file's time shown as the recorded one"** — T5 checks the
   `details` only for "changed". The "used though changed" answer can drop the recorded hash and both times, in its
   text and its details; the "changed" text can show the file's time as the recorded time, or leave the file's time
   out. Assert each field of both answers by value, in the text and the details, with a recorded time that is not the
   file's.
5. **B7 "such an error used as it is"** — `file_error = beam.db_pixel_err` without its `_finite` check stays green: the
   module refuses such a file error today, but only computed errors are tested. Add the file's error `nan`, `inf` and
   `-0.1`.
6. **B7 "the bounds compared as binary numbers give them"** — dropping `+ TOLERANCE` from the bound used when the file
   carries no error stays green. A value that tells them apart: a file at 120.02 without an error against a computed
   121.04 ± 0.34 — they agree (1.02 is exactly three times 0.34), and under the mutant they disagree.
7. **v1 item 5; B2 "the file is read once, by any way of opening"** — `tell` now reads the file itself (`_bytes_of`),
   not through `read_direct_beam`; a second read through `pathlib` parsed there stays green. The audit test covers
   `read_direct_beam` only (T4 collects opened paths into a set; T8 counts calls to `_bytes_of`). Count `open` events
   by the interpreter's audit through `tell` too, each answer's path.

## Advisory (no change asked)

- With "use it all the same", a copy that no longer parses raises the parser's `LiqrefError` instead of answering a
  case; the plan does not say what happens where B6 and the hash-first rule meet.
- `TOLERANCE` is not marked as proposed beside `FACTOR` and `FLOOR`; the module's description keeps v1's sentence that
  reads two ways and says "Both numbers are proposed".
- The maker writes `db_pixel_err = 0.0` for every one-run direct beam and whenever the error is below 0.005; such a
  file counts as carrying an error, so the floor never applies (with a computed error of 0, a difference of 2e-9
  disagrees). As the plan says; D-4 should decide it.
- A finite `numpy.float32`, `int64` or 0-d array is refused as "not a finite number"; accept any real number.
- Wrong argument types (`None` or bytes for a directory, a generator of runs, `records=None`) escape as `TypeError` or
  `AttributeError` — programmer errors, not inputs the plan names.
- A named choice other than the two is recorded as given, or as "nobody answered" without a test seeing it.
- Removing the leg's `os.makedirs(staged)` stays green (only the gate catches it); `tell` writing into the parent
  directory is not seen; the fixtures set the access time equal to the modification time; the "fourth column" fixture
  is ragged (one five-column row); T8 patches the private `_bytes_of`.
- Carried from v1: a FIFO still hangs `tell`; a dangling link raises instead of "gone"; CR-only line ends and header
  lines holding `\x0c` or `\x85` are refused though the library reads them; a one-row file gives shape `(1,)` where
  the library gives 0-d arrays; a record whose path's base name differs from its name stages a file the reduction will
  not find; the hash comparison is case-sensitive.
