"""The reduction table shows a LIQREF sequence's angles; their settings are typed there, and angles are added,
removed and moved (K7): what a sequence holds for each angle and its changes (B1 to B3,
quicknxs/liqref/sequence.py), the model's doors (B4), the table in the window (B5 to B10) and the gate's leg (B11).
A LIQREF dataset is an `LRDataset` made in the test, what reduces is stood in, and the window is made as K9's tests
make it. Every number and name here is made up and was checked against the exported reference before use; the
library's default range of times of flight is read from the module, not written out.
"""
import copy
import math

import pytest

RUNS = [7, 8, 9]


def _s():
    """The plan's made-up sequence S: DBname and BkgROI one entry longer than the runs; ThetaShift and LambdaMin
    absent; method_per_run one for all."""
    return {"DBname": ["a.txt", "b.txt", "c.txt", "d.txt"], "RB_Ymin": [140, 141, 142], "RB_Ymax": [150, 152, 152],
            "BkgROI": [[133, 137, 153, 157], [134, 138, 154, 158], [135, 139, 155, 159], [136, 140, 156, 160]],
            "useBS": [1, 1, 0], "ThetaShift": [], "ScaleFactor": [1, 0.5, 2.0], "tof_min": [12500, 12600, 12700],
            "tof_max": [22500, 22600, 22700], "method_per_run": ["constantTOF"], "LambdaMin": None,
            "LambdaMax": [9.5, 9.6, 9.7], "data_x_range": [50, 200], "AutoScale": True}


def _with(**changed):
    settings = _s()
    settings.update(changed)
    return settings


def _same(a, b):
    """Equal and of the same types, as the model compares two recipes."""
    from quicknxs.liqref.model import _equal

    return _equal(a, b)


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(60)
def test_what_a_sequence_holds_for_each_angle():
    """T1 (B1): the table of rows for S, and each value after it."""
    from quicknxs.liqref import sequence

    top = sequence.DEFAULTS["tof_max"]
    rows = sequence.rows(RUNS, _s())
    assert [tuple(row) for row in rows] == [
        (1, 7, "a.txt", (140, 150), (133, 137, 153, 157), True, (12500, 22500), "constanttof", 0, 1),
        (2, 8, "b.txt", (141, 152), (134, 138, 154, 158), True, (12600, 22600), "constanttof", 0, 0.5),
        (3, 9, "c.txt", (142, 152), (135, 139, 155, 159), False, (12700, 22700), "constanttof", 0, 2.0)]
    assert sequence.BY_POSITION == ("DBname", "RB_Ymin", "RB_Ymax", "BkgROI", "useBS", "ThetaShift", "ScaleFactor",
                                    "tof_min", "tof_max", "method_per_run", "LambdaMin", "LambdaMax")

    def column(member, **changed):
        return [getattr(row, member) for row in sequence.rows(RUNS, _with(**changed))]

    assert column("beam", DBname=["a.txt", "../b.txt", 3]) == ["a.txt", None, None]
    assert column("tof", tof_min=[12500, 22600, "x"]) == [(12500, 22500), None, None]
    assert column("scale", ScaleFactor=[1, True, math.nan]) == [1, None, None]
    assert column("shift", ThetaShift=[0.1]) == [0.1, None, None]
    assert column("method", method_per_run=["meanTheta", "fastest", "constantq"]) == ["meantheta", None, "constantq"]
    assert column("tof", tof_min=[], tof_max=[]) == [(0, top)] * 3
    assert column("method", method_per_run=[]) == ["meantheta"] * 3
    assert [row.method for row in sequence.rows([7], _with(method_per_run=["constantQ"]))] == ["constantq"]


