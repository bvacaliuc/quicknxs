"""The window makes a result at one place, and for LIQREF that place answers from a model (K20): the seam
(quicknxs/results.py, B1), the window (B4 to B7) and the gate's leg (B8). A LIQREF dataset is an `LRDataset` made in
the test without a file, and what reduces is stood in. The window is made as tests/main_gui_test.py makes it. Every
number and every name here is made up and was checked against the exported reference before use.
"""
import ast
import contextlib
import logging
import os
import re
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
LIQREF_SAMPLE = os.path.join(REPO, "tests", "test_refl_histo.nxs")  # the repository's LIQREF sample (the plan's V17)
RUNS = [86511, 86512, 86513]
EXPERIMENT = "IPTS-97591"
CALLERS = ("quicknxs/main_gui.py", "quicknxs/qio.py", "quicknxs/separate_plots.py", "quicknxs/rawcompare_plots.py")


def _made_up_lr(run=RUNS[1]):
    from quicknxs.qreduce import LRDataset

    dataset = LRDataset()
    dataset.number = run
    dataset.origin = ("/made/up/REF_L_%d.nxs.h5" % run, "x")
    dataset.read_options = {"made_up": True}
    return dataset


def _result(runs):
    from quicknxs.liqref.adapter import Angle, Curve, Result

    angles = tuple(Angle(position, run, np.array([0.01, 0.02, 0.03]) * position, np.array([1.0, 0.5, 0.2]) / position,
                         np.array([0.1, 0.05, 0.02]), np.array([0.001, 0.002, 0.003]))
                   for position, run in enumerate(runs, 1) if run is not None)
    return Result(angles, Curve(np.array([0.01]), np.array([1.0]), np.array([0.1]), np.array([0.001])), {}, "made-up",
                  "1" * 40, "")


class Reducer(object):
    def __init__(self):
        self.calls = 0

    def __call__(self, recipe):
        self.calls += 1
        return _result(list(recipe.runs))


def _recipe(runs=RUNS):
    from quicknxs.liqref.adapter import Recipe

    return Recipe(runs=list(runs), settings={"DBname": ["DB_made_up_%d.txt" % (i + 1) for i in range(len(runs))]},
                  experiment=EXPERIMENT, raw_directory="/made/up/raw", direct_beam_directory="/made/up/beams")


def class_calls(source):
    """The lines of the calls in ``source`` of qreduce's class ``Reflectivity`` (v3, B1): a call whose function is
    (a) the bare name ``Reflectivity``, whatever the source imports; (b) an attribute named ``Reflectivity``, of
    whatever it is an attribute; (c) a name the source binds to the class, by an import with ``as`` from whatever
    module, or by an assignment from a name or an attribute that (a), (b) or (c) already knows. A read of an attribute
    of the class, and a call of something on it, is no call of the class. Not claimed: a name worked out when the
    program runs (``getattr``, the class handed to another function)."""
    tree = ast.parse(source)
    names = {"Reflectivity"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names.update(alias.asname for alias in node.names if alias.name == "Reflectivity" and alias.asname)

    def is_class(node):
        if isinstance(node, ast.Name):
            return node.id in names
        return isinstance(node, ast.Attribute) and node.attr == "Reflectivity"

    grown = True
    while grown:  # names bound to the class by assignment, through names already known
        grown = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and is_class(node.value):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id not in names:
                        names.add(target.id)
                        grown = True
    return [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Call) and is_class(node.func)]


