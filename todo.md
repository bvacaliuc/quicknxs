# todo — `liqref-window-seam` (K20) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-window-seam`), not a plan revision. Gated commit: `71217ec`
(`qa/liqref-window-seam`), attempt 1 of 3. The work order: the plan at `triage/liqref-window-seam` (as amended at
step 0 and at the gate). Every blocking item cites the clause it fails; everything else is advisory. Every token below
is made up; nothing of the reference.

**Five things block, each small:** two in the window's behaviour (a sentence the status bar loses; GISANS refused
for a MAGREF file after a LIQREF run), one of the declared scope (to be amended by the Analyst; no code asked), and two
rows of section 7 whose named wrong build stays green in a plain form (the tests). The seam, the model, the drawing,
MAGREF's own way and the new leg hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 863 s;
  suite 439 passed (384.6 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; `magref` 5 cases,
  37 files, no difference (16.8 s) against the baseline this seat recorded at `71217ec`; **ground-truth-window 45
  identical (39.1 s)** (G1); reference-leak 0 findings (325.5 s); the tree unchanged. Token check 0. CI on `71217ec`:
  `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **The MAGREF baseline moved by B6's rule, checked by this seat:** its own old baseline (recorded at `bef0eca`, tree
  `fd91a36`) kept aside; a new one recorded at `71217ec` with the leg's two commands (tree `ae2f773`, unmodified, the
  packages hash in it); `compare(old, new)`: the four MAGREF cases 0 differences; the fifth, the repository's LIQREF
  sample, 4 files exported before and `NotAvailable` raised now (acceptance 7).
- Acceptance 2 to 5, by this seat: 12 files (six new, six changed, `gate/legs/magref.py` in `BASELINE_TREE` and its
  comment only); `qio.py`, `separate_plots.py`, `rawcompare_plots.py` hold the seam's import and its calls and no other
  line; no call of the class `Reflectivity` in the four files; under `tests/` the two new files alone.
- **G2 (M8), by this seat on the facility** (a scratch clone at `71217ec`, the row function changed for the trial
  and changed back, the leg alone): (a) the window's `R` x 1.001 before it is written, for manifest rows 1 to 3:
  those three fail, each naming its row and every position, the other 42 identical; (b) the model's result
  forgotten before each run: rows 1 to 3 fail, "the window reduced the sequence 3 / 4 / 3 times, not once" (their
  angles), the other 42 identical.
- **UI:** the LIQREF curve is drawn whole (x Q, y R, bars R±dR; every point with the range set to cut), on a log axis
  as for MAGREF; no save-plot-data path reads it; each of B5's eight menu and toolbar actions puts its sentence in the
  status bar with no dialog, keeps the range and leaves both lists empty, and a second trigger changes nothing; with a
  LIQREF result and MAGREF active, and the reverse, `setNorm` and `addRefList` refuse; the reduction runs inside
  `fileOpen`'s `busy()` (wait cursor on); five `calc_refl` on the kept result 0.2 ms.
- **Design:** the seam is the one place the four files make a result; importing the model pulls in no Qt, pyplot
  or library; the recipe's identity is type-strict, deep and cheap; a kept error is raised again without reducing,
  and `forget()` clears it. MAGREF: both sample files through `calc_refl` (with and without a direct beam),
  `plot_refl` (whole and cut), `addRefList`, `recalculateReflectivity` and `qio`'s exports give identical digests at
  `25c2822` and `71217ec`, with no LIQREF sentence and no dialog.
- **Tests:** every other named wrong build of section 7 red at its named assertion (124 builds: each of the nine inner
  names, the recipe's identity by whole-recipe `==`, without types, by top-level keys, by `dict ==`; both deep copies;
  the kept error; B4's one reduction; the MAGREF refusal for 11 of the 12 rows); both new files 10 of 10; the window
  tests and `qio`'s: 155 passed with warnings as errors.

## Blocking (against a clause of the plan)

### 1. B5 — "the sentence is in the status bar" does not hold for `automaticExtraction` with the window's own `fileOpen`

B5: "For each of the first nine: the sentence is in the status bar, and no dialog and no file dialog was asked for."
`automaticExtraction` is one of the nine. Where a file of its list opens as LIQREF's, the function says the sentence
and ends its loop — and then opens the last file again; that open runs `busy()` and `_activity_transient`, and each
clears the status bar. With the window's real `fileOpen` on the repository's LIQREF sample (the reduction stood in;
the facility's paths barred by an audit hook; a home of the probe's own), reproduced by this seat:

```
real fileOpen, the model's sequence holds the run   sentence said; status bar now ''; indicator 'Complete'; table 0
real fileOpen, no sequence                          sentence said; status bar now ''; indicator 'Complete'; table 0
fileOpen stood in, as T5 does                       sentence said; status bar now 'Automatic extraction is not ...'
```

T5 stands `fileOpen` in, so it cannot see it. The user is not told why the table is empty.

**Fix.** Say the sentence after the last file is opened again (or give it to `busy()` as its closing text), and a value
of T5 with the window's own `fileOpen` on the repository's LIQREF sample: the sentence is in the status bar after the
call.

### 2. B7 — "the helper is false" for a MAGREF dataset does not hold for GISANS after a LIQREF run

B7: "For a dataset that is not LIQREF's ... the helper is false (B5), and `calc_refl` and `plot_refl` take their old
way"; failure mode 4. `plot_gisans` asks the helper without `dataset_only`, and it runs on the path that loads a file
(`plotActiveTab`) before `calc_refl` has replaced `self.refl`. So a MAGREF file opened after a LIQREF run, with the
GISANS tab active, gets the LIQREF sentence and no GISANS (shown by the design review, offscreen, the reduction stood
in):

```
71217ec:                         GISANS started for the MAGREF file: False | LIQREF sentence said: ['GISANS is not available for LIQREF.']
25c2822, and 71217ec without the LIQREF open:  True | []
```

**Fix.** `plot_gisans` asks about the active dataset alone (`dataset_only`), and the GISANS thread is never handed a
LIQREF result's `options` (its `normalization` is a text). A value of T5/T6: the repository's MAGREF file opened
after a LIQREF result, with the GISANS tab active: GISANS starts, and no sentence is said.

### 3. The declared scope — `autoRef`'s walk is stopped at a place the scope does not list

The scope's `quicknxs/main_gui.py` is "in these places and no other": the helper's call at the top of each function
of B5's table, and `automaticExtraction`'s stop. `a16f5de` ("found by CI") adds a second call inside `autoRef`'s walk,
where it reaches a LIQREF file. The design review finds the behaviour right — it is `automaticExtraction`'s stop, for
`autoRef` — and no amendment covers it. **The way out is an amendment of the scope by the Analyst** (as at step 0
and at the gate), not a revert: no change of code is asked of this item. If the scope is not amended, the line
goes.

### 4. Section 7, M5a — "the caller returns at once" stays green for three rows of B5's table

B5: the helper is true, "it then logs the feature's sentence at INFO ... and the caller returns at once". With the
`return` dropped (the sentence said, the function going on), `cutPoints`, `plot_xtof` and `plot_gisans` each leave the
tests green (`8 passed`): T5 sets up no direct beam, so for these three the old way changes nothing and "the lists and
the two widgets are what they were" cannot fail. With a MAGREF direct beam that the made-up LIQREF dataset matches
(`getNorm()` shown not None first), each such build does harm: `cutPoints` moves the range (from 3, 4 to 76, 2);
`plot_xtof` divides the LIQREF image by the MAGREF beam; `plot_gisans` starts the GISANS calculation, which raises
(the test review's probe; red on each of the three builds, green at `71217ec`).

**Fix (tests only).** T5 builds that state (a matching MAGREF direct beam, shown first) for the rows whose old way reads
the direct beam.

### 5. Section 7, M1c — "the text of that file holds no call of the class" stays green for a call by the module's name

T1's check is the pattern `(?<![.\w])Reflectivity\(`: a call written `qreduce.Reflectivity(...)` (with `from . import
qreduce`) passes it, in `separate_plots.py` and in `main_gui.py`'s `recalculateReflectivity` (`8 passed`). Acceptance
4's `\bReflectivity\(` would find it; a name bound by `as` gets past both.

**Fix (tests only).** Find the calls through the syntax tree (`ast`: a `Call` whose function resolves to
`qreduce.Reflectivity` by any name it is imported or bound under), or at least drop the `.` from the look-behind.

## Advisory (no change asked)

- The same clearing, after real gestures, for three more sentences: B4's "no sequence" sentence after an open (the
  common case today, since nothing in the window sets the sequence yet), `plot_xtof`'s through its tab or checkbox, and
  `calcReflParams`'s.
- `calcReflParams`' sentence is said on every LIQREF open, also with the automatic X peak off.
- `results._held` keeps a closed window's model and recipe; `use(None)` on close would drop them.
- `rangeStart`, `rangeEnd` and the band widgets stay editable for LIQREF and change nothing; nothing says so.
- `plot_overview`'s normalized X-ToF is not guarded (only `plot_xtof` is); reached only if a MAGREF direct beam matched
  a LIQREF run's ToF and wavelength centre (not shown).
- `drawBG` with the advanced-background dialog already open, then a LIQREF run: `AttributeError: 'str' object has no
  attribute 'Rraw'` (the base: nothing), not `NotAvailable` with its sentence as B5's row promises.
- `curve` "does not raise for a run" holds for K2's error only: a reduction that raises another type escapes, is not
  kept, and is reduced again on each call (the adapter's import of the library is outside its `try`).
- Raising the kept error again grows its traceback (4, 22, 202 entries after 1, 10, 100 calls): `with_traceback(None)`.
- Wording: `results.py`'s "the one place" — `polarization_gui.py` still makes five MAGREF results by the class; the
  commit note "nothing changed" is not so for `automaticExtraction` and `calcReflParams`.
- `_same` names the recipe's five fields by hand (`dataclasses.fields` would follow the type); dropping `runs`, the
  experiment or a directory from it, comparing the first recipe's keys only, or lists without their length, leaves
  the tests green: a changed sequence with the same settings would show a stale curve (D-7's harm).
- The last `use()` wins, and `calc_refl` asks `results.model()`, not `self.liqref`: a second window takes the seam.
- Tests: `result()` re-raising a new error of the same text passes (T2 checks the type); `curve`'s guard for a run that
  is not an integer can be removed (a float run would get a curve); a silent early return for MAGREF in `cutPoints`,
  `normalizeTotalReflection`, `exportRawData`, `open_advanced_background` or `plot_gisans` stays green (only
  `addRefList`'s goes red); T3 changes `options` by hand where its value names the window doing it; T5's LIQREF loop
  does not show that `gui.refl` is a LIQREF result; T7 and part of T5 record dialogs without asserting none; no test
  reaches a B5 function by a click or a shortcut. The window tests write the real `~/.quicknxs/` as the existing ones
  do (the campaign's real-home todo).
