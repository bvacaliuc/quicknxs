# todo — `liqref-display-bands` (K9) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-display-bands`), not a plan revision. Gated commit: `dd61a4d`
(`qa/liqref-display-bands`), attempt 1 of 3. The work order: the plan at `triage/liqref-display-bands`. Every blocking
item cites the clause it fails; everything else is advisory. Every token below is made up; nothing of the reference.

**Two things block, both in the window's mouse and mode code, each a few lines:** a drag whose release was lost is not
ended by a motion with no button held, with the window's real events (B8); and leaving the bands' mode redraws four
plots for every MAGREF file too ("MAGREF is not changed"). The turn, the bands' arithmetic, the fields, the drags, the
modes, the labels and the new leg hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 1102 s;
  suite 469 passed (491.8 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; `magref` no
  difference (no baseline recorded); ground-truth-window and -window-from-file 45 identical each;
  **ground-truth-window-bands 45 identical (61.1 s)**; reference-leak 0 findings (331.8 s). Token check 0. CI on
  `dd61a4d`: `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **G1, by this seat on the facility** (the campaign's ledger script, a home of its own): the first manifest row's
  stored file loaded in 2 s, no dialog, nothing raised in a slot, reduced once; the sentence said; the four fields hold
  the recipe's peak and low-resolution range, the checkbox its subtraction; one background bound dragged by two pixels:
  that bound alone moved by two; dragged back: the recipe the row's again; the sequence reduced 3 times in all (the
  opening, the drag, the drag back), each about 1 s.
- **Numbers (B1, B3–B5):** the repository's LIQREF sample through `from_histogram`: `data` the file's with its first two
  axes exchanged, `xtofdata` and `xydata` the file's own, bitwise; the sizes and active areas exchanged; the largest of
  `xdata` at 129; `from_event` and `from_event_h5` (stood in) turned once, bitwise; both MAGREF samples, all 8 datasets,
  bitwise as at `5498d19`. B4's table and `bound` hold; `ends` against an exact rational reference over every tenth of
  centre and width on both axes (about two million pairs): no difference; `fields(ends(...))` comes back to the same
  `ends`. `bounds` equals the library's sorter on 100000 random entries. `set_bands` writes the position's entry alone,
  as whole numbers, over 3000 random calls. The library's pixel numbering and the reader's turned index agree: a band
  at 140–150 holds the same events in both.
- **The window (offscreen, the reduction stood in, matplotlib's own canvas events):** each field by typing and Enter,
  by leaving it, by its arrows, and the checkbox by Space: one `set_bands`, one reduction in K10's scope, one
  "Complete"; the same value writes nothing; all seven drags change the model once, at the release, with no drawing
  asked for during the drag, the lines following; a drag and back restores the recipe; zoom mode does nothing;
  entering and leaving the mode (a run of the sequence, another, a run not held, MAGREF, and back) restores the
  window's own values, tooltips and enabled states, and MAGREF's edits touch neither the roles' regions nor the recipe;
  the labels change to the detector's and back; the sample's brightest X-ToF row drawn at 129; the lines on the
  304-pixel axis. MAGREF's fields, lines, labels and drags are those of `5498d19`.

## Blocking (against a clause of the plan)

### 1. B8 — "a motion with no button held, after a drag whose release did not arrive, ends the drag as the release does" does not hold with the window's real events

B8's table: "a press and a motion on `x_project`, then a motion with no button, no release | at that motion: as a
release". Matplotlib gives a motion event the `button` of the last press on that canvas, so the motion with no button
held arrives with `button` set, and `_band_motion_ends` never sees `None`: the drag goes on (the UI review, through
matplotlib's own event processing):

```
motion to 150, no button held (the release lost):  drag still 'centre', refXPos 150.0, set_bands 0
motion to 152:                                     drag still 'centre', refXPos 152.0
```

T8 passes because its made-up events skip that step of matplotlib's.

**Fix.** Tell "no button held" by the event's set of buttons held (`event.buttons`, empty), or by the GUI event's own
state, not by `event.button`; and drive T8's value through `MouseEvent(...)._process()` (or the canvas's own
`button_press_event`/`motion_notify_event`), so that matplotlib fills the event as it does in the window.

### 2. The declared scope — "MAGREF is not changed": leaving the bands' mode redraws four plots for every MAGREF file

`_leave_band_mode` redraws the X-Y and X-ToF overviews and the two projections each time it is called, also when the
window was already in its own mode. So a MAGREF file now redraws them at each `calcReflParams` (reproduced by this
seat with the UI review's probe, both at `5498d19` and here, the repository's MAGREF file):

```
5498d19:  calcReflParams x 5 -> drawings {}                                                   0.07 s
dd61a4d:  calcReflParams x 5 -> {x_project: 5, xtof_overview: 5, xy_overview: 5, y_project: 5}   0.38 s
          (a MAGREF open: 0.16 s -> 0.24 s)
```

**Fix.** Draw on leaving only where the window was in the bands' mode. A value of T7 (or of the MAGREF test): the
drawings asked for by `calcReflParams` on the repository's MAGREF file are what the base asks for (none).

## Advisory (no change asked)

- A width's arrow up then down shifts the peak by one pixel (140–150, 140–151, 141–151): B4's rule of the tie upward,
  as written.
- B9's sentence after a change is said outside any busy scope, so K10's "Reducing" scope clears it (shown for at most
  the trigger's 0.25 s).
- Opening the repository's MAGREF file, then its old-format LIQREF sample, draws the sample's turned (304, 256) X-Y
  image inside MAGREF's extent (stretched; the axis's numbers wrong): the window's `imshow` keeps the extent of the
  first image it drew. The base had the same fault for new-format files; the turn puts the old format there too.
- After a LIQREF gesture "Complete" stays hidden (carried from K20).
