"""The window's reduction table for a LIQREF sequence (K7, B11): each cell of QuickNXS's own table holds what the row's
recipe holds, read by the leg itself; an angle moved there and back leaves the recipe the given one; and the reduction
through the window is the reference's.

For every row of the reference's manifest, in a worker of K1's rows machinery (``gate/rows.py``), the window made and
its model given the row's recipe as K9's leg does (``gate/window_truth.py``, whose functions this uses as they are), its
delayed trigger answered by a recorder: a drawing asked for is recorded and not made, and the leg reduces where it says,
with ``calc_refl()``.

1. The first position's run opened with ``fileOpen(path, do_plot=False)``: the table has fifteen columns and one row for
   each position; each cell holds the leg's own reading of the recipe at that position (read here, not through
   ``quicknxs/liqref/sequence.py``); the model's recipe is the one given and nothing was reduced. A position with a
   member the window does not take fails, and says which.
2. Where the sequence has two runs or more: the last row made current, "Move Angle Up": the runs and each holding list
   have their last two positions exchanged and nothing else differs (the leg's own exchange); "Move Angle Down": the
   recipe is the one given.
3. Position 1's ``Scale`` cell typed with the text of twice the factor it holds: the recipe differs from the one given
   in ``ScaleFactor``'s first entry alone, which is twice what it was; with the first run looked at, ``calc_refl()``:
   the model reduced once; the window's result is kept.
4. That cell typed with the text it held: the recipe is the one given (the model's comparison, each value's type
   included); then for each position ``fileOpen``, ``calc_refl()``, the curve written and held to the reference's
   hashes by K1's comparison; the model reduced twice in all.
5. The result kept at step 3 has ``R`` and ``dR`` twice step 4's first angle's (within 1e-12 relative), ``Q`` and
   ``dQ`` equal, and an ``R`` that is not 0.
6. No dialog was asked for and nothing was raised in a slot.

A failure names the manifest row, the position and the column (``failing``), never an experiment, a sequence or a run.
"""
import copy
import json
import os
import sys

from gate import program_truth, truth, window_truth

HEADERS = ("Pos", "Run", "Direct beam", "Peak lo", "Peak hi", "Bg 1", "Bg 2", "Bg 3", "Bg 4", "Subtract", "TOF min",
           "TOF max", "Method", "Offset", "Scale")
# the settings the library reads by the run's index, as the leg reads them
BY_INDEX = ("DBname", "RB_Ymin", "RB_Ymax", "BkgROI", "useBS", "ThetaShift", "ScaleFactor", "tof_min", "tof_max",
            "method_per_run", "LambdaMin", "LambdaMax")
DEFAULTS = {"tof_min": 0, "tof_max": 100000, "ThetaShift": 0, "ScaleFactor": 1, "method_per_run": "meantheta",
            "useBS": 1}


def failing(number, position, column, what):
    """The detail of a failing cell: the manifest row, the position and the column, and what failed."""
    return "manifest row %d, position %d, column %s: %s" % (number, position, column, what)


def text(value):
    """A number's text as the table shows it: a whole number by str, a decimal by repr."""
    return repr(value) if isinstance(value, float) else str(value)


def _entry(settings, name, position, count):
    values = settings.get(name)
    if values is None or values == []:
        return DEFAULTS.get(name)
    if name == "method_per_run" and isinstance(values, list) and len(values) == 1 and count > 1:
        return values[0]
    return values[position - 1] if isinstance(values, list) and len(values) >= position else None


