# todo — `liqref-export` (K6) v2 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-export`), not a plan revision. Gated commit: `86074a4`
(`qa/liqref-export`), **attempt 2 of 3: the next attempt is the last before the cap.** The work order: the plan at
`triage/liqref-export-v2`. Every blocking item cites the clause it fails; everything else is advisory. Every token below
is made up; nothing of the reference.

**Two things block, each one line:** the message `save` builds for a refused `mtime` can itself raise (B5's v2 row,
B9), and one more step of `put_files` whose error, let out, leaves the tests green (section 7, M9). All four items of v1
are mended and shown mended.

## What v2 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 811 s;
  suite 432 passed (372.5 s); ground-truth, -program, -from-file and -staged-beams 45 identical each;
  ground-truth-saved 30 identical, 15 equal to nine digits (82.5 s); reference-leak 0 findings (256.1 s); the tree
  unchanged. Token check 0. CI on `86074a4`: `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **v1's four items, mended:** a 400-digit `mtime` is not taken by K4's reader (its note; no `OverflowError`), and NaN,
  ±Infinity, `1e400`, `true` and text likewise; `save` refuses them with K2's error, nothing written. The plain forms
  that were green at v1 are red: M4d's count-only checks (`!=` and `<`); M7e's second `os.open` and second `open`; M9's
  look's error let out. Also red: M7e by `io.open`, `pathlib` or a relative path; M9 with the directory looked at by
  `os.stat` or the look's error taken as "nothing there"; M4d with only fewer lines refused, with no count, with the
  starts cut to two characters; each named `mtime` build (v1's `math.isfinite`, no `try`, whole numbers always taken,
  the overflow taken as true, large whole numbers turned away, a truth value let through).
- **Numbers:** all 15 saved files of the numerical probe byte-identical to v1's; a float `mtime` bitwise (`-0.0`'s sign,
  `5e-324`, the largest float); whole numbers a float holds taken and given back as the same whole number (to
  `2**1024 - 2**970 - 1`); `10**309` and larger refused; nothing taken and changed. The new "does not claim" sentence
  states the review's N1 rightly.
- **Security:** the v1 surfaces unchanged (the adapter's 14 cases; 35 cases of `save` and `put_files` writing nothing
  outside the directory; the race probe's output identical to `02662ec`'s); the scan of what v2 adds: 0.
- **Tests:** v1's tests pass unchanged on v2's code; the test file gains 64 lines and loses none; the new values 10 of
  10.

## Blocking (against a clause of the plan)

### 1. B5's v2 row and B9 — the message for a refused `mtime` raises `ValueError` for a whole number of more than 4300 digits

B5's v2 row: a whole number too large for a float is refused in `save` with K2's error; B9: one error type.
`save` builds its refusal as `"... %.80r" % (record.mtime,)`; Python (3.11 and later) refuses to turn a whole number of
more than 4300 digits into text, so the `repr` raises before K2's error is made:

```
'%.80r' % (10**5000,)                -> ValueError: Exceeds the limit (4300 digits) for integer string conversion
save(..., records=[Record(..., mtime=10**5000)])  -> ValueError escapes; nothing written   (also 10**4300)
```

(The security review's probe; the first line by the Integrator.) Likewise a float subclass whose `__float__` raises
`ValueError` gets past `is_time`, which catches `OverflowError` only. K4's reader cannot meet either (JSON refuses more
than 4300 digits, and `is_time` refuses 310 to 4300); a caller that builds a `Record` can.

**Fix.** Do not `repr` the value in the message (say its type, and for a whole number its `bit_length()`), and let
`is_time` take `ValueError` and `TypeError` as "not a time" too. Guard: a value of T5 (`save` with a record whose `mtime`
is `10**5000`: K2's error, nothing written).

### 2. Section 7, M9 — "an error of the system let out of `put_files` as it is" stays green at the placing's look

M9's row is general: an error of the system let out of `put_files` as it is. v2 holds the look (step 3). At the placing
(step 5), after the system reports an error for the link, the name is looked at with `os.lstat`; with that look's
`except OSError` narrowed to `FileNotFoundError`, the tests pass (`15 passed`). The build at `86074a4` is right: where
the link and then the look both fail with an input/output error (a mount that drops), it raises K2's error with the
link's error as the cause; the narrowed build raises a plain `OSError` with no cause (shown in a copy by the test
review).

**Fix (tests only).** A value of T6: the link refused with an error of the system, and the look after it refused too
(an input/output error put into `os.lstat` for that name only): K2's error, its cause the link's error, nothing under
the name, no made-up name left.

## Advisory (no change asked)

- M7e: a second open through `os.open(<the file's name>, ..., dir_fd=<the directory's descriptor>)` is not counted (the
  event carries the relative name; the hook resolves it against the working directory). The reader holds no directory
  descriptor; counting events whose path ends in the file's name would close it.
- M4d: a start check of only the first three or five characters passes (T4 replaces each whole start); a fifteenth line
  put before the first passes when the last fourteen are checked.
- `mtime` ±Infinity and text are in the plan's type domains but in no test value: a `not math.isnan` check, and one that
  lets text through, each pass.