# ------------------------------------------------------------------------------------------------ T2
@pytest.mark.timeout(60)
def test_one_setting_of_an_angle_changed():
    """T2 (B2): each value; each refusal's text, the arguments equal to a copy kept before; the library's choices are
    the ones the method's refusal names."""
    from quicknxs.liqref import sequence
    from quicknxs.liqref.adapter import LiqrefError

    top = sequence.DEFAULTS["tof_max"]

    def change(position, member, value, settings=None, runs=None):
        settings = _s() if settings is None else settings
        runs = list(RUNS) if runs is None else runs
        kept = (copy.deepcopy(runs), copy.deepcopy(settings))
        got = sequence.changed(runs, settings, position, member, value)
        assert _same((runs, settings), kept), (position, member, value)  # the arguments not changed
        return got

    def written(position, member, value, settings=None):
        runs, settings, wrote = change(position, member, value, settings)
        assert wrote, (position, member, value)
        return runs, settings

    def nothing(position, member, value, settings=None):
        before = _s() if settings is None else copy.deepcopy(settings)
        runs, settings, wrote = change(position, member, value, settings)
        assert not wrote and _same(settings, before) and runs == RUNS, (position, member, value)
        return settings

    assert written(2, "scale", 2)[1]["ScaleFactor"] == [1, 2, 2.0]
    nothing(2, "scale", 0.5)
    nothing(1, "scale", 1.0)
    assert written(3, "shift", -0.02)[1]["ThetaShift"] == [0, 0, -0.02]
    assert nothing(3, "shift", 0)["ThetaShift"] == []
    assert written(1, "method", "meanTheta")[1]["method_per_run"] == ["meantheta", "constantTOF", "constantTOF"]
    assert nothing(1, "method", "ConstantTof")["method_per_run"] == ["constantTOF"]
    _runs, settings = written(2, "tof", (12000, 22600))
    assert settings["tof_min"] == [12500, 12000, 12700] and settings["tof_max"] == [22500, 22600, 22700]
    nothing(2, "tof", (12600, 22600.0))
    empty = _with(tof_min=[], tof_max=[])
    _runs, settings = written(2, "tof", (0, 43210.5), empty)
    assert settings["tof_min"] == [0, 0, 0] and settings["tof_max"] == [top, 43210.5, top]
    assert nothing(2, "tof", (0, top), empty)["tof_max"] == []
    assert written(2, "beam", "e.txt")[1]["DBname"] == ["a.txt", "e.txt", "c.txt", "d.txt"]
    runs, settings = written(2, "run", 10)
    assert runs == [7, 10, 9] and _same(settings, _s())
    nothing(2, "run", 8.0)
    _runs, settings = written(3, "peak", (143, 152))
    assert settings["RB_Ymin"] == [140, 141, 143] and settings["RB_Ymax"] == [150, 152, 152]
    assert written(3, "subtract", True)[1]["useBS"] == [1, 1, 1]
    choices = sequence.methods()
    refusals = [
        ((0, "scale", 2), "0 is not a position of the sequence (1 to 3)"),
        ((4, "scale", 2), "4 is not a position of the sequence (1 to 3)"),
        ((True, "scale", 2), "True is not a position of the sequence (1 to 3)"),
        ((1, "colour", 2), "'colour' is not a setting of an angle"),
        ((1, "scale", 0), "a scale factor is a number above 0, not 0"),
        ((1, "scale", -1.5), "a scale factor is a number above 0, not -1.5"),
        ((1, "scale", "2"), "a scale factor is a number above 0, not '2'"),
        ((1, "scale", True), "a scale factor is a number above 0, not True"),
        ((1, "scale", math.inf), "a scale factor is a number above 0, not inf"),
        ((2, "scale", 2, _with(ScaleFactor=[1])), "ScaleFactor does not hold position 2"),
        ((1, "shift", "0.1"), "an angle offset is a number, not '0.1'"),
        ((1, "method", "fastest"), "a method is one of %s, not 'fastest'" % ", ".join(choices)),
        ((3, "method", "constantq", _with(method_per_run=["constantTOF", "meanTheta"])),
         "method_per_run does not hold position 3"),
        ((1, "tof", (22500, 12500)),
         "a time-of-flight range is two numbers, the first 0 or more and below the second, not (22500, 12500)"),
        ((1, "tof", (-1, 12500)),
         "a time-of-flight range is two numbers, the first 0 or more and below the second, not (-1, 12500)"),
        ((2, "tof", (0, 1), _with(tof_max=[22500])), "tof_max does not hold position 2"),
        ((1, "beam", "../e.txt"), "a direct beam is one file name, not '../e.txt'"),
        ((1, "beam", ""), "a direct beam is one file name, not ''"),
        ((2, "beam", "e.txt", _with(DBname=["a.txt"])), "DBname does not hold position 2"),
        ((2, "run", 9), "run 9 is already position 3 of the sequence"),
        ((1, "run", 0), "a run is a whole number of 1 or more, not 0"),
        ((1, "run", 8.5), "a run is a whole number of 1 or more, not 8.5"),
        ((1, "run", True), "a run is a whole number of 1 or more, not True")]
    assert choices == ("meantheta", "constantq", "constanttof")
    for arguments, said in refusals:
        with pytest.raises(LiqrefError) as raised:
            change(*arguments)
        assert str(raised.value) == said, (arguments, str(raised.value))