def reading(recipe, position):
    """The leg's own reading of the recipe at ``position``: the fifteen cells, each a text, the Subtract cell a truth
    value; None where the recipe holds nothing there for the cell."""
    settings, count = recipe.settings, len(recipe.runs)

    def entry(name):
        return _entry(settings, name, position, count)

    background = entry("BkgROI") or [None] * 4
    method = entry("method_per_run")
    cells = [str(position), text(recipe.runs[position - 1]), entry("DBname"), entry("RB_Ymin"), entry("RB_Ymax")]
    cells += list(background) + [bool(entry("useBS"))]
    cells += [entry("tof_min"), entry("tof_max"), method.lower() if isinstance(method, str) else None]
    cells += [entry("ThetaShift"), entry("ScaleFactor")]
    for column in (3, 4, 5, 6, 7, 8):  # the bands as K9 shows them: whole pixels
        cells[column] = None if cells[column] is None else str(int(cells[column]))
    for column in (10, 11, 13, 14):
        cells[column] = None if cells[column] is None else text(cells[column])
    return cells


def _exchanged(recipe):
    """The leg's own exchange of the last two positions: the runs and each list that holds them; a tail stays."""
    moved, count = copy.deepcopy(recipe), len(recipe.runs)
    runs = list(moved.runs)
    runs[-2], runs[-1] = runs[-1], runs[-2]
    moved.runs = runs
    for name in BY_INDEX:
        values = moved.settings.get(name)
        if isinstance(values, list) and len(values) >= count:
            values[count - 2], values[count - 1] = values[count - 1], values[count - 2]
    return moved


def _write(gui, path):
    from quicknxs.liqref.model import LiqrefReflectivity

    if not isinstance(gui.refl, LiqrefReflectivity):
        return "the window's result is not a LIQREF result"
    if gui.refl.said is not None:
        return "the window's result has no points"
    program_truth.write_block(path, gui.refl)
    return None


