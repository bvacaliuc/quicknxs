# todo — `liqref-reduce-and-plot` (K10) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-reduce-and-plot`), not a plan revision. Gated commit: `e458e75`
(`qa/liqref-reduce-and-plot`), attempt 1 of 3. The work order: the plan at `triage/liqref-reduce-and-plot`. Every
blocking item cites the clause it fails; everything else is advisory. Every token below is made up; nothing of the
reference.

**Three things block, each small:** one in the window's behaviour (the "Reducing" scope opened where nothing is
reduced), and two values the tests do not hold (the error bars; MAGREF's plot with a direct beam). The drawing, the
marks, the axes, the acknowledgement for a run of the sequence, the dialog's closing and MAGREF's own way hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 838 s;
  suite 448 passed (394.4 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; `magref` 5 cases,
  37 files, no difference (19.3 s); ground-truth-window 45 identical (38.5 s); reference-leak 0 findings (278.9 s); the
  tree unchanged. Token check 0. CI on `e458e75`: `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **G1, by this seat on the facility** (the campaign's ledger script, at `e458e75`): 45 of 45 rows drawn — each
  stored file opened by the model, its first run opened, `plot_refl()` called — with no error, no dialog, an entry for
  each angle, "combined" and "opened file"; the drawing's time median 1.39 s, at most 3.42 s.
- **Scope:** `main_gui.py` only in `calc_refl`'s LIQREF branch (B2, B8) and `plot_refl`'s branch for a LIQREF result
  with points; `model.py` only the members named (`result`, `curve`, `forget`, `_same`, `recipe` unchanged);
  `responsiveness_test.py` additions only (92 lines, none removed).
- **B1, B3:** `pending` reduces nothing; `curves()` and `combined()` reduce only through `result()`; a data block that
  cannot be read leaves the open standing; `set_recipe` empties both; the file is opened only through K25's one place.
- **B4–B6, with a made-up sequence of three angles and an opened curve:** the order of drawing (opened file, the other
  runs, combined, Active, marks); each curve's x and y its arrays; the marks the two points with `dR > R` and `R > 0`,
  the label counting three; the colours apart; x logarithmic, y following the checkbox, every positive point in view;
  x linear again for MAGREF; no save or export path reads these lines.
- **B2 for a run of the sequence:** "Reducing LIQREF sequence..." painted and the wait cursor set before the library
  runs; one "Complete"; the cursor released, also when the reduction raises; a second `calc_refl` opens no scope;
  K20's sentences still end where K20 put them.
- **B8:** no exception in a slot (the base gives `'str' object has no attribute 'Rraw'` twice for the same gesture);
  the dialog closed and the sentence said; reopened on MAGREF, it draws.
- **B7:** both MAGREF files, raw and normalized, y log and linear: lines, labels, scales, limits, the recalculation
  and all exports identical to `62f3e68`'s, no scope added.
- **Gestures:** switching runs within the sequence reduces nothing and opens no scope; the log checkbox gives one
  "Complete"; a drag of five ticks gives one.
- **Tests:** every row of section 7 red at its named assertion but M7's plain form (below); T7's written labels hold at
  the base (not its own oracle); T2 deterministic; both files 10 of 10.

## Blocking (against a clause of the plan)

### 1. D-2 and its standing sentence — "the scope is opened where a reduction will run, and nowhere else" does not hold for a run the sequence does not hold

D-2: "the scope is opened where a reduction will run, and nowhere else. The window asks for the result at each change
of a widget; a message at each would be the flash the program's convention forbids." The standing sentence: "K10 opens
the scope where a reduction will run and nowhere else"; failure row 2. `calc_refl` opens the scope where the model is
`pending`; but `curve(run)` returns at once, reducing nothing, for a run the sequence does not hold (and a run that is
not a whole number, or a sum of runs). The model then stays pending, and every `calc_refl` — every tick of a drag —
opens "Reducing LIQREF sequence..." with the wait cursor, and a "Complete" (the UI and design reviews, each with its
own probe, offscreen, the reduction stood in):

```
3 x calc_refl, a LIQREF run the sequence does not hold:  pending True, reductions 0,
                                                         scopes ['Reducing LIQREF sequence...'] x 3, Complete x 3
a drag of 5 ticks, the same:                             Complete x 5; the label alternating "Adjusting..." / "Reducing..."
```

Today a script or a test sets the sequence (as G1 does); the next work item lets the window set it. The code's comment
"will be reduced now" is false there.

**Fix.** Open the scope only where this run will be reduced: the model pending **and** the run held by the sequence
(as `curve` decides it — one function of the model answering both would keep them from drifting apart). A value of T2:
a pending model and a LIQREF run its sequence does not hold — no scope opened, `reductions` 0.

### 2. B4's values — "each curve's data equal to its arrays" is held for x and y, not for the errors

B4 draws the opened file's curve, each angle and the active run "with its errors"; its values: "each curve's data
equal to its arrays" (R6: "with errors"). T4 reads each line's x and y and never the error bars; each of these builds
passes (`7 passed`): the opened file's curve drawn without `yerr`; the other angles drawn without `yerr`; the active
run's bars taken from `dQ`.

**Fix (tests only).** For each `errorbar` entry, compare its bar segments with `R ± dR` of its arrays.

### 3. Section 7, M7 — "an entry added to MAGREF's plot" stays green in the branch with a direct beam

M7's assertion is T7's written list of labels. T7 draws the repository's MAGREF file without a direct beam; an entry
added in the branch that draws a normalized curve (a MAGREF file with a direct beam) leaves this file and
`main_gui_test.py` green (`7 passed`, `130 passed`). In the branch T7 draws, the same build is red, and so is x left
logarithmic.

**Fix (tests only).** A case of T7 with a direct beam set: its labels and x scale as the base gives them (written out).

## Advisory (no change asked)

- With `pending` replaced by `reductions == 0`, T2 passes: a reduction after a change of the recipe is never shown
  inside the scope.
- B5: `dR >= R` passes (no point has `dR == R`); another marker or colour passes. B3: the bound ignored passes; a file
  with no data line giving an empty curve rather than None passes. B1: `curves()` without its sort passes (the stand-in
  gives the angles in order). B4: the combined curve drawn with markers passes.
- T4 and T5 do not assert the state they build; the window's fixture stands in the dialogs silently and not `exec_`,
  so a dialog fails no test.
- The two reads of the opened file are not tied together: a file replaced between them gives one file's recipe and
  another's curve (`_data_block` drops the read's status; comparing it with the first read's would tie them).
- Wording: "read once" (in `_data_block` and `4a2923f`) is true of that function's own read; `open` reads the file
  twice. `e458e75`'s "only an interrupt passes through": an exit of the interpreter does too.
- Carried from K20: after a LIQREF open, "Complete" is set and not painted while the re-said sentence is up.