# ------------------------------------------------------------------------------------------------ T3
@pytest.mark.timeout(60)
def test_the_sequences_shape():
    """T3 (B3): removed, moved, added; each refusal; the arguments equal to a copy kept before."""
    from quicknxs.liqref import sequence
    from quicknxs.liqref.adapter import LiqrefError

    def call(function, *arguments, runs=None, settings=None):
        runs = list(RUNS) if runs is None else runs
        settings = _s() if settings is None else settings
        kept = (copy.deepcopy(runs), copy.deepcopy(settings))
        got = function(runs, settings, *arguments)
        assert _same((runs, settings), kept), (function.__name__, arguments)
        return got

    runs, settings = call(sequence.removed, 2)
    assert runs == [7, 9] and settings["DBname"] == ["a.txt", "c.txt", "d.txt"] and settings["RB_Ymin"] == [140, 142]
    assert settings["BkgROI"] == [_s()["BkgROI"][i] for i in (0, 2, 3)] and settings["useBS"] == [1, 0]
    assert settings["ScaleFactor"] == [1, 2.0] and settings["tof_min"] == [12500, 12700]
    assert settings["tof_max"] == [22500, 22700] and settings["LambdaMax"] == [9.5, 9.7]
    assert settings["ThetaShift"] == [] and settings["method_per_run"] == ["constantTOF"]
    assert settings["LambdaMin"] is None
    assert settings["data_x_range"] == [50, 200] and settings["AutoScale"] is True
    runs, settings, wrote = call(sequence.moved, 3, 1)
    assert wrote and runs == [9, 7, 8] and settings["DBname"] == ["c.txt", "a.txt", "b.txt", "d.txt"]
    assert settings["RB_Ymin"] == [142, 140, 141] and settings["RB_Ymax"] == [152, 150, 152]
    assert settings["useBS"] == [0, 1, 1] and settings["ScaleFactor"] == [2.0, 1, 0.5]
    assert settings["tof_min"] == [12700, 12500, 12600] and settings["LambdaMax"] == [9.7, 9.5, 9.6]
    assert settings["BkgROI"][0] == [135, 139, 155, 159] and settings["BkgROI"][3] == [136, 140, 156, 160]
    back, settings_back, wrote = sequence.moved(runs, settings, 1, 3)
    assert wrote and back == RUNS and _same(settings_back, _s())
    runs, settings, wrote = call(sequence.moved, 2, 2)
    assert not wrote and runs == RUNS and _same(settings, _s())
    runs, settings, own, copied = call(sequence.added, 10)
    assert runs == [7, 8, 9, 10] and own == ("DBname", "BkgROI")
    assert copied == ("RB_Ymin", "RB_Ymax", "useBS", "ScaleFactor", "tof_min", "tof_max", "LambdaMax")
    assert settings["DBname"] == _s()["DBname"] and settings["BkgROI"] == _s()["BkgROI"]
    assert settings["RB_Ymin"] == [140, 141, 142, 142] and settings["RB_Ymax"] == [150, 152, 152, 152]
    assert settings["useBS"] == [1, 1, 0, 0] and settings["ScaleFactor"] == [1, 0.5, 2.0, 2.0]
    assert settings["tof_min"] == [12500, 12600, 12700, 12700] and settings["LambdaMax"] == [9.5, 9.6, 9.7, 9.7]
    assert settings["ThetaShift"] == [] and settings["method_per_run"] == ["constantTOF"]
    assert settings["LambdaMin"] is None
    assert tuple(sequence.rows(runs, settings)[3]) == (4, 10, "d.txt", (142, 152), (136, 140, 156, 160), False,
                                                       (12700, 22700), "constanttof", 0, 2.0)
    three = _with(BkgROI=_s()["BkgROI"][:3])
    runs, settings, own, copied = call(sequence.added, 10, settings=three)
    assert settings["BkgROI"][3] == settings["BkgROI"][2] and settings["BkgROI"][3] is not settings["BkgROI"][2]
    runs, settings, _wrote = sequence.changed(runs, settings, 4, "background", (130, 134, 150, 154))
    assert settings["BkgROI"][3] == [130, 134, 150, 154] and settings["BkgROI"][2] == [135, 139, 155, 159]
    runs, settings, own, copied = call(sequence.added, 8, runs=[7], settings=_with(method_per_run=["constantTOF"]))
    assert settings["method_per_run"] == ["constantTOF", "constantTOF"]
    refusals = [((sequence.removed, 1), dict(runs=[7]), "the sequence's only angle is not removed"),
                ((sequence.removed, 4), {}, "4 is not a position of the sequence (1 to 3)"),
                ((sequence.moved, 1, 0), {}, "0 is not a position of the sequence (1 to 3)"),
                ((sequence.removed, 2), dict(settings=_with(RB_Ymax=[150, 152])),
                 "RB_Ymax holds 2 entries for 3 runs, so the sequence's shape is not changed"),
                ((sequence.moved, 1, 2), dict(settings=_with(LambdaMax=9.5)),
                 "LambdaMax is not a list, so the sequence's shape is not changed"),
                ((sequence.added, 8), {}, "run 8 is already position 2 of the sequence"),
                ((sequence.added, "10"), {}, "a run is a whole number of 1 or more, not '10'"),
                ((sequence.added, 10), dict(settings=_with(useBS=[1])),
                 "useBS holds 1 entries for 3 runs, so the sequence's shape is not changed")]
    for arguments, named, said in refusals:
        with pytest.raises(LiqrefError) as raised:
            call(*arguments, **named)
        assert str(raised.value) == said, (arguments, str(raised.value))


# ------------------------------------------------------------------------------------------------ T4
class Reducer(object):
    """A stand-in reduction that counts and keeps the recipe it is given."""

    def __init__(self):
        self.calls, self.given = 0, None

    def __call__(self, recipe):
        from quicknxs.liqref.adapter import Angle, Curve, Result
        import numpy as np

        self.calls += 1
        self.given = copy.deepcopy(recipe)
        angles = tuple(Angle(position, run, np.array([0.01, 0.02]) * position, np.array([1.0, 0.5]) / position,
                             np.array([0.1, 0.05]), np.array([0.001, 0.002]))
                       for position, run in enumerate(recipe.runs, 1) if run is not None)
        return Result(angles, Curve(np.array([0.01]), np.array([1.0]), np.array([0.1]), np.array([0.001])), {},
                      "made-up", "1" * 40, "")


def _recipe(raw, settings=None, runs=None):
    from quicknxs.liqref.adapter import Recipe

    return Recipe(runs=list(RUNS if runs is None else runs), settings=_s() if settings is None else settings,
                  experiment="made-up", raw_directory=str(raw), direct_beam_directory="/made/up/beams")


def _model(raw, settings=None, runs=None):
    from quicknxs.liqref.model import Model

    model = Model(reduce=Reducer())
    model.set_recipe(_recipe(raw, settings, runs))
    return model


@pytest.fixture
def raw(tmp_path):
    """The raw directory the test makes: run 10's file, as K2's raw_file names it, an empty file."""
    from quicknxs.liqref.adapter import raw_file

    directory = tmp_path / "raw"
    directory.mkdir()
    open(raw_file(str(directory), 10), "w").close()
    return directory


