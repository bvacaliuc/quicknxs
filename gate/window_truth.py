"""The window's ground truth (K20, B8): QuickNXS's own window, answering a LIQREF run through the seam
(``quicknxs/results.py``) from its model (``quicknxs/liqref/model.py``), shows the campaign reference's curve for that
run, row by row, and reduces each row's sequence once.

For every row of the reference's manifest, in a worker of K1's rows machinery (``gate/rows.py``):

1. the row's direct-beam copies in the seat's cache are held to the recipe's hashes, as K2's leg holds them
   (``gate/program_truth.py``);
2. the window is made as its tests make it (``tests/main_gui_test.py``: ``MainGUI([])``, its delayed trigger off), with
   every ``QMessageBox`` dialog stood in: a dialog asked for fails the row;
3. the window's model is given the row's recipe (``program_truth.recipe_of``);
4. for each run of the row, in the sequence's order: ``fileOpen(path, do_plot=False)``, then ``calc_refl()``; the
   result's ``Q``, ``R``, ``dR``, ``dQ`` are written as K2's leg writes a curve, and held to that angle's hashes by
   K1's comparison (``gate/truth.py``, ``compare_row``);
5. the model reduced the sequence once, or the row fails and says how many times;
6. the window is closed.

Once in each worker, before the window's module is imported, the home is a directory of that worker under the leg's
scratch (the window reads and writes its configuration and its state file there) and the platform plugin is
``offscreen``. An error raised in one of the window's slots (it would end the worker otherwise) is taken by an
excepthook and fails the row, naming the position.

A failure names the manifest row and the position (``failing``), never an experiment, a sequence or a run; what a
row raises is told by the machinery, which leaves out every number of four digits or more and every experiment.
"""
import json
import os
import sys

from gate import program_truth, rows, truth
from gate.runner import LegResult

DIALOGS = ("warning", "critical", "question", "information", "about", "aboutQt")
LABEL = "position %d"  # the label of a position's file in K1's comparison: its detail names the row and the position
_PROCESS = {}


def failing(number, position, what):
    """The detail of a failing position of a manifest row: the row and the position, and what failed."""
    return "manifest row %d, position %d: %s" % (number, position, what)


def raw_path(raw_directory, run):
    """A LIQREF run's raw file in its experiment's directory, as the facility names it."""
    return os.path.join(raw_directory, "REF_L_%d.nxs.h5" % run)


def _window_process(scratch):
    """Once in a worker: the home under the leg's scratch and the offscreen platform, before the window's module is
    imported; the Qt application. Returns None, or why the window cannot be made here."""
    if "home" not in _PROCESS:
        if "quicknxs.config" in sys.modules:
            return "the window's configuration was read before the worker's home was set"
        home = os.path.join(scratch, "window-home-%d" % os.getpid())
        os.makedirs(home)
        os.environ["HOME"] = home
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        _PROCESS["home"] = home
    from qtpy.QtWidgets import QApplication

    _PROCESS["app"] = QApplication.instance() or QApplication([])
    return None


def _stand_in_the_dialogs(asked):
    from qtpy.QtWidgets import QMessageBox

    for name in DIALOGS:
        setattr(QMessageBox, name, staticmethod(lambda *args, _name=name, **named: asked.append(_name) or
                                                QMessageBox.No))
    QMessageBox.exec_ = lambda self, *args, **named: asked.append("exec_") or 0


def window_row(row):
    """One manifest row (a ``rows.Row``) through the window, its recipe given to the model; (outcome, detail)."""
    return _window_row(row, from_file=False)


def window_row_from_file(row):
    """One manifest row through the window, its stored file opened by the window's own "Load Extraction" with a
    model given the row's raw directory and the cache's direct-beam copies (K11, B10); (outcome, detail)."""
    return _window_row(row, from_file=True)


