# todo — `liqref-leak-leg-unreadable-content` (K21) v2 rejected at the review gate (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-leak-leg-unreadable-content`), not a plan revision (D-20). Gated commit:
`24f3cd2` (`qa/liqref-leak-leg-unreadable-content`), **attempt 2 of 3: the next is the last before the cap.** The work
order: the plan at `triage/liqref-leak-leg-unreadable-content-v2`. Every blocking item cites the clause it fails;
everything else is advisory. Every token below is made up; nothing of the reference.

**Both blocking items are in the tests, not in the leg.** The leg does what B1, B1.1 and B1.2 ask; two values of the
plan are not taken by a test, so a regression of each would pass. The fix is two test cases and two lines of a commit
message's ledger; `gate/leak.py` need not change for them.

## What v2 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 557 s; suite 349 passed (368.8 s); ground
  truth 45 identical (25.6 s); reference leak 0 findings (155.5 s); the tree unchanged. The leak leg shown to fail: a
  scratch commit adding a run of the reference in a list → FAIL, 2 findings, no token in the text. The leg's token
  check: 0 unknown. CI on `24f3cd2`: `test` success, `codecov/project` and `codecov/patch` success (`lint`: the base's
  two lines of `quicknxs/qreduce.py`, which K22 mends).
- **v1's two items give the opposite result** (reproduced by the Integrator and by the security review): with a base
  directory that cannot be searched, the leg finds what K1's tip found and shows no token; with an untracked file in a
  directory git cannot list, the leg cannot run under `LANGUAGE=de` and `LC_ALL=fr_FR.UTF-8` as in English.
- **B1.1 and B1.2 hold in behaviour** (security review: 11 ways a refusal arises × 6 places a token sits, 66 cases, no
  token and no fragment of three digits in any leg text; the reason cut after the tokens are left out; notices on the
  base and the ignored listing do not stop the leg). **B1.3 holds**, and where git does not answer in the language the
  test says so and is skipped, never passed. The change is narrow: the three declared files, `todo.md` removed.
- Mutations: the Integrator's 80 (K21's rows that still apply, and R-rows for B1.1 to B1.3): 79 red, one survivor
  (item 2 below). The test review broke 35 values alone in copies: every one red except the two below. `pixi run ruff
  check quicknxs/` (CI's lint): the base's two lines only.

## Blocking (each against a clause of the plan)

### 1. B1 (v2) "a file taken out of the index and still on disk", ignored or not — T40 commits the removal, so the state the plan names is never built

Section 3: "Each value named is taken by a test" (acceptance 3); M46 (v2) names "a file taken out of the index and
still on disk refused (this branch at `2e323a6`)"; section 5 row 8: "a seat untracks a file and keeps it … and runs
the gate **before it commits**"; V11: the state "after `git rm --cached` of a file that stays on disk: git reports it
deleted against `HEAD`". T40's `uncached` and `uncached-ignored` cases run `git rm --cached` and then **commit**; after
the commit `git diff --name-status HEAD` lists nothing, so `_deleted` is never reached. A mutant with 2e323a6's
behaviour (refuse when a regular file is there) leaves T40 green, and changes the verdict in the uncommitted state:

```
# scratch repo: base tracks d/f.txt ("x = 1"); branch `work`: git rm --cached d/f.txt, then d/f.txt rewritten as
# "run = 'REF_L_765432.nxs.h5'" -- not committed (git status: "D  d/f.txt", "?? d/")
at 24f3cd2: [Finding('d/f.txt:1', 'run (raw file name)')]
mutant:     Unattributable: d/f.txt: a file is there          # a false stop
T40 under the mutant: 1 passed
```

The test review found three more mutants green for the same reason (each changes the verdict in the uncommitted
state): the same file ignored and refused (a false stop); untracked paths still in `HEAD` skipped (the leak passed
over); a deleted file that is ignored read (a false finding). **d84fedf's** line "(v2) a file out of the index and on
disk refused (2e323a6's behaviour) … T40 -> 1 failed" holds only through the directory-to-link case.

**Fix (tests).** Build both values — not ignored, and ignored — in the uncommitted state (`git rm --cached`, the file
rewritten, no commit), asserting the leg's outcome: the finding when not ignored, nothing when ignored. Keep the
committed cases if wanted; they are a different state. Correct d84fedf's claim in the next commit's ledger.

### 2. B1.1 "that text longer than the cut, with a token lying across the cut" — T44's run lies across 300 of git's line, not across the cut

M48 (v2): "the text cut before the tokens are taken out (this branch at `2e323a6`)" → T44. The cut is applied to the
refusal's **reason**, which carries a 24-character prefix (`git could not reach it: `); T44 places the run four
characters before the 300th character of **git's line**, so in the reason it starts at 320, wholly after the cut. A
mutant that cuts first (`safe(error.why[:REFUSAL_CUT], tokens)`) leaves T44 green, and shows part of a token:

```
# scan with a refusal whose reason is 305 characters, a made-up run starting at character 297 of the reason
at 24f3cd2: ...yyyREF_L_…_x        (300 characters, the run left out)
mutant:     ...yyyREF_L_765        (three digits of the run)
T44 under the mutant: 1 passed            # the Integrator's battery, row R1b: SURVIVED
```

Re-adding 2e323a6's cut inside `_git` also survives (the outer cut hides it). **d84fedf's** line "the reason cut before
the tokens are taken out (2e323a6's): T44 -> 1 failed" does not hold.

**Fix (tests).** Place the run so it lies across the cut **of the reason** as the leg builds it (derive the position
from the prefix, or assert on the leg's own text with the run's position computed from it), so that the cut-first
mutant shows a fragment and the test goes red. Correct d84fedf's claim in the next commit's ledger.

## To correct in v3 (wording; B3 — on its own a correction for the request's text, not a block)

- **"Only what the branch adds can stop the leg"** (`doc/liqref-engine-environment.md`, `gate/leak.py`'s description)
  is wider than the code: a notice on the two calls that listen (the working tree's diff, the untracked listing)
  stops the leg whatever path it names — the seat's own git configuration included, e.g. a `core.excludesFile` that
  cannot be read. The plan declares that out of scope; the sentence should say the limit, not "only".
- **"git runs with `LC_ALL=C`"**: `_read_blob` and `reference_leak._exists` call git without `GIT_ENVIRONMENT`. No
  verdict depends on it (neither reads git's error text); say so, or route both through `_git`'s environment.

## Advisory (no change asked)

- T45: a mutant that adds a token-free copy of the notice to the leg's text survives; B1.2's sentence says "nothing of
  that notice's text", its values only "no token".
- T46 asserts `scan` raises with `says="u"`, which any refusal text matches; the leg's own text would pin more (D-6).
- T45 (a): `place.split(" ", 2)[2]` drops the commit field (pinned by other tests).
- The example "(a directory above it that cannot be searched)" is one case of a refusal by the system; a directory
  replaced by a link to itself is another ("such as").
- `_QUOTED` cuts the refusal's path field short when a quoted path holds an apostrophe; the full path is in the reason,
  tokens left out. No leak.
- Outside this work order, routed to the ledger's K1 known-limits: a git call that times out puts its command line,
  which can hold a token, into the leg's text.
