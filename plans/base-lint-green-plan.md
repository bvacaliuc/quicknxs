# Plan: `base-lint-green` — the base's own lint passes, and the CI's pixi is held at the version the lock is kept with

**Campaign:** `liqref` · **Leaf:** `base-lint-green` (K22; refs `triage/base-lint-green-v2`, `feature/base-lint-green`, `qa/base-lint-green`) ·
**Status:** v2 dispatched 2026-12-07, attempt 2 of 3. v1 was built at `e5f888a` and passed (draft request #23); v2 adds one thing the maintainer asked for after that, and changes nothing v1 built ·
**Base:** `feature/liqref` @ `fbd8672`: the feature branch is cut from the base itself, not from a work item; v2 continues it from `e5f888a` ·
**PR:** draft request #23 into `feature/liqref` on the fork; only the human merges; the maintainer merges it before K1's request ·
**Requirement:** none of R1 to R17: the base's own hygiene, asked by the maintainer · **Review domains:** test (block), design (advise) ·
**Gate:** the base has no `pixi run gate` yet (K1 brings it). What is run instead is in section 8.

Campaign: liqref

## Declared scope

**In.** Three files.

1. `quicknxs/qreduce.py`: the two entries `subtract_background` and `offspec_flux_floor` of
   `Reflectivity._OPTIONS_DESCRTIPTION` (lines 2775 and 2776 at the base). Each string is written as adjacent
   literals inside parentheses, so that no line is longer than the lint allows. The value of each is unchanged.
   **Built at `e5f888a` and passed; v2 does not touch it again.**
2. **(v2)** `.github/workflows/ci.yml`: the two `prefix-dev/setup-pixi` steps (jobs `lint` and `test`).
   `.github/workflows/update-lockfile.yml`: its one `prefix-dev/setup-pixi` step. Each of the three steps gets
   the key `pixi-version: v0.60.0` under `with:`, and one comment line above the key that says why.

**Out.**

- Every other line of those files and every other file. No test file is added: `quicknxs/qreduce.py` is the
  reduction MAGREF runs on, and this work item changes how two strings are written, not what any code does.
- `pixi.lock` and `pyproject.toml`: not touched. The lock stays at the format it has (the maintainer's word).
- The action's own version and the other actions the workflows pin; the workflows' triggers, jobs and steps.
- Running `update-lockfile.yml`: a run of it opens a pull request against another branch. It is changed, not run.
- The open monthly request for a lock update, and the copy of the workflows on the repository's default
  branch: the pin reaches them when the maintainer merges onward.
- `quicknxs_v1.egg-info/`, which an install rewrites: restored after an install, never committed.
- Anything of the campaign's reference.

## 1. Request and symptom

The repository's CI job `lint` is red on the base and has been since before the campaign: `pixi run ruff check
quicknxs/` reports two lines of `quicknxs/qreduce.py` longer than 120 characters. Every branch cut from the base
carries them, so K1's draft request shows a red check that is not K1's. The maintainer asked for a work item
that fixes the two lines and can be merged before K1.

The same CI log carries a warning: the lock file is in an older format than the pixi the CI installs writes. The
maintainer keeps the lock in that format on purpose, and after v1 was built asked that the CI's pixi be held at
the version that writes it, 0.60.0 (v2).

## 2. Verified facts (2026-12-07; the base `fbd8672`)

| # | Fact | Where |
|---|---|---|
| V1 | The lint's limit is 120 characters; the rules selected are E, F and W | `pyproject.toml:86-90` |
| V2 | CI runs `pixi run ruff check quicknxs/` in its job `lint` and `pixi run pytest --cov=quicknxs --cov-report=xml` in its job `test`, on pushes to the branches the workflow lists, `feature/**` among them | `.github/workflows/ci.yml:10-22, 50-51, 74-75` |
| V3 | The two lines: `subtract_background='…'`, 184 characters, and `offspec_flux_floor='…'`, 211 characters; each is one keyword of the `dict(` that begins at line 2763, the class's `_OPTIONS_DESCRTIPTION` | `quicknxs/qreduce.py:2763, 2775, 2776` |
| V4 | The descriptions are read as strings by the options' machinery; nothing depends on how the literal is written in the source | `quicknxs/qreduce.py:313-320` |
| V5 | No other finding: ruff reports these two lines and nothing else on `quicknxs/` at the base | the CI log the maintainer quoted; v1's delivery |
| V6 | The workflows hold three `prefix-dev/setup-pixi` steps: two in `ci.yml` (jobs `lint` and `test`, each `with: cache: true`) and one in `update-lockfile.yml` (`with: cache: false`). None names a pixi version, so each installs the newest pixi | `.github/workflows/ci.yml:45-48, 69-72`; `.github/workflows/update-lockfile.yml` (the step "Set up pixi") |
| V7 | The action, at the commit the workflows pin, has the input `pixi-version` ("Version of pixi to install"), and uses `pixi install --locked` when a lock file is present | the action's `action.yml` at `a0af7a2` |
| V8 | The lock at the base is in format 6 (`version: 6`, its first line). The CI's unpinned pixi (0.86.0 in the run on `e5f888a`: the step prints `Pixi version: 0.86.0`) says so in both jobs of every run: "the lock file is up-to-date but uses an older format (v6), run `pixi lock` to upgrade to v7" | `pixi.lock:1`; the log of the run of `ci.yml` on `e5f888a`, read 2026-12-07 |
| V9 | The monthly workflow runs `pixi update` and opens a pull request with the rewritten lock. Unpinned, it writes the newer format: the open monthly request's lock begins `version: 7` | `.github/workflows/update-lockfile.yml`; the branch `chore/update-pixi-lockfile` |

## 3. Design — behaviours

| # | Behaviour | Values |
|---|---|---|
| B1 | **The two strings are wrapped.** Each is written as adjacent string literals inside one pair of parentheses, on lines of at most 120 characters. No `+`, no call, no change of quote style beyond what the split needs | — |
| B2 | **The two values are what they were.** Read from the source of the base and of the branch with Python's `ast`, the value of each of the two keywords is equal, character for character; so is every other keyword of that `dict(`, and the number of keywords | the two keywords; every other keyword of the same call |
| B3 | **Nothing else changes.** `git diff fbd8672..HEAD` touches the three files of the declared scope only: in `quicknxs/qreduce.py` only the lines of those two entries, in the two workflow files only the added lines of B5 | — |
| B4 | **The lint passes.** `pixi run ruff check quicknxs/` returns zero | — |
| B5 | **(v2) The CI's pixi is held at 0.60.0.** Each of the three steps of V6 has, under `with:` and above its `cache:` key, the comment line `# Held at the pixi that writes pixi.lock in format 6 (the maintainer's choice for the lock).` and below it the key `pixi-version: v0.60.0`. Six added lines in all, no line changed or removed | the three steps: `ci.yml` job `lint`, `ci.yml` job `test`, `update-lockfile.yml` job `update-lockfile` |
| B6 | **(v2) The CI runs with it.** In the run of `ci.yml` on the branch, both jobs install pixi 0.60.0, both succeed, and the warning of V8 is in neither job's log | the two jobs `lint` and `test` |

## 4. Files to change

| File | What |
|---|---|
| `quicknxs/qreduce.py` | the two entries of B1 (done at `e5f888a`) |
| `.github/workflows/ci.yml` | B5, two steps |
| `.github/workflows/update-lockfile.yml` | B5, one step |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a character of a description is lost or added in the wrapping (a space at a join) | common when a string is split by hand | the comparison of B2 shows it; the branch is not tagged | B2; G1 |
| 2 | the wrapped lines are still too long, or a new finding appears | edge | ruff is not zero; the branch is not tagged | B4; G2 |
| 3 | an editor or a formatter changes other lines of a file | common | the diff shows more than the declared lines; they are taken out again | B3; G3, G5 |
| 4 | an install rewrites the tracked build metadata or the lock | common | restored, not committed; the lock's hash is the base's | Declared scope; G3 |
| 5 | MAGREF's output changes | not expected: no value changes | the suite passes as at the base; the campaign's MAGREF records are of the tree of `quicknxs/` at K1's tip and are not this work item's | G4 |
| 6 | one of the three steps is missed, or the key is put outside `with:` | common | G5's counts are not 2 and 1, or the job installs the newest pixi and the warning is still in its log | B5, B6; G5, G6 |
| 7 | pixi 0.60.0 cannot install the base's environment in the CI (the action, the lock or the manifest refuses it) | edge | the job fails; the branch is not tagged; it is reported as found, with the log. The version is the maintainer's choice: no other version is tried, and nothing else is changed to make it pass | B6; G6 |
| 8 | the monthly workflow still runs without the pin | not this work item's: a scheduled workflow runs from the default branch's copy of the file | said in the request's text (acceptance 10) | — |

## 6. Red-Green seed

No test is added (the declared scope). What shows each behaviour is run on the branch and written, with its
output, in the commit body and with the verdict:

- **G1 (B2)** a few lines of Python that parse `quicknxs/qreduce.py` of `fbd8672` and of the branch with `ast`,
  find the `dict(` call assigned to `_OPTIONS_DESCRTIPTION` in the class `Reflectivity`, and compare the
  keywords and their values: equal in number, in names and in every value. Run first on the base against
  itself (equal), and shown to fail on a scratch copy with one character changed in one of the two strings.
- **G2 (B4)** `pixi run ruff check quicknxs/` returns zero on the branch; on the base it reports the two lines.
- **G3 (B3)** `git diff --stat fbd8672..HEAD` lists the three files of the declared scope only; `git diff
  fbd8672..HEAD -- quicknxs/qreduce.py` shows only the lines of the two entries; `git diff --quiet
  fbd8672..HEAD -- pixi.lock pyproject.toml` is quiet.
- **G4** the suite: `pixi run pytest` passes and collects as many tests as at the base.
- **G5 (B5)** `git diff e5f888a..HEAD` is six added lines in the two workflow files and nothing else; `grep -c
  'pixi-version: v0.60.0'` gives 2 for `ci.yml` and 1 for `update-lockfile.yml`; in each place the key is in the
  `with:` block of a `prefix-dev/setup-pixi` step, at the indentation of its `cache:` key.
- **G6 (B6)** the run of `ci.yml` on the pushed commit, read with `gh run view --log`: in each of the two jobs
  the step "Set up pixi environment" prints `Pixi version` as `0.60.0`; the words `older format` are nowhere
  in the log; both jobs succeed. For contrast, the run on `e5f888a` prints `0.86.0` and has the warning in both
  jobs.

## 7. Mutate-once gate

| # | Clause | Observation | Mutation | Shown |
|---|---|---|---|---|
| M1 | B2 | G1 | one character dropped at a join of one of the two strings, in a scratch copy | G1 reports the keyword and that the values differ |
| M2 | B4 | G2 | one wrapped line joined again | ruff reports it |
| M3 | B5 | G5 | one of the three keys removed, in a scratch copy | the counts are no longer 2 and 1 |

B6 has no mutation that can be run on the host: what tells its two states apart is the pair of CI runs in G6.

## 8. Acceptance criteria

1. `pixi run ruff check quicknxs/` returns zero on the branch.
2. G1's comparison says equal, and is in a commit body with its output; M1 is shown.
3. `git diff --stat fbd8672..HEAD` lists the three files of the declared scope only; the lock file and
   `pyproject.toml` are byte for byte the base's.
4. `pixi run pytest` passes with as many tests collected as at the base.
5. The repository's CI on the pushed branch: `lint` and `test` both green.
6. Nothing of the reference is in the diff, the commit messages, the branch name or the pull request's text.
7. The pull request says that it is to be merged before K1's request, and that K1's branch then takes the base
   by one regular merge.
8. **(v2)** G5 holds: six added lines, three keys, in the three steps of V6.
9. **(v2)** G6 holds on the commit that is tagged: pixi 0.60.0 in both jobs, no warning about the lock's format,
   both jobs green.
10. **(v2)** The pull request's text says what the pin is for, that `update-lockfile.yml` was changed and not
    run, and that the monthly workflow runs from the default branch's copy, so the pin holds there only once it
    is merged there.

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
- **D-5 — (v2) the version is the maintainer's.** 0.60.0 is the pixi the maintainer keeps the lock with; it
  writes format 6. The plan names no other version and gives no rule for choosing one.
- **D-6 — (v2) all three steps, the monthly one too.** The two CI steps only read the lock; the monthly step
  rewrites it. Unpinned, it is the one that would change the lock's format (V9).
- **D-7 — (v2) a comment at each key.** A version held on purpose looks like a stale one to the next reader;
  the comment says it is on purpose and what it is tied to.
- **D-8 — (v2) why this is v2 and not a new work item.** The maintainer asked for the pin as part of this
  work item, to merge one request before K1. v1 passed as built; v2 is the same branch, two more files.

## Clause, observation, mutation (the table the gate audits)

| Clause | Behaviour | Observation | Mutation |
|---|---|---|---|
| the two strings wrapped | B1 | G2, G3 | M2 |
| their values, and every other value of the call, unchanged | B2 | G1 | M1 |
| nothing else changes | B3 | G3, G5 | — |
| the lint passes | B4 | G2 | M2 |
| the three steps hold pixi at 0.60.0 | B5 | G5 | M3 |
| the CI runs with it, without the warning | B6 | G6 | — (the two runs of G6) |

## Revision history

- **v1 — 2026-12-07, dispatched, attempt 1 of 3.** Asked by the maintainer when K1's draft request showed
  the base's red lint; the backlog's row K22. Read at the base `fbd8672`. Built at `e5f888a`; passed; draft
  request #23.

### v2 — 2026-12-07, dispatched, attempt 2 of 3: the pixi pin, added by the maintainer after v1 passed

Not a rejection: v1 passed. The maintainer then asked that the CI's pixi be held at 0.60.0 within this work
item. New in this text: scope item 2, V6 to V9, B5, B6, failure modes 6 to 8, G5, G6, M3, acceptance 8 to 10,
D-5 to D-8. B3, G3 and acceptance 3 now name three files. Nothing of v1's build is changed: the branch
continues from `e5f888a`.
