# todo — `liqref-export` (K6) v3 rejected at the review gate: **the cap** (Integrator, 2026-12-09)

**What this is:** a rejection at the cap (`review/liqref-export`), not a plan revision. Gated commit: `ad09291`
(`qa/liqref-export`), **attempt 3 of 3 — the cap.** The items below are in scope and demonstrated, so only the human
may loosen them; the options are at the end, for the cap's decision. Every token below is made up; nothing of the
reference.

**What stands between this attempt and a pass is narrow:** the boundary v3 added keeps its first promise (K2's error is
the type that leaves) for every realistic case, and not its second (what was put is named) where the exception that
reaches it is not one of the system's errors. Everything else of K6 holds, at its third attempt as at its first two.

## What v3 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 754 s;
  suite 432 passed (356.5 s); ground-truth, -program, -from-file and -staged-beams 45 identical each;
  ground-truth-saved 30 identical, 15 equal to nine digits (50.4 s); reference-leak 0 findings (260.6 s); the tree
  unchanged. Token check 0. CI on `ad09291`: `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **Numbers (v3):** the 15 saved files of the numerical probe byte-identical to v2's and v1's; the boundary changes
  no byte of a save that succeeds (the 36 files of the `mtime` saves identical to v2's).
- **v2's two items, mended:** `save` refuses an `mtime` of `10**5000`, `10**4300`, or a float subclass whose conversion
  raises, with K2's error, nothing written, and a sentence that holds only the type and a bit count; v2's M9 form (the
  placing's look narrowed) is red, by the cause.
- **The boundary's common cases:** a path whose `__fspath__` raises, names that raise while they are read, content that
  is not bytes, a result whose attribute raises, a `MemoryError` before the writing: K2's error each time, the cause
  kept, nothing written, no text of the exception in the sentence; an interrupt and an exit pass through as the same
  object, made-up names removed (6 of 6).
- **Unchanged since v1 and v2:** the adapter (21 cases), `save` and `put_files` writing nothing outside the directory
  (35 cases), the race cells (output identical to v2's), the reader's line (41 variants, no escape); every saved file
  byte for byte the library's but for the five settings and the line (all 15 of the numerical probe identical at v1, v2
  and v3); `mtime` given back bitwise; G2 (v1, on the facility): each of the leg's three comparisons compares.
- **Tests:** 27 wrong builds of v3, each red, every named value and wrong build of v3 among them; v1's and v2's tests
  unchanged; the new values 10 of 10. The scan of what v3 adds: 0.

## Blocking (in scope, demonstrated)

### 1. v3's B9 row — "where it came in the writing or the placing, what was put stays and is named" does not hold for an exception that is not the system's error

v3's row: an exception of another type raised inside `save` or `put_files` — "by a check, by the building of a file's
content or of a sentence, or by a call of the system" — is raised as K2's error; "where it came in the writing or the
placing, what was put stays and is named, each made-up name is removed, and a made-up file the system refuses to remove
is named." `put_files`' inner handler names what was put for an error of the system only; an exception of another
type that reaches it in the placing becomes the boundary's bare sentence. Reproduced by the Integrator (three names; the
exception put into the second `os.link`, or into the removal of a made-up name):

```
OSError (EIO) at the 2nd link     -> K2: b.dat could not be put under its name (OSError); put: a.dat; not put: b.dat, c.dat
MemoryError at the 2nd link       -> K2: put_files failed: MemoryError, an error of another type than K2's
                                     left: a.dat            (put, and not named)
RuntimeError at a made-up removal -> K2: put_files failed: RuntimeError, an error of another type than K2's
                                     left: a.dat b.dat c.dat and three made-up files (a save that put all three,
                                     reported as failed; the leftovers not named)
```

The security review showed the same through an audit hook. Of the system's own calls only a `MemoryError` reaches this
in practice; the rest need a hook. The harm where it does: the caller is told the save failed and is not told which
files are already under their names (a second try is then refused for them) or which made-up files stay.

**Fix (narrow).** In `put_files`' handler, name what was put and what was not for any `Exception` (as for an error of
the system); in the clean-up, take any `Exception` from the removal of a made-up name as a refusal (the file named),
not only an error of the system. Values: a `MemoryError` put into the second link (K2's error names the put and the not
put); a `RuntimeError` put into the removal of a made-up name after each file was put (K2's error says the files are
saved and names the made-up files).

### 2. B9 — "K2's error is the only `Exception` that leaves" fails where the exception's type cannot say its name

`_crossing` builds its sentence from `type(error).__name__`; for an exception whose class's metaclass makes `__name__`
raise, that raises inside the boundary, and a `RuntimeError` leaves `put_files` (the security review: `PASSES
RuntimeError`). Contrived — no code raises such an exception — but it is the boundary's own promise.

**Fix (one line).** Read the type's name inside a `try`, with a fixed word to fall back on.

## Advisory (no change asked)

- `is_time` without `TypeError`, and `_crossing` putting the exception's own text into its sentence, leave the tests
  green (the boundary still refuses; only the sentence would differ).
- As the plan's "Left as it is in v3" lists: an open through the directory's descriptor not counted by T7's hook; a
  check of only the first characters of a header line's start, and a fifteenth line before the first, pass T4; the
  infinities and text as an `mtime` have no test value of their own.

## For the cap's decision (the human's)

1. **A narrow fourth attempt** `[recommended by this seat]`: items 1 and 2 above and their values — a few lines in
   `put_files` and `_crossing`, and three values in T6/T8 — and nothing else; the gate and the reviews as for v3. The
   detection the boundary promises becomes complete, at the cost of one more cycle.
2. **Accept at `ad09291`**, with items 1 and 2 as a work item of their own (for the work item that gives the package
   one way of writing, which the campaign's ledger already holds): the boundary's type promise holds for every
   realistic case, and the naming fails only for an exception that is not the system's error in the placing
   (in practice a `MemoryError`).
3. **Amend v3's B9 row** to the domain the build covers (errors of the system name what was put; other exceptions give
   K2's error with their type) and accept at `ad09291` — the plan's text is the Analyst's, the decision to narrow a
   promise is the human's.
