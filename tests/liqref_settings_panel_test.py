"""A LIQREF sequence's own settings in a panel of the window (K8): what a sequence holds for itself and a change of it
(B1 to B3, quicknxs/liqref/settings.py), the model's doors (B4), the dock and the panel in the window (B5 to B8), and
the gate's leg (B9). A LIQREF dataset is an `LRDataset` made in the test, what reduces is stood in, and the window is
made as K7's tests make it. The made-up numbers of four digits or more here were checked against the exported
reference before use; the library's defaults and the most points a bin may make are read from the modules.
"""
import copy
import math

import pytest

RUNS = [7, 8, 9]


def _p():
    """The plan's made-up sequence P."""
    return {"DBname": ["a.txt", "b.txt", "c.txt"], "useCalcTheta": False, "Normalize": False, "Qnorm": 0.012,
            "AutoScale": True, "dqbin": 0.024, "qmin": 0.002, "qmax": 0.4, "DetResFn": "gaussian", "DetSigma": 0.7,
            "tof_bin": 40, "LambdaMin": [3.0, 3.0, 3.0, 4.5], "LambdaMax": [8.0, 8.0, 8.0, 11.0],
            "tof_min": [12500, 12600, 12700], "tof_max": [22500, 22600, 22700]}


def _but(**changed):
    settings = _p()
    for name, value in changed.items():
        if value is _MISSING:
            settings.pop(name, None)
        else:
            settings[name] = value
    return settings


_MISSING = object()


def _same(a, b):
    from quicknxs.liqref.model import _equal

    return _equal(a, b)


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(60)
def test_what_a_sequence_holds_for_itself():
    """T1 (B1): each row of the values; the defaults row read from the library."""
    from quicknxs.liqref import settings

    read = settings.read
    assert read(RUNS, _p()) == settings.Settings(angles="off", normalize=False, limit=0.012, autoscale=True, qbin=0.024,
                                                 resolution="gaussian", width=0.7, wavelength=(3.0, 8.0), timebin=40)
    held = settings.defaults()
    assert read(RUNS, {"DBname": ["a.txt", "b.txt", "c.txt"]}) == settings.Settings(
        "off", held["Normalize"], held["Qnorm"], held["AutoScale"], held["dqbin"], held["DetResFn"], held["DetSigma"],
        "library", held["tof_bin"])
    assert held["useCalcTheta"] is False and held["LambdaMin"] is None and held["LambdaMax"] is None

    def member(name, **changed):
        return getattr(read(RUNS, _but(**changed)), name)

    assert [member("angles", useCalcTheta=v) for v in (True, "Sample_Angle", None)] == ["detector_angle",
                                                                                      "sample_angle", "off"]
    assert [member("angles", useCalcTheta=v) for v in ("theta", "", 1)] == [None] * 3
    assert member("normalize", Normalize=1) is None and member("autoscale", AutoScale="True") is None
    assert [member("limit", Qnorm=v) for v in (0, True)] == [None, None]
    assert [member("qbin", **changed) for changed in (dict(qmin=0), dict(qmin=0.4), dict(dqbin="0.024"))] == [None] * 3
    assert [member("resolution", DetResFn=v) for v in ("none", "Gaussian")] == [None, None]
    assert member("width", DetSigma=-0.7) is None and member("timebin", tof_bin=0) is None
    assert member("wavelength", LambdaMin=None, LambdaMax=None) == "library"
    assert member("wavelength", LambdaMin=[], LambdaMax=_MISSING) == "library"
    assert member("wavelength", LambdaMin=[3.0, 3.5, 3.0, 4.5]) == "by angle"
    pair = member("wavelength", LambdaMin=[3, 3.0, 3.0])
    assert pair == (3, 8.0) and type(pair[0]) is int
    for changed in (dict(LambdaMax=None), dict(LambdaMin=[3.0, 3.0]), dict(LambdaMin=[9.0, 3.0, 3.0])):
        assert member("wavelength", **changed) is None, changed


