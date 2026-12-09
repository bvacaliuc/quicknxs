"""The first LIQREF reduction seen in the window (K10, liqref-reduce-and-plot): the model says when it will reduce and
gives the sequence's curves and the opened file's own (B1, B3); the window draws them (B4 to B6), leaves MAGREF's
plot as it was (B7) and closes the advanced-background dialog over a LIQREF run (B8). B2's test is in
tests/responsiveness_test.py. A LIQREF dataset is an `LRDataset` made in the test without a file, and what reduces is
stood in. Every number and every name here is made up and was checked against the exported reference before use.
"""
import os

import numpy as np
import pytest

RUNS = [86511, 86512, 86513]
EXPERIMENT = "IPTS-97591"


def _result(runs=RUNS):
    from quicknxs.liqref.adapter import Angle, Curve, Result

    angles = tuple(Angle(position, run, np.array([0.01, 0.02, 0.03]) * position, np.array([1.0, 0.5, 0.2]) / position,
                         np.array([0.1, 0.05, 0.02]), np.array([0.001, 0.002, 0.003]))
                   for position, run in enumerate(runs, 1) if run is not None)
    combined = Curve(np.array([0.01, 0.02, 0.04]), np.array([1.0, 0.6, 0.1]), np.array([0.1, 0.06, 0.01]),
                     np.array([0.001, 0.002, 0.004]))
    return Result(angles, combined, {}, "made-up", "1" * 40, "")


class Reducer(object):
    """A stand-in for K2's reduce_recipe: counts its calls; gives a made-up Result, or raises what it is told."""

    def __init__(self, raises=None):
        self.calls, self.raises = 0, raises

    def __call__(self, recipe):
        self.calls += 1
        if self.raises is not None:
            raise self.raises
        return _result(list(recipe.runs))


def _recipe(runs=RUNS, **settings):
    from quicknxs.liqref.adapter import Recipe

    base = {"ScaleFactor": [1.0] * len(runs), "DBname": ["DB_made_up_%d.txt" % (i + 1) for i in range(len(runs))]}
    base.update(settings)
    return Recipe(runs=list(runs), settings=base, experiment=EXPERIMENT, raw_directory="/made/up/raw",
                  direct_beam_directory="/made/up/beams")


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(60)
def test_the_model_says_when_it_will_reduce():
    """T1 (B1): `pending` with no recipe, a recipe just set (asking reduces nothing), after `result()`, after a failed
    reduction, after `forget()`, after a setting changed; `curves()` of three angles, in the positions' order, each
    as `curve(run)`; `combined()` as copies; no recipe or a kept error: no curves, no combined curve."""
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.model import LiqrefReflectivity, Model

    held = Model(reduce=Reducer())
    assert held.pending is False and held.curves() == [] and held.combined() is None
    held.set_recipe(_recipe())
    assert held.pending is True and held.pending is True and held.reductions == 0
    held.result()
    assert held.pending is False and held.reductions == 1
    curves = held.curves()
    assert len(curves) == 3 and all(isinstance(curve, LiqrefReflectivity) for curve in curves)
    for curve, run in zip(curves, RUNS):
        alone = held.curve(run)
        for name in ("Q", "R", "dR", "dQ"):
            assert np.array_equal(getattr(curve, name), getattr(alone, name)), (run, name)
    assert [curve.options["number"] for curve in curves] == [str(run) for run in RUNS]
    combined = held.combined()
    assert np.array_equal(combined.Q, [0.01, 0.02, 0.04]) and np.array_equal(combined.R, [1.0, 0.6, 0.1])
    assert np.array_equal(combined.dR, [0.1, 0.06, 0.01]) and np.array_equal(combined.dQ, [0.001, 0.002, 0.004])
    combined.R[0] = -7.0
    assert held.result().combined.R[0] == 1.0 and held.combined().R[0] == 1.0
    held.forget()
    assert held.pending is True
    held.result()
    held.set_recipe(_recipe(ScaleFactor=[1.0, 2.0, 1.0]))
    assert held.pending is True and held.reductions == 2
    failing = Model(reduce=Reducer(raises=LiqrefError("made up: the library refused")))
    failing.set_recipe(_recipe())
    assert failing.pending is True
    with pytest.raises(LiqrefError):
        failing.result()
    assert failing.pending is False and failing.curves() == [] and failing.combined() is None
    assert failing.reductions == 1
    # (v2) will_reduce(run): true where asking curve(run) now would reduce; it reduces nothing
    asked = [RUNS[1], 86519, [RUNS[1]], True]
    held = Model(reduce=Reducer())
    assert [held.will_reduce(run) for run in asked] == [False] * 4  # no recipe
    held.set_recipe(_recipe(runs=[1] + RUNS[1:]))  # the run 1 held, for True
    assert [held.will_reduce(run) for run in asked] == [True, False, False, False] and held.reductions == 0
    held.result()
    assert [held.will_reduce(run) for run in asked] == [False] * 4
    held.forget()
    assert held.will_reduce(RUNS[1]) is True
    held.result()
    held.set_recipe(_recipe(runs=[1] + RUNS[1:], ScaleFactor=[1.0, 2.0, 1.0]))
    assert held.will_reduce(RUNS[1]) is True and held.reductions == 2
    failing = Model(reduce=Reducer(raises=LiqrefError("made up: the library refused")))
    failing.set_recipe(_recipe())
    failing.curve(RUNS[0])
    assert failing.will_reduce(RUNS[0]) is False and failing.reductions == 1
    for run in asked:  # will_reduce and curve agree, each on a model just set
        agreeing = Model(reduce=Reducer())
        agreeing.set_recipe(_recipe(runs=[1] + RUNS[1:]))
        will = agreeing.will_reduce(run)
        agreeing.curve(run)
        assert agreeing.reductions == (1 if will else 0), run