@pytest.mark.timeout(60)
def test_the_models_doors(raw):
    """T4 (B4): the five members; a run that comes in has its file; with no recipe, angles() is () and the four
    raise."""
    from quicknxs.liqref.adapter import LiqrefError, raw_file
    from quicknxs.liqref.model import Model, _same as same_recipe

    model = _model(raw)
    marker = object()
    model.opened_curve = marker
    model.result()
    assert model.reductions == 1 and not model.pending
    assert model.angles()[1].scale == 0.5
    row = model.set_angle(2, "scale", 2)
    assert row.scale == 2 and row.position == 2 and model.pending and model.reductions == 1
    assert model.opened_curve is marker
    model.result()
    assert model.reductions == 2 and model._reduce.given.settings["ScaleFactor"] == [1, 2, 2.0]
    assert same_recipe(model._reduce.given, model.recipe)
    model.set_angle(2, "scale", 2.0)
    assert not model.pending and model.reductions == 2
    model.set_angle(2, "run", 10)
    assert model.recipe.runs == [7, 10, 9]
    with pytest.raises(LiqrefError) as raised:
        model.set_angle(2, "run", 11)
    assert str(raised.value) == "run 11's file is not there: %s" % raw_file(str(raw), 11)
    assert model.recipe.runs == [7, 10, 9]
    model = _model(raw)
    assert model.add_run(10) == (4, ("DBname", "BkgROI"), ("RB_Ymin", "RB_Ymax", "useBS", "ScaleFactor", "tof_min",
                                                           "tof_max", "LambdaMax"))
    model = _model(raw)
    before = model.recipe
    with pytest.raises(LiqrefError) as raised:
        model.add_run(11)
    assert str(raised.value) == "run 11's file is not there: %s" % raw_file(str(raw), 11)
    assert same_recipe(model.recipe, before) and model.recipe.runs == [7, 8, 9]
    assert model.remove_position(2) == 8 and model.recipe.runs == [7, 9]
    model = _model(raw)
    assert model.move_position(3, 1) is True and model.recipe.runs == [9, 7, 8]
    model.result()
    pending = model.pending
    assert model.move_position(2, 2) is False and model.pending == pending
    assert model.reductions == 1
    empty = Model(reduce=Reducer())
    assert empty.angles() == ()
    for call in (lambda: empty.set_angle(1, "scale", 2), lambda: empty.add_run(10), lambda: empty.remove_position(1),
                 lambda: empty.move_position(1, 2)):
        with pytest.raises(LiqrefError, match="no sequence is open in the model"):
            call()


# ------------------------------------------------------------------------------------------------ the window
import logging  # noqa: E402 -- the window's part of the file
import os  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest.mock import patch  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
STATE = os.path.join(os.path.expanduser("~/.quicknxs"), "run_state.dat")
CHANNEL = "x"
HEADERS = ["Pos", "Run", "Direct beam", "Peak lo", "Peak hi", "Bg 1", "Bg 2", "Bg 3", "Bg 4", "Subtract", "TOF min",
           "TOF max", "Method", "Offset", "Scale"]
CLEAR_TIP = "Clear List is not available for a LIQREF sequence: Remove takes an angle out."
EMPTY_TIP = "Not shown: the sequence's settings hold no value the window takes here."


def _lr(run):
    """A made-up LRDataset as the reader leaves it after K9's turn, of the run ``run``."""
    import numpy as np

    from quicknxs.qreduce import LRDataset

    dataset = LRDataset()
    dataset.number = run
    dataset.origin = ("/made/up/REF_L_%d.nxs.h5" % run, "x")
    dataset.read_options = {"made_up": True}
    data = np.ones((304, 256, 5)) + np.arange(304)[:, None, None] % 7
    dataset.data = data
    dataset.xydata, dataset.xtofdata = data.sum(axis=2).transpose(), data.sum(axis=1)
    dataset.tof_edges = np.linspace(12500.0, 22500.0, 6)
    dataset.proton_charge, dataset.total_counts = 1.0, float(data.sum())
    return dataset


class Container(object):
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


def _active(gui, dataset):
    """``dataset`` becomes the active file's channel, and what the window does then for it (fileLoaded's
    calcReflParams and _applyRoleRegion), and its LIQREF result (calc_refl)."""
    gui.channels, gui.active_channel, gui.active_data = [CHANNEL], CHANNEL, Container(dataset)
    gui.calcReflParams()
    gui._applyRoleRegion()


class Said(logging.Handler):
    def __init__(self):
        logging.Handler.__init__(self, level=logging.INFO)
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


@pytest.fixture
def window(monkeypatch, raw):
    """The window without a display, as K9's tests make it: its delayed trigger answered at once and recorded (a
    drawing asked for reduces where the model is pending, through calc_refl, as K10's drawing does), the dialogs stood
    in, its model holding S with a raw directory of the test's (run 10's file there) and a stand-in reduction."""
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
    drawings = []

    def trigger(action, *args):
        drawings.append(action)
        if action == "initiateReflectivityPlot":
            gui.calc_refl()

    gui.trigger = trigger
    asked = []
    for name, answer in (("warning", QMessageBox.Ok), ("critical", QMessageBox.Ok), ("question", QMessageBox.No),
                         ("information", QMessageBox.Ok), ("exec_", 0)):
        monkeypatch.setattr(QMessageBox, name, lambda *a, _n=name, _r=answer, **k: asked.append(_n) or _r)
    for name in ("getSaveFileName", "getOpenFileName", "getOpenFileNames", "getExistingDirectory"):
        monkeypatch.setattr(QFileDialog, name, lambda *a, _n=name, **k: asked.append(_n) or ("", ""))
    gui.liqref = _model(raw)
    results.use(gui.liqref)
    said = Said()
    logger = logging.getLogger()
    level = logger.level
    logger.setLevel(logging.INFO)
    logger.addHandler(said)
    try:
        yield SimpleNamespace(gui=gui, asked=asked, said=said.messages, drawings=drawings, raw=raw)
    finally:
        logger.removeHandler(said)
        logger.setLevel(level)
        gui.close()
        app.processEvents()
        if os.path.exists(STATE):
            os.remove(STATE)


