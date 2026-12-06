# todo — `liqref-engine-environment` v3 rejected at the review gate (Integrator, 2026-12-06)

**What this is:** a rejection (`review/liqref-engine-environment`), not a plan revision (D-20). Gated commit:
`37af210` (`qa/liqref-engine-environment`), **attempt 3 of 3: the cap is reached**; what happens next is not a v4
by default (the Analyst's escalation; the human's decision). The work order: the plan at
`triage/liqref-engine-environment-v3` = `analysis/liqref` @ `d9e0453`. Every blocking item cites the clause of that
plan it fails; everything else is advisory at the end. Every token in the reproductions is made up (the ones
`tests/gate_test.py` already uses); nothing of the reference.

## What v3 got right (verified, not to be redone)

- **The gate: PASS**, independently rebuilt and run with nothing else in the clone (analysis-node21): exit 0, 497 s;
  suite 342 passed (334.5 s); ground truth 45 identical (25.7 s); reference leak 0 findings, 709 run tokens (134.5 s);
  the tree unchanged. Facts as before (release 3.1.0 both; copy = upstream `exp`; OpenBLAS 0.3.34 both). Broken input:
  one row's angle file, both hashes changed → FAIL naming that row and file only; another row's full hash only → "equal
  to nine digits". CI on `37af210`: `test` success; `lint` the base's two lines only.
- The v2 rejection's reproductions give the opposite result at `37af210`: item 1 (the library's wrapped read error is
  the host's), item 2 (the probe is made when the row comes back: 0.1 s, not after the last row), item 3 (a seat's
  textconv no longer hides a committed line), item 5 (the files column: the leg's token check finds 0 of 709 recorded
  runs unknown, and 0 unknown in every class — acceptance 13). Item 4's five mutations go red.
- The six respects of item 3 hold in 22 configurations (each set in a scratch repository's own configuration or
  attributes, and all at once). B10's classification holds on every raiser × number × file name × probe state, a real
  kernel EIO wrapped as the library wraps it included.
- The Integrator's mutation run: 62 mutations (v1's and v2's that still apply, and one or more per v3 value); 61 red.
  The survivor is item 2 below. No leak: two independent scans of `fbd8672..37af210` find nothing of the reference
  outside what the base holds.

## Blocking (each against a declared clause)

### 1. B10, v3 item 2 and acceptance 13 — T37 does not take the value "the mount recovers before the row's result"

In T37's "before" case the probe always answers, so the mount never fails and nothing recovers; in its other cases
the probe is silent from the moment the row is handed out. So a probe made when the row is **handed out**, and used at
its result or bound, passes T37 as well as the probe made when the row **comes back**. The behaviour at `37af210` is
right (two reviews reproduced all six values of item 2); the value is not taken by a test, and v3 asks that each value
be. Found independently by the numerical and the test reviews.

```
# mutation (a copy of 37af210): the directory probed once when the row is handed out, that state used at its result
# and at its bound. The whole of tests/gate_test.py:
43 passed, 1 deselected
# its consequence, a mount that answers until the row starts its read and then never again:
# at 37af210: probe-state=silent, classification=host; mutated: probe-state=answers, classification=failed
```

**Fix.** T37's "before" case: the mount is silent while the row reads and answers before its result comes back
(expect the row's failure). A case where the mount answers at hand-out and fails before the result (expect the host's).
Both for a row that raised and for a row ended at its bound.

### 2. B9 and acceptance 2 — an unreadable untracked file is passed over, while the document says the leg cannot run

`leak._added` reads an untracked file with `except OSError: continue`. B9: "a line the leg cannot attribute to a path
makes it unable to run"; the document: "A changed file whose content cannot be read makes the leg unable to run"; the
module's description: untracked files are read "whole". The tracked paths raise `Unattributable` as described, but no
test pins it: making `_file_added` return nothing for a committed file it cannot read leaves the whole file green (the
Integrator's mutation J5).

```
# scratch repo; branch `work`; untracked notes.txt holding experiment = 'IPTS-97531'
untracked, readable: [Finding('notes.txt:1', 'experiment')]
untracked, mode 000: []
```

No leak follows from it today (git cannot add a file it cannot read); the sentence and B9 still say what does not
happen. **Fix (behaviour).** Any added content the scan cannot read, committed, tracked in the working tree or
untracked, makes the leg unable to run; a test takes each of the three (J5 then goes red). Or B9 and the two sentences
are narrowed to what the code does — which is the plan's to decide, not the build's.

### 3. B9 — a commit message is not read past a U+0001 byte

`leak.scan` reads messages with `git log --format=%H%x00%B%x01` and splits on `\x01`; a block without `\x00` is passed
over. A message holding that byte hides every line after it, and the token is published in history that is not
rewritten (failure-mode row 19). B9: "… and the messages of those commits".

```
# scratch repo; branch `work` commits a message "made up", "", "\x01", "experiment IPTS-97531"
token in the commit object: 1
with a U+0001 line: []
without it: [Finding('commit 614abab536a8 message line 3', 'experiment')]
```

No ordinary tool puts that byte in a message (the design review weighed it as advisory; the security review as
blocking); it is a hole in the guard of a public history, and it is in B9's text. **Fix.** Read messages with a
separator a message cannot hold (`git log -z`, or each commit's object); T9's message case adds a line with the byte
before its token.

## Advisory (not required; recorded for the maintainer with `todo-k1-gate-known-limits.md`)

- **The suite on a loaded node** (strongly recommended with any next build): each worker- or record-making test has
  its own limit ≥ 5× its time on the node where it was measured, but on analysis-node21 at load 40–50 T34's own
  assertion "ended within 3 + 25 s" failed four times (77.7, 60.0, 38.1, 28.8 s; worker cold start from an environment
  on NFS) and T24 reached its 120 s limit twice; T35 alone takes 31.5–31.7 s here against 150 s (4.7×). A correct
  subject can fail the suite leg on the deploy target's load.
- T24's in-worker "raised from" case carries EACCES with a probe that answers, so it is "failed" whether or not the
  chain arrives (give it a host's number). The recipe fields the document lists are not pinned one by one (the
  Analyst's token check is the guard on real data).
- `_base_holds` lists names with `git grep -l` (newline-separated, quoted, binary files skipped): V13's exception can
  fail for a base file with such a name, a false finding, never a miss. A candidate token is passed on git's command
  line, visible in the process list of a shared node.
- The copied library catches some read errors itself and goes on with a default; a mount fault there becomes a
  mismatch, outside B10's reach (errors a row raises).
- `magref_baseline`'s "nothing else" also leaves out what text mode with `errors="replace"` hides and any line that
  starts `# Date: `; not reachable with today's records.
- An untracked FIFO blocks the scan's `open()`.
- The rest as listed in the ledger's `todo-k1-gate-known-limits.md`.
