# Plan: `base-lint-green` — the base's own lint passes: two long lines of option descriptions are wrapped, and their values are unchanged

**Campaign:** `liqref` · **Leaf:** `base-lint-green` (K22; refs `triage/base-lint-green`, `feature/base-lint-green`, `qa/base-lint-green`) ·
**Status:** dispatched 2026-12-07 as v1, attempt 1 of 3 ·
**Base:** `feature/liqref` @ `fbd8672`: the feature branch is cut from the base itself, not from a work item ·
**PR:** draft into `feature/liqref` on the fork; only the human merges; the maintainer merges it before K1's request ·
**Requirement:** none of R1 to R17: the base's own hygiene, asked by the maintainer · **Review domains:** test (block), design (advise) ·
**Gate:** the base has no `pixi run gate` yet (K1 brings it). What is run instead is in section 8.

Campaign: liqref

## Declared scope

**In.** One file, two entries.

1. `quicknxs/qreduce.py`: the two entries `subtract_background` and `offspec_flux_floor` of
   `Reflectivity._OPTIONS_DESCRTIPTION` (lines 2775 and 2776 at the base). Each string is written as adjacent
   literals inside parentheses, so that no line is longer than the lint allows. The value of each is unchanged.

**Out.**

- Every other line of that file and every other file. No test file is added: the file is the reduction MAGREF
  runs on, and this work item changes how two strings are written, not what any code does.