MADE_UP_CALLS = (
    "from .qreduce import NXSData, Reflectivity\nmade = Reflectivity(data, **options)\n",
    "from . import qreduce\nmade = qreduce.Reflectivity(data, **options)\n",
    "from .qreduce import Reflectivity as Made\nmade = Made(data, **options)\n",
    "import quicknxs.qreduce as q\nMade = q.Reflectivity\nmade = Made(data)\n",
    # (v3) the name reached by a star import; from another module; an attribute of another module; bound by `as`
    # in an import from another module; assigned to another name
    "from .qreduce import *\nmade = Reflectivity(data, **options)\n",
    "from .qio import HeaderParser, Reflectivity\nmade = Reflectivity(data, **options)\n",
    "from . import qio\nmade = qio.Reflectivity(data, **options)\n",
    "from .qio import Reflectivity as Made\nmade = Made(data, **options)\n",
    "from .qreduce import *\nMade = Reflectivity\nmade = Made(data)\n",
)
NO_CALL = ("from .qreduce import Reflectivity\nkeys = Reflectivity.DEFAULT_OPTIONS.keys()\n"
           "width = Reflectivity.DEFAULT_OPTIONS[\"x_width\"]\n")  # (v3) reads of the class are no call of it


@pytest.fixture
def seam(monkeypatch):
    from quicknxs import results

    monkeypatch.setattr(results, "_held", {})
    return results


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(120)
def test_the_seam(seam):
    """T1 (B1): the MAGREF file's result is the class's own, equal to the class called directly; a made-up LRDataset
    gives the model's curve for its number, with its origin; no model given: an empty model's answer, the same object
    on a second call; a model given is the one; the repository's LIQREF sample, read by the base's reader, is LIQREF's
    and is answered by the model (amended at the gate); the four files of V1 hold no call of the class."""
    from quicknxs.liqref.model import LiqrefReflectivity, Model
    from quicknxs.qreduce import NXSData, Reflectivity

    data = NXSData(MAGREF_FILE)[0]
    lr = _made_up_lr()
    assert seam.is_liqref(lr) is True and seam.is_liqref(data) is False
    options = {"x_pos": 200.0, "x_width": 9.0}
    made = seam.reflectivity(data, **options)
    direct = Reflectivity(data, **options)
    assert type(made) is Reflectivity
    for name in ("Q", "R", "dR", "dQ"):
        assert np.array_equal(getattr(made, name), getattr(direct, name), equal_nan=True), name
    assert made.options == direct.options
    empty = seam.reflectivity(lr)
    assert isinstance(empty, LiqrefReflectivity) and len(empty.Q) == 0 and empty.said
    assert seam.model() is seam.model()
    given = Model(reduce=Reducer())
    given.set_recipe(_recipe())
    seam.use(given)
    assert seam.model() is given
    curve = seam.reflectivity(lr, x_pos=1.0)
    assert list(curve.Q) == [0.02, 0.04, 0.06] and curve.origin == lr.origin and curve.read_options == lr.read_options
    sample = NXSData(LIQREF_SAMPLE)[0]  # read by the base's reader
    assert seam.is_liqref(sample) is True

    class Asked(object):
        def __init__(self):
            self.runs, self.made = [], LiqrefReflectivity([], [], [], [], {}, "made up")

        def curve(self, run):
            self.runs.append(run)
            return self.made

    asked = Asked()
    seam.use(asked)
    answer = seam.reflectivity(sample, x_pos=1.0)
    assert answer is asked.made and asked.runs == [sample.number] and answer.origin == sample.origin
    for source in MADE_UP_CALLS:  # (v2, v3) the reading finds each form first
        assert len(class_calls(source)) == 1, source
    assert class_calls(NO_CALL) == []
    for path in CALLERS:
        with open(os.path.join(REPO, path), encoding="utf-8") as handle:
            text = handle.read()
        assert class_calls(text) == [], path


# ------------------------------------------------------------------------------------------------ the window
CHANNEL = "x"
DASH = "-"
STATE = os.path.join(os.path.expanduser("~/.quicknxs"), "run_state.dat")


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


def _activate(gui, dataset):
    gui.channels = [CHANNEL]
    gui.active_channel = CHANNEL
    gui.active_data = Container(dataset)