# ------------------------------------------------------------------------------------------------ T3
def _opened(tmp_path, name, change=None):
    """A combined file written by the library's own writer (as K4's tests write theirs), its data lines changed by
    ``change`` (a function of the list of data lines), and the two directories K4's reader is given."""
    from tests.liqref_reduced_file_test import write_sequence

    path = write_sequence(tmp_path / name)
    if change is not None:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
        head = [line for line in lines if line.startswith("#")]
        data = [line for line in lines if line and not line.startswith("#")]
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(head + change(data)) + "\n")
    places = []
    for place in ("raw", "beams"):
        (tmp_path / name / place).mkdir()
        places.append(str(tmp_path / name / place))
    return path, places


@pytest.mark.timeout(120)
def test_the_opened_files_curve(tmp_path, monkeypatch):
    """T3 (B3): the library's own combined file: the four arrays equal its columns, read once through the package's
    one reader of a whole file; eight columns: the first four; a data line of three columns, a line holding a word,
    and the read raising K2's error: no curve, a sentence, and the open stands; `set_recipe` empties both."""
    from quicknxs.liqref import files
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.model import Model

    real, reads = files.read_regular, []

    def reading(path, *args, **named):
        reads.append(os.fspath(path))
        return real(path, *args, **named)

    monkeypatch.setattr(files, "read_regular", reading)
    path, places = _opened(tmp_path, "library")
    held = Model(reduce=Reducer())
    opened = held.open(path, *places)
    columns = np.loadtxt(path)
    assert reads.count(path) == 1, reads
    for index, name in enumerate(("Q", "R", "dR", "dQ")):
        assert np.array_equal(getattr(held.opened_curve, name), columns[:, index]), name
    assert held.opened_said is None and held.recipe.runs == opened.recipe.runs
    eight, places = _opened(tmp_path, "eight", lambda data: [line + "\t1.5\t2.5\t3.5\t4.5" for line in data])
    held.open(eight, *places)
    assert np.loadtxt(eight).shape[1] == 8 and np.array_equal(held.opened_curve.dQ, columns[:, 3])
    bad = {"three columns": lambda data: data[:2] + ["\t".join(data[2].split("\t")[:3])] + data[3:],
           "a word": lambda data: data[:1] + ["made\tup\twords\there"] + data[1:]}
    for what, change in bad.items():
        broken, places = _opened(tmp_path, what.replace(" ", "-"), change)
        again = Model(reduce=Reducer())
        opened = again.open(broken, *places)
        assert again.opened_curve is None and again.opened_said, what
        assert again.recipe is not None and again.recipe.runs == opened.recipe.runs, what
    refused, places = _opened(tmp_path, "refused")

    def raising(path, *args, **named):
        raise LiqrefError("made up: the read refused")

    monkeypatch.setattr(files, "read_regular", raising)
    again = Model(reduce=Reducer())
    opened = again.open(refused, *places)
    assert again.opened_curve is None and "made up: the read refused" in again.opened_said
    assert again.recipe.runs == opened.recipe.runs
    again.set_recipe(_recipe())
    assert again.opened_curve is None and again.opened_said is None
    held.set_recipe(None)
    assert held.opened_curve is None and held.opened_said is None