# ------------------------------------------------------------------------------------------------ T2
@pytest.mark.timeout(60)
def test_one_setting_of_the_sequence_changed():
    """T2 (B2): each value; each refusal's text; the arguments equal to a copy kept before."""
    from quicknxs.liqref import settings
    from quicknxs.liqref.adapter import LiqrefError

    def change(member, value, given=None, runs=None):
        given = _p() if given is None else given
        runs = list(RUNS) if runs is None else runs
        kept = copy.deepcopy(given)
        got, wrote = settings.changed(runs, given, member, value)
        assert _same(given, kept), (member, value)
        return got, wrote, given

    got, wrote, given = change("qbin", 0.016)
    assert wrote and got["dqbin"] == 0.016 and _same(given, _p())
    got, wrote, given = change("qbin", 0.024)
    assert not wrote and got is given
    got, _wrote, _given = change("angles", "detector_angle")
    assert got["useCalcTheta"] == "detector_angle"
    assert change("angles", "off", got)[0]["useCalcTheta"] is False
    legacy = _but(useCalcTheta=True)
    got, wrote, _given = change("angles", "detector_angle", legacy)
    assert not wrote and got["useCalcTheta"] is True
    assert change("angles", "sample_angle", legacy)[0]["useCalcTheta"] == "sample_angle"
    for member, value, name in (("normalize", True, "Normalize"), ("autoscale", False, "AutoScale"),
                                ("limit", 0.02, "Qnorm"), ("resolution", "rectangular", "DetResFn")):
        assert change(member, value)[0][name] == value, member
    got = change("width", 1)[0]
    assert got["DetSigma"] == 1 and type(got["DetSigma"]) is int
    assert change("timebin", 80)[0]["tof_bin"] == 80 and not change("timebin", 40.0)[1]
    got, wrote, _given = change("timebin", 0.2)
    assert wrote and math.ceil((22500 - 12500) / 0.2) == settings.MOST
    got = change("wavelength", (3.5, 7.5))[0]
    assert got["LambdaMin"] == [3.5, 3.5, 3.5, 4.5] and got["LambdaMax"] == [7.5, 7.5, 7.5, 11.0]
    assert not change("wavelength", (3.0, 8.0))[1]
    got = change("wavelength", "library")[0]
    assert got["LambdaMin"] is None and got["LambdaMax"] is None
    got = change("wavelength", [3.5, 7.5], _but(LambdaMin=None, LambdaMax=None))[0]
    assert got["LambdaMin"] == [3.5, 3.5, 3.5] and got["LambdaMax"] == [7.5, 7.5, 7.5]
    by_angle = _but(LambdaMin=[3.0, 3.5, 3.0, 4.5])
    assert not change("wavelength", "by angle", by_angle)[1]
    assert _same(change("wavelength", (3.0, 8.0), by_angle)[0], _p())
    alone = {"DBname": ["a.txt", "b.txt", "c.txt"]}
    got, wrote, _given = change("qbin", settings.defaults()["dqbin"], alone)
    assert not wrote and "dqbin" not in got
    assert change("qbin", 0.008, alone)[0]["dqbin"] == 0.008
    assert not change("qbin", 0.0001, _but(dqbin=0.0001))[1]
    most = settings.MOST
    refusals = [
        (("bin", 1), {}, "'bin' is not a setting of the sequence"),
        (("resolution", "gaussian"), dict(given=_but(DetResFn="none")),
         "the sequence's settings hold no detector resolution the window takes"),
        (("wavelength", (3.0, 8.0)), dict(given=_but(LambdaMax=None)),
         "the sequence's settings hold no wavelength limits the window takes"),
        (("angles", "Detector_Angle"), {}, "calculated angles are off, detector_angle or sample_angle, not "
                                           "'Detector_Angle'"),
        (("angles", True), {}, "calculated angles are off, detector_angle or sample_angle, not True"),
        (("normalize", 1), {}, "normalization is on or off, not 1"),
        (("autoscale", "yes"), {}, "scaling between angles is on or off, not 'yes'"),
        (("limit", 0), {}, "a normalization limit is a number above 0, not 0"),
        (("qbin", -0.01), {}, "a Q bin is a number above 0, not -0.01"),
        (("qbin", True), {}, "a Q bin is a number above 0, not True"),
        (("qbin", 0.0001), {}, "a Q bin of 0.0001 would make 52987 points of Q (at most %d)" % most),
        (("resolution", "none"), {}, "a detector resolution is rectangular or gaussian, not 'none'"),
        (("width", 0), {}, "a detector resolution width is a number above 0, not 0"),
        (("width", math.inf), {}, "a detector resolution width is a number above 0, not inf"),
        (("timebin", 0), {}, "a time bin is a number above 0, not 0"),
        (("timebin", 0.1), {}, "a time bin of 0.1 would make %d time bins at position 1 (at most %d)" % (
            round((22500 - 12500) / 0.1), most)),
        (("wavelength", (8.0, 3.0)), {}, "wavelength limits are two numbers, the first above 0 and below the second, "
                                         "not 8.0 to 3.0"),
        (("wavelength", (0, 8.0)), {}, "wavelength limits are two numbers, the first above 0 and below the second, "
                                       "not 0 to 8.0"),
        (("wavelength", 5), {}, "wavelength limits are two numbers, the first above 0 and below the second, not 5"),
        (("wavelength", "by angle"), {}, "wavelength limits by angle are not typed here")]
    for arguments, named, said in refusals:
        with pytest.raises(LiqrefError) as raised:
            change(*arguments, **named)
        assert str(raised.value) == said, (arguments, str(raised.value))


