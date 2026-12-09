"""The window's bands (K9, B11): QuickNXS's own window shows a LIQREF run's bands from its sequence's settings, a band
moved with the window's own mouse handler reaches the reduction, and moved back the reduction is the reference's.

For every row of the reference's manifest, in a worker of K1's rows machinery (``gate/rows.py``), the window made and
its model given the row's recipe as K20's leg does (``gate/window_truth.py``, whose functions this uses as they are):

1. for each position, in the sequence's order: ``fileOpen(path, do_plot=False)``; the model's recipe is the one given
   (the model's own comparison) and nothing was reduced; the fields hold the position's peak, its low-resolution range
   and its subtraction (``quicknxs/liqref/bands.py``). A position whose peak, range or subtraction the window does not
   take fails, and says which;
2. with the last position's run active, its peak is moved by one pixel through ``plotPickX`` (a made event of the left
   button at the peak's centre, one at the centre and a pixel more, or less where the peak ends at the detector's last
   pixel) and ``plotRelese``: the recipe then differs from the one given in that position's ``RB_Ymin`` and
   ``RB_Ymax``, each by that pixel, and in nothing else; ``calc_refl()`` reduces once, and that position's curve is
   **not** the reference's;
3. the peak is moved back the same way: the recipe is the one given; for each position ``fileOpen`` and
   ``calc_refl()``, the curve held to the reference's hashes by K1's comparison; the model reduced twice in all;
4. no dialog was asked for and nothing was raised in a slot.

A failure names the manifest row and the position (``failing``), never an experiment, a sequence or a run.
"""
import copy
import json
import os
import sys
from types import SimpleNamespace

from gate import program_truth, truth, window_truth

failing = window_truth.failing


def _event(button, place):
    return SimpleNamespace(button=button, xdata=place, ydata=None, name="made-up")


def _move(gui, start, end):
    """The peak's centre taken at ``start`` and moved to ``end`` by the window's own handler, then released."""
    gui.plotPickX(_event(1, start))
    gui.plotPickX(_event(1, end))
    gui.plotRelese(_event(None, end))


def _write(gui, path):
    """The window's result written as K2's leg writes a curve; None, or why it was not."""
    from quicknxs.liqref.model import LiqrefReflectivity

    if not isinstance(gui.refl, LiqrefReflectivity):
        return "the window's result is not a LIQREF result"
    if gui.refl.said is not None:
        return "the window's result has no points"
    program_truth.write_block(path, gui.refl)
    return None


def walk(gui, number, given, positions, path_of, compare, scratch):
    """Steps 1 to 3 for one row: ``gui`` the window, its model holding ``given``; ``positions`` the (position, run) of
    the sequence in its order; ``path_of(run)`` a run's file; ``compare(position, path)`` whether the curve written at
    ``path`` is the reference's for ``position``. Each position's curve of step 3 is written to
    ``scratch/angle-<position>.dat``. Returns what failed (nothing: the row holds)."""
    from quicknxs.liqref import bands
    from quicknxs.liqref.model import _equal, _same

    model, ui, problems = gui.liqref, gui.ui, []
    for position, run in positions:
        gui.fileOpen(path_of(run), do_plot=False)
        if not _same(model.recipe, given) or model.reductions != 0:
            problems.append(failing(number, position, "a run that became active changed or reduced the recipe"))
        shown = bands.read(given.settings, position)
        missing = [name for name, member in (("the peak (RB_Ymin and RB_Ymax)", shown.peak),
                                             ("the low-resolution range (data_x_range)", shown.low_resolution),
                                             ("the subtraction (useBS)", shown.subtract)) if member is None]
        if missing:
            problems.append(failing(number, position, "%s not taken by the window" % " and ".join(missing)))
            continue
        held = ((ui.refXPos.value(), ui.refXWidth.value()), (ui.refYPos.value(), ui.refYWidth.value()),
                ui.bgActive.isChecked())
        if held != (bands.fields(*shown.peak), bands.fields(*shown.low_resolution), shown.subtract):
            problems.append(failing(number, position, "the fields do not hold the position's bands"))
    if problems:
        return problems
    position = positions[-1][0]
    lo, hi = bands.read(given.settings, position).peak
    centre, step = (lo + hi) / 2.0, (1 if hi < bands.RESOLVED - 1 else -1)
    _move(gui, centre, centre + step)
    moved, expected = model.recipe.settings, copy.deepcopy(given.settings)
    expected["RB_Ymin"][position - 1], expected["RB_Ymax"][position - 1] = lo + step, hi + step
    others = [name for name in set(moved) | set(expected) if name not in ("RB_Ymin", "RB_Ymax")]
    if moved.get("RB_Ymin") != expected["RB_Ymin"] or moved.get("RB_Ymax") != expected["RB_Ymax"] or \
            not all(_equal(moved.get(name), expected.get(name)) for name in others):
        problems.append(failing(number, position, "the peak moved by one pixel did not change the recipe in that "
                                                  "pixel alone"))
    gui.calc_refl()
    if model.reductions != 1:
        problems.append(failing(number, position, "the moved peak was reduced %d times, not once" % model.reductions))
    path = os.path.join(scratch, "moved-%d.dat" % position)
    why = _write(gui, path)
    if why is not None:
        problems.append(failing(number, position, "with the peak moved, " + why))
    elif compare(position, path):
        problems.append(failing(number, position, "the moved curve is the reference's: the band did not reach the "
                                                  "reduction"))
    _move(gui, centre + step, centre)
    if not _same(model.recipe, given):
        problems.append(failing(number, position, "moved back, the recipe is not the one given"))
    for position, run in positions:
        gui.fileOpen(path_of(run), do_plot=False)
        gui.calc_refl()
        path = os.path.join(scratch, "angle-%d.dat" % position)
        why = _write(gui, path)
        if why is not None:
            problems.append(failing(number, position, why))
        elif not compare(position, path):
            problems.append(failing(number, position, "the curve is not the reference's"))
    if model.reductions != 2:
        problems.append("manifest row %d: the window reduced the sequence %d times, not twice" % (number,
                                                                                                   model.reductions))
    return problems