def _imaged_lr(run=RUNS[1]):
    """A made-up LRDataset with a made-up X-ToF image, for the functions that draw it."""
    dataset = _made_up_lr(run)
    dataset.xtofdata = np.arange(1.0, 81.0).reshape(8, 10)
    dataset.xydata = np.arange(1.0, 49.0).reshape(6, 8)
    dataset.tof_edges = np.linspace(10000.0, 20000.0, 11)
    return dataset


class Said(logging.Handler):
    def __init__(self):
        logging.Handler.__init__(self, level=logging.INFO)
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


@pytest.fixture
def window(monkeypatch):
    """The window without a display, as tests/main_gui_test.py makes it; every dialog and file dialog stood in by a
    recorder; what the root logger is told, recorded."""
    from qtpy.QtWidgets import QApplication, QFileDialog, QMessageBox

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
    asked = []
    for name, answer in (("warning", QMessageBox.Ok), ("critical", QMessageBox.Ok), ("question", QMessageBox.No),
                         ("information", QMessageBox.Ok), ("exec_", 0)):
        monkeypatch.setattr(QMessageBox, name, lambda *a, _n=name, _r=answer, **k: asked.append(_n) or _r)
    for name in ("getSaveFileName", "getOpenFileName", "getOpenFileNames", "getExistingDirectory"):
        monkeypatch.setattr(QFileDialog, name, lambda *a, _n=name, **k: asked.append(_n) or ("", ""))
    said = Said()
    logger = logging.getLogger()
    level = logger.level
    logger.setLevel(logging.INFO)  # as the program's start sets it (gui_logging.setup_system)
    logger.addHandler(said)
    try:
        yield gui, asked, said.messages
    finally:
        logger.removeHandler(said)
        logger.setLevel(level)
        gui.close()
        app.processEvents()
        if os.path.exists(STATE):
            os.remove(STATE)


@pytest.mark.timeout(300)
def test_a_liqref_run_in_the_window(window, monkeypatch):
    """T4 (B4): the model's curve through the seam, the two labels a dash; reduced once for three calc_refl and two
    plot_refl, and for a second run of the sequence; the drawn line holds each point with rangeStart set; no sequence:
    no points, "No points to show", the sentence in the status bar; no dialog in any."""
    from quicknxs import results
    from quicknxs.liqref.model import LiqrefReflectivity

    gui, asked, _said = window
    reducer = Reducer()
    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", reducer)
    assert results.model() is gui.liqref
    gui.liqref.set_recipe(_recipe())
    _activate(gui, _made_up_lr(RUNS[1]))
    assert gui.calc_refl() is True
    expected = _result(RUNS).angles
    assert isinstance(gui.refl, LiqrefReflectivity)
    for name in ("Q", "R", "dR", "dQ"):
        assert np.array_equal(getattr(gui.refl, name), getattr(expected[1], name)), name
    assert gui.ui.datasetAi.text() == DASH and gui.ui.datasetROI.text() == DASH
    gui.calc_refl(), gui.calc_refl(), gui.plot_refl(), gui.plot_refl()
    assert gui.liqref.reductions == 1 and reducer.calls == 1
    _activate(gui, _made_up_lr(RUNS[2]))
    gui.calc_refl()
    assert np.array_equal(gui.refl.Q, expected[2].Q) and gui.liqref.reductions == 1
    gui.ui.rangeStart.setValue(2)
    gui.ui.rangeEnd.setValue(1)
    gui.plot_refl()
    drawn = [box for box in gui.ui.refl.canvas.ax.containers if box.get_label() == "Active"]
    assert len(drawn) == 1 and np.array_equal(drawn[0].lines[0].get_xdata(), expected[2].Q)
    assert np.array_equal(drawn[0].lines[0].get_ydata(), expected[2].R)
    gui.liqref.set_recipe(None)
    gui.plot_refl()
    assert len(gui.refl.Q) == 0 and gui.refl.said
    assert any("No points to show" in text.get_text() for text in gui.ui.refl.canvas.ax.texts)
    assert gui.ui.statusbar.currentMessage() == gui.refl.said
    # (v2) the window's own fileOpen (its busy scope clears the status bar when it ends): the result's sentence is
    # what the status bar holds when the open has returned; after the MAGREF file, it is not
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui.fileOpen(LIQREF_SAMPLE)
    sentence = gui.refl.said
    assert sentence and gui.ui.statusbar.currentMessage() == sentence
    gui.fileOpen(MAGREF_FILE)
    assert gui.ui.statusbar.currentMessage() not in {sentence} | set(NOT_AVAILABLE.values())
    assert asked == []


