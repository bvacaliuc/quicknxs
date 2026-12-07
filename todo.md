# todo — `liqref-direct-beam-file` (K5) v3 rejected at the review gate: **the cap is reached** (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-direct-beam-file`) of attempt 3 of 3. Gated commit: `b2203bf`
(`qa/liqref-direct-beam-file`). The work order: the plan at `triage/liqref-direct-beam-file-v3`. **This was the last
attempt: what happens next is the maintainer's decision** (see the end). Every token below is made up; nothing of the
reference.

**Three items block**, all narrow: the leg's new `try` turns a host's fault on a cache copy into a failure of the
work; and two of T5's cases are not built (the two times swapped; case (5) with a matching hash, and "gone", with the
caller's word). The module itself holds.

## What v3 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 752 s; suite 374 passed (391.4 s);
  ground-truth 45 identical (31.0 s); ground-truth-program 45 identical (22.3 s); **ground-truth-staged-beams 45
  identical (117.4 s)**; reference-leak 0 findings (188.3 s); the tree unchanged. **G1** holds (45 identical in each);
  on the reference's copies nothing v3 now refuses was met. v1's G2 (which caught M9) stands: v3's change to the leg
  is only on a copy that cannot be read.
- **Numerical review: PASS.** B7 exact on every grid (0 wrong of 571600 two-decimal, 552616 three-decimal, 10250
  integer pairs); a file pixel written `nan`, `-nan`, `inf`, `-inf`, `+Infinity`, `1e999` gives case (5) lacking the
  pixel, an angle likewise, on all four paths (with a hash, without, by path, changed with the caller's word);
  `compare_pixel` refuses a non-finite file pixel and a file error of `nan`, `inf`, `-0.1`; 120.02 against 121.04 ±
  0.34 agrees. B2: 58 of 58 files bit-identical to `load_db_file`; through `tell` the file is opened once on every
  path and the hash is of the bytes parsed. B8: staged bytes equal the bytes read, for all 58. The leg compares at K2's
  precision.
- **Design review:** case (5) holds in all 36 combinations of `tell`; a changed copy that no longer parses, used anyway,
  is `LiqrefError`; the leg's text holds no file name for any of six kinds of bad copy; `RULE_STATUS` names the three
  numbers as proposed; nothing else escapes `read_direct_beam`, `stage` or `tell_sequence` for what a file, record or
  directory holds (but a link to a device, below). The diff touches the four declared files.
- **Test review:** of the twelve rows of "Values added in v3", eleven are red in every form tried (96 mutants, each on
  a copy restored by its hash); v2's seven items red but one form of item 4 (below); `aca5f26`'s module and leg in a
  copy turn four tests red; 18 v2-row mutants, v1's item 11, M2 to M8 and the leg passing over the case red; the commit
  bodies' "→ 1 failed" claims hold where tried. No elapsed-time assertion; the K5 tests reach no facility path.
- The diff from K2's `76c8af1` is the four declared files; the lock is K2's. Token check: 0 unknown. CI on
  `b2203bf`: `test` success, `codecov/project` and `codecov/patch` success (`lint`: the base's two lines, which K22
  mends).
- Mutations: the Integrator's 137 (K2's rows, v2's X-rows, Y-rows for v3; every K5 row runs the whole K5 test file):
  136 red. X6l (`if beam.db_pixel is None` dropped from `compare_pixel`) survives as an equivalent mutant: v3's
  `_finite(beam.db_pixel, …)` refuses `None` as `LiqrefError` too, so that check is now redundant. `pixi run ruff check
  quicknxs/` (CI's lint): the base's two lines only.

## Blocking (against a clause of the plan, with the behaviour shown)

### 1. §5 row 11 ("the mount fails while a file is read … in the gate, the machinery decides whose fault it is") and B10 ("inside K1's rows machinery, as K2's leg is") — the leg now turns a host's fault into a verdict against the work

v3 wraps the leg's `tell` in `except direct_beam.LiqrefError` and returns "not as recorded" (`gate/beam_truth.py:32-37`).
So a host's error number on a cache copy (EIO, ESTALE, ENOTCONN) never reaches `rows.classify`, which calls the host's
any chain that carries one of `HOST_ERRNOS`. The gate then gives a verdict against the work (exit 1) where v2 gave a
host error and no verdict (exit 2). K1's and K2's legs let a row's errors through to the machinery. Design review, a
made-up row with EIO put into the `open` that `_bytes_of` calls:

```
v3 b2203bf | worker status: ok     | outcome: ('not as recorded', 'manifest row 7: a direct beam could not be read (OSError)')
             rows.result -> LegResult passed=False   (gate exit 1: a verdict against the subject)
v2 aca5f26 | worker status: raised | outcome: ('host', 'LiqrefError', ['EIO'])
             rows.result -> HostError                (gate exit 2: no verdict)
```

Confirmed in the code by the Integrator: the `except` returns before the error can reach the machinery.

**Fix (the leg's `except`).** When any error of the chain carries one of `HOST_ERRNOS`, raise
`LiqrefError("a direct beam could not be read") from error.__cause__` (the machinery prints only the top error's
message, so no file's name leaves; T9 stays as it is); otherwise return as now. **The guard:** a value of T9 — a made-up
row whose copy's read raises EIO: the leg's result is a host error, not a failed row.

### 2. "Values added in v3", B5/B6: "the file's time shown as the recorded one, in either answer" — swapping the two times in the text stays green

Fifteen forms of that row are red; one is green: the two times swapped in the shared text, so both answers say "the
file's time is <recorded>, the recorded time <file's>" (`20 passed`). T5 v3 checks that each value appears somewhere in
the text, not after which label. This is also v1's item 9. **Fix:** assert each label with its value (`the file's time
is <file's>`, `the recorded time <recorded>`), in both answers.

### 3. Acceptance 10, T5's cases "with a hash and without, with and without the caller's word" — two are not built

- Case (5) is never run with a recorded hash that matches the file: "verified" answered before the case-(5) look (the
  mirror of v2's item 1, which v1 stopped) stays green (`20 passed`).
- "Gone" is never run with the caller's word to use a changed copy: making it go on stays green (`20 passed`).

**Fix:** add both to T5.

## Advisory (no change asked)

- A link to `/dev/zero` (or another device), as the copy or as a record's path, is read without limit and escapes as
  `MemoryError` (0.4 s under a 3 GB limit), unchanged since v1: there is no regular-file check before the read, as
  there is none for a named pipe (the known limit). The ledger's limits should say "any file that is not a regular
  file". A file removed between `lstat` and `open` gives `LiqrefError`, not "gone".
- v3 refuses some files the library reads: a lone CR, and VT, FF, FS, NEL, LS or PS anywhere in the file (also in a
  data row, or a final lone CR), which the library reads as line ends or spaces. Refused, never misread; no writer the
  plan names produces them. The B2 description still says "as the library reads them"; say the exception.
- `compare_pixel(beam, 10**400, 0.1)` raises `OverflowError` (the caller's argument; D-6 as narrowed leaves it out).
- T6 takes the file's pixel as `nan` only (a guard that refuses only `nan` lets `inf` through); an `inf` angle is not
  taken; T9 v3 does not pin the error's type; swapping the two hashes in the text stays green; of the nine refused
  line-end characters three are tested.

## For the maintainer: K5 is at the cap

The plan allows three attempts; this was the third. The Analyst puts the decision to you. As the Integrator sees it:

1. **A narrow fourth attempt**: the leg's `except` above with its T9 value, and the three T5 cases. The module and
   everything else of K5 hold and would not be redone.
2. **Accept K5 as built at `b2203bf`**, the host-fault classification of this leg and the three T5 cases carried as a
   work item of their own (until then a host's fault on a cache copy reads as a failed row on this leg).
3. Something else.
