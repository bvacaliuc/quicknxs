# Plan: `magref-baseline-tied-to-packages` — the MAGREF baseline is tied to the packages of the lock, not to the project's own entry in it

**Campaign:** `liqref` · **Leaf:** `magref-baseline-tied-to-packages` (K24; refs `triage/magref-baseline-tied-to-packages`, `feature/magref-baseline-tied-to-packages`, `qa/magref-baseline-tied-to-packages`) ·
**Status:** v1 dispatched 2026-12-09, attempt 1 of 3 ·
**Base:** K3's branch at `bef0eca`: K3's passing tip with K1's merged branch in it and the baseline moved once; gated by the Integrator on 2026-12-09. The feature branch is cut from that commit ·
**PR:** draft; stacked on K3's request #24; only the human merges ·
**Requirement:** R2's guard, kept usable: a change of the project's own metadata no longer stops the leg on every seat · **Review domains:** test (block), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Three existing files, in the places named.

1. `gate/magref_baseline.py` (K1's): one new function, the hash of the lock's packages, and one new field of
   the record (B1, B2).
2. `gate/legs/magref.py` (K3's): the one check of the baseline against the lock (B3, B4).
3. `tests/gate_magref_test.py` (K3's): new tests; and the one value of its fifth test that pins the old check
   (B5).

**Out.**

- Every other file. `BASELINE_TREE` is not changed, and no baseline is recorded again by this work item.
- What the baseline is compared with (K1's `compare`), the cases, the host's faults: K3's, as they are.
- A lock in another format than 6. The lock stays at format 6 (the maintainer's decision of 2026-12-07); a lock
  of another format is refused by name (B1).
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

K3's leg takes a seat's baseline only if the baseline's recorded hash of `pixi.lock` is the hash of the tree's
lock, the whole file's. The lock also holds the project's own entry, with a hash of its packaging files and its
version. K23 changed two licence keys in `pyproject.toml`: no package of the environment changed, the lock's
hash did, and the leg could not run on any seat until each had recorded its baseline again (done once, by
K3's rule B6, on 2026-12-09). The maintainer marked this work item on 2026-12-07: the tie becomes the lock
without the project's own entry, on both sides.

## 2. Verified facts (2026-12-09; K3's branch at `bef0eca`)

| # | Fact | Where |
|---|---|---|
| V1 | **The check.** The leg cannot run when the record's `lock_sha256` is not the SHA-256 of this tree's `pixi.lock`: "the baseline was made under another lock than this tree's pixi.lock" | `gate/legs/magref.py:113-118` |
| V2 | **The record.** `provenance()` writes, among others, `commit`, `quicknxs_tree`, `quicknxs_tree_modified` and `lock_sha256`, the hash of the whole lock file. The lock file itself is not kept with the record | `gate/magref_baseline.py:149-165` |
| V3 | **The lock.** Its first line is `version: 6`. Under the top-level key `packages:` each entry begins with a line `- ` in the first column. The project's own entry begins with `- pypi: ./` and holds its name, its version, a `sha256`, `requires_python` and `editable`; the next entry begins with the next line `- ` in the first column. Under `environments:` one line, indented, names `- pypi: ./` | `pixi.lock:1, 244, 2845-2851` |
| V4 | **What changed with K23:** the `sha256` line of that entry, and no other line of the lock | the Integrator's check of K1's merge, 2026-12-09; `git diff c4b04b3 f7ad3c6 -- pixi.lock` |
| V5 | **A test pins the old check:** the fifth test of K3's file writes a record whose `lock_sha256` is sixty-four ones and asks for "made under another lock" | `tests/gate_magref_test.py:254-272` |
| V6 | **A record names its commit,** so the lock it was made under can be read from the repository: `git show <commit>:pixi.lock` | V2 |

## 3. Design — behaviours

"Values" are the values a guard's test takes; each one named is taken by a test.

| # | Behaviour | Values |
|---|---|---|
| B1 | **The hash of the lock's packages.** One function of `gate/magref_baseline.py` takes the bytes of a lock and returns the SHA-256 of them without the project's own entry: without the lines from the top-level line `- pypi: ./` up to, and not with, the next line that begins `- ` in the first column, or up to the end. A lock whose first line is not `version: 6` is refused, the format named. A lock with more than one such entry is refused. A lock without one gives the hash of the whole file | on a made-up lock of format 6 with three entries, the project's own in the middle: its `sha256` line changed (the same hash); its version line changed (the same); a line added inside it (the same); another entry's `sha256` changed (another hash); another entry's first line changed (another); an entry added (another); the indented line under `environments:` taken out (another: it is not part of the entry); the project's entry last in the file (the same as when its `sha256` changes); no such entry (the hash of the whole file); two such entries (refused); a first line `version: 7` (refused, with "7" in the text) |
| B2 | **The record holds it.** `provenance()` writes `lock_packages_sha256` beside `lock_sha256`, which stays | a record made by the recorder in a made-up repository: both fields, each the hash it names |
| B3 | **The leg's check is on the packages.** The leg takes this tree's lock and the record's side of the tie, and cannot run when the two differ: "the baseline was made under other packages than this tree's pixi.lock holds". The record's side is its `lock_packages_sha256` where it has one | a record with the field equal to this tree's (taken); with another value (cannot run, the sentence) |
| B4 | **A record made before this work item is read by its own lock.** Where the record has no `lock_packages_sha256`, the leg reads the lock of the commit the record names from the repository, holds it to the record's `lock_sha256`, and takes the hash of its packages. It cannot run, and says which, when the commit is not in the repository, when the commit holds no lock, or when that lock's hash is not the record's | a record without the field whose commit's lock differs from this tree's in the project's `sha256` line and in nothing else (taken: K23's case); whose commit's lock differs in another entry (cannot run, B3's sentence); whose `lock_sha256` is not the hash of its commit's lock (cannot run, saying that the record and its commit do not agree); whose commit is not in the repository (cannot run, saying so); whose commit holds no `pixi.lock` (cannot run, saying so) |
| B5 | **K3's fifth test keeps what it asks, in the new terms:** a record whose `lock_sha256` is made up is a record that its commit does not agree with (B4's third value). The other values of that test, and the other tests of K3, pass as they are; if one cannot, the work stops and the campaign's ledger says which and why | the test file's other tests, unchanged |

## 4. Files to change

| File | What |
|---|---|
| `gate/magref_baseline.py` (K1's) | the function of B1; `lock_packages_sha256` in `provenance()` (B2) |
| `gate/legs/magref.py` (K3's) | the check of `baseline(ctx)` (B3, B4); the module's description |
| `tests/gate_magref_test.py` (K3's) | T1 to T3, added; the one value of its fifth test (B5) |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | the project's own metadata changes and no package does (K23's case) | common | the seat's baseline stays valid; the leg runs | B1, B4; T1, T3; G2 |
| 2 | a package's version or hash changes | common | the leg cannot run, and names the lock | B1, B3; T1, T2; G2 |
| 3 | a baseline recorded before this work item | common, on every seat today | read by the lock of its own commit | B4; T3; G1 |
| 4 | a record that does not agree with its commit's lock | pathological | cannot run, saying so | B4; T3 |
| 5 | the record's commit is not in this clone | edge | cannot run, saying so; the two commands that record a baseline are given, as today | B4; T3 |
| 6 | a lock in another format | edge | refused by name; the lock stays at format 6 | B1; T1 |
| 7 | MAGREF's exports change | — | K3's comparison, untouched | Declared scope |

## 6. Red-Green seed

Every number and every name in the tests is made up.

| Test | Pins |
|---|---|
| T1 `test_the_hash_of_the_locks_packages` | B1: each value |
| T2 `test_the_record_and_the_leg_are_tied_by_the_packages` | B2, B3: each value |
| T3 `test_a_record_made_before_is_read_by_its_own_lock` | B4: each value, in a made-up repository with two commits |

On the facility, by the Developer and again by the Integrator, written with the verdict:

- **G1** the gate passes at the tag with the seat's baseline as it is, recorded before this work item: no
  baseline is recorded again.
- **G2** in a scratch copy of the tree: with the `sha256` line of the project's own entry changed in the lock,
  the leg runs and passes; with another entry's `sha256` changed, the leg cannot run and its text names the
  lock.

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M1 | B1 | T1 | only the entry's `sha256` line left out (a changed version then changes the hash); the entry's end taken one line late (the next entry's first line is lost); the indented line under `environments:` left out too; a second entry not refused; the format not looked at | T1, each |
| M2 | B2 | T2 | the new field not written; the whole file's hash written under the new name | T2, each |
| M3 | B3 | T2 | the whole file's hashes compared, as before; a record's field not looked at | T2 or T3, each |
| M4 | B4 | T3 | the commit's lock not held to the record's `lock_sha256`; a commit that is not there taken as agreeing; this tree's lock read in place of the commit's | T3, each |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, each
   leg with its wall time; G1 and G2 are written with the verdict.
2. What this branch adds beyond `bef0eca` is in the three files named, and in no other:
   `git diff --stat bef0eca..HEAD`. `BASELINE_TREE` is the one of `bef0eca`.
3. In `tests/gate_magref_test.py`, the lines taken away are in the fifth test's value for a made-up lock hash,
   and nowhere else.
4. The suite passes with warnings as errors and lists no fewer tests than its base plus the new ones; ruff is
   clean on the changed files with the repository's configuration.
5. Every row of section 7 has its observed result in a commit body; the mutation ledger lists the frame, where
   each value of section 3 is taken, and every change without a row.
6. K1's leg for the reference passes on this branch: nothing of the reference is in what any commit adds, in
   the names of its paths, in the commit messages, the branch name or the pull request's text.
7. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
8. No `todo.md` is in the tree at the tag.

## 9. Learnings relied on

From this campaign's merge of K22 and K23: the tie to the whole lock stopped the leg on every seat for a
change that touched no package (the finding in the campaign's ledger). From the two caps: the changed check is
written beside the standing things it acts with: K3's fifth test, which pins the old sentence (V5; its value
is kept in the new terms, B5), and the baselines every seat holds today (B4; G1 shows one is still taken). A
record is not trusted by its own word alone: where it is read through its commit, the commit's lock is held
to the hash the record wrote.

## 10. Decisions

- **D-1 — the project's own entry is left out as lines, not parsed.** The gate reads the lock as text and has
  no parser for it; format 6 puts each entry at the first column (V3). A lock of another format is refused by
  name, and the lock stays at format 6.
- **D-2 — the whole entry is left out, not only its hash.** Its version carries the count of commits and moves
  whenever the lock is written again; its other lines are the project's metadata too.
- **D-3 — a baseline made before stays valid, read by its own commit's lock.** Every seat recorded one on
  2026-12-09. Asking each to record again would be the stop this work item removes.
- **D-4 — `lock_sha256` stays in the record.** It is what holds an older record to its commit, and it costs
  nothing.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test or observation | Mutation |
|---|---|---|---|
| the hash of the lock's packages leaves the project's own entry out, and nothing else | B1 | T1 | M1 |
| the record holds it | B2 | T2 | M2 |
| the leg's check is on the packages | B3 | T2; G2 | M3 |
| a record made before is read by its own commit's lock | B4 | T3; G1 | M4 |
| K3's tests keep what they ask | B5 | the test file's other tests, unchanged | — |

## Revision history

- **v1 — 2026-12-09 (A-85), dispatched, attempt 1 of 3.** Written against K3's branch at `bef0eca`, after K3's
  baseline had moved once and the Integrator had gated it.
