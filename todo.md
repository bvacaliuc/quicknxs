# todo — `liqref-engine-environment` v4 rejected at the review gate (Integrator, 2026-12-06)

**What this is:** a rejection (`review/liqref-engine-environment`), not a plan revision (D-20). Gated commit:
`3a14159` (`qa/liqref-engine-environment`), **attempt 4: the maintainer's one extension of the cap.** A fifth attempt
does not follow without the maintainer. The work order: the plan at `triage/liqref-engine-environment-v4` =
`analysis/liqref` @ `e52d4e0`, "What v4 asks". Every blocking item cites the clause it fails; everything else is
advisory. Every token in the reproductions is made up; nothing of the reference.

## What v4 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, run alone in its clone (analysis-node21, load 20 at the start): exit 0,
  498.5 s; suite 344 passed (334.6 s); ground truth 45 identical (22.2 s); reference leak 0 findings, 709 run tokens
  (139.4 s); the tree unchanged. Broken input: one row's combined hashes changed → FAIL naming that row and file only;
  another row's full hash only → "equal to nine digits". CI on `3a14159`: `test` success; `lint` the base's two lines.
  The leg's token check (`analyst-leak-leg-token-check.py`): 0 recorded tokens unknown in every class.
- The v3 rejection's three reproductions give the opposite result: T37's mutation (the probe made at hand-out) goes red,
  both windows, for a raised row and a row ended at its bound; an unreadable untracked file makes the leg unable to run
  and names it; a message is read past a U+0001 byte (and past NUL, other control bytes, invalid UTF-8).
- No test asserts an elapsed time. Unreadable committed and tracked files (by their own mode), links (not read through),
  FIFOs (named, not opened), every printed place and refusal without a token: held under review.
- The Integrator's mutation run: 70 mutations (every earlier one that still applies, one or more per v4 value); all red.
  Two independent scans of `fbd8672..3a14159` find nothing of the reference outside what the base holds.

## Blocking (each against a clause of the plan as v4 states it)

### 1. v4 item 2 (B9) — a tracked file changed in the working tree, unreadable through its directory, is passed over

v4 item 2: "added content that cannot be read makes the leg unable to run, and the leg says which path: … a tracked
file changed in the working tree". When the file's directory cannot be searched, git reports the file as deleted
(`D`), `_changed` drops it, and the leg passes without naming it. The same file unreadable by its own mode is refused,
as asked.

```
# scratch repo: base commits private/notes.txt; branch `work` appends "experiment = 'IPTS-97531'" to it
directory searchable: [Finding('private/notes.txt:2', 'experiment')]
chmod 600 private        # git status: "private/notes.txt: Permission denied"
directory mode 600 (no search): []
```

No leak follows from it (`git commit -a` refuses: "Permission denied"); the clause and the document's sentence still say
what does not happen. **Fix (behaviour).** A path git reports as deleted whose `lstat` raises anything but "not
found", and a directory the tree walk cannot enter, make the leg unable to run and are named (tokens left out). **The
guard** (T39) adds a tracked file changed in a directory that cannot be searched.

### 2. v4 item 2, T39's row and acceptance 14 — "a link to a file is read as the path it points to" is not pinned

T39's row: an untracked symbolic link to a file, to a directory and to nothing "is read as the path it points to: a
made-up token in that path is a finding". T39's link to a file points at a path that holds no token, so only "not read
through" is pinned for it. Acceptance 14: "each value named in 'What v4 asks' is taken by a test".

```
# mutation (a copy of 3a14159): in _working_content, a link to an existing file gives b"" instead of its target path
whole file: 45 passed, 1 deselected
# its consequence: untracked notes.txt -> .../IPTS-97531-shared.txt (made up)
at 3a14159: [Finding('notes.txt:1', 'experiment')]      mutated: []
```

**Fix.** T39's link to a file points at a path that holds a made-up token, which is a finding.

### 3. v4 item 5 and acceptance 14 — the recipe's nine-digit hashes are not pinned

v4 item 5: "T27 pins each recipe field the document lists, one made-up number in each"; the document lists "the
expected run and hashes of every file". `RECIPE_FIELDS` asserts `data_sha1` only; the recipes' `data_sha1_9digits`
(combined and per angle) are written into the made-up recipe and never asserted. On the exported reference the
per-angle nine-digit hashes are recorded nowhere else, so this field is the only way they become tokens.

```
# mutation (a copy of 3a14159): gate/leak.py:132 reads ("data_sha1",) only
-k "test_each_listed_recipe_field_is_read or test_every_recorded_run_is_a_token or test_leak_rule_finds_each_class"
3 passed
```

**Fix.** `RECIPE_FIELDS` takes `data_sha1_9digits` of the combined file and of an angle, each with a made-up hash of
its own.

## Advisory (not required; recorded for the maintainer with `todo-k1-gate-known-limits.md`)

- **Limits on the gate's node.** Each worker- or record-making test meets 10× on the mutation ledger's times
  (analysis-node01). On analysis-node21 the times alone were T35 31.5–32.1 s against 300 s (9.4–9.5×), T24 11.1–25.8 s
  against 150 s (5.8–13.5×), T36 0.35–51.8 s against 80 s; T35's record child is bounded at 80 s (about 5× a record's
  16 s here; section 6 allows a child its own bound). Workers' imports of the environment's bytecode from the NFS home
  were traced blocking 5–89 s; no limit was reached in the reviews' runs.
- A tracked file replaced by a FIFO in the working tree is reported by git as modified and opened by the scan, which then
  waits (item 2 names untracked FIFOs only). An untracked nested repository makes the leg unable to run with
  "IsADirectoryError" (v3 passed it; it is a false refusal, not a leak). A FIFO in a directory whose only other entry is
  ignored is not named.
- T37: a probe that takes the worse of hand-out and result survives (a mount silent at hand-out and answering at the
  result would be the host's); v4's values do not name that window.
- No test checks that a token in an unreadable path's name is left out of the "cannot run" text (it is, today).
  `scan` re-raises without `from None`, so the exception's chain still holds the unredacted path (nothing prints it).
  A `TimeoutExpired` of a 300 s hang in reading git's objects would carry `<rev>:<path>` into the leg's text.
- A control character inside a run setting's context (`run_number =\x01<run>`) hides the match; unchanged since v1.

## Next steps

The maintainer's decision (the Analyst's decision request). If a fifth attempt is granted: the three items above,
each a small change and a pin, and nothing else.