def walk(gui, number, given, positions, path_of, compare, scratch):
    """Steps 1 to 5 for one row: ``gui`` the window (its delayed trigger a recorder), its model holding ``given``;
    ``positions`` the (position, run) of the sequence in its order; ``path_of(run)`` a run's file;
    ``compare(position, path)`` whether the curve written at ``path`` is the reference's for ``position``. Each
    position's curve of step 4 is written to ``scratch/angle-<position>.dat``. Returns what failed (nothing: the row
    holds)."""
    from qtpy.QtCore import Qt

    from quicknxs.liqref.model import _same

    model, table, problems = gui.liqref, gui.ui.reductionTable, []
    gui.fileOpen(path_of(positions[0][1]), do_plot=False)
    if table.columnCount() != len(HEADERS) or table.rowCount() != len(positions):
        return ["manifest row %d: the table has %d columns and %d rows, not %d and %d" % (
            number, table.columnCount(), table.rowCount(), len(HEADERS), len(positions))]
    for position, _run in positions:
        for column, expected in enumerate(reading(given, position)):
            item = table.item(position - 1, column)
            if column == 9:
                shown = item is not None and bool(item.flags() & Qt.ItemIsUserCheckable) and \
                    item.checkState() == Qt.Checked
                taken = item is not None and bool(item.flags() & Qt.ItemIsUserCheckable)
            else:
                shown = item.text() if item is not None else ""
                taken = shown != ""
            if expected is not None and not taken:
                problems.append(failing(number, position, HEADERS[column], "the window does not take it"))
            elif expected is not None and shown != expected:
                problems.append(failing(number, position, HEADERS[column], "the cell is not the recipe's"))
    if not _same(model.recipe, given) or model.reductions != 0:
        problems.append("manifest row %d: the opening changed or reduced the recipe" % number)
    if problems:
        return problems
    if len(positions) >= 2:
        table.setCurrentCell(len(positions) - 1, 0)
        gui.actionMoveAngleUp.trigger()
        if not _same(model.recipe, _exchanged(given)):
            problems.append(failing(number, len(positions), "Pos", "moved up, the recipe is not the one with the last "
                                                                   "two positions exchanged"))
        gui.actionMoveAngleDown.trigger()
        if not _same(model.recipe, given):
            problems.append(failing(number, len(positions) - 1, "Pos", "moved back, the recipe is not the one given"))
    import numpy

    from quicknxs.liqref.model import LiqrefReflectivity, _equal

    factor = model.angles()[0].scale
    held = table.item(0, HEADERS.index("Scale")).text()
    table.item(0, HEADERS.index("Scale")).setText(text(factor * 2))
    doubled = copy.deepcopy(given.settings)
    doubled["ScaleFactor"][0] = factor * 2
    if not _equal(model.recipe.settings, doubled) or list(model.recipe.runs) != list(given.runs):
        problems.append(failing(number, 1, "Scale", "twice the factor typed, the recipe is not the one given with "
                                                    "its first factor doubled"))
    gui.fileOpen(path_of(positions[0][1]), do_plot=False)
    gui.calc_refl()
    kept = gui.refl if isinstance(gui.refl, LiqrefReflectivity) and gui.refl.said is None else None
    if model.reductions != 1:
        problems.append(failing(number, 1, "Scale", "the factor doubled was reduced %d times, not once" %
                                model.reductions))
    table.item(0, HEADERS.index("Scale")).setText(held)
    if not _same(model.recipe, given):
        problems.append(failing(number, 1, "Scale", "the text it held typed again, the recipe is not the one given"))
    first = None
    for position, run in positions:
        gui.fileOpen(path_of(run), do_plot=False)
        gui.calc_refl()
        if position == positions[0][0]:
            first = gui.refl
        path = os.path.join(scratch, "angle-%d.dat" % position)
        why = _write(gui, path)
        if why is not None:
            problems.append(window_truth.failing(number, position, why))
        elif not compare(position, path):
            problems.append(window_truth.failing(number, position, "the curve is not the reference's"))
    if model.reductions != 2:
        problems.append("manifest row %d: the window reduced the sequence %d times, not twice" % (number,
                                                                                                   model.reductions))
    follows = kept is not None and isinstance(first, LiqrefReflectivity) and first.said is None and \
        numpy.array_equal(kept.Q, first.Q) and numpy.array_equal(kept.dQ, first.dQ) and \
        numpy.allclose(kept.R, 2 * numpy.asarray(first.R), rtol=1e-12, atol=0) and \
        numpy.allclose(kept.dR, 2 * numpy.asarray(first.dR), rtol=1e-12, atol=0) and \
        bool((numpy.asarray(first.R) != 0).any())
    if not follows:
        problems.append(failing(number, 1, "Scale", "the first angle does not follow its factor: R and dR not twice, "
                                                    "Q or dQ not equal, or R 0 throughout"))
    return problems


def table_row(row):
    """One manifest row (a ``rows.Row``) through the window's table; (outcome, detail)."""
    return window_row(row, walk, "table-row-%02d")


def window_row(row, walk, name):
    """K7's harness of one manifest row, given the walk (K8, D-11): the row's direct-beam copies held to the recipe's
    hashes; the window made with its dialogs stood in and its delayed trigger a recorder; the model given the row's
    recipe; ``walk(gui, number, given, positions, path_of, compare, scratch)``, ``scratch`` named ``name % number``;
    the curves the walk wrote, ``angle-<position>.dat``, held to the reference's hashes. (outcome, detail)."""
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
    out = os.path.join(row.scratch, name % row.number)
    os.makedirs(out)
    asked, raised, drawings = [], [], []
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
        gui.trigger = lambda action, *args: drawings.append(action)  # recorded, not made
        problems = []
        if asked:
            problems.append("manifest row %d: the window asked for a dialog when it was made" % row.number)
        made = len(asked)
        recipe = program_truth.recipe_of(reference, row.mount, beams)
        gui.liqref.set_recipe(recipe)
        problems += walk(gui, row.number, gui.liqref.recipe, [(part["position"], part["run"]) for part in parts],
                         lambda run: window_truth.raw_path(recipe.raw_directory, run), compare, out)
        if len(asked) > made:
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
