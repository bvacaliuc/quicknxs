# Plan: `magref-no-regression-guard` — the gate's MAGREF leg: what QuickNXS exports for MAGREF is held to the baseline K1 recorded

**Campaign:** `liqref` · **Leaf:** `magref-no-regression-guard` (K3; refs `triage/magref-no-regression-guard-v2` for the merge of K1's branch and the baseline's one move, which is not an attempt; `triage/magref-no-regression-guard`, `feature/magref-no-regression-guard`, `qa/magref-no-regression-guard`) ·
**Status:** dispatched 2026-12-06 as v1, attempt 1 of 3, sealed against K1's branch at `37af210`. It goes out before K1 has passed, on the maintainer's word; K1's fourth attempt is in flight ·
**Base:** K1's branch at `37af210`, K1's third attempt as gated: the feature branch is cut from that commit. It takes K1's later commits only from K1's passing tip, by one regular merge, and its `qa/` tag is not pushed before that merge (acceptance 7). K1's fourth attempt changes `gate/leak.py`, `tests/gate_test.py` and the document, none of which this work item touches. The base is `feature/liqref` once K1 is merged ·
**PR:** draft; into `feature/liqref` once K1 is merged, stacked on K1's request before; only the human merges ·
**Requirement:** R2 · **Review domains:** test (block), numerical (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

This file is public: it rides `triage/magref-no-regression-guard` on the subject. It names an entry of the
campaign's reference by the purpose label of its list of test runs and nothing else. What needs more is in
the campaign's ledger, named here by file.

## Declared scope

**In.** Two new files, and one line of one existing file.

1. `gate/legs/magref.py`: the leg (B1 to B6).
2. `tests/gate_magref_test.py`: the pins of section 6 that need no facility.
3. One line of `tests/gate_test.py`, in K1's test of the legs the gate finds
   (`test_gate_runs_the_legs_it_finds`): the assertion that the legs found are exactly K1's three becomes the
   assertion that K1's three are among them. Nothing else of that file is changed. K1's own clause says that a
   later work item adds a leg by adding a file; as built, its test did not allow it (B7). The same line is
   changed in the same way by the adapter's work item; whichever is merged second finds it done.

**Out.**

- Every existing file, but for the one line of the scope's item 3: `quicknxs/`, K1's `gate/` (its recorder and its comparison are used as they are), its
  legs, its tests, its document.
- Any change to what QuickNXS computes or exports for MAGREF. This work item is tests only.
- Any baseline record, any exported file and any hash of one: they stay on the seat's disk.

## 1. Request and symptom

R2: on the two MAGREF sets of the reference's list of test runs and on the sample files in the repository,
every output equals the baseline outside the two header lines that carry the program's version and the
date; the gate compares with the second of K1's two records. The backlog's row: the leg fails on a changed
output and passes on the baseline, leaving out the version and date lines only.

K1 built the recorder and the comparison and took the records by hand. Nothing in the gate runs them: a later
work item that changes what MAGREF exports would pass the gate today.

The backlog also says what happens when LIQREF cannot be made to work without changing MAGREF: LIQREF is
made to work and the issue is written to a todo in the ledger. This leg is what notices, and section 3 says
how the baseline then moves (B6).

## 2. Verified facts (2026-12-06; K1's branch at `37af210`, its v3 as built)

| # | Fact | Evidence |
|---|---|---|
| V1 | `python -m gate.magref_baseline record --out <directory>` reduces and exports, without a display, the reference's sets `magref-specular` and `magref-declared-correct` and the three sample files under `tests/`, into `<out>/<case>/` with an `OUTCOME.txt` each; `<out>/record.json` names the commit, the tree of `quicknxs/`, whether that tree was modified, the lock file's hash, the interpreter, numpy, the host and the date. The directory must not exist. A case that raises is recorded as `raised <type>: <text>` and counted, and the command still ends with status 0; for an error of the system the text is Python's, which begins with the error's number in brackets and holds the path. A record does not depend on where the clone is: the clone's directory is written as `<clone>` in what is exported (K1's v2) | `gate/magref_baseline.py:1-38, 116-134, 149-193, 234-263` |
| V2 | `gate.magref_baseline.compare(a, b)` returns every difference between two records as text: a file in one only, a line that differs, a line without a counterpart; `record.json` itself is not compared; the lines left out are `# Datafile created by QuickNXS …` and `# Date: …` and no other | `gate/magref_baseline.py:49, 195-232` |
| V3 | The exported files are named from the instrument, the run numbers, the item and the state, so a difference's text holds run numbers of the reference's sets | `gate/magref_baseline.py:44` (`EXPORT_NAME`) |
| V4 | The MAGREF sets are read from the facility mount (`<data root>/REF_M/<experiment>/nexus/`) and their runs from the exported reference's list of test runs; the sample files from the repository | `gate/magref_baseline.py:57-85` |
| V5 | A leg is a file of `gate/legs/` with `NAME`, `ORDER` and `run(ctx)`; the legs are `suite` (10), `ground-truth` (20), `reference-leak` (40). A leg returns `LegResult(passed, summary, details)` or raises `CannotRun` or `HostError`; a leg that raises anything else has failed, and a leg file that does not load fails the gate. What is the host's: the numbers of `runner.HOST_ERRNOS`, and `rows.probe(path, bound)`, which reads a directory in a thread it gives up on after the bound and answers `answers`, `absent`, `error` or `silent`. K1's v2 has no `host_error` function any more | `gate/runner.py:38, 66-99, 107, 265-285`; `gate/rows.py:74-94` |
| V6 | The tree of `quicknxs/` at K1's tip is `f342ec698c0bb1417f221d90c9184ff47639cc4b`; against the campaign's base it adds the copy of the library and changes no existing file | `git rev-parse 37af210:quicknxs` (the same at `13f9f22` and `3ee6743`: K1's v2 and v3 changed nothing under `quicknxs/`); `git diff --stat --diff-filter=MDR fbd8672..37af210 -- quicknxs/` is empty |
| V7 | K1's second record, taken in the copy form, equals its first, taken at the base in the base's environment: no difference | the ledger's `plans/liqref-engine-environment-magref-baseline.md` |
| V8 | K1's test `test_baseline_comparison` and its mutation hold the comparison itself (the two lines left out and no third) | K1's plan, T12 and M13; `tests/gate_test.py` |

## 3. Design — behaviours

| # | Behaviour |
|---|---|
| B1 | **The gate has a leg `magref`,** `ORDER = 30`: after the two ground-truth legs and before the leak leg. It records what this tree exports for the cases of V1, in a child process with a bound, into a scratch directory outside the repository and outside the mount, and compares that record with the seat's baseline by K1's `compare`. No difference: it passes and says how many cases and files it compared. |
| B2 | **The baseline is one named thing.** It is the record in `magref-baseline/` under the seat's cache (`QUICKNXS_LIQREF_CACHE`). The leg takes it only if its `record.json` says that the tree of `quicknxs/` it was made from is the one named by a constant of the leg (K1's, V6), that this tree was not modified, and that its lock file's hash is the hash of this tree's lock file. Otherwise the leg cannot run, and says which of the three failed and the two commands that make the baseline. |
| B3 | **Any difference fails,** and every difference is listed with its case and the kind of file, and with no run number: numbers of four digits or more in the text are left out. A case that raised in the baseline and raises the same way now is no difference; a case that raises now and did not, or the other way, is one. |
| B4 | **A leg that cannot run is a failure and says why:** no reference, no cache, no baseline, a baseline that is not the named one (B2), the MAGREF mount not readable, the recorder's child process ending with an error. The host's faults are told apart before anything is called a difference. When the recorder's child does not end within its bound, it is ended. Then, for a child that was ended, and for every case that this record has as raised and the baseline has as exported: if what was raised carries one of the host's numbers, or K1's probe of the directory that case reads errors or does not answer, it is a host error, with no verdict on the subject; if that directory is absent the leg cannot run; otherwise it is a failure, or a difference like any other. A host error names the mount and never an experiment's directory. |
| B5 | **The leg writes into its scratch directory only,** and removes it: after a run the repository's working tree and the baseline's directory list as they did before it. Of a record and of its hashes the leg prints B3's list and no more. |
| B6 | **How the baseline moves** is written in the leg's own description and nowhere changed by this work item: only a work item that changes the environment, or one that had to change MAGREF so that LIQREF works, records a new baseline. It records it at its own tip, shows the comparison of the old baseline with the new one in the ledger (for the second kind, in the todo the backlog asks for), and changes the leg's constant in the same commit. |
| B7 | **K1's test of the legs lets a leg be added.** It asserts that K1's three legs are among the legs found and, as before, that `suite` and `ground-truth` come first and `reference-leak` last. It no longer asserts that they are the only ones. |