def _texts(table, row):
    return [table.item(row, column).text() if table.item(row, column) is not None else None
            for column in range(table.columnCount())]


def _headers(table):
    return [table.horizontalHeaderItem(column).text() for column in range(table.columnCount())]


def _bold(table, row):
    return table.item(row, 0).font().bold() and table.item(row, 1).font().bold()


def _typed(gui, row, column, text):
    gui.ui.reductionTable.item(row, column).setText(text)


def _new(win, settings=None, runs=None, looked=8):
    """The model given ``settings`` (S) afresh, and the run ``looked`` made active with its LIQREF result."""
    from quicknxs import results

    win.gui.liqref = _model(win.raw, settings, runs)
    results.use(win.gui.liqref)
    _active(win.gui, _lr(looked))
    win.gui.calc_refl()
    del win.said[:]
    del win.drawings[:]
    return win.gui.liqref


# ------------------------------------------------------------------------------------------------ T5
@pytest.mark.timeout(300)
def test_the_tables_two_contents(window):
    """T5 (B5): MAGREF's table kept and put back, the same objects; the sequence's shown for a LIQREF dataset with a
    sequence open; the actions; nothing taken or put while the table stays MAGREF's."""
    gui, table = window.gui, window.gui.ui.reductionTable
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    magref = (gui.active_data, gui.active_channel, list(gui.channels))
    from qtpy.QtWidgets import QTableWidgetItem

    gui.auto_change_active = True
    table.setRowCount(2)
    for row in range(2):
        for column in range(13):
            table.setItem(row, column, QTableWidgetItem("r%dc%d" % (row, column)))
    gui.auto_change_active = False
    headers, tip11, clear_tip = _headers(table), table.horizontalHeaderItem(11).toolTip(), gui.ui.actionClear.toolTip()
    for run in (8, 100):
        _active(gui, _lr(run))
        assert table.columnCount() == 15 and _headers(table) == HEADERS and table.rowCount() == 3
        assert not gui.ui.actionClear.isEnabled() and gui.ui.actionClear.toolTip() == CLEAR_TIP
        assert gui.actionMoveAngleUp.isVisible() and gui.actionMoveAngleDown.isVisible()
    gui.active_data, gui.active_channel, gui.channels = magref
    gui.calcReflParams()
    assert table.columnCount() == 13 and _headers(table) == headers and table.rowCount() == 2
    assert table.horizontalHeaderItem(11).toolTip() == tip11
    assert [_texts(table, row) for row in range(2)] == [["r%dc%d" % (row, column) for column in range(13)]
                                                       for row in range(2)]
    assert gui.ui.actionClear.isEnabled() and gui.ui.actionClear.toolTip() == clear_tip
    assert not gui.actionMoveAngleUp.isVisible() and not gui.actionMoveAngleDown.isVisible()
    items = [table.item(row, column) for row in range(2) for column in range(13)]
    gui.calcReflParams()
    assert [table.item(row, column) for row in range(2) for column in range(13)] == items
    assert all(a is b for a, b in zip(items, [table.item(row, column) for row in range(2) for column in range(13)]))
    gui.liqref.set_recipe(None)
    _active(gui, _lr(8))
    assert table.columnCount() == 13


# ------------------------------------------------------------------------------------------------ T6
@pytest.mark.timeout(300)
def test_the_sequences_table_filled(window):
    """T6 (B6): the cells of S with run 8 looked at; the headers and their three tooltips; which cells can be typed;
    a member not taken; the current cell kept and the bold row following the run looked at."""
    from qtpy.QtCore import Qt

    gui, table = window.gui, window.gui.ui.reductionTable
    _new(window)
    assert _headers(table) == HEADERS
    assert _texts(table, 0) == ["1", "7", "a.txt", "140", "150", "133", "137", "153", "157", "", "12500", "22500",
                                "constanttof", "0", "1"]
    assert table.item(0, 9).checkState() == Qt.Checked and table.item(2, 9).checkState() == Qt.Unchecked
    assert table.item(1, 14).text() == "0.5" and table.item(2, 14).text() == "2.0"
    assert _bold(table, 1) and not table.item(0, 0).font().bold() and not table.item(2, 1).font().bold()
    tips = {name: table.horizontalHeaderItem(HEADERS.index(name)).toolTip() for name in ("Scale", "Method", "Bg 3")}
    assert tips["Scale"].startswith("The factor asked for this angle (ScaleFactor).")
    assert tips["Method"] == "One of: meantheta, constantq, constanttof."
    assert tips["Bg 3"].startswith("The background's four bounds, as the sequence holds them")
    editable = [bool(table.item(0, column).flags() & Qt.ItemIsEditable) for column in range(15)]
    assert editable == [False] + [True] * 8 + [False] + [True] * 5
    assert table.item(0, 9).flags() & Qt.ItemIsUserCheckable
    _new(window, _with(ScaleFactor=[1, True, 2.0]))
    cell = table.item(1, 14)
    assert cell.text() == "" and not cell.flags() & Qt.ItemIsEditable and cell.toolTip() == EMPTY_TIP
    _new(window)
    table.setCurrentCell(1, 14)
    _active(gui, _lr(9))
    assert (table.currentRow(), table.currentColumn()) == (1, 14) and _bold(table, 2) and not _bold(table, 1)