# ------------------------------------------------------------------------------------------------ T3
@pytest.mark.timeout(60)
def test_between_a_setting_and_the_panel():
    """T3 (B3): choices, typed, text, said."""
    from quicknxs.liqref import settings
    from quicknxs.liqref.adapter import LiqrefError

    assert settings.choices("angles") == ("off", "detector_angle", "sample_angle")
    assert settings.choices("resolution") == ("rectangular", "gaussian")
    assert settings.typed("qbin", " 0.016 ") == 0.016
    timebin = settings.typed("timebin", "80")
    assert timebin == 80 and type(timebin) is int
    assert settings.typed("wavelength", "") == "library" and settings.typed("wavelength", "  ") == "library"
    assert settings.typed("wavelength", "by angle") == "by angle"
    assert settings.typed("wavelength", "3.5 to 7.5") == (3.5, 7.5)
    assert settings.typed("wavelength", " 3  to  8 ") == (3, 8)
    with pytest.raises(LiqrefError, match="^'fine' is not a number$"):
        settings.typed("qbin", "fine")
    for cell in ("3.5, 7.5", "3.5 to", "3 to 5 to 8", "a to b"):
        with pytest.raises(LiqrefError) as raised:
            settings.typed("wavelength", cell)
        assert str(raised.value) == "%r is not two numbers with the word to between them, as 3 to 8" % cell, cell
    assert settings.text("wavelength", (3.0, 8.0)) == "3.0 to 8.0"
    assert settings.typed("wavelength", settings.text("wavelength", (3.0, 8.0))) == (3.0, 8.0)
    assert settings.text("wavelength", (3, 8.0)) == "3 to 8.0" and settings.text("width", 1.0) == "1.0"
    assert settings.said(RUNS, "qbin", 0.024, 0.016) == "LIQREF sequence of 3 angles: Q bin 0.024 -> 0.016."
    assert settings.said(RUNS, "wavelength", "by angle", (3.0, 8.0)) == (
        "LIQREF sequence of 3 angles: wavelength limits by angle -> 3.0 to 8.0.")
    assert settings.said([7], "wavelength", (3.0, 8.0), "library") == (
        "LIQREF sequence of 1 angle: wavelength limits 3.0 to 8.0 -> left to the library.")
    assert settings.said(RUNS, "normalize", False, True) == "LIQREF sequence of 3 angles: normalization off -> on."
    assert settings.said(RUNS, "angles", "off", "detector_angle") == (
        "LIQREF sequence of 3 angles: calculated angles off -> detector_angle.")


# ------------------------------------------------------------------------------------------------ T4
class Reducer(object):
    """A stand-in reduction that counts, keeps the recipe it is given, and gives a result whose settings hold the
    factors given; each angle's R as given for position 1."""

    def __init__(self, factors=(1.0, 0.5, 0.25, 9.0), first=None, raises=False):
        self.calls, self.given, self.factors, self.first, self.raises = 0, None, factors, first, raises

    def __call__(self, recipe):
        import numpy as np

        from quicknxs.liqref.adapter import Angle, Curve, LiqrefError, Result

        self.calls += 1
        self.given = copy.deepcopy(recipe)
        if self.raises:
            raise LiqrefError("made up: the reduction failed")
        angles = []
        for position, run in enumerate(recipe.runs, 1):
            R = np.array(self.first, dtype=float) if position == 1 and self.first is not None else \
                np.array([1.0, 0.5]) / position
            Q = np.linspace(0.01, 0.02, len(R)) * position
            angles.append(Angle(position, run, Q, R, np.full(len(R), 0.1), np.full(len(R), 0.001)))
        held = {} if self.factors is None else {"ScaleFactor": list(self.factors)}
        return Result(tuple(angles), Curve(np.array([0.01]), np.array([1.0]), np.array([0.1]), np.array([0.001])),
                      held, "made-up", "1" * 40, "")