# ------------------------------------------------------------------------------------------------ the window
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
STATE = os.path.join(os.path.expanduser("~/.quicknxs"), "run_state.dat")
CHANNEL = "x"


class Container(object):
    """A made-up container of one made-up dataset, indexed as the window indexes NXSData."""

    def __init__(self, dataset):
        self.dataset, self.number = dataset, dataset.number
        self.lambda_center, self.origin = dataset.lambda_center, dataset.origin

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return [self.dataset][key]
        if key == CHANNEL:
            return self.dataset
        raise KeyError(key)

    def __len__(self):
        return 1

    def keys(self):
        return [CHANNEL]


def _activate(gui, run):
    from quicknxs.qreduce import LRDataset

    dataset = LRDataset()
    dataset.number, dataset.origin, dataset.read_options = run, ("/made/up/REF_L_%d.nxs.h5" % run, "x"), {}
    # a made-up image, for the window's own drawings that a change of a widget sets off (projections, overview)
    dataset.xydata = np.arange(1.0, 49.0).reshape(6, 8)
    dataset.xtofdata = np.arange(1.0, 81.0).reshape(8, 10)
    dataset.tof_edges = np.linspace(10000.0, 20000.0, 11)
    gui.channels, gui.active_channel, gui.active_data = [CHANNEL], CHANNEL, Container(dataset)
    return dataset


@pytest.fixture
def window(monkeypatch):
    """The window without a display, as tests/main_gui_test.py makes it; the seam's model the window's."""
    from unittest.mock import patch

    from qtpy.QtWidgets import QApplication, QMessageBox

    from quicknxs import results
    from quicknxs.main_gui import MainGUI

    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(results, "_held", {})
    if os.path.exists(STATE):
        os.remove(STATE)
    with patch.object(QMessageBox, "warning", return_value=QMessageBox.No):
        gui = MainGUI([])
    gui.trigger.stay_alive = False
    gui.trigger.wait()
    gui.trigger = lambda action, *args: gui.processDelayedTrigger(action, args)
    for name in ("warning", "critical", "question", "information"):  # a dialog asked for would wait for a click
        monkeypatch.setattr(QMessageBox, name, lambda *args, **named: QMessageBox.No)
    try:
        yield gui
    finally:
        gui.close()
        app.processEvents()
        if os.path.exists(STATE):
            os.remove(STATE)


def _sequence(monkeypatch, gui, result):
    """The window's model given a made-up sequence whose reduction is ``result`` (the adapter stood in)."""
    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", lambda recipe: result)
    gui.liqref.set_recipe(_recipe(runs=[angle.run for angle in result.angles]))
    gui.liqref.forget()  # a sequence of the same recipe as the last would keep the last result


def _entries(gui):
    """The plot's entries in the order they were drawn: (label, x, y), each entry's line read from the axes. The
    axes' own list of legend entries puts `plot`'s lines before `errorbar`'s (matplotlib 3.10), so each entry is
    placed by its line's place among the axes' lines, which is the drawing order."""
    ax = gui.ui.refl.canvas.ax
    handles, labels = ax.get_legend_handles_labels()
    lines = list(ax.lines)
    found = []
    for handle, label in zip(handles, labels):
        line = handle.lines[0] if hasattr(handle, "lines") else handle
        found.append((lines.index(line), label, np.asarray(line.get_xdata()), np.asarray(line.get_ydata())))
    return [(label, x, y) for _place, label, x, y in sorted(found, key=lambda entry: entry[0])]


def _bars(gui, label):
    """The ends of the error bars of the entry ``label``, read from its container among the axes' containers:
    sorted (Q, lower, upper); [] where the entry has no bars."""
    for box in gui.ui.refl.canvas.ax.containers:
        if box.get_label() == label:
            found = []
            for collection in box.lines[2]:
                for segment in collection.get_segments():
                    (q, low), (_q, high) = segment[0], segment[-1]
                    found.append((float(q), float(min(low, high)), float(max(low, high))))
            return sorted(found)
    raise AssertionError("no entry %r drawn with errors" % label)


def _made(arrays):
    """A made-up Result from ``{run: (Q, R, dR)}`` in position order; the combined curve the first angle's."""
    from quicknxs.liqref.adapter import Angle, Curve, Result

    angles = tuple(Angle(position, run, np.asarray(q, float), np.asarray(r, float), np.asarray(dr, float),
                         np.asarray(q, float) / 100.0) for position, (run, (q, r, dr)) in enumerate(arrays.items(), 1))
    first = angles[0]
    return Result(angles, Curve(first.Q, first.R, first.dR, first.dQ), {}, "made-up", "1" * 40, "")


