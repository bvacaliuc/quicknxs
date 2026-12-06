# todo — `liqref-engine-environment` v2 rejected at the review gate (Integrator, 2026-12-06)

**What this is:** a rejection (`review/liqref-engine-environment`), not a plan revision (D-20). Gated commit:
`5500178` (`qa/liqref-engine-environment`), attempt 2 of 3. The work order: the plan at
`triage/liqref-engine-environment-v2` = `analysis/liqref` @ `bf37a00`. Every blocking item cites the clause of that
plan it fails; everything else is advisory at the end and is **not** required. Every token in the reproductions is
made up (the ones `tests/gate_test.py` already uses); nothing of the reference.

## What v2 got right (verified, not to be redone)

- v1's reproductions of items 1 to 4 give the opposite result at `5500178`; item 5's count is still one worker for three
  rows and the sentences of items 5 and 6 are corrected.
- Corrections A to F are built; A (no experiment in a host error), B (every commit read), C (records independent of the
  clone's directory), D (one rows machinery), E (T3 with `-p no:xvfb`) hold under review.
- The Integrator's own mutation run: 52 mutations, one or more per pin of the clause table (v1's 34 plus T24 to T36 and
  T8 amended), every one red.
- No leak: the security review's scan of `fbd8672..5500178` (every added line, path, commit message, the branch name)
  finds nothing of the reference outside what the base already holds and the angle-only exception.

## The gate: PASS (a quiet re-run, independently rebuilt)

On analysis-node21, the Integrator's own clone and environment, with nothing else running in the clone:
`pixi run gate` exit 0, wall 458 s; the tree unchanged.

| Leg | Verdict | Time |
|---|---|---|
| suite | PASS, 340 passed | 313.6 s |
| ground-truth | PASS, 45 manifest rows: 45 identical | 23.3 s |
| reference-leak | PASS, 0 findings (every commit since the base) | 120.0 s |

Facts as at v1 (release 3.1.0 both; copy = upstream `exp` `bb0b41e`; both environments OpenBLAS 0.3.34). Broken input:
two expected hashes of one row changed in a scratch copy of the reference → the leg FAILs naming that row's combined
file only; another row with its full-precision hash only changed → "equal to nine digits". CI on `5500178`: `test`
success; `lint` the base's two lines only. An earlier run of the gate on this node is void and is not the subject's: a
concurrent `pixi run` in the same clone reinstalled the editable package mid-run and rewrote the tracked egg-info (the
tree check failed), and T35 failed in that loaded run (it passes alone in 35.7 s; see the first advisory).

## Blocking (each against a declared clause)

### 1. B10 (item 1) — the library's own wrapping of a read error is never probed

`rows.classify` probes only an `OSError` that carries no number. The copied library catches every failure of its event
read and raises a plain `RuntimeError` instead (`nr_reduction_calc.py`, `_make_binary_files`: `except Exception as e:
raise RuntimeError(f"Failed to compute binary data for run …: {str(e)}")`), so on the path every row takes, a host
fault is neither a number nor an `OSError`: the row is "failed" and the gate gives a verdict, even while the mount does
not answer. B10: "an error that carries no number is one only if a bounded probe of the directory that row was reading
fails"; item 1's "Vary": "raised inside a worker of the ground-truth leg". T24 raises only made-up `OSError`s.

```
# rows.run at 5500178 in spawned workers; the row's reduction does what the library does with an h5py EIO; the probe
# is made to report "silent" (the mount does not answer):
item 1, the library's wrapped error, mount not answering:
  [(1, 'failed', 'manifest row 1: RuntimeError: Failed to compute binary data for run <n>: [Errno 5] Unable to ...')]
  | probe calls: []
```

**Fix (behaviour).** Type domain: the raised error is an `OSError` or not; it carries a number on itself, on its
`__cause__`/`__context__` chain, or nowhere. An error whose chain holds an `OSError` with a host's number is the host's;
any error that carries no number anywhere (not only an `OSError`) is the host's if the probe fails or does not answer.
**The guard must vary** the raiser (a made-up `OSError`, the library's wrapping as above, a `RuntimeError` with no
`OSError` behind it) and the probe's state.

### 2. B10 (item 1, correction F) — the probe runs after the last row, not "at that moment"

`rows.run` calls `classify`/`probe` only after `map_bounded` has returned for every row. A row that raised early, or
was ended at its bound, is probed minutes (up to hours on a stuck mount) later; a stall that has recovered by then
makes the row "failed" and the gate a FAIL verdict instead of a host error. B10 and the document: "fails or does not
answer at that moment"; F: "the same probe decides".

```
# row 1 raises an OSError with no number about 0.1 s after its worker takes it up; row 2 takes 6 s:
item 2, row 1 raised at about 0.1 s ...; probe called at (s): [6.1]
```

**Fix (behaviour).** The directory a row was reading is probed when its error comes back or when it is ended, and that
state travels with the row's result. **The guard must vary** when the mount recovers (before the row's result, between
it and the leg's end, never) and assert the classification at each.

### 3. B9 (item 2) — a textconv driver of the seat's git hides committed lines

`leak._file_added` runs `git diff` without `--no-textconv`; `GIT_FIXED` does not neutralise a `diff.<driver>.textconv`
(the layout `nbstripout --install --global` writes). Item 2: "however the seat's git is configured"; the module's
docstring says the same.