## 4. Files to change

| File | Change |
|---|---|
| `gate/legs/magref.py` (new) | B1 to B6 |
| `tests/gate_magref_test.py` (new) | section 6 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | this tree exports what the baseline holds | common | the leg passes | T1; G1 |
| 2 | one value of one exported file differs | common after a change to shared code | the leg fails; the case and the kind of file are named, the run is not | T2; G2 |
| 3 | only the version or the date line differs | common: every record differs there | the leg passes | T3 |
| 4 | a file is exported that the baseline lacks, or one is missing | edge | the leg fails and names it | T4 |
| 5 | the seat has no baseline, or one made from another tree, a modified tree or another lock | common on a new seat | the leg cannot run; it says which, and the two commands | T5 |
| 6 | the recorder's child process ends with an error, or one more case raises than in the baseline | edge | failure, never a pass | T6, T2 |
| 7 | the MAGREF mount gives an input or output error, a file on it reads as missing because the mount fails, or a read does not return | common on the analysis cluster | host error, no verdict; never a difference | T7 |
| 8 | a later work item changes the lock | edge | the leg cannot run until that work item has recorded the new baseline and moved the constant (B6) | T5 |
| 9 | LIQREF cannot be made to work without changing MAGREF | edge, foreseen by the backlog | the leg fails; that work item lists the differences in a todo of the ledger, records the new baseline and moves the constant (B6) | B6 |
| 10 | someone edits the baseline record on the seat's disk | pathological | not detectable by the leg; the record's file list in the ledger is what a seat compares it with | — |
| 11 | **observed 2026-12-06:** K1's test of the legs asserts the exact set of K1's three, so the suite fails as soon as a leg is added | observed | the one line is edited (B7); nothing else of K1 is touched | B7; T9 |