# ------------------------------------------------------------------------------------------------ T7
@pytest.mark.timeout(300)
def test_a_cell_changed(window):
    """T7 (B7): each row of the table of typed cells; after each refusal the model is what it was."""
    from qtpy.QtCore import Qt

    from quicknxs.liqref.model import _same as same_recipe

    gui, table, said = window.gui, window.gui.ui.reductionTable, window.said
    model = _new(window)
    _typed(gui, 1, 14, "2")
    assert model.angles()[1].scale == 2 and said[-1] == "LIQREF position 2 of 3 (run 8): scale factor 0.5 -> 2."
    assert window.drawings.count("initiateReflectivityPlot") == 1 and table.item(1, 14).text() == "2"
    del said[:], window.drawings[:]
    _typed(gui, 1, 14, "2.0")
    assert said == [] and window.drawings == [] and table.item(1, 14).text() == "2"
    for typed, text in (("0", "a scale factor is a number above 0, not 0"), ("abc", "'abc' is not a number")):
        kept = model.recipe
        _typed(gui, 1, 14, typed)
        assert said[-1] == "LIQREF: position 2 is not changed: %s" % text and table.item(1, 14).text() == "2"
        assert same_recipe(model.recipe, kept) and window.drawings == []
    _typed(gui, 1, 3, "143")
    assert model.angles()[1].peak == (143, 152) and (gui.ui.refXPos.value(), gui.ui.refXWidth.value()) == (147.5, 9.0)
    assert said[-1] == "LIQREF position 2 of 3 (run 8): peak 141 to 152 -> 143 to 152."
    model = _new(window)
    kept = model.recipe
    _typed(gui, 1, 4, "141")
    assert said[-1] == ("LIQREF: position 2 is not changed: the peak (141, 141) is not two whole pixels within 0 to "
                        "303, the first below the second") and same_recipe(model.recipe, kept)
    fields = gui.ui.refXPos.value()
    _typed(gui, 0, 7, "154")
    assert model.angles()[0].background == (133, 137, 154, 157) and gui.ui.refXPos.value() == fields
    settings = _s()
    settings["BkgROI"][0] = [153, 150, 133, 137]
    model = _new(window, settings)
    _typed(gui, 0, 7, "134")
    assert model.recipe.settings["BkgROI"][0] == [153, 150, 134, 137]
    model = _new(window)
    table.item(2, 9).setCheckState(Qt.Checked)
    assert model.recipe.settings["useBS"] == [1, 1, 1]
    assert said[-1] == "LIQREF position 3 of 3 (run 9): background subtraction off -> on."
    _typed(gui, 1, 10, "12000")
    assert said[-1] == "LIQREF position 2 of 3 (run 8): time-of-flight range 12600 to 22600 -> 12000 to 22600."
    _typed(gui, 0, 12, "meanTheta")
    assert model.recipe.settings["method_per_run"] == ["meantheta", "constantTOF", "constantTOF"]
    assert table.item(0, 12).text() == "meantheta"
    assert said[-1] == "LIQREF position 1 of 3 (run 7): method constanttof -> meantheta."
    _typed(gui, 2, 13, "-0.02")
    assert model.recipe.settings["ThetaShift"] == [0, 0, -0.02]
    assert said[-1] == "LIQREF position 3 of 3 (run 9): angle offset 0 -> -0.02."
    _typed(gui, 1, 2, "e.txt")
    assert said[-1] == "LIQREF position 2 of 3 (run 8): direct beam b.txt -> e.txt."
    own = gui._own_band_values
    _typed(gui, 1, 1, "10")
    assert model.recipe.runs == [7, 10, 9] and said[-1] == "LIQREF position 2 of 3 (run 10): run 8 -> 10."
    assert gui._band_run is None and gui._band_values() == own
    assert table.columnCount() == 15 and not any(_bold(table, row) for row in range(3))