def _model(settings=None, reduce=None, runs=None):
    from quicknxs.liqref.adapter import Recipe
    from quicknxs.liqref.model import Model

    model = Model(reduce=reduce or Reducer())
    model.set_recipe(Recipe(runs=list(RUNS if runs is None else runs), settings=_p() if settings is None else settings,
                            experiment="made-up", raw_directory="/made/up/raw", direct_beam_directory="/made/up/beams"))
    return model


@pytest.mark.timeout(60)
def test_the_models_doors():
    """T4 (B4): each row of the table."""
    import numpy as np

    from quicknxs.liqref import settings
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.model import Model, _same as same_recipe

    empty = Model(reduce=Reducer())
    assert empty.sequence_settings() is None and empty.factors_used() is None
    with pytest.raises(LiqrefError, match="^no sequence is open in the model$"):
        empty.set_sequence_setting("qbin", 0.016)
    model = _model()
    marker = object()
    model.opened_curve = marker
    assert model.sequence_settings() == settings.read(RUNS, _p())
    assert model.factors_used() is None and model.reductions == 0
    model.result()
    assert model.factors_used() == (1.0, 0.5, 0.25) and model.reductions == 1
    got = model.set_sequence_setting("qbin", 0.016)
    assert got.qbin == 0.016 and model.recipe.settings["dqbin"] == 0.016 and model.pending
    assert model.reductions == 1 and model.opened_curve is marker and model.factors_used() is None
    kept = model.recipe
    model.set_sequence_setting("qbin", 0.016)
    assert same_recipe(model.recipe, kept)
    with pytest.raises(LiqrefError):
        model.set_sequence_setting("qbin", 0)
    assert same_recipe(model.recipe, kept)
    failing = _model(reduce=Reducer(raises=True))
    failing.curve(8)
    assert failing.factors_used() is None
    for factors, expected in ((None, (None, None, None)), ((1.0, 0.5), (1.0, 0.5, None))):
        held = _model(reduce=Reducer(factors=factors))
        held.result()
        assert held.factors_used() == expected, factors
    sentence = ("with normalization on, the first angle's curve is not a number: the normalization limit is 0.012 and "
                "the angle's lowest Q is 0.01 (normalization divides by the mean of the points at and below the limit)")
    nan = _model(_but(Normalize=True), Reducer(first=[np.nan, np.nan]))
    assert nan.curve(7).said == sentence and nan.curve(8).said is None
    for first in ([np.nan, 1.0], []):
        assert _model(_but(Normalize=True), Reducer(first=first)).curve(7).said is None, first
    for given in (_p(), _but(Normalize=1)):
        assert _model(given, Reducer(first=[np.nan, np.nan])).curve(7).said is None


# ------------------------------------------------------------------------------------------------ the window
import logging  # noqa: E402 -- the window's part of the file
import os  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest.mock import patch  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
STATE = os.path.join(os.path.expanduser("~/.quicknxs"), "run_state.dat")
CHANNEL = "x"
NOT_TAKEN = "Not shown: the sequence's settings hold no value the window takes here."
NINE = ("angles", "normalize", "limit", "autoscale", "qbin", "resolution", "width", "wavelength", "timebin")


def _lr(run):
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
    gui.channels, gui.active_channel, gui.active_data = [CHANNEL], CHANNEL, Container(dataset)
    gui.calcReflParams()
    gui._applyRoleRegion()


class Said(logging.Handler):
    def __init__(self):
        logging.Handler.__init__(self, level=logging.INFO)
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


def _make_window(monkeypatch):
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
    asked = []
    for name, answer in (("warning", QMessageBox.Ok), ("critical", QMessageBox.Ok), ("question", QMessageBox.No),
                         ("information", QMessageBox.Ok), ("exec_", 0)):
        monkeypatch.setattr(QMessageBox, name, lambda *a, _n=name, _r=answer, **k: asked.append(_n) or _r)
    for name in ("getSaveFileName", "getOpenFileName", "getOpenFileNames", "getExistingDirectory"):
        monkeypatch.setattr(QFileDialog, name, lambda *a, _n=name, **k: asked.append(_n) or ("", ""))
    return app, gui, asked


