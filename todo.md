# todo — `liqref-recipe-from-reduced-file` (K4) v3 rejected at the review gate: **the cap is reached** (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-recipe-from-reduced-file`) of attempt 3 of 3. Gated commit: `cf3aa11`
(`qa/liqref-recipe-from-reduced-file`). The work order: the plan at `triage/liqref-recipe-from-reduced-file-v3`.
**This was the last attempt: what happens next is the maintainer's decision** (see the end). Every token below is
made up; nothing of the reference.

**One item blocks**, in the reader, and it is narrow: a named pipe put in the file's place between the reader's look
and its open makes the reader wait forever. Everything else v3 asks holds.

## What v3 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 614 s; suite 371 passed, 1 skipped (358.1 s;
  the skip is T8's "a time no date holds": "the filesystem takes no such time: this value is not run");
  ground-truth, ground-truth-program, **ground-truth-from-file** 45 identical each; reference-leak 0 findings (182.8 s);
  the tree unchanged. **G1** holds; the leg is v2's (v1's G2 and G3 stand).
- **Every row of "Values added in v3" is red** but the one the plan lets count as not run (the test review: 37
  mutants, each in a fresh copy); **v2's four items are red** (`1e3743d`'s reader against v3's tests: 3 failed); v1's
  eight items and v2's rows, sampled, red. Positions `10**8` and `10**30` refused in 0.00 s at 15 MB; 17145
  per-angle files with gaps in 0.02 s, "and 2439 more"; a FIFO, a socket, and links to a FIFO, `/dev/zero`,
  `/dev/null`, `/dev/stdin` refused at once (static); a per-angle link to a FIFO or a device not opened; a header line
  of exactly the bound accepted, one byte more refused; not UTF-8 after `# Config:`, nesting of 500k levels, NUL,
  `\ud800`, bytes, ELOOP, ENOTDIR, ENAMETOOLONG, EACCES (file, search, listing): `LiqrefError`, with the cause.
- The diff from K2's `76c8af1` is the four declared files; the lock is K2's. Token check: 0 unknown. CI on `cf3aa11`:
  `test` success, `codecov/project` and `codecov/patch` success (`lint`: the base's two lines, which K22 mends).
  Mutations: the Integrator's 135 (K2's rows, v1's and v2's S-rows, and S15 to S25 for v3): 134 red; S23 (a time no
  date holds, the interpreter's error let through) survives because T8 skips that value on every host (below).
  `pixi run ruff check quicknxs/` (CI's lint): the base's two lines only.

## Blocking (against a clause of the plan, with the harm shown)

### 1. B9 "a named pipe given as the file: K2's error, promptly … nothing is read from it", and v3's sentence "refused without being opened" (acceptance 6) — between `os.stat` and `open`, a pipe put in the file's place makes `open` wait forever

`_header` looks at the path with `os.stat`, refuses a pipe, a socket or a device, and then opens the path by name. If
the file is replaced by a pipe between the two calls, `open` blocks until a writer appears — that is, for ever. The
design review, made-up files: a second process loops `os.link(pipe|regular, t); os.replace(t, "REFL_7_combined.dat")`
while the reader loops over the name — in 3 runs of 3 the reader was still in `open()` of the pipe at the 30 s limit
(`/proc/<pid>/wchan` = `wait_for_partner`). Reproduced by the Integrator: with the racer, the first call did not
return in 30 s (exit 124); without it, 2000 opens of the regular file and 2000 refusals of a static pipe took 0.1 s.

Who can do it: anyone who can write into the directory that holds the opened file, while the reader opens it. The
reader the window will call (K11) would then hang the window.

**Fix (one function).** Keep the `os.stat` look; then `os.open(path, O_RDONLY | O_NONBLOCK | O_NOCTTY)`, `os.fstat` the
descriptor and refuse unless it is a regular file, then clear `O_NONBLOCK` and read through `os.fdopen`. A pipe opened
non-blocking returns at once, and the check is then on what was opened, not on the name. **The guard:** a value of T9
— the race above, bounded by the test's own time limit, asserting `LiqrefError` (or a right result) every time and no
wait.

## Also required by the plan (wording, and one test value; on their own, not a block)

- **The corrections the plan asked of "the next commit's body" are not in any v3 commit body**
  (`git log --format=%B 19784fa..cf3aa11 | grep -E "arrival|unchanged but"` finds nothing): `08fa066`'s "refused on
  arrival" (the reader then said `the file could not be read (FileNotFoundError)`) and `1e3743d`'s "unchanged but for
  the directories' note" (both name patterns and the `except` also changed).
- **"Reads at most LINE_BOUND bytes" after the header** (the description, `6f41437`) is wider than the code: after a
  first non-blank line of up to LINE_BOUND + 1 bytes it reads up to LINE_BOUND more — at most 2·LINE_BOUND + 1. The
  read is bounded; the sentence should say so.
- **T8's "a time no date holds"** uses `1e20` seconds, which overflows the interpreter's `time_t` before any system call
  on every 64-bit host: that value can be run nowhere, yet the skip says "the filesystem takes no such time". A time
  a filesystem keeps but no date holds (about `2.6e11` on tmpfs; xfs rounds it to 2486, a valid date) would run where
  the filesystem keeps it; skip only when `os.stat` shows it was rounded.
- The module's description still says "Every refusal is K2's LiqrefError"; a path of another type (`3`, `None`, a
  list) escapes `os.fspath` as `TypeError` — say what B9's "not text" covers.

## Advisory (no change asked)

- A position larger than the number of per-angle files still lists "missing: position <n>" beside the "larger than"
  part (bounded at ten).
- The header's total size is not bounded (32 MiB of `#` lines: 2.83 s, 14 MB); B2 bounds a line and B9 the search for
  data.
- T4's order value reverses `os.listdir` rather than writing the files out of order, so taking the listing's order
  through `os.scandir` passes; dropping the cause of the path refusal passes; the "path" wording is pinned; the
  newline-name value is told apart by the message only.

## For the maintainer: K4 is at the cap

The plan allows three attempts; this was the third. The Analyst puts the decision to you. As the Integrator sees it:

1. **A narrow fourth attempt**: the one function above (`os.open` with `O_NONBLOCK`, `fstat` the descriptor) with its
   race test, and the wording items. The rest of K4 holds and would not be redone.
2. **Accept K4 as built at `cf3aa11`**, the race carried as a work item of its own (it needs a writer racing in the
   file's own directory; the static cases are refused).
3. Something else.