def _window_row(row, from_file):
    """The row function, the way the sequence reaches the window taken by ``from_file``."""
    with open(row.recipe, encoding="utf-8") as handle:
        reference = json.load(handle)
    beams = os.path.join(row.cache, "direct-beam", reference["ipts"])
    for beam in reference["direct_beam"]:
        copy = os.path.join(beams, beam["name"])
        if not os.path.isfile(copy) or truth._sha1(copy) != beam["sha1"]:
            return "cannot", "manifest row %d: a direct-beam copy in the cache is missing or not the recorded one" % (
                row.number)
    stored = None
    if from_file:
        from gate import file_truth

        stored = file_truth.stored_file(reference.get("source_header") or "", row.mount)
        if stored is None:
            return "cannot", "manifest row %d: the recipe names no stored file" % row.number
    cannot = _window_process(row.scratch)
    if cannot:
        return "cannot", "manifest row %d: %s" % (row.number, cannot)
    out = os.path.join(row.scratch, "window-row-%02d" % row.number)
    os.makedirs(out)
    asked, raised = [], []
    _stand_in_the_dialogs(asked)
    from quicknxs.main_gui import MainGUI

    gui = MainGUI([])
    hook = sys.excepthook
    sys.excepthook = lambda kind, value, trace: raised.append(kind.__name__)
    try:
        gui.trigger.stay_alive = False
        gui.trigger.wait()
        gui.trigger = lambda action, *args: gui.processDelayedTrigger(action, args)
        from quicknxs.liqref.model import LiqrefReflectivity

        problems, files = [], []
        if asked:
            problems.append("manifest row %d: the window asked for a dialog when it was made" % row.number)
        if from_file:
            raw_directory = _loaded(gui, row, reference, beams, stored, asked, raised, problems)
        else:
            recipe = program_truth.recipe_of(reference, row.mount, beams)
            gui.liqref.set_recipe(recipe)
            raw_directory = recipe.raw_directory
        for part in sorted(reference["expected"]["per_angle"], key=lambda part: part["position"]):
            position, before = part["position"], (len(asked), len(raised))
            gui.fileOpen(raw_path(raw_directory, part["run"]), do_plot=False)
            gui.calc_refl()
            if len(raised) > before[1]:
                problems.append(failing(row.number, position, "the window raised %s in a slot" %
                                        ", ".join(raised[before[1]:])))
            if len(asked) > before[0]:
                problems.append(failing(row.number, position, "the window asked for a dialog"))
            path = os.path.join(out, "angle-%d.dat" % position)
            if not isinstance(gui.refl, LiqrefReflectivity):
                problems.append(failing(row.number, position, "the window's result is not a LIQREF result"))
            elif gui.refl.said is not None:
                problems.append(failing(row.number, position, "the window's result has no points"))
            else:
                program_truth.write_block(path, gui.refl)
            files.append((LABEL % position, path, part))
        if gui.liqref.reductions != 1:
            problems.append("manifest row %d: the window reduced the sequence %d times, not once" % (
                row.number, gui.liqref.reductions))
    finally:
        sys.excepthook = hook
        gui.close()
        _PROCESS["app"].processEvents()
    outcome, detail = truth.compare_row(row.number, files)
    if problems:
        return "failed", "; ".join(problems + ([detail] if detail else []))
    return outcome, detail


def _loaded(gui, row, reference, beams, stored, asked, raised, problems):
    """The row's stored file opened by the window's "Load Extraction", the window given a model whose directories
    are the row's raw directory and the cache's direct-beam copies; what went wrong added to ``problems``; the raw
    directory returned (K11, B10)."""
    from quicknxs import results
    from quicknxs.liqref.model import Model
    from quicknxs.qreduce import LRDataset

    raw = os.path.join(row.mount, reference["ipts"], "nexus")
    model = Model(directories=lambda experiment: (raw, beams))
    gui.liqref = model
    results.use(model)
    before = (len(asked), len(raised))
    gui.loadExtraction(stored)
    if len(asked) > before[0]:
        problems.append("manifest row %d: the window asked for a dialog when it opened the stored file" % row.number)
    if len(raised) > before[1]:
        problems.append("manifest row %d: the window raised %s in a slot when it opened the stored file" % (
            row.number, ", ".join(raised[before[1]:])))
    runs = [int(run) for run in reference["runs"]]
    if model.recipe is None or list(model.recipe.runs) != runs:
        problems.append("manifest row %d: the model's runs are not the row's" % row.number)
    data = None if gui.active_data is None else gui.active_data[0]
    if not (isinstance(data, LRDataset) and data.number == runs[0]):
        problems.append("manifest row %d: the active data is not the first run's" % row.number)
    return raw


def run_leg(ctx, function=None):
    reference, _cache, _mount = rows.preconditions(ctx)
    problem = truth.self_check(truth.reference_hashes(reference))
    if problem:
        return LegResult(False, problem)
    return rows.leg(ctx, function or window_row)