@pytest.fixture
def window(monkeypatch):
    """The window as K7's tests make it: its delayed trigger answered at once and recorded (a drawing reduces through
    calc_refl where the model is pending), the dialogs stood in, the model holding P with B4's stand-in reduction."""
    from quicknxs import results

    app, gui, asked = _make_window(monkeypatch)
    drawings, answer = [], [True]

    def trigger(action, *args):
        drawings.append(action)
        if action == "initiateReflectivityPlot" and answer[0]:
            gui.calc_refl()

    gui.trigger = trigger
    gui.liqref = _model()
    results.use(gui.liqref)
    said = Said()
    logger = logging.getLogger()
    level = logger.level
    logger.setLevel(logging.INFO)
    logger.addHandler(said)
    try:
        yield SimpleNamespace(gui=gui, asked=asked, said=said.messages, drawings=drawings, answer=answer)
    finally:
        logger.removeHandler(said)
        logger.setLevel(level)
        gui.close()
        app.processEvents()
        if os.path.exists(STATE):
            os.remove(STATE)


def _new(win, given=None, looked=8, reduce=None):
    from quicknxs import results

    win.gui.liqref = _model(given, reduce)
    results.use(win.gui.liqref)
    _active(win.gui, _lr(looked))
    del win.said[:]
    del win.drawings[:]
    return win.gui.liqref


def _shown(panel, member):
    widget = getattr(panel, member)
    if member in ("angles", "resolution"):
        return widget.currentText() if widget.currentIndex() >= 0 else None
    if member in ("normalize", "autoscale"):
        return widget.isChecked()
    return widget.text()


def _type(widget, text):
    widget.setText(text)
    widget.setModified(True)
    widget.editingFinished.emit()


# ------------------------------------------------------------------------------------------------ T5
@pytest.mark.timeout(300)
def test_the_dock(window, monkeypatch):
    """T5 (B5): a window made with no saved state: the dock hidden, its title and name; the menu's last entry; shown
    and hidden by it; the window's saved state; made before readSettings. The window's state is kept by its own
    closeEvent in the program's configuration: the test starts from none, and hides each dock before a window closes,
    so that no run leaves a shown dock to the next."""
    from quicknxs.config import gui as gui_config
    from quicknxs.main_gui import MainGUI

    window.gui.liqrefSettingsDock.hide()
    gui_config.state = None  # a home holding no saved state
    _app, gui, _asked = _make_window(monkeypatch)
    dock = gui.liqrefSettingsDock
    assert dock.isHidden() and dock.windowTitle() == "LIQREF sequence settings"
    assert dock.objectName() == "liqrefSettingsDock"
    actions = gui.ui.menuReduction.actions()
    assert gui.ui.actionRemove in actions and gui.ui.actionClear in actions
    entry = actions[-1]
    assert entry is dock.toggleViewAction() and entry.text() == "LIQREF sequence settings"
    assert entry.isCheckable() and not entry.isChecked()
    entry.trigger()
    assert not dock.isHidden()
    entry.trigger()
    assert dock.isHidden()
    entry.trigger()
    state = gui.saveState()
    entry.trigger()
    assert dock.isHidden()
    gui.restoreState(state)
    assert not dock.isHidden()
    dock.hide()
    held = []
    monkeypatch.setattr(MainGUI, "readSettings", lambda self: held.append(hasattr(self, "liqrefSettingsDock")))
    _app, other, _asked = _make_window(monkeypatch)
    assert held == [True]
    # the base's closeEvent removes the state file, which the windows share: it is put there for each close
    for made in (other, gui):
        made.liqrefSettingsDock.hide()
        open(STATE, "w").close()
        made.close()
    open(STATE, "w").close()


