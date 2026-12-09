# todo — `liqref-direct-beam-from-runs` (K14) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-direct-beam-from-runs`), not a plan revision. Gated commit: `948a92d`
(`qa/liqref-direct-beam-from-runs`), attempt 1 of 3. The work order: the plan at `triage/liqref-direct-beam-from-runs`.
Every blocking item cites the clause it fails; everything else is advisory. Every token below is made up; nothing of
the reference.

**Two items block, both in writing a file:** the module's own scratch copy of the cadmium data, and the saved direct
beam after a failed write. The making, the numbers, the tests and K1's machinery hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 616 s;
  suite 394 passed (345.6 s); ground-truth, -program, -staged-beams 45 identical each; **direct-beam-from-runs PASS
  (2.6 s): the set made twice, 2 identical** (G1); reference-leak 0 findings (206.7 s); the tree unchanged.
- **Numerical review: PASS.** On made-up REF_L event files (both attenuator-log routes, one run with
  `scale_multiplier`), the library's maker called directly and `make_direct_beam` on the same runs, given unsorted, in
  six aligned cases (the set; flipped on both sides; one run; the fallback actuators plain and flipped; the leg's own
  form): `beam.content` and the saved file byte-equal to the library's file, the arrays bit-equal, the header's direct
  pixel, angle, errors and source runs the maker's. B3's bound taken and refused where the plan says, `nan`/`inf`
  refused with the run named; B5's cadmium copy hashed at the call equals the record and the source, opened once; the
  flip reaches the maker as given.
- **Test review: PASS.** 148 mutants of the reviewer's own, each value of B2 to B11 and each row of B11's table and of
  section 7: no named value and no row left green. **B11 is exact:** `run`, `result` and `leg` before and after the
  factoring answer identically over 1610 task results (an injected difference found 5 times), and K1's gate tests pass
  the same 43 with both files. The tests reach no facility path (traced). The commit's 64 rows of mutate-once hold.
- **Design review:** the change to `gate/rows.py` is one hunk and equivalent on 204 made-up results; B1 holds (no Qt,
  config, Mantid, library or pyplot loaded on import; no file created); making leaves the raw, working and
  attenuation directories as they were and no scratch behind; the library's facility fallbacks (`<exp>/nexus/`,
  `<exp>/shared/transmission/`, the settings' `cd-attenuator-correction-file`) are never reached by the module, which
  passes no experiment and always a scratch copy as `mu_file`.
- The diff is the four declared files and the one place in `gate/rows.py`; it holds K5's `7e8e8bf`; the lock is K1's.
  Token check: 0 unknown. CI on `948a92d`: `test`
  success, `lint` success.

## Blocking (each against a clause of the plan, with the behaviour shown)

### 1. D-9 (one error type, K2's) — writing the scratch copy of the cadmium data can raise the system's error as it is

`beam_maker.py:186-188` writes the copy with no `except` around it. A full scratch disk (ENOSPC) or a file-size limit
(EFBIG) escapes as `OSError`. Design review, a made-up attenuation file of 2 MB under a 1 MB `RLIMIT_FSIZE`:

```
cadmium copy: ESCAPES as OSError (EFBIG)
```

**Fix.** Refuse as `LiqrefError` with the system's error as its cause, as the module's other writes do. **The guard:**
a value of T8 — the copy's write failing (a file-size limit in a child process, or a directory that cannot be
written).

### 2. B9 ("nothing is written but on request, and then one file … never written over", D-5) — a failed save leaves a truncated direct-beam file under the beam's name, which then reads back

Saving goes through K5's `stage`, which opens the target exclusively and writes; when the write fails part way, the
file is left. Design review, a made-up 3 MB direct beam saved under a 1 MB file-size limit:

```
save: LiqrefError … could not be staged (OSError) | cause: OSError
left behind: True 1000000 of 3000195 bytes
retry: a file named DB_7-8.txt is already … nothing is overwritten
read back by K5: rows 13331          # the last row's third value cut to "2.833"
```

A caller who retries is refused, and a later reader takes the truncated file as a direct beam: fewer rows and a cut
number, with no error. **Fix (inside this work item):** when the name was absent before and the save fails with a
cause other than `FileExistsError`, remove the partial file before raising (or write to a temporary name in the same
directory and rename into place). **The guard:** a value of T9 — a save that fails part way leaves no file of that
name, and a retry succeeds.

## Advisory (no change asked)

- **The angle's type:** with a detector-angle log stored as float32 (the library's reader accepts it), pairs the plan
  takes (4.000 and 4.010) are refused: the difference is the bound plus about 2e-7, far beyond the 1e-9 tolerance.
  In one run of the campaign's set the Integrator read the log's type: `float64` (both `BL4B:Mot:tthd.RBV` and
  `tthd`), so the plan's pairs are taken there; an older or other file storing float32 would be refused.
- `db_runs` of 11 six-digit runs is wrapped by numpy over two header lines; K5's reader keeps the first, and the leg's
  header comparison reads only the first line.
- numpy chooses compression from a name's suffix: a `.gz` cadmium file works in a direct library call but the module's
  `.dat` copy is refused; a beam name ending `.gz` makes the maker gzip its file, which K5's reader refuses (refusals,
  not wrong numbers).
- At the gate's bound the worker is stopped and the making's scratch (`quicknxs-liqref-maker-*`) stays in the system
  temp directory, outside the gate's scratch; the task could set the temp directory to its own scratch.
- Other types escape for programmer errors (a numpy array of runs, a bytes directory, `None` as a target).
- A hand-altered result whose name is `../x.txt` is written outside the directory: check the name used, not only one
  given.
- `outcome_of`'s description says result texts are redacted, but texts of passing outcomes are returned as they are
  (as K1's `run` did) — a correction of wording.
- Tests: the runs are always given sorted with rising angles (a sorted text and `abs(last − first)` for the spread pass);
  `flip_atten` is taken with one value only; the one hold of K2's lock across reading and making is not pinned; the
  cadmium file read twice passes (the test rewrites it after both reads); the angle tolerance is pinned only as a
  constant; three variants of the leg's task and three of T8's error handling pass; T11 checks its own literal.