## 6. Red-Green seed

Red today: the gate has no leg `magref`; a tree whose MAGREF exports differ from K1's records passes it.

The repository's CI has no facility data and no baseline. In the suite the leg's one step that needs them,
recording this tree, is replaced by the test's own patching with a step that copies a made-up record; the
leg gets no argument that exists only for tests. K1's `compare` is the real one.

| Test (in `tests/gate_magref_test.py`) | Pins |
|---|---|
| T1 `test_equal_records_pass` | B1: a made-up baseline and an equal record: the leg passes and names the number of cases and files |
| T2 `test_a_changed_line_fails_without_naming_a_run` | B3: one data line of one file changed: the leg fails; the detail names the case and the kind of file; a made-up run number of five digits in the file's name does not appear in what the leg returns. Also: a case that raises now and did not in the baseline fails |
| T3 `test_version_and_date_lines_are_left_out` | B1, V2: records that differ only in those two lines pass |
| T4 `test_a_file_in_one_record_only_fails` | B3: one file more, then one file less |
| T5 `test_the_baseline_must_be_the_named_one` | B2, B4: no `magref-baseline/`; no `record.json`; another tree; a modified tree; another lock hash. Each time the leg cannot run, names which, and gives the two commands; the recording step is not called |
| T6 `test_a_failed_recorder_is_a_failure` | B4: the recording step ends with an error: the leg fails, and does not pass on an empty record |
| T7 `test_host_error_is_not_a_verdict` | B4: a case raised with one of the host's numbers; a case raised as a missing file while the probe errors, and while the probe does not answer; the recording step not ending within a short bound while the probe errors: each is a host error that names the mount and no experiment. The same cases with a probe that answers: a difference, and a failure that says the recorder did not end. A probe that says absent: the leg cannot run |
| T8 `test_the_leg_is_found_in_its_place` | B1: the gate's discovery lists `magref` after `ground-truth` and before `reference-leak`; the scratch directory is gone after a run |
| T9 K1's `test_gate_runs_the_legs_it_finds`, as edited | B7: it passes with this leg in `gate/legs/`; it fails when one of K1's three leg files is not found |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** with the seat's baseline made by the two commands at K1's tip, the leg passes on this branch.
- **G2** the leg is shown to fail: in a scratch copy of the cache, one data line of one exported file of the
  baseline changed; the leg names that case and that kind of file and no run.