# ------------------------------------------------------------------------------------------------ T6
@pytest.mark.timeout(300)
def test_the_panel_filled(window, monkeypatch):
    """T6 (B6): each row of the panel's table; the labels, the placeholder and the two combo boxes' entries."""
    gui = window.gui
    panel = gui.liqrefSettings
    first = {"angles": "off", "normalize": False, "limit": "0.012", "autoscale": True, "qbin": "0.024",
             "resolution": "gaussian", "width": "0.7", "wavelength": "3.0 to 8.0", "timebin": "40"}

    def holds(expected, blank=(), disabled=()):
        for member in NINE:
            widget = getattr(panel, member)
            if member in blank:
                assert not widget.isEnabled() and widget.toolTip() == NOT_TAKEN, member
                assert _shown(panel, member) in (None, False, ""), member
            else:
                assert _shown(panel, member) == expected[member], (member, _shown(panel, member))
                assert widget.isEnabled() and widget.toolTip() != NOT_TAKEN, member

    for looked in (8, 100):
        _new(window, looked=looked)
        assert panel.state.text() == "LIQREF sequence of 3 angles." and panel.factors.text() == ""
        holds(first)
    _new(window, _but(DetResFn="none", LambdaMax=None))
    holds(first, blank=("resolution", "wavelength"))
    _new(window, _but(Normalize=1, tof_bin=0))
    holds(first, blank=("normalize", "timebin"))
    _new(window, _but(LambdaMin=[3.0, 3.5, 3.0, 4.5]))
    assert panel.wavelength.text() == "by angle" and panel.wavelength.isEnabled()
    _new(window, _but(LambdaMin=None, LambdaMax=None))
    assert panel.wavelength.text() == "" and panel.wavelength.isEnabled()
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    gui.calcReflParams()
    assert panel.state.text() == "No LIQREF sequence is shown."
    for member in NINE:
        assert not getattr(panel, member).isEnabled() and _shown(panel, member) in (None, False, ""), member
    fills = []
    real = panel.fill
    monkeypatch.setattr(panel, "fill", lambda *args: fills.append(args) or real(*args))
    for _ in range(4):
        gui.calcReflParams()
    assert fills == []
    monkeypatch.setattr(panel, "fill", real)
    gui.liqref.set_recipe(None)
    _active(gui, _lr(8))
    assert panel.state.text() == "No LIQREF sequence is shown." and not panel.qbin.isEnabled()
    model = _new(window)
    calls = []
    real_set = model.set_sequence_setting
    monkeypatch.setattr(model, "set_sequence_setting", lambda *args: calls.append(args) or real_set(*args))
    panel.width.setText("0.9")
    panel.width.setModified(True)
    gui._band_mode()
    assert panel.width.text() == "0.9" and panel.qbin.text() == "0.024"
    panel.width.editingFinished.emit()
    assert model.recipe.settings["DetSigma"] == 0.9
    model = _new(window)
    calls = []
    real_set = model.set_sequence_setting
    monkeypatch.setattr(model, "set_sequence_setting", lambda *args: calls.append(args) or real_set(*args))
    panel.width.editingFinished.emit()
    assert calls == []
    panel.fill(model.sequence_settings()._replace(normalize=True), None, 3)
    assert panel.normalize.isChecked() and calls == []
    labels = {member: panel.labels[member].text() for member in panel.labels}
    assert labels == {"angles": "Calculated angles", "normalize": "Normalize the first angle",
                      "limit": "at and below Q",
                      "autoscale": "Scale each angle to the one before", "factors": "Factors used", "qbin": "Q bin",
                      "resolution": "Detector resolution", "width": "Width", "wavelength": "Wavelength limits",
                      "timebin": "Time bin"}
    assert panel.wavelength.placeholderText() == "left to the library"
    assert [panel.angles.itemText(i) for i in range(panel.angles.count())] == ["off", "detector_angle", "sample_angle"]
    assert [panel.resolution.itemText(i) for i in range(panel.resolution.count())] == ["rectangular", "gaussian"]