# ------------------------------------------------------------------------------------------------ T8
@pytest.mark.timeout(300)
def test_an_angle_added_removed_moved(window):
    """T8 (B8): each row of the table of added, removed and moved angles."""
    from quicknxs.liqref.adapter import raw_file
    from quicknxs.liqref.model import NOT_AVAILABLE, _same as same_recipe

    gui, table, said = window.gui, window.gui.ui.reductionTable, window.said
    model = _new(window, looked=10)
    gui.addRefList(do_plot=False)
    assert model.recipe.runs == [7, 8, 9, 10] and table.rowCount() == 4 and _bold(table, 3)
    assert said[-1] == ("LIQREF run 10 added as position 4 of 4: DBname, BkgROI as the sequence held them for that "
                       "position; RB_Ymin, RB_Ymax, useBS, ScaleFactor, tof_min, tof_max, LambdaMax as position 3's.")
    assert gui.reduction_list == [] and window.drawings.count("initiateReflectivityPlot") == 1
    model = _new(window, looked=8)
    kept = model.recipe
    gui.addRefList(do_plot=False)
    assert said[-1] == "LIQREF: run 8 is not added: run 8 is already position 2 of the sequence"
    assert same_recipe(model.recipe, kept)
    _new(window, looked=11)
    gui.addRefList(do_plot=False)
    assert said[-1] == "LIQREF: run 11 is not added: run 11's file is not there: %s" % raw_file(str(window.raw), 11)
    gui.liqref.set_recipe(None)
    gui.addRefList(do_plot=False)
    assert said[-1] == NOT_AVAILABLE["reduction table"]
    model = _new(window, looked=10)
    gui.refl = SimpleNamespace(options={})
    gui.addRefList(do_plot=False)
    assert said[-1] == NOT_AVAILABLE["reduction table"] and model.recipe.runs == [7, 8, 9]
    model = _new(window, looked=7)
    table.setCurrentCell(2, 14)
    gui.removeRefList()
    assert model.recipe.runs == [7, 8] and said[-1] == "LIQREF position 3 (run 9) removed: 2 angles remain."
    assert table.currentRow() == 1
    model = _new(window, looked=7)
    table.setCurrentCell(-1, -1)
    kept = model.recipe
    gui.removeRefList()
    assert said[-1] == "LIQREF: no angle is selected in the table." and same_recipe(model.recipe, kept)
    model = _new(window, looked=7)
    table.setCurrentCell(2, 14)
    gui.actionMoveAngleUp.trigger()
    assert model.recipe.runs == [7, 9, 8] and (table.currentRow(), table.currentColumn()) == (1, 14)
    assert said[-1] == "LIQREF run 9 moved from position 3 to position 2 of 3."
    gui.actionMoveAngleUp.trigger()
    assert model.recipe.runs == [9, 7, 8] and (table.currentRow(), table.currentColumn()) == (0, 14)
    gui.actionMoveAngleUp.trigger()
    assert said[-1] == "LIQREF: position 1 is not moved: 0 is not a position of the sequence (1 to 3)"
    assert model.recipe.runs == [9, 7, 8]
    _new(window, runs=[7], looked=7)
    table.setCurrentCell(0, 1)
    gui.removeRefList()
    assert said[-1] == "LIQREF: position 1 is not removed: the sequence's only angle is not removed"


