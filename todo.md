# todo — `liqref-window-seam` (K20) v2 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-window-seam`), not a plan revision. Gated commit: `1dce147`
(`qa/liqref-window-seam`), **attempt 2 of 3: the next attempt is the last before the cap.** The work order: the plan
at `triage/liqref-window-seam-v2`. Every blocking item cites the clause it fails; everything else is advisory. Every
token below is made up; nothing of the reference.

**One thing blocks, in the tests:** T1's syntax-tree check of the calls of the class misses a call by the class's own
name where the name came by a star import or through another module. Everything else of v2 holds: all five of v1's
items are mended and shown mended.

## What v2 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 795 s;
  suite 440 passed (352.6 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; `magref` 5 cases,
  37 files, no difference (16.5 s) against the baseline this seat recorded at `1dce147`; **ground-truth-window 45
  identical (38.7 s)**; reference-leak 0 findings (271.8 s); the tree unchanged. Token check 0. CI on `1dce147`: `lint`
  and `test` success; CI's `ruff check quicknxs/` clean.
- **The baseline (acceptance 13), by this seat:** recorded at `1dce147` (tree `34cd676`); against v1's (`ae2f773`): 0
  differences; against the one from before K20 (`fd91a36`): the four MAGREF cases 0 differences, the LIQREF sample's 4
  files exported → `NotAvailable`.
- **G2, by this seat on the facility, again at `1dce147`:** (a) `R` x 1.001 for rows 1 to 3: those three fail, each
  naming its row and every position, 42 identical; (b) the result forgotten before each run: rows 1 to 3 fail,
  "reduced the sequence 3 / 4 / 3 times, not once", 42 identical.
- **v1's five items, mended:** U1 and U2 — with real gestures, events processed, every sentence of B5's table is in the
  status bar once the window is idle (an open with no sequence; `calcReflParams`; `plot_xtof` and `plot_overview`
  through their tabs; `automaticExtraction` with the window's own `fileOpen`), with no visible flicker; G1 — GISANS
  starts for a MAGREF file after a LIQREF run, and is refused with its sentence for a LIQREF file after a MAGREF result;
  the scope — amended by the Analyst, and the `main_gui.py` diff within the amended list; M5a — the `return` dropped
  is red for every row, `plot_overview` included, with the matching direct beam set up; M1c — a call by the module's
  name and through an `as` alias are red.
- **Every v2 value red at its named assertion** (the test review): `automaticExtraction`'s sentence dropped at the end
  or said only in the loop; the scope's sentence not said again, said before "Complete", not forgotten, or the first
  kept rather than the last; `plot_gisans` asking about the result or handed the LIQREF options; only K2's error kept,
  `BaseException` kept, a new error raised, the type left out of the sentence; each of the recipe's four fields dropped
  from the comparison.
- **MAGREF unchanged** (the design review): both MAGREF files through `calc_refl`, `plot_refl`, `addRefList`,
  `recalculateReflectivity` and the exports: identical digests to the base, no LIQREF sentence, no dialog.
- **Responsiveness:** one "Complete" per gesture, nested scopes included; the coalescing of continuous input intact; the
  subject's tests of the busy scope and the indicator pass as they are (29) — acceptance 14. The two K20 test files 10
  of 10.

## Blocking (against a clause of the plan)

### 1. B1 / section 7, M1c — "no call whose function is qreduce's `Reflectivity`, under whatever name it is imported" stays green for a call by the bare name

v2's T1 follows `from .qreduce import Reflectivity` (and an `as` name) and imports of the module; a call by the class's
own bare name passes where the name came another way:

```
rawcompare_plots.py: from .qreduce import *            ; refl=Reflectivity(data, **gui.refl.options)   -> 9 passed
main_gui.py:         from .qio import ..., Reflectivity ; Reflectivity(...) in recalculateReflectivity    -> 9 passed
```

(The test review's builds.) The star import is `rawcompare_plots.py`'s own idiom; `qio` imports the class and so offers
it. v1's pattern caught both; acceptance 4's `git grep` catches both, but only once, at review.

**Fix (tests only).** Flag any call whose function is the bare name `Reflectivity` or an attribute named `Reflectivity`,
whatever the import (a name the files of the list never bind to anything else), as well as the names the imports bind.
Values: the two builds above.

## Advisory (no change asked)

- Recipe sameness: lists compared without their length, or only the first recipe's keys compared, pass (`12 passed`); a
  run added to the sequence would then get the kept result.
- Other call forms pass: `getattr(qreduce, "Reflectivity")(...)`, `functools.partial(Reflectivity, ...)`.
- Kind-(b) callers made dataset-alone, one at a time, pass for `cutPoints`, `normalizeTotalReflection`,
  `exportRawData`, `open_advanced_background`, `open_rawdata_dialog` and `autoRef`'s start (only `setNorm` and
  `addRefList` have values); a sentence remembered outside a scope, and the helper saying its sentence without going
  through `_say_liqref`, pass.
- After a LIQREF gesture the indicator's fading "Complete" is not painted: Qt hides the status bar's own widgets while
  the 5 s sentence is up (`show_complete(sentence)` would carry both).
- The model now keeps an error of any type, so a programming error shows only as a status-bar sentence until the recipe
  changes; `_same` names the recipe's five fields by hand (a sixth would not be compared).
- As the plan's "Left as it is in v2" lists: the sentence cleared while a continuous input settles; `calcReflParams`'
  sentence at each LIQREF open; the seam keeps a closed window's model; the range and band widgets editable for LIQREF;
  the advanced-background dialog raising in its own drawing; the kept error's traceback growing; "the one place" with
  `polarization_gui.py`'s five MAGREF calls.