# ------------------------------------------------------------------------------------------------ T7
@pytest.mark.timeout(300)
def test_a_setting_changed(window):
    """T7 (B7): each row of the table; after each refusal the model equals a copy kept before."""
    from quicknxs.liqref.model import _same as same_recipe

    gui, said = window.gui, window.said
    panel = gui.liqrefSettings

    def changed(sentence, reduced_before=None):
        assert said.count(sentence) == 2 and gui.ui.statusbar.currentMessage() == sentence, said
        assert window.drawings.count("initiateReflectivityPlot") == 1

    model = _new(window)
    before = model.reductions
    _type(panel.qbin, "0.016")
    assert model.recipe.settings["dqbin"] == 0.016 and panel.qbin.text() == "0.016"
    changed("LIQREF sequence of 3 angles: Q bin 0.024 -> 0.016.")
    assert model.reductions == before + 1
    model = _new(window)
    before = model.reductions
    _type(panel.qbin, " 0.024 ")
    assert said == [] and window.drawings == [] and model.reductions == before and panel.qbin.text() == "0.024"
    for text, refusal in (("fine", "'fine' is not a number"),
                          ("0.0001", "a Q bin of 0.0001 would make 52987 points of Q (at most 50000)")):
        model = _new(window)
        kept = model.recipe
        _type(panel.qbin, text)
        assert said[-1] == "LIQREF: Q bin is not changed: %s" % refusal and panel.qbin.text() == "0.024"
        assert same_recipe(model.recipe, kept) and window.drawings == []
    model = _new(window)
    panel.angles.setCurrentIndex(panel.angles.findText("detector_angle"))
    panel.angles.activated.emit(panel.angles.currentIndex())
    assert model.recipe.settings["useCalcTheta"] == "detector_angle"
    changed("LIQREF sequence of 3 angles: calculated angles off -> detector_angle.")
    model = _new(window)
    panel.normalize.click()
    assert model.recipe.settings["Normalize"] is True
    changed("LIQREF sequence of 3 angles: normalization off -> on.")
    rows = [(lambda: panel.autoscale.click(), "AutoScale", False, "scaling between angles on -> off"),
            (lambda: _type(panel.limit, "0.02"), "Qnorm", 0.02, "normalization limit 0.012 -> 0.02"),
            (lambda: (panel.resolution.setCurrentIndex(panel.resolution.findText("rectangular")),
                      panel.resolution.activated.emit(panel.resolution.currentIndex())), "DetResFn", "rectangular",
             "detector resolution gaussian -> rectangular"),
            (lambda: _type(panel.width, "1"), "DetSigma", 1, "detector resolution width 0.7 -> 1"),
            (lambda: _type(panel.timebin, "80"), "tof_bin", 80, "time bin 40 -> 80")]
    for gesture, name, value, words in rows:
        model = _new(window)
        gesture()
        held = model.recipe.settings[name]
        assert held == value and type(held) is type(value), (name, held)
        changed("LIQREF sequence of 3 angles: %s." % words)
    model = _new(window)
    _type(panel.wavelength, "3.5 to 7.5")
    assert model.recipe.settings["LambdaMin"] == [3.5, 3.5, 3.5, 4.5]
    changed("LIQREF sequence of 3 angles: wavelength limits 3.0 to 8.0 -> 3.5 to 7.5.")
    model = _new(window)
    _type(panel.wavelength, "")
    assert model.recipe.settings["LambdaMin"] is None and model.recipe.settings["LambdaMax"] is None
    changed("LIQREF sequence of 3 angles: wavelength limits 3.0 to 8.0 -> left to the library.")
    model = _new(window)
    _type(panel.wavelength, "3.5, 7.5")
    assert said[-1] == ("LIQREF: wavelength limits is not changed: '3.5, 7.5' is not two numbers with the word to "
                        "between them, as 3 to 8") and panel.wavelength.text() == "3.0 to 8.0"
    model = _new(window, looked=100)
    before = model.reductions
    _type(panel.qbin, "0.016")
    assert model.recipe.settings["dqbin"] == 0.016 and model.reductions == before
    assert said.count("LIQREF sequence of 3 angles: Q bin 0.024 -> 0.016.") == 1
    assert window.drawings.count("initiateReflectivityPlot") == 1
    model = _new(window)
    kept = model.recipe
    gui.fileOpen(MAGREF_FILE, do_plot=False)
    gui.calcReflParams()
    del said[:], window.drawings[:]
    panel.asked.emit("qbin", "0.016")
    assert same_recipe(model.recipe, kept) and not [text for text in said if text.startswith("LIQREF")]
    assert window.drawings == [] and panel.state.text() == "No LIQREF sequence is shown."