- `pixi.lock` and `pyproject.toml`: not touched. The lock stays at the format it has (the maintainer's word).
- The CI workflows: the notice about the lock's format in the CI log is a separate question, with the
  maintainer.
- `quicknxs_v1.egg-info/`, which an install rewrites: restored after an install, never committed.
- Anything of the campaign's reference.

## 1. Request and symptom

The repository's CI job `lint` is red on the base and has been since before the campaign: `pixi run ruff check
quicknxs/` reports two lines of `quicknxs/qreduce.py` longer than 120 characters. Every branch cut from the base
carries them, so K1's draft request shows a red check that is not K1's. The maintainer asked for a work item
that fixes the two lines and can be merged before K1.

## 2. Verified facts (2026-12-07; the base `fbd8672`)

| # | Fact | Where |
|---|---|---|
| V1 | The lint's limit is 120 characters; the rules selected are E, F and W | `pyproject.toml:86-90` |
| V2 | CI runs `pixi run ruff check quicknxs/` in its job `lint` and `pixi run pytest --cov=quicknxs --cov-report=xml` in its job `test`, on pushes to the branches the workflow lists | `.github/workflows/ci.yml:10-22, 50-51, 74-75` |
| V3 | The two lines: `subtract_background='…'`, 184 characters, and `offspec_flux_floor='…'`, 211 characters; each is one keyword of the `dict(` that begins at line 2763, the class's `_OPTIONS_DESCRTIPTION` | `quicknxs/qreduce.py:2763, 2775, 2776` |
| V4 | The descriptions are read as strings by the options' machinery; nothing depends on how the literal is written in the source | `quicknxs/qreduce.py:313-320` |
| V5 | No other finding: ruff reports these two lines and nothing else on `quicknxs/` at the base | the campaign's ledger, `todo-subject-base-lint-red.md`; the CI log the maintainer quoted |

## 3. Design — behaviours

| # | Behaviour | Values |
|---|---|---|
| B1 | **The two strings are wrapped.** Each is written as adjacent string literals inside one pair of parentheses, on lines of at most 120 characters. No `+`, no call, no change of quote style beyond what the split needs | — |
| B2 | **The two values are what they were.** Read from the source of the base and of the branch with Python's `ast`, the value of each of the two keywords is equal, character for character; so is every other keyword of that `dict(`, and the number of keywords | the two keywords; every other keyword of the same call |
| B3 | **Nothing else changes.** `git diff fbd8672..HEAD` touches `quicknxs/qreduce.py` only, and in it only the lines of those two entries | — |
| B4 | **The lint passes.** `pixi run ruff check quicknxs/` returns zero | — |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/qreduce.py` | the two entries of B1 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a character of a description is lost or added in the wrapping (a space at a join) | common when a string is split by hand | the comparison of B2 shows it; the branch is not tagged | B2; G1 |
| 2 | the wrapped lines are still too long, or a new finding appears | edge | ruff is not zero; the branch is not tagged | B4; G2 |
| 3 | an editor or a formatter changes other lines of the file | common | the diff shows more than the two entries; they are taken out again | B3; G3 |
| 4 | an install rewrites the tracked build metadata or the lock | common | restored, not committed; the lock's hash is the base's | Declared scope; G3 |
| 5 | MAGREF's output changes | not expected: no value changes | the suite passes as at the base; the campaign's MAGREF records are of the tree of `quicknxs/` at K1's tip and are not this work item's | G4 |

## 6. Red-Green seed

No test is added (the declared scope). What shows each behaviour is run on the branch and written, with its
output, in the commit body and with the verdict:

- **G1 (B2)** a few lines of Python that parse `quicknxs/qreduce.py` of `fbd8672` and of the branch with `ast`,
  find the `dict(` call assigned to `_OPTIONS_DESCRTIPTION` in the class `Reflectivity`, and compare the
  keywords and their values: equal in number, in names and in every value. Run first on the base against
  itself (equal), and shown to fail on a scratch copy with one character changed in one of the two strings.
- **G2 (B4)** `pixi run ruff check quicknxs/` returns zero on the branch; on the base it reports the two lines.
- **G3 (B3)** `git diff --stat fbd8672..HEAD` lists `quicknxs/qreduce.py` only; `git diff fbd8672..HEAD` shows
  only the lines of the two entries; `git diff --quiet fbd8672..HEAD -- pixi.lock pyproject.toml` is quiet.
- **G4** the suite: `pixi run pytest` passes and collects as many tests as at the base.

## 7. Mutate-once gate

| # | Clause | Observation | Mutation | Shown |
|---|---|---|---|---|
| M1 | B2 | G1 | one character dropped at a join of one of the two strings, in a scratch copy | G1 reports the keyword and that the values differ |
| M2 | B4 | G2 | one wrapped line joined again | ruff reports it |

## 8. Acceptance criteria

1. `pixi run ruff check quicknxs/` returns zero on the branch.
2. G1's comparison says equal, and is in a commit body with its output; M1 is shown.
3. `git diff --stat fbd8672..HEAD` lists `quicknxs/qreduce.py` only; the lock file and `pyproject.toml` are
   byte for byte the base's.
4. `pixi run pytest` passes with as many tests collected as at the base.
5. The repository's CI on the pushed branch: `lint` and `test` both green.
6. Nothing of the reference is in the diff, the commit messages, the branch name or the pull request's text.
7. The pull request says that it is to be merged before K1's request, and that K1's branch then takes the base
   by one regular merge.

## 9. Learnings relied on

From K1 (the ledger's `plans/liqref-engine-environment-learning.md`): push the branch early and read the
repository's CI before the `qa/` tag; here the CI's two jobs are the acceptance. A sentence that says "no value
changes" is shown by the command that would falsify it (G1), not by reading the diff.

## 10. Decisions

- **D-1 — the file is MAGREF's, and it is edited on the maintainer's word.** The campaign changes nothing of
  MAGREF unless LIQREF cannot work otherwise. This is not that case: it is the base's own lint, asked by the
  maintainer, and it changes how two strings are written and no value (B2).
- **D-2 — adjacent literals in parentheses, nothing cleverer.** It is the form the file's neighbours can be
  read with, and `ast` gives the same string for it.
- **D-3 — no new test.** A test that pins two description strings would be a second copy of them. The
  comparison across the two commits is the check that matters, once.
- **D-4 — after the merge.** When the maintainer has merged this into the base, K1's branch and every open
  work item's branch take the base by one regular merge; that is asked where each of them is planned, not
  here.

## Clause, observation, mutation (the table the gate audits)

| Clause | Behaviour | Observation | Mutation |
|---|---|---|---|
| the two strings wrapped | B1 | G2, G3 | M2 |
| their values, and every other value of the call, unchanged | B2 | G1 | M1 |
| nothing else changes | B3 | G3 | — |
| the lint passes | B4 | G2 | M2 |

## Revision history

- **v1 — 2026-12-07 (A-37), dispatched, attempt 1 of 3.** Asked by the maintainer when K1's draft request showed
  the base's red lint; the backlog's row K22. Read at the base `fbd8672`.