- **G3** the baseline's file list equals the one K1 put in the ledger for its second record.

## 7. Mutate-once gate

Each row is applied once to the thing the test names; the observed `<test> -> N failed` is written in the
commit body; the mutation is removed before the commit. The frame is enumerated first.

| # | Clause | Test | Mutation | Must go red |
|---|---|---|---|---|
| M1 | B3 | T2 | the leg made to pass when `compare` returns differences | T2 |
| M2 | B3 | T2 | the numbers left in the listed differences | T2 |
| M3 | B2 | T5 | each of the three checks of the baseline removed, one at a time | T5, each |
| M4 | B4 | T6 | a recorder's error treated as an empty record | T6 |
| M5 | B4 | T7 | the host error reported as a failed leg; the probe not asked; the bound on the recorder removed | T7, each |
| M6 | B1 | T8 | `ORDER` set after the leak leg's; the scratch directory left | T8, both |
| M7 | B1 | T4 | the comparison limited to files present in both records | T4 |
| M8 | B7 | T9 | one of K1's three leg files hidden from the discovery, each in turn | K1's test, each |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, with
   K1's legs and the leg `magref`, each with its wall time; G1, G2 and G3 are written with the verdict.
2. What this branch adds beyond K1's branch is the two new files and the one line of `tests/gate_test.py` named in the scope, and no other: `git diff
   --stat <K1's commit that this branch holds>..HEAD`.
3. The suite passes with warnings as errors; ruff is clean on the two files with the repository's
   configuration.
4. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame and
   every change without a row.
5. K1's leg for the reference passes on this branch; nothing of the reference, and no run number, is in the
   diff, the commit messages, the branch name, the pull request's text or the leg's output.
6. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
7. The branch holds K1's passing tip, taken by one regular merge, and the gate of criterion 1 is run at or
   after that merge. The `qa/` tag is not pushed before K1 has passed. If K1's fourth attempt is rejected, this
   work item waits where it is and says so in the ledger.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`), as they bear here. *Run a new
guard on the branch it guards before trusting it:* K1's leak leg passed every made-up case and failed its
first real run. This leg is run on the facility against the seat's real baseline before the `qa/` tag (G1),
and its output is read for run numbers before it is trusted (B3). *A nine-digit hash is a check of the
build:* the same holds for a MAGREF record. It is the output of one environment, which is why the lock
file's hash is part of what names the baseline (B2), and why K1 found no difference between its two records
only after it was measured.

K1's later learnings, from its three reviews, bear on every guard and every sentence here. *A guard that
holds one shape is the defect:* before a guard is written, the shapes its input takes in the real data are
listed, and the fixture carries the real shape. *Make the guard's test see the case it claims:* after a case
is written, the guard is broken for that case alone and the test is seen to go red. *A sentence that says
every, never, always, cannot or whatever* is pinned by a named test, or reworded to what a test shows, or
marked as inferred where it stands: this is what acceptance 6 was held to, three times, in K1.


## 10. Decisions

- **D-7 — the one line of K1's test is edited here, and in the adapter's work item, in the same way.** K1 is at
  its review and is not changed for it. The edit makes K1's own sentence true: a later work item adds a leg by
  adding a file. Each later leg is ordered between K1's `ground-truth` and its `reference-leak`, which K1's
  test still asserts.
- **D-1 — the baseline is named by the tree of `quicknxs/` and the lock, not by a commit.** A commit of K1's
  branch that changes only a document makes the same exports; a record taken at any commit with that tree and
  this lock is the baseline. A record cannot say what environment it was really made in beyond the lock's
  hash, the interpreter and numpy that it records; that is as far as the leg can check.
- **D-2 — the baseline is under the seat's cache,** where the reference's expected numbers already are, so that
  no export is added to the charter. The reference's own tools read `expected/`, `direct-beam/` and the build
  record there and leave another directory alone (read in its script; not run).
- **D-3 — the leg records in a child process,** through the command K1 documented, so that what is compared
  is what that command makes and the gate's own process imports nothing of the window.
- **D-4 — the comparison is K1's and is not pinned again here** (V8). This work item pins what the leg does
  with it.
- **D-5 — moving the baseline is not this work item's.** It says how (B6), so that the work item which one day
  has to move it finds the rule in the leg and in the backlog, and does not move it silently.
- **D-6 — no overlap with the adapter's work item:** that one adds `quicknxs/liqref/`, two files of `gate/` of
  its own and a test file; this one adds a leg file and a test file. Both are cut from K1's branch.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| a leg `magref`, in its place, that passes on the baseline | B1 | T1, T3, T8; G1 | M6 |
| the baseline is the named one | B2 | T5; G3 | M3 |
| any difference fails, listed without a run | B3 | T2, T4; G2 | M1, M2, M7 |
| cannot run is a failure; host errors apart | B4 | T5, T6, T7 | M4, M5 |
| K1's test of the legs lets a leg be added | B7 | T9 | M8 |
| nothing written, nothing of a record printed | B5 | T8; acceptance 5 | M6 |
| how the baseline moves is written in the leg | B6 | read by the reviewer against this row | — |

## The branch takes K1's branch as merged (2026-12-09; work order `triage/magref-no-regression-guard-v2`)

**This is not an attempt at K3.** K3 has passed at `b57ad8f`, and nothing of its scope is built, changed or
reviewed again. The work order is on the bus only because the bus is how the Developer takes work.

**Why.** K22 and K23 are in the base, and K1's branch holds the base since 2026-12-08 (`f7ad3c6`, gated by the
Integrator). This branch is cut from K1's, and takes that line by one regular merge before its own request is
merged.

**What is done.**

1. On `feature/magref-no-regression-guard` at `b57ad8f`: one regular merge of K1's branch at `f7ad3c6`. No rebase, no squash.
2. **No conflict is expected.** This branch changed none of the files the base brought, and neither
   `pyproject.toml`, `setup.py`, `setup.cfg` nor `pixi.lock`; a merge of the two commits made without a working
   tree (`git merge-tree`) is clean (2026-12-09). **A conflict stops the work:** it is written to the campaign's
   ledger, and nothing is merged by hand.
3. The gate on the commit that moves the baseline (below), and the clean-worktree locked install.
4. `qa/magref-no-regression-guard` at that commit.

**The baseline moves, once (this plan's B6, applied).** The leg takes a seat's baseline only under the lock it
was made with, and K23 changed one line of the lock. So after the merge the leg cannot run until the baseline is
recorded again:

5. At the merge commit, in a clean checkout: a new baseline is recorded with the leg's two commands.
6. The old baseline and the new one are compared with K1's `compare`, and the outcome is written to the
   campaign's ledger before the tag. It is also the evidence that K22's two wrapped lines and K23's lines of
   the About dialog leave what MAGREF exports as it was. **If the comparison shows a difference, the work stops
   there:** the difference is written to the ledger and nothing is tagged.
7. One commit after the merge changes `BASELINE_TREE` in `gate/legs/magref.py` to the tree of `quicknxs/` at
   the merge commit, and the comment above it that says which tree it is. Nothing else.

**Declared scope.** In: the merge commit, and the one commit that moves `BASELINE_TREE` and its comment. Out: every other content of every file; any change to what
K3 built.

**Acceptance.**

1. Two commits beyond `b57ad8f`: the merge, with the parents `b57ad8f` and `f7ad3c6`; then one commit that changes `BASELINE_TREE` and its comment in `gate/legs/magref.py`, and no other line of any file.
2. `git diff f7ad3c6..<the tag> --stat` names what this branch added to K1's and no other file; `git diff
   b57ad8f..<the merge commit> --stat` names what K1's branch brought: K22's and K23's files, and `pixi.lock`.
3. `pixi.lock` at the tag is byte for byte K1's at `f7ad3c6`.
4. `pixi run gate` returns zero at the tag, each leg with its wall time; the locked install from a clean
   worktree returns zero.
5. No `todo.md` is in the tree at the tag.
6. `BASELINE_TREE` is the tree of `quicknxs/` at the tag (`git rev-parse <the tag>:quicknxs`).
7. The campaign's ledger holds, written before the tag, the comparison of the old baseline with the new one:
   no difference. K3's leg is among the legs that pass at the tag, with the new baseline.

## Revision history

- **2026-12-09 (A-76): the branch takes K1's branch as merged.** A work order on the bus (`triage/magref-no-regression-guard-v2`) that is not an attempt: the section above.
- **v1 — 2026-12-06 (A-14):** staged, not dispatched. Sealed against K1's branch at `13f9f22`: the recorder, the
  comparison, the legs' interface and the tree of `quicknxs/` were read there. If K1 is rejected and its
  branch changes, the seal is made again; the leg's constant is the tree of `quicknxs/` at the tip K1 passes
  with.
- **v1 sealed again — 2026-12-06 (A-20), against K1's branch at `3ee6743`** (K1's v2 as built; not yet passed).
  The tree of `quicknxs/` is the one this plan names (V6), so the leg's constant stands. K1's v2 changed three
  things this plan stands on. A record no longer depends on where the clone is (V1), so a seat makes the
  baseline from any directory of that tree. The function that told a host error is gone; what is the host's
  is now a set of numbers and a bounded probe (V5). And every child of the gate has a bound. B4, row 7, T7 and
  M5 follow: the recorder's child has a bound, and a case that raised where the baseline exported is looked at
  for the host's fault before it is called a difference, because the recorder writes a failing mount as a
  missing file. Line numbers of section 2 read again at `3ee6743`. Sealed once more only if K1 passes with
  another tip.
- **v1 sealed once more — 2026-12-06 (A-23), against K1's branch at `37af210`** (K1's v3 as built; not yet
  passed). The tree of `quicknxs/` is unchanged, so the leg's constant stands. The recorder and the runner
  changed one sentence of description each; the probe this plan uses has the same four answers and moved
  (V5). Nothing else of section 2 moved.
- **v1 dispatched — 2026-12-06 (A-26), attempt 1 of 3,** on the maintainer's word, after K1's fourth attempt
  and before K1 has passed (the ledger holds the words). The branch is cut from `37af210` and takes K1's passing
  tip by a merge before its `qa/` tag (the header's base line, acceptance 2 and 7). B5 now says what a test
  shows. Section 9 takes in K1's later learnings.
- **v1 amended at build — 2026-12-06 (A-28), on the Developer's decision request (D-24):** the leg was built and
  passes, and the gate failed on K1's own test of the legs, which asserts the exact set of K1's three. The
  declared scope is widened by that one line (the scope's item 3, B7, T9, M8, row 11, acceptance 2, D-7). Still
  v1, attempt 1 of 3: nothing was gated.