# ------------------------------------------------------------------------------------------------ T8
@pytest.mark.timeout(300)
def test_the_factors_the_library_used(window):
    """T8 (B8): the factors' text and tooltip; in the window, after a reduction, after a change, and the sentence of a
    normalization that found no point at the drawing."""
    import numpy as np

    from quicknxs.liqref import settings_panel

    assert settings_panel.factors_text((1.0, 0.5, 0.25)) == "1, 0.5, 0.25"
    assert settings_panel.factors_text((1.0, 0.123456789, None)) == "1, 0.1235, ?"
    gui = window.gui
    panel = gui.liqrefSettings
    assert panel.factors.toolTip() == "The scale factor the library used for each angle at the last reduction."
    window.answer[0] = False  # the delayed trigger recorded and not answered
    _new(window)
    gui.calc_refl()
    assert panel.factors.text() == "1, 0.5, 0.25"
    _type(panel.qbin, "0.016")
    assert panel.factors.text() == ""
    gui.calc_refl()
    assert panel.factors.text() == "1, 0.5, 0.25"
    _new(window, _but(Normalize=True), looked=7, reduce=Reducer(first=[np.nan, np.nan]))
    gui.plot_refl()
    assert window.said[-1] == ("with normalization on, the first angle's curve is not a number: the normalization "
                               "limit is 0.012 and the angle's lowest Q is 0.01 (normalization divides by the mean of "
                               "the points at and below the limit)"), window.said[-3:]


# ------------------------------------------------------------------------------------------------ T9
@pytest.mark.timeout(300)
def test_the_leg(window, tmp_path, monkeypatch):
    """T9 (B9): the leg is found, named and ordered (37: after 36, before 40); the walk of one row
    (``settings_truth.walk``) with the window's reduction stood in and a made-up recipe of three runs: it holds; a
    stand-in window whose qbin shows another text: step 1 fails, naming the row, the step and the member; a stand-in
    reduction for the window that ignores dqbin: step 3 fails; a panel whose timebin typed back writes a decimal: step
    4 fails."""
    import dataclasses
    import re

    import numpy as np

    from gate import runner, settings_truth
    from quicknxs import results
    from quicknxs.liqref import settings as program_settings

    legs = {leg.NAME: leg for leg in runner.discover()}
    assert not any(isinstance(leg, runner.LoadFailure) for leg in legs.values())
    assert legs["ground-truth-window-settings"].ORDER == 37
    assert (legs["ground-truth-window-table"].ORDER, legs["reference-leak"].ORDER) == (36, 40)
    gui = window.gui
    paths = {"/made/up/REF_L_%d.nxs.h5" % run: run for run in RUNS}
    monkeypatch.setattr(gui, "fileOpen", lambda path, do_plot=True: _active(gui, _lr(paths[path])))

    def follows(recipe):
        """A stand-in reduction whose curves follow dqbin: each angle's R times 1 + dqbin."""
        got = Reducer()(recipe)
        factor = 1 + recipe.settings["dqbin"]
        return dataclasses.replace(got, angles=tuple(dataclasses.replace(angle, R=angle.R * factor)
                                                     for angle in got.angles))

    reference = follows(_model().recipe)

    def compare(position, path):
        return np.allclose(np.loadtxt(path)[:, 1], reference.angles[position - 1].R)

    def walk(scratch, window_reduce=follows):
        gui.liqref = _model(reduce=window_reduce)
        results.use(gui.liqref)
        gui.trigger = lambda action, *args: None  # the leg's recorder: no drawing made
        os.makedirs(str(tmp_path / scratch))
        return settings_truth.walk(gui, 7, gui.liqref.recipe, list(enumerate(RUNS, 1)),
                                   lambda run: "/made/up/REF_L_%d.nxs.h5" % run, follows, compare,
                                   str(tmp_path / scratch))

    assert walk("holds") == []
    assert gui.liqref.reductions == 2
    text = program_settings.text  # the program's own module made to give another text, which a leg reading the panel
    # through that module would not see
    monkeypatch.setattr(program_settings, "text", lambda member, value: "0.098" if member == "qbin" else
                        text(member, value))
    problems = walk("other-text")
    assert problems and "manifest row 7, step 1, qbin" in problems[0], problems
    monkeypatch.setattr(program_settings, "text", text)
    problems = walk("ignores", window_reduce=lambda recipe: Reducer()(recipe))
    assert any("step 3" in problem for problem in problems), problems
    typed = program_settings.typed
    monkeypatch.setattr(program_settings, "typed", lambda member, cell: float(typed(member, cell))
                        if member == "timebin" and cell.strip() == "40" else typed(member, cell))
    problems = walk("decimal")
    assert any("step 4" in problem for problem in problems), problems
    for detail in problems + [settings_truth.failing(7, 1, "qbin", "made up")]:
        assert "manifest row 7" in detail and not re.search(r"\d{4,}", detail), detail