def bands_row(row):
    """One manifest row (a ``rows.Row``) through the window's bands; (outcome, detail)."""
    with open(row.recipe, encoding="utf-8") as handle:
        reference = json.load(handle)
    beams = os.path.join(row.cache, "direct-beam", reference["ipts"])
    for beam in reference["direct_beam"]:
        copied = os.path.join(beams, beam["name"])
        if not os.path.isfile(copied) or truth._sha1(copied) != beam["sha1"]:
            return "cannot", "manifest row %d: a direct-beam copy in the cache is missing or not the recorded one" % (
                row.number)
    cannot = window_truth._window_process(row.scratch)
    if cannot:
        return "cannot", "manifest row %d: %s" % (row.number, cannot)
    out = os.path.join(row.scratch, "bands-row-%02d" % row.number)
    os.makedirs(out)
    asked, raised = [], []
    window_truth._stand_in_the_dialogs(asked)
    from quicknxs.main_gui import MainGUI

    gui = MainGUI([])
    hook = sys.excepthook
    sys.excepthook = lambda kind, value, trace: raised.append(kind.__name__)
    parts = sorted(reference["expected"]["per_angle"], key=lambda part: part["position"])
    by_position = {part["position"]: part for part in parts}

    def compare(position, path):
        outcome, _detail = truth.compare_row(row.number, [(window_truth.LABEL % position, path,
                                                            by_position[position])])
        return outcome != "mismatch"

    try:
        gui.trigger.stay_alive = False
        gui.trigger.wait()
        gui.trigger = lambda action, *args: gui.processDelayedTrigger(action, args)
        problems = []
        if asked:
            problems.append("manifest row %d: the window asked for a dialog when it was made" % row.number)
        recipe = program_truth.recipe_of(reference, row.mount, beams)
        gui.liqref.set_recipe(recipe)
        problems += walk(gui, row.number, gui.liqref.recipe, [(part["position"], part["run"]) for part in parts],
                         lambda run: window_truth.raw_path(recipe.raw_directory, run), compare, out)
        if len(asked) > (1 if problems and problems[0].endswith("when it was made") else 0):
            problems.append("manifest row %d: the window asked for a dialog" % row.number)
        if raised:
            problems.append("manifest row %d: the window raised %s in a slot" % (row.number,
                                                                                 ", ".join(sorted(set(raised)))))
    finally:
        sys.excepthook = hook
        gui.close()
        window_truth._PROCESS["app"].processEvents()
    if problems:
        return "failed", "; ".join(problems)
    return truth.compare_row(row.number, [(window_truth.LABEL % position, os.path.join(out, "angle-%d.dat" % position),
                                           by_position[position]) for position in sorted(by_position)])