def _rows(gui, lr):
    """B5's table: (function, key, call)."""
    return [
        ("cutPoints", "cut points", gui.cutPoints),
        ("setNorm", "direct beam from a run", lambda: gui.setNorm(do_plot=False, do_remove=False)),
        ("normalizeTotalReflection", "total reflection", gui.normalizeTotalReflection),
        ("addRefList", "reduction table", lambda: gui.addRefList(do_plot=False)),
        ("autoRef", "automatic sequence", gui.autoRef),
        ("automaticExtraction", "automatic extraction",
         lambda: gui.automaticExtraction(["/made/up/REF_L_%d.nxs" % RUNS[1]])),
        ("exportRawData", "raw export", gui.exportRawData),
        ("open_advanced_background", "advanced background", gui.open_advanced_background),
        ("open_rawdata_dialog", "raw comparison", gui.open_rawdata_dialog),
        ("plot_gisans", "GISANS", gui.plot_gisans),
        ("plot_xtof", "normalized image", gui.plot_xtof),
        ("calcReflParams", "automatic regions", gui.calcReflParams),
    ]


BAND = ("refXPos", "refXWidth", "refYPos", "refYWidth", "bgCenter", "bgWidth")


def _search_stood_in(called, raises):
    """The three functions of qcalc that calcReflParams calls, stood in: each call recorded; raising, or passed on."""
    import quicknxs.main_gui as mg

    stack = contextlib.ExitStack()
    for name in ("get_xpos", "get_xregion", "get_yregion"):
        real = getattr(mg, name)

        def stood_in(*args, _name=name, _real=real, **kwargs):
            called.append(_name)
            if raises:
                raise AssertionError("the old engine's search was called: %s" % _name)
            return _real(*args, **kwargs)

        stack.enter_context(patch.object(mg, name, stood_in))
    return stack


def _each_row_with_liqref(gui, lr, called, asked):
    from quicknxs.liqref.model import NOT_AVAILABLE

    for function, key, call in _rows(gui, lr):
        _activate(gui, lr)
        gui.calc_refl()
        gui.ui.normalizeXTof.setChecked(True)
        gui.ui.rangeStart.setValue(3)
        gui.ui.rangeEnd.setValue(4)
        band = [getattr(gui.ui, name).value() for name in BAND]
        del called[:]
        gui.ui.statusbar.clearMessage()
        call()
        expected = NOT_AVAILABLE[key]
        if function == "calcReflParams" and gui.liqref.position(lr.number) is not None:
            # a run of the window's sequence: K9's sentence of its bands is said, not K20's (K9, B6, B9)
            from quicknxs.liqref import bands

            expected = bands.said(lr.number, gui.liqref.position(lr.number), len(gui.liqref.recipe.runs),
                                  gui.liqref.bands(lr.number))
        if function == "addRefList" and gui.liqref.position(lr.number) is not None:
            # a LIQREF run looked at, its LIQREF result, a sequence open that holds it: K7's refusal (K7, B8)
            expected = "LIQREF: run %d is not added: run %d is already position %d of the sequence" % (
                lr.number, lr.number, gui.liqref.position(lr.number))
        assert gui.ui.statusbar.currentMessage() == expected, function
        assert asked == [] and gui.reduction_list == [] and gui.ref_norm == {}, (function, asked)
        if function != "automaticExtraction":
            assert (gui.ui.rangeStart.value(), gui.ui.rangeEnd.value()) == (3, 4), function
        if function == "calcReflParams":
            assert called == [] and [getattr(gui.ui, name).value() for name in BAND] == band and gui.y_bg == 0


