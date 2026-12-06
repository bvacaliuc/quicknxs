# todo — `liqref-engine-environment` v1 rejected at the review gate (Integrator, 2026-12-06)

**What this is:** a rejection (`review/liqref-engine-environment`), not a plan revision (D-20). Gated commit:
`13f9f22` (`qa/liqref-engine-environment`), attempt 1 of 3. The work order: the plan at the triage tip
(`plans/liqref-engine-environment-plan.md` in the campaign's ledger). Every blocking item below cites the clause of
that plan it fails; everything outside the declared scope is listed at the end as advisory and is **not** required.
Every token in the reproductions is made up (the ones `tests/gate_test.py` already uses); nothing of the reference.

## The gate itself: PASS (independently rebuilt)

On analysis-node21, the Integrator's own clone and environment (`pixi install --locked`, own cache), the charter's
exports and `QUICKNXS_LIQREF_FACILITY_PYTHON`: `pixi run gate` exit 0, wall 272 s.

| Leg | Verdict | Time |
|---|---|---|
| suite | PASS, 327 passed | 249.2 s |
| ground-truth | PASS, 45 manifest rows: 45 identical | 20.2 s |
| reference-leak | PASS, 0 findings | 0.7 s |

Facts: facility release 3.1.0; built under 3.1.0; library commit (copy) `bb0b41e` = upstream `exp`; copy against
upstream 12 files equal; this environment python 3.12.12, numpy 2.4.2, openblas 0.3.34; facility python 3.11.18,
numpy 2.1.3, openblas 0.3.34. Broken input: one manifest row's two expected hashes changed in a scratch copy of the
reference → the leg FAILs naming only that row and its combined file; a second row with only its full-precision hash
changed → "equal to nine digits" (as B3 says). A mutation for each new pin (34 rows): all red. CI on `13f9f22`: `test`
success; `lint` the base's two lines only. `ruff check quicknxs/ gate/ tests/gate_test.py`: the base's two lines only.

## Blocking (each against a declared clause)

### 1. B10 — a host fault on the NeXus reads is a FAIL verdict, never a host error

`runner.host_error` needs an `OSError` that carries a `filename` under the mount. The library reads every run through
h5py, and h5py raises `OSError(errno, message)` with `filename=None`:

```
$ pixi run python -c "import errno,h5py,os,tempfile; from gate import runner
d=tempfile.mkdtemp(); p=os.path.join(d,'x.h5'); h5py.File(p,'w').close(); os.chmod(p,0)
try: h5py.File(p,'r')
except OSError as e: print(type(e).__name__, e.errno, e.filename); print(runner.host_error(OSError(errno.EIO, str(e)), d))"
PermissionError 13 None
None
```

So an EIO/ESTALE/ENOTCONN while a row reads its runs becomes the outcome "failed", and the gate exits 1 with a verdict
on the subject: the plan's failure-mode row 8 ("common on the analysis cluster": host error, no verdict). T14 pins only
the shape with a filename. Second path, same clause: `truth.preconditions` asks `os.path.isdir(<mount>/REF_L)`, which
returns False on an I/O error, so a mount that errors is reported as "cannot run" (row 7) instead of a host error.

**Fix (behaviour, not code).** The type domain is mixed: `errno` is an int or None, `filename` a string or None, and
the raiser is the library, h5py or the OS. Prescribed behaviour: an `OSError` raised while a row is reduced is a host
error when its `errno` is one of `HOST_ERRNOS`, with or without a filename (the leg knows the row, hence the
directory, it was reading); an `OSError` with no errno is a host error only if a bounded probe of that row's directory
on the mount fails at that moment; anything else stays the subject's. The mount precondition tells "absent"
(row 7, FAIL) from "errors when read" (row 8, host error) with an explicit `stat`, not `isdir`. **The reproduction
covered** errno set, filename None, h5py's shape. **The guard must vary** all three dimensions: filename present and
absent; errno in `HOST_ERRNOS`, outside it, and None; raised from inside a worker of the ground-truth leg (the path
the leg really takes), not only from `host_error` called directly.

### 2. B9 — the leak scan silently drops every added line of a file whose name git quotes

`leak._added` parses `+++ b/<path>`. Git quotes a path with a non-ASCII character, a tab, a quote or a backslash
(`+++ "b/notes-\303\251.txt"`), and `_added` then sets `path = None` and skips that file's lines; a seat's
`diff.noprefix` or `diff.mnemonicPrefix` does the same to every file.

```
# scratch repo; branch `work` adds three files, each holding `experiment = "IPTS-97531"`:
#   plain.txt, notes-é.txt, and a name with a tab in it
$ pixi run python -c "from gate import leak; print(leak.scan('<repo>', 'base', leak.Tokens(experiments=['97531'])))"
[Finding('plain.txt:1', 'experiment')]
```

**Fix (behaviour).** Every added line of every changed or untracked file is scanned whatever its name and whatever the
seat's git configuration; a line the scan cannot attribute to a path makes the leg fail ("cannot run"), never pass.
**The guard must vary** the name (ASCII, non-ASCII, tab, quote) and the configuration (`diff.noprefix`,
`diff.mnemonicPrefix`, `core.quotePath`).

### 3. B9 — the direct-beam runs of the recipes never become tokens

The exported recipes record `db_runs` as a string (`"[<run> <run> …]"`), not a list. `Tokens.from_reference` iterates
it character by character, so each direct-beam run becomes single digits, which `MIN_RUN_DIGITS` drops. On the real
reference the large majority of the direct-beam runs are missing from the token set (the count is in the ledger,
transcript-Integrator I-2). T9's made-up reference uses a list of ints, so it stays green.

```
# made-up recipe with "db_runs": "[864190 864191]" (the exported shape), runs [864201, 864202]
direct-beam run 864190 is a token: False | run 864201 is a token: True
```

**Fix (behaviour).** Every run number a recipe or table records is a token whatever the field's shape: a list of
ints, a list of strings, or a string of numbers. **The guard must vary** the shape (list, string), and T9's made-up
reference must carry the exported shape.

### 4. B9 — an added file's name is never scanned, and the report prints a path as it is

`scan` treats a path only as the label of its lines. A fixture named after a run of the reference passes; and when a
line inside a path that holds a token is found for another reason, `report` prints the token inside the path, which B9
forbids ("its place and its class; never its value").

```
# branch adds tests/data/REF_L_864201.nxs.h5 (binary) and tests/data/REF_L_864201/notes.txt with an experiment token;
# 864201 is a run token
findings: [Finding('tests/data/REF_L_864201/notes.txt:1', 'experiment')]
report: tests/data/REF_L_864201/notes.txt:1: experiment
```

**Fix (behaviour).** Each added, renamed or untracked path is a place of its own, matched like a line (a raw file
name is a run's context); a reported place never shows a token: the matched span is replaced in every path the report
prints. **The guard must vary** where the token sits (file name, directory name, both) and whether the file is text,
binary or untracked.

### 5. Acceptance 2 — `doc/liqref-engine-environment.md`, table of legs, `ground-truth`: "each row in a freshly started worker process"

False: `truth.in_workers` uses one `ProcessPoolExecutor` without `max_tasks_per_child`, so a worker reduces many rows.

```
$ pixi run python -c "from gate import truth; print(len({r['pid'] for r in truth.in_workers(truth.worker_conditions, 1, [None]*3)}))"
1
```

The test's docstring (`test_ground_truth_rows_run_under_the_reference_build_conditions`, "every row is reduced in a
fresh worker process") says the same. **Fix:** either make it true (one row per worker) or say what is true (workers
spawned for the leg, never the gate's own process); the doc, the docstrings and the code agree. Not a numerical
harm: the numerical review found 45 identical with jobs 1 and 4.

### 6. Acceptance 2 — commit body of `16735df`: "The tenth- and ninth-decimal cases are what make the plan's M4 (precision eight, and ten) observable both ways"

False for the ninth-decimal case: T4's expected hashes come from the test's own `%.9e` rule, so under `%.8e` or
`%.10e` the ninth-decimal case is a mismatch either way and stays green; M4 goes red on the first equality assertion
and on the "equal to nine digits" cases (twelfth and tenth decimal). M4 itself holds. **Fix:** history is not
rewritten; a later commit's body (and the mutation ledger) corrects the sentence.

### 7. Plan section 7 and acceptance 6 — five mutations leave the whole of `tests/gate_test.py` green, and the frame does not list them

"A mutation that leaves the suite green is a finding"; acceptance 6 asks the frame to list every helper and every
change with no row.

| # | Mutation | Clause left unpinned | Observed |
|---|---|---|---|
| a | `gate/legs/suite.py`: `LegResult(result.returncode == 0, …)` → `LegResult(True, …)` | B1(c), B2: the suite leg fails on a failing suite | 29 passed |
| b | `gate/legs/suite.py`: `warnings_are_errors` → `return True` | B1(c): warnings as errors | 29 passed |
| c | `gate/truth.py`: `_redacted` → `return str(text)[:200]` | B3: a row's failure never names an experiment, a sequence or a run | 29 passed |
| d | `gate/runner.py`, `run`: `problems.append(label)` → `pass` | D-3 ("on a seat's machine that is a failure"), B1 (a copy that differs from upstream) | 29 passed |
| e | `gate/runner.py`: `openblas_version` → always `"unknown"` | B2/T8: T8 takes its expected value from `runner.openblas_version()` itself (plan section 9: a check never asks the code under test) | 29 passed |

**Fix (behaviour).** Each row gets a pin that goes red on that mutation: the suite leg driven on a made-up project
whose suite fails, and one whose first filter is not `error`; a row failure whose message holds an experiment and a
run is reported without them; a gate run whose copy differs from upstream, and one with no facility interpreter,
exits non-zero; T8's OpenBLAS expectation comes from somewhere other than the function under test (the lock, or at
least `!= "unknown"` on a machine where it is known). The mutation ledger's frame lists them.

## Advisory (not required; recorded in the draft request's body)

- A leg that raises `SystemExit` (or a worker that does) ends the gate with that code, skipping the remaining legs and
  the verdict: `run_leg` catches `Exception` only. No shipped leg and no copied module can raise it today.
- The copy can be imported a second time under its package name (`import quicknxs.liqref_engine.lr_reduction.nr_tools`
  gives a second module object beside `lr_reduction.nr_tools`); B1's guard refuses a foreign `lr_reduction` only. K2's
  natural spelling would meet it.
- A host error returns before the working-tree check (`run`), so a host error hides a change to the tree.
- A host error prints the mount directory, which names an experiment; B10 asks for "the path's directory" and the
  reference rule forbids an experiment in anything public: a question for the plan, not a defect of the code.
- The leak scan reads the working tree's diff only: a token committed and removed in a later commit passes and stays in
  the published history. Untracked files are read through symlinks.
- `%.9e` keeps ten significant digits; the plan's "nine significant digits" is off by one from the reference's rule,
  which the code follows. The run conditions' one thread per library is a precaution: 16 BLAS threads also gave 45
  identical on this node.
- `magref_baseline.compare` also leaves out `record.json` (sensible; say so); the sample-file exports carry the clone's
  absolute path, so two records compare equal only from the same clone path (relevant to K3 on another seat).
- T3's child does not pass `-p no:xvfb`: where Xvfb is installed the listing succeeds without the B4 fix.
- Several child timeouts reached from tests exceed the plan's "below 90 s" (120, 300, 600 s; the worker pool none).
- The scratch repositories in the tests read the user's global git configuration (`GIT_CONFIG_GLOBAL=/dev/null`,
  `GIT_CONFIG_NOSYSTEM=1` would isolate them).
- Design: `Context` is closed to later legs' inputs; `truth.run_leg` hard-wires `reduce_row` (an adapter leg would copy
  the worker/scratch/tally code); a function defined in a leg file cannot run in spawned workers; `runner.py` mixes the
  leg API, the facts and the aggregation; duplicated constants (expected file names, the manifest precondition,
  `DATA_ROOT`, `UPSTREAM`, the jobs default).
- The install rewrites the tracked `quicknxs_v1.egg-info/SOURCES.txt` as well as `PKG-INFO` (ledger:
  `todo-subject-egg-info-sources-drift.md`); not this work item's to change.

## Next steps

1. Items 1 to 4 and 7: RED/GREEN as the plan's loop has it, each guard varying the dimensions named above; record the
   new rows in the mutation ledger.
2. Items 5 and 6: correct the sentences (6 in a new commit body, history unchanged).
3. Clear this `todo.md` in the commit that answers it or a later one (it must not reach the base), re-run
   `pixi run gate`, push `feature/liqref-engine-environment`, tag `qa/liqref-engine-environment` at the new tip.