@pytest.mark.timeout(300)
def test_what_is_drawn_for_a_sequence(window, monkeypatch):
    """T4 (B4): the entries in the order drawn, the opened file's, the other angles', "combined", "Active", each
    with its arrays; the active run drawn once; without an opened curve no such entry; one angle: "Active" and
    "combined"."""
    from quicknxs.liqref.adapter import Curve

    gui = window
    result = _result()
    _sequence(monkeypatch, gui, result)
    gui.liqref.opened_curve = Curve(np.array([0.011, 0.021]), np.array([0.9, 0.4]), np.array([0.09, 0.04]),
                                    np.array([0.001, 0.002]))
    _activate(gui, RUNS[1])
    # (v2) shown first: the model holds the three angles and the opened curve it is drawn from
    assert [curve.options["number"] for curve in gui.liqref.curves()] == [str(run) for run in RUNS]
    assert gui.liqref.opened_curve is not None
    gui.plot_refl()
    entries = _entries(gui)
    assert [label for label, _x, _y in entries] == ["opened file", str(RUNS[0]), str(RUNS[2]), "combined", "Active"]
    expected = [(gui.liqref.opened_curve.Q, gui.liqref.opened_curve.R), (result.angles[0].Q, result.angles[0].R),
                (result.angles[2].Q, result.angles[2].R), (result.combined.Q, result.combined.R),
                (result.angles[1].Q, result.angles[1].R)]
    for (label, x, y), (q, r) in zip(entries, expected):
        assert np.array_equal(x, q) and np.array_equal(y, r), label
    # (v2) the bars of each entry drawn with errors: R - dR and R + dR at its Q
    errors = {"opened file": gui.liqref.opened_curve, str(RUNS[0]): result.angles[0], str(RUNS[2]): result.angles[2],
              "Active": result.angles[1]}
    for label, curve in errors.items():
        assert _bars(gui, label) == sorted((q, r - dr, r + dr) for q, r, dr in zip(curve.Q, curve.R, curve.dR)), label
    gui.liqref.opened_curve = None
    gui.plot_refl()
    assert "opened file" not in [label for label, _x, _y in _entries(gui)]
    _sequence(monkeypatch, gui, _result(runs=[RUNS[0]]))
    _activate(gui, RUNS[0])
    gui.plot_refl()
    assert [label for label, _x, _y in _entries(gui)] == ["combined", "Active"]


@pytest.mark.timeout(300)
def test_points_with_an_error_larger_than_their_value_are_marked(window, monkeypatch):
    """T5 (B5): two points of dR > R with R > 0 and one with R < 0: the mark's data are the two points, its label
    holds 3; none: no mark, no entry; the opened file's curve is not marked."""
    import re

    from quicknxs.liqref.adapter import Curve

    gui = window
    result = _made({RUNS[0]: ([0.01, 0.02, 0.03], [1.0, 0.02, 0.5], [0.1, 0.05, 0.01]),
                    RUNS[1]: ([0.04, 0.05, 0.06], [0.2, -0.01, 0.003], [0.02, 0.03, 0.004])})
    wide = [(q, r) for angle in result.angles for q, r, dr in zip(angle.Q, angle.R, angle.dR) if dr > r]
    assert len(wide) == 3 and len([point for point in wide if point[1] > 0]) == 2  # (v2) the state, shown first
    _sequence(monkeypatch, gui, result)
    gui.liqref.opened_curve = Curve(np.array([0.015]), np.array([0.001]), np.array([0.5]), np.array([0.001]))
    _activate(gui, RUNS[1])
    gui.plot_refl()
    marks = [(label, x, y) for label, x, y in _entries(gui) if label not in
             ("opened file", "combined", "Active", str(RUNS[0]))]
    assert len(marks) == 1, marks
    label, x, y = marks[0]
    assert sorted(zip(x.tolist(), y.tolist())) == [(0.02, 0.02), (0.06, 0.003)]
    assert re.search(r"(?<!\d)3(?!\d)", label), label
    plain = _made({RUNS[0]: ([0.01, 0.02], [1.0, 0.5], [0.1, 0.05]), RUNS[1]: ([0.03, 0.04], [0.4, 0.2],
                                                                                [0.04, 0.02])})
    _sequence(monkeypatch, gui, plain)
    _activate(gui, RUNS[1])
    gui.plot_refl()
    assert [label for label, _x, _y in _entries(gui)] == [str(RUNS[0]), "combined", "Active"]