@pytest.mark.timeout(600)
def test_what_is_not_available_says_so(window, monkeypatch):
    """T5 (B5): each row of the table with a LIQREF active dataset and its result: the sentence in the status bar, no
    dialog, the lists and the range what they were (automaticExtraction: its row); calcReflParams calls none of the
    search (shown called first with the MAGREF file), the six band widgets what they were; setNorm and addRefList with
    a MAGREF dataset and a LIQREF result; the first nine with the MAGREF file: no sentence of the list."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, asked, said = window
    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", Reducer())
    gui.liqref.set_recipe(_recipe())
    gui.ui.actionAutomaticXPeak.setChecked(True)
    gui.ui.actionAutoYLimits.setChecked(True)
    called = []
    with _search_stood_in(called, raises=False):
        gui.fileOpen(MAGREF_FILE, do_plot=False)
    assert "get_xpos" in called  # with the MAGREF file the first of the three is called
    magref, magref_channel, magref_channels = gui.active_data, gui.active_channel, list(gui.channels)
    lr = _imaged_lr()
    with patch.object(gui, "fileOpen", lambda filename, do_plot=True: _activate(gui, lr)), \
            _search_stood_in(called, raises=True):
        _each_row_with_liqref(gui, lr, called, asked)
    gui.active_data, gui.active_channel, gui.channels = magref, magref_channel, magref_channels
    for function, key, call in _rows(gui, lr)[1:4:2]:  # setNorm and addRefList: a MAGREF dataset, a LIQREF result
        gui.refl = gui.liqref.curve(RUNS[0])
        gui.ui.statusbar.clearMessage()
        call()
        assert gui.ui.statusbar.currentMessage() == NOT_AVAILABLE[key], function
        assert gui.reduction_list == [] and gui.ref_norm == {}, function
    # The first nine with the MAGREF file: the helper is false, and no sentence of the list is said. autoRef's walk
    # through the folder is stood in (it stays on the MAGREF file): the folder's order is the file system's, and the
    # repository's LIQREF sample is in it (V17); the walk into a LIQREF file is test_the_auto_sequence_stops_at_liqref.
    # The raw comparison's dialog is stood in: on the base it raises with this file (rawcompare_plots.draw_plot,
    # numpy's max given a second array as its axis), which is not K20's to change; that it is made shows the
    # function went past the helper.
    made = []
    with patch("quicknxs.main_gui.RawCompare", lambda parent: made.append(parent) or MagicMock()), \
            patch.object(gui, "nextFile", lambda: None), patch.object(gui, "prevFile", lambda: None):
        for function, _key, call in _rows(gui, lr)[:9]:
            if function == "automaticExtraction":
                call = lambda: gui.automaticExtraction([MAGREF_FILE])  # noqa: E731
            gui.fileOpen(MAGREF_FILE, do_plot=False)
            gui.calc_refl()
            del said[:]
            call()
            assert not set(said) & set(NOT_AVAILABLE.values()), function
    assert made == [gui]


@pytest.mark.timeout(600)
def test_what_is_not_available_says_so_v2(window, monkeypatch):
    """T5's values added in v2: automaticExtraction with the window's own fileOpen and the repository's LIQREF sample
    (the sentence is what the status bar holds when it returns; MAGREF's list empty, and the table the sequence's
    that the model holds, K7's D-3); plot_gisans for the MAGREF file
    with a direct beam, opened after a LIQREF result with the GISANS tab active (started once, with the MAGREF file's
    own options; no sentence); "the caller returns at once" where going on would do harm: a made-up LIQREF dataset and
    a MAGREF direct beam that matches it (cutPoints keeps the range; plot_xtof and plot_overview draw the dataset's own
    image; plot_gisans starts nothing)."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, _asked, said = window
    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", Reducer())
    gui.liqref.set_recipe(_recipe())
    started = []
    monkeypatch.setattr("quicknxs.main_gui.gisansCalcThread",
                        lambda data, options: started.append(dict(options)) or MagicMock())
    gui.automaticExtraction([LIQREF_SAMPLE])
    assert gui.ui.statusbar.currentMessage() == NOT_AVAILABLE["automatic extraction"]
    table = gui.ui.reductionTable  # K7 (the scope's item 6): the table is the sequence's, its runs as given
    assert gui.reduction_list == [] and (table.columnCount(), table.rowCount()) == (15, 3)
    assert [table.item(row, 1).text() for row in range(3)] == [str(run) for run in RUNS]
    assert list(gui.liqref.recipe.runs) == RUNS
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    gui.calc_refl()
    gui.setNorm(do_plot=False, do_remove=False)
    norm = gui.getNorm()
    assert norm is not None  # a direct beam is set for the MAGREF file
    gui.ui.plotTab.setCurrentIndex(4)  # the GISANS tab
    gui.refl = gui.liqref.curve(RUNS[0])  # a LIQREF result on screen
    del started[:], said[:]
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    assert len(started) == 1 and not isinstance(started[0]["normalization"], str), started
    assert not set(said) & set(NOT_AVAILABLE.values()), said
    gui.ui.plotTab.setCurrentIndex(0)
    bins = len(norm.Rraw)
    lr = _made_up_lr(RUNS[1])
    lr.tof_edges = np.linspace(10000.0, 20000.0, bins + 1)
    lr.lambda_center = norm.lambda_center
    lr.xtofdata = np.arange(1.0, 1.0 + 8 * bins).reshape(8, bins)
    lr.xydata = np.arange(1.0, 49.0).reshape(6, 8)
    _activate(gui, lr)
    gui.calc_refl()
    assert gui.getNorm() is norm  # the MAGREF direct beam matches the LIQREF dataset
    gui.ui.rangeStart.setValue(3)
    gui.ui.rangeEnd.setValue(4)
    gui.cutPoints()
    assert (gui.ui.rangeStart.value(), gui.ui.rangeEnd.value()) == (3, 4)
    gui.ui.normalizeXTof.setChecked(True)
    gui.plot_xtof()
    drawn = np.sort(np.asarray(gui.ui.xtof_pp.cplot.get_array(), dtype=float).ravel())
    assert np.allclose(drawn, np.sort((lr.xtofdata / lr.proton_charge).ravel())), "plot_xtof divided the image"
    gui.plot_overview()
    drawn = np.sort(np.asarray(gui.ui.xtof_overview.cplot.get_array(), dtype=float).ravel())
    assert np.allclose(drawn, np.sort(lr.xtofdata.ravel())), "plot_overview divided the image"
    del started[:]
    gui.plot_gisans()
    assert started == []


@pytest.mark.timeout(300)
def test_a_magref_file_after_a_liqref_result(window):
    """Not in the plan's T5; the Developer's, for the three calls that take the dataset alone: the window's fileLoaded
    signal runs calcReflParams and plot_xtof (through plotActiveTab) before plot_refl makes the new file's result, and
    automaticExtraction looks at a file before calc_refl, so `refl` is still the last file's there. With the MAGREF
    file active and a LIQREF result left in `refl`, none of the three says a sentence, and the search runs."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, _asked, said = window
    gui.ui.actionAutomaticXPeak.setChecked(True)
    gui.ui.normalizeXTof.setChecked(True)
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    called = []
    with _search_stood_in(called, raises=False):
        for call in (gui.calcReflParams, gui.plot_xtof, lambda: gui.automaticExtraction([MAGREF_FILE])):
            gui.refl = gui.liqref.curve(RUNS[0])
            del said[:]
            call()
            assert not set(said) & set(NOT_AVAILABLE.values()), said
    assert "get_xpos" in called


@pytest.mark.timeout(300)
def test_the_auto_sequence_stops_at_liqref(window, monkeypatch):
    """Not in the plan's T5; the Developer's, found by CI: autoRef, started on a MAGREF file, walks the folder with
    nextFile and reads each new result's angle. Where the walk reaches a LIQREF file, the sequence ends there, with
    the sentence, and nothing of the old engine's is read of the LIQREF result; the walk goes back (prevFile) as it
    does at its end."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, _asked, said = window
    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", Reducer())
    gui.liqref.set_recipe(_recipe())
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    gui.calc_refl()
    gui.setNorm(do_plot=False, do_remove=False)  # a direct beam, so that autoRef starts
    walked, back = [], []
    lr = _made_up_lr(RUNS[1])

    def next_file():  # what the file list's next row does with the plot on: the file opened, its result made
        walked.append(1)
        _activate(gui, lr)
        gui.calc_refl()

    with patch.object(gui, "nextFile", next_file), patch.object(gui, "prevFile", lambda: back.append(1)):
        del said[:]
        gui.autoRef()
    assert walked == [1] and back == [1]
    assert NOT_AVAILABLE["automatic sequence"] in said


@pytest.mark.timeout(300)
def test_no_liqref_result_enters_the_lists(window, monkeypatch):
    """T6 (B6): setNorm(do_plot=False, do_remove=False) and addRefList(do_plot=False) for three LIQREF results in turn,
    as loadExtraction calls them: both lists empty, the sentence said each time."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, asked, said = window
    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", Reducer())
    gui.liqref.set_recipe(_recipe())
    del said[:]
    for run in RUNS:
        gui.refl = gui.liqref.curve(run)
        gui.setNorm(do_plot=False, do_remove=False)
        gui.addRefList(do_plot=False)
    assert gui.reduction_list == [] and gui.ref_norm == {} and asked == []
    assert said.count(NOT_AVAILABLE["direct beam from a run"]) == 3
    assert said.count(NOT_AVAILABLE["reduction table"]) == 3


@pytest.mark.timeout(300)
def test_magref_is_what_it_was(window):
    """T7 (B7): the MAGREF file opened with its plot: the class's own result, equal to the class called with the same
    dataset and the result's own options."""
    from quicknxs.qreduce import Reflectivity

    gui, asked, _said = window
    gui.fileOpen(MAGREF_FILE, do_plot=True)
    assert type(gui.refl) is Reflectivity
    direct = Reflectivity(gui.active_data[gui.active_channel], **gui.refl.options)
    for name in ("Q", "R", "dR"):
        assert np.array_equal(getattr(gui.refl, name), getattr(direct, name), equal_nan=True), name


# ------------------------------------------------------------------------------------------------ T8
@pytest.mark.timeout(120)
def test_the_leg_is_found_and_ordered(tmp_path):
    """T8 (B8): the leg is found under its name, ordered after the magref leg (30) and before the leak leg (40); the
    details the row function makes for a failing position of a made-up row (its own, and K1's comparison of the
    position's file under the row function's label) hold the manifest row and the position, and no number of four
    digits or more."""
    from gate import runner, truth, window_truth

    legs = {leg.NAME: leg for leg in runner.discover()}
    assert not any(isinstance(leg, runner.LoadFailure) for leg in legs.values())
    assert (legs["magref"].ORDER, legs["reference-leak"].ORDER) == (30, 40)
    assert 30 < legs["ground-truth-window"].ORDER < 40
    position_file = tmp_path / "angle-3.dat"
    position_file.write_text("0.01\t1.0\t0.1\t0.001\n0.02\t0.5\t0.05\t0.002\n")
    made_up = {"data_sha1": "0" * 40, "data_sha1_9digits": "0" * 40}
    outcome, compared = truth.compare_row(7, [(window_truth.LABEL % 3, str(position_file), made_up)])
    assert outcome == "mismatch"
    for detail in (window_truth.failing(7, 3, "the window's result has no points"), compared):
        assert "manifest row 7" in detail and "position 3" in detail, detail
        assert not re.search(r"\d{4,}", detail), detail