```
# scratch repo; branch `work` commits fixture.txt holding `experiment = "IPTS-97531"`; then
# .git/info/attributes: "*.txt diff=strip", git config diff.strip.textconv "sed -e s/IPTS-97531/made-up-removed/"
blob holds the token: True
findings with the seat textconv: []
findings without it: [Finding('commit 4a85b50f38a8 fixture.txt:1', 'experiment')]
```

**Fix.** Every diff the scan reads is taken without textconv. **The guard** (T26) adds a seat textconv to the
configurations it varies.

### 4. Section 7 and the clause table — five pins do not vary what their clause composes

Each mutation below leaves the whole of `tests/gate_test.py` green (41 passed, T17 deselected in an archive copy; the
test review's runs), and each has a demonstrated consequence.

| # | Pin | Mutation that survives | Consequence | Clause |
|---|---|---|---|---|
| a | T25 replaces `rows.probe` with a stub; no mount that raises is made | `probe`'s `except OSError: "error"` → `"absent"` | a mount of mode 000 becomes "cannot run" instead of a host error | B10, item 1, M24 |
| b | T34 tests the probe "silent" only; T24's no-number case "answers" and "absent" only | `if state == "answers"` (timeout path) → `if state != "silent"`; `!= "answers"` (no number) → `== "absent"` | a row ended at its bound with the probe "error" or "absent" is a failed row, a verdict | B10, item 1, F; T34 as written |
| c | T26 commits only the plain and the non-ASCII names; the tab and quote names are untracked only, so they never pass through the diff channel item 2 is about; its docstring ("each is found, committed and in the working tree") does not hold (acceptance 2) | `_changed` without `-z`, split on newlines and tabs | five committed names (plain, é, tab, quote, backslash): 2 findings instead of 5 | B9, item 2 "Vary", M25 |
| d | T28 asserts `len(paths) >= 4` of 5 | the untracked path's place removed | an untracked `REF_L_<run>.nxs.h5` fixture: no finding | B9, item 4 "Vary" (an untracked one), M27 |
| e | no test renames a file | `--no-renames` dropped from `_changed` | a commit that `git mv`s a file to `REF_L_<run>.txt`: no finding | B9 ("every path added or renamed"), item 4 "What is asked" |

**Fix (behaviour).** Each pin varies the input its row composes and goes red on the mutation above.

### 5. Acceptance 2 — the widened token reading says more than it does

`Tokens.from_reference`'s docstring and `5500178`'s subject say every run "any of its tables … records" is a token. On
the exported reference, a column of one table that records per-angle file names (not named for runs) holds run numbers
of which a large part are not tokens (the count is in the ledger, transcript-Integrator I-4). The widening was not asked
by v2 (the plan, A-19); its sentence still has to hold. **Fix:** either read run numbers out of file-name columns too, or
say exactly which columns are read. (The ledger's `todo-leak-leg-tokens-leave-out-two-tables.md` is the open question
of which tables the leg must read; it is not asked here.)

## Advisory (not required; recorded in the draft request's body)

- Several tests take tens of seconds (T35 about 30 to 36 s alone; T24, T34, T36 spawn workers) against the suite's 90 s
  per-test timeout; under load on an analysis node T24, T35 and T36 were each seen to hit it. A small bound and start
  allowance (or `jobs=1`) in those tests would keep the suite leg from failing on the host's load.
- On a stuck mount the remaining rows are still dispatched, each waiting its 600 s bound and then a 30 s probe one after
  another; stopping dispatch at the first confirmed host error, and probing a directory once, would end the gate in
  minutes rather than hours. A worker that dies (a SIGBUS from a failing mount) is a failed row without a probe; a send
  to a dead idle worker ends the leg as "raised". A worker in uninterruptible sleep survives `_stop`, and the
  interpreter's exit then joins it without a timeout.
- `QUICKNXS_GATE_ROW_BOUND` is not validated (`0` becomes 600; a negative value ends every row; a word raises).
- `rows.run`/`preconditions` are written for the LIQREF manifest and `REF_L`; a MAGREF leg (K3) would copy about 25
  lines of `run`. `leak.py` (356 lines), `runner.py` (339) and `rows.py` (309) mix concerns (tokens, git reading, facts).
- T29's "a merge that brings the base's commits is no finding" cannot fail (its token is one the base holds).
  T8 reads `/proc/self/maps` and assumes one `libopenblas` in the lock. T24 does not vary "another number" without a
  file name.
- Content the scan cannot decode (UTF-16, gzip, compressed HDF5, git-lfs objects) passes; untracked files are read
  through symlinks. `rows.redacted` leaves direct-beam file names in place (no current path prints one).
- `3ee6743`'s correction says the "equal to nine digits" cases go red under `%.10e`; they do under `%.8e` too.
  `magref_baseline`'s "and nothing else" also leaves out `record.json` (sensible; say so).
- The 7.06 s and 0.86 s row times in the document have no command or record behind them.
- The install rewrites the tracked `quicknxs_v1.egg-info/` (ledger: `todo-subject-egg-info-sources-drift.md`, parked).

## Next steps

1. Items 1 and 2 together (one change: classify an error, and probe, when its row's result comes back), item 3 (one
   flag), item 4's five pins, item 5's sentence or reading: RED/GREEN, the new rows in the mutation ledger.
2. Clear this `todo.md`, run `pixi run gate` with nothing else running in the clone, push, tag `qa/` at the new tip.