@pytest.mark.timeout(300)
def test_the_axes(window, monkeypatch):
    """T6 (B6): a LIQREF sequence: x logarithmic, y as the checkbox says; then the repository's MAGREF file opened and
    drawn: x linear."""
    gui = window
    _sequence(monkeypatch, gui, _result())
    _activate(gui, RUNS[1])
    ax = lambda: gui.ui.refl.canvas.ax  # noqa: E731 -- the window may make its axes again
    gui.ui.logarithmic_y.setChecked(True)
    gui.plot_refl()
    assert (ax().get_xscale(), ax().get_yscale()) == ("log", "log")
    gui.ui.logarithmic_y.setChecked(False)
    gui.plot_refl()
    assert (ax().get_xscale(), ax().get_yscale()) == ("log", "linear")
    gui.fileOpen(MAGREF_FILE, do_plot=True)
    gui.plot_refl()
    assert ax().get_xscale() == "linear"


@pytest.mark.timeout(300)
def test_magrefs_plot_is_what_it_was(window):
    """T7 (B7): the repository's MAGREF file drawn: the plot's entries and the x scale are those the base (62f3e68)
    gives for it, written out (the run's number read from the file)."""
    gui = window
    gui.fileOpen(MAGREF_FILE, do_plot=True)
    gui.plot_refl()
    number = gui.active_data.number
    ax = gui.ui.refl.canvas.ax
    assert ax.get_legend_handles_labels()[1] == ["I-%s" % number, "BG-%s" % number]
    assert ax.get_xscale() == "linear"
    # (v2) with a direct beam set for it (the branch that draws a normalized curve), as the base gives it
    gui.calc_refl()
    gui.setNorm(do_plot=False, do_remove=False)
    assert gui.getNorm() is not None
    gui.plot_refl()
    ax = gui.ui.refl.canvas.ax
    assert ax.get_legend_handles_labels()[1] == ["Active"] and ax.get_xscale() == "linear"


@pytest.mark.timeout(300)
def test_the_advanced_background_dialog_and_a_liqref_run(window, monkeypatch):
    """T8 (B8): the dialog opened for the MAGREF file (shown visible, and drawn by the window's signal); a LIQREF run
    made active and calc_refl() called, the signal emitted: nothing raised in a slot, the dialog not visible, the
    sentence said; the MAGREF file after, the dialog opened again: it is visible and draws, also after calc_refl()."""
    import logging
    import sys

    from quicknxs.advanced_background import BackgroundDialog
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui = window
    drawn, raised, said = [], [], []
    real = BackgroundDialog.drawBG

    def drawing(dialog, *_signal):  # the signal's own argument is not the drawing's
        drawn.append(dialog)
        return real(dialog)

    class Said(logging.Handler):
        def emit(self, record):
            said.append(record.getMessage())

    monkeypatch.setattr(BackgroundDialog, "drawBG", drawing)
    monkeypatch.setattr(sys, "excepthook", lambda kind, value, trace: raised.append("%s: %s" % (kind.__name__, value)))
    logger, handler = logging.getLogger(), Said()
    level = logger.level
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    try:
        gui.fileOpen(MAGREF_FILE, do_plot=True)
        gui.open_advanced_background()
        dialog = gui.background_dialog
        assert dialog is not None and dialog.isVisible()
        del drawn[:]
        gui.initiateReflectivityPlot.emit(False)
        assert drawn == [dialog]  # the window's signal reaches the dialog's drawing
        _sequence(monkeypatch, gui, _result())
        _activate(gui, RUNS[1])
        del drawn[:], said[:]
        gui.calc_refl()
        gui.initiateReflectivityPlot.emit(False)
        assert raised == [] and drawn == [], (raised, drawn)
        assert not dialog.isVisible() and gui.background_dialog is None
        assert NOT_AVAILABLE["advanced background"] in said
        gui.fileOpen(MAGREF_FILE, do_plot=True)
        gui.open_advanced_background()
        again = gui.background_dialog
        assert again is not None and again.isVisible()
        del drawn[:]
        gui.calc_refl()
        gui.initiateReflectivityPlot.emit(False)
        assert again.isVisible() and drawn == [again] and raised == [], (drawn, raised)
    finally:
        logger.removeHandler(handler)
        logger.setLevel(level)
        if gui.background_dialog is not None:
            gui.background_dialog.close()