# ------------------------------------------------------------------------------------------------ T9
@pytest.mark.timeout(300)
def test_what_is_said_and_that_it_stays(window):
    """T9 (B9): the sentence of a change said again when the drawing it asked for has ended; said once where nothing
    will be reduced; K20's sentence's new text."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, said = window.gui, window.said
    _new(window)
    _typed(gui, 1, 14, "2")
    sentence = "LIQREF position 2 of 3 (run 8): scale factor 0.5 -> 2."
    assert said.count(sentence) == 2 and gui.ui.statusbar.currentMessage() == sentence
    _new(window, looked=100)
    _typed(gui, 1, 14, "2")
    assert said.count(sentence) == 1
    with gui.busy(u"made up"):
        pass
    assert said.count(sentence) == 1
    assert NOT_AVAILABLE["reduction table"] == ("The reduction table is not available for LIQREF without an open "
                                                "sequence: open a sequence's reduced file with Load Extraction first; "
                                                "Keep Item in List then adds the run looked at as an angle.")


# ------------------------------------------------------------------------------------------------ T10
@pytest.mark.timeout(300)
def test_magrefs_writers_while_the_sequence_is_shown(window):
    """T10 (B10): clearRefList, stripOverlap, scaleOnPlot, K9's drag, addRefList for a MAGREF result, and the MAGREF
    table left alone."""
    import numpy as np

    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, table, said = window.gui, window.gui.ui.reductionTable, window.said
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    magref = (gui.active_data, gui.active_channel, list(gui.channels))
    _new(window)
    gui.clearRefList()
    assert table.columnCount() == 15 and table.rowCount() == 3 and gui.reduction_list == []
    gui.active_data, gui.active_channel, gui.channels = magref
    gui.calcReflParams()
    assert table.columnCount() == 13 and table.rowCount() == 0
    model = _new(window)
    cells = [_texts(table, row) for row in range(3)]
    gui.reduction_list = [SimpleNamespace(Q=np.array([3.0, 2.0, 1.0]), options={"P0": 0, "PN": 0, "scale": 1.0})
                          for _ in range(2)]
    gui.stripOverlap()
    assert model.recipe.settings["RB_Ymin"] == [140, 141, 142] and said[-1] == NOT_AVAILABLE["cut points"]
    assert [_texts(table, row) for row in range(3)] == cells
    gui.reduction_list = [SimpleNamespace(Q=np.array([1.0]), options={"PN": 0, "scale": 1.0})]
    del said[:]
    gui.scaleOnPlot(SimpleNamespace(step=1, xdata=0.0))
    assert said == [] and [_texts(table, row) for row in range(3)] == cells
    gui.reduction_list = []
    gui.plot_projections()
    gui.plotPickX(SimpleNamespace(button=1, xdata=146.5, ydata=None))
    gui.plotPickX(SimpleNamespace(button=1, xdata=147.5, ydata=None))
    gui.plotRelese(SimpleNamespace(button=None, xdata=147.5, ydata=None))
    assert (table.item(1, 3).text(), table.item(1, 4).text()) == ("142", "153")
    gui.fileOpen(MAGREF_FILE, do_plot=True)
    gui.calc_refl()
    gui.setNorm(do_plot=False, do_remove=False)
    gui.calc_refl()
    magref = (gui.active_data, gui.active_channel, list(gui.channels), gui.refl)
    _active(gui, _lr(8))
    assert table.columnCount() == 15
    gui.active_data, gui.active_channel, gui.channels, gui.refl = magref
    gui.addRefList(do_plot=False)
    assert table.columnCount() == 13 and table.rowCount() == 1 and len(gui.reduction_list) == 1
    assert table.item(0, 0).text() == str(gui.active_data.number)
    calls = []
    for name in ("setItem", "takeItem", "setColumnCount"):
        real = getattr(table, name)
        setattr(table, name, lambda *args, _name=name, _real=real: calls.append(_name) or _real(*args))
    for _ in range(5):
        gui.calcReflParams()
    assert calls == []


@pytest.mark.timeout(300)
def test_automatic_extraction_of_a_liqref_file(window):
    """T10 (B10's seventh value, added at the build): automaticExtraction of the repository's LIQREF sample with the
    model holding S: K20's sentence of "automatic extraction" in the status bar; MAGREF's list empty; the table the
    sequence's, 15 columns and three rows, each row's Run cell that position's run; the model's runs as given. With no
    sequence: 13 columns and no row."""
    from quicknxs.liqref.model import NOT_AVAILABLE

    gui, table = window.gui, window.gui.ui.reductionTable
    sample = os.path.join(REPO, "tests", "test_refl_histo.nxs")
    gui.automaticExtraction([sample])
    assert gui.ui.statusbar.currentMessage() == NOT_AVAILABLE["automatic extraction"]
    assert gui.reduction_list == [] and (table.columnCount(), table.rowCount()) == (15, 3)
    assert [table.item(row, 1).text() for row in range(3)] == [str(run) for run in RUNS]
    assert list(gui.liqref.recipe.runs) == RUNS
    gui.liqref.set_recipe(None)
    gui.automaticExtraction([sample])
    assert (table.columnCount(), table.rowCount()) == (13, 0)


# ------------------------------------------------------------------------------------------------ T11
@pytest.mark.timeout(300)
def test_the_leg(window, tmp_path, monkeypatch):
    """T11 (B11): the leg is found, named and ordered (36: after 35, before 40); the walk of one row
    (``table_truth.walk``, given the window, the recipe, the positions and the two functions that give a run's path
    and compare a curve) with the window's reduction stood in: a made-up recipe of three runs holds; a stand-in window
    whose table shows one wrong cell (the program's own module made to give it) fails, naming the row, the position
    and the column, with no number of four digits or more; a stand-in reduction that ignores ScaleFactor fails at step
    5; one whose first angle is below 0 throughout and follows its factor holds; one whose first angle is 0
    throughout fails at step 5 (added at the build)."""
    import dataclasses

    import re

    import numpy as np

    from gate import runner, table_truth
    from quicknxs import results
    from quicknxs.liqref import sequence

    legs = {leg.NAME: leg for leg in runner.discover()}
    assert not any(isinstance(leg, runner.LoadFailure) for leg in legs.values())
    assert legs["ground-truth-window-table"].ORDER == 36
    assert (legs["ground-truth-window-bands"].ORDER, legs["reference-leak"].ORDER) == (35, 40)
    gui = window.gui
    paths = {"/made/up/REF_L_%d.nxs.h5" % run: run for run in RUNS}
    monkeypatch.setattr(gui, "fileOpen", lambda path, do_plot=True: _active(gui, _lr(paths[path])))

    def made(follows=True, sign=1.0, zero=False):
        """A stand-in reduction: the made-up curves, each angle's R and dR times its ScaleFactor where it follows the
        factor; the first angle's R times ``sign``, or 0 throughout."""
        def reduce(recipe):
            got = Reducer()(recipe)
            factors = recipe.settings.get("ScaleFactor") or [1] * len(recipe.runs)
            angles = []
            for angle in got.angles:
                factor = factors[angle.position - 1] if follows else 1
                first = angle.position == 1
                R = angle.R * (0.0 if zero and first else sign if first else 1.0)
                angles.append(dataclasses.replace(angle, R=R * factor, dR=angle.dR * factor))
            return dataclasses.replace(got, angles=tuple(angles))

        return reduce

    def walk(scratch, reduce=None):
        reduce = reduce or made()
        gui.liqref = _model(window.raw)
        gui.liqref._reduce = reduce
        results.use(gui.liqref)
        reference = reduce(gui.liqref.recipe)
        gui.trigger = lambda action, *args: None  # the leg's recorder: no drawing made
        os.makedirs(str(tmp_path / scratch))

        def compare(position, path):
            return np.allclose(np.loadtxt(path)[:, 1], reference.angles[position - 1].R)

        return table_truth.walk(gui, 7, gui.liqref.recipe, list(enumerate(RUNS, 1)),
                                lambda run: "/made/up/REF_L_%d.nxs.h5" % run, compare, str(tmp_path / scratch))

    assert walk("holds") == []
    assert gui.liqref.reductions == 2
    ignores = walk("ignores", made(follows=False))
    assert ignores and any("position 1, column Scale" in problem for problem in ignores), ignores
    assert walk("below", made(sign=-1.0)) == []
    zero = walk("zero", made(zero=True))
    assert zero and any("position 1, column Scale" in problem for problem in zero), zero
    text = sequence.text
    monkeypatch.setattr(sequence, "text", lambda value: "999" if value == 0.5 else text(value))
    problems = walk("one-wrong-cell")
    assert problems and "manifest row 7, position 2, column Scale" in problems[0], problems
    for detail in problems + [table_truth.failing(7, 2, "Scale", "made up")]:
        assert not re.search(r"\d{4,}", detail), detail
