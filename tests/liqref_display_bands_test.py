"""The bands of a LIQREF run, drawn on the detector axis the library resolves along and set with the mouse (K9): the
reader's turn (B1), the axes' names (B2), the bands read and the arithmetic between fields and pixels (B3, B4,
quicknxs/liqref/bands.py), the model's change of them (B5), the window's sequence mode, its fields, the mouse, what is
said and the lines (B6 to B10), and the gate's leg (B11). A LIQREF dataset is an `LRDataset` made in the test without a
file (but for T1), what reduces is stood in, and the window is made as tests/main_gui_test.py makes it. Every number and
name here is made up and was checked against the exported reference before use.
"""
import copy
import logging
import os
import re
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
LIQREF_SAMPLE = os.path.join(REPO, "tests", "test_refl_histo.nxs")  # the repository's LIQREF sample, the old format
RUNS = [7, 8, 9]
STATE = os.path.join(os.path.expanduser("~/.quicknxs"), "run_state.dat")
CHANNEL = "x"
BOUNDS_TIP = "LIQREF's background is two bands: 133 to 137 and 153 to 157. Drag a bound on the projection."
FORM_TIPS = ("Center of region used for extraction", "Width of region used for extraction")


# ------------------------------------------------------------------------------------------------ made-up things
def _settings(**changed):
    settings = {"RB_Ymin": [140, 141.0], "RB_Ymax": [150, 151], "BkgROI": [[153, 150, 133, 137], [137, 153, 0, 0]],
                "useBS": [1, 0], "data_x_range": [50, 200]}
    settings.update(changed)
    return settings


def _recipe(settings=None, runs=RUNS):
    from quicknxs.liqref.adapter import Recipe

    return Recipe(runs=list(runs), settings=copy.deepcopy(settings if settings is not None else _settings()),
                  experiment="made-up", raw_directory="/made/up/raw", direct_beam_directory="/made/up/beams")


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


def _model(settings=None, runs=RUNS):
    from quicknxs.liqref.model import Model

    model = Model(reduce=Reducer())
    model.set_recipe(_recipe(settings, runs))
    return model


def _lr(run=RUNS[0], first=304, other=256, tofs=5):
    """A made-up LRDataset as the reader leaves it after the turn: its first axis ``first`` pixels long."""
    from quicknxs.qreduce import LRDataset

    dataset = LRDataset()
    dataset.number = run
    dataset.origin = ("/made/up/REF_L_%d.nxs.h5" % run, "x")
    dataset.read_options = {"made_up": True}
    data = np.ones((first, other, tofs)) + np.arange(first)[:, None, None] % 7
    dataset.data = data
    dataset.xydata = data.sum(axis=2).transpose()
    dataset.xtofdata = data.sum(axis=1)
    dataset.tof_edges = np.linspace(12500.0, 22500.0, tofs + 1)
    dataset.proton_charge, dataset.total_counts = 1.0, float(data.sum())
    return dataset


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


def _active(gui, dataset):
    """``dataset`` becomes the active file's channel, and what the window does then for the bands (``fileLoaded``'s
    ``calcReflParams`` and ``_applyRoleRegion``, in that order)."""
    gui.channels = [CHANNEL]
    gui.active_channel = CHANNEL
    gui.active_data = Container(dataset)
    gui.calcReflParams()
    gui._applyRoleRegion()


def _fields(gui):
    ui = gui.ui
    return (ui.refXPos.value(), ui.refXWidth.value(), ui.refYPos.value(), ui.refYWidth.value(), ui.bgCenter.value(),
            ui.bgWidth.value())


def _set_fields(gui, values, checked):
    gui.auto_change_active = True
    for field, value in zip(("refXPos", "refXWidth", "refYPos", "refYWidth", "bgCenter", "bgWidth"), values):
        getattr(gui.ui, field).setValue(value)
    gui.ui.bgActive.setChecked(checked)
    gui.auto_change_active = False


def _event(button, x=None, y=None):
    return SimpleNamespace(button=button, xdata=x, ydata=y, name="made-up")


class Said(logging.Handler):
    def __init__(self):
        logging.Handler.__init__(self, level=logging.INFO)
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


@pytest.fixture
def window(monkeypatch):
    """The window without a display, as tests/main_gui_test.py makes it; every dialog stood in by a recorder; its
    delayed trigger answered at once and recorded (a drawing asked for reduces where the model is pending, as K10's
    drawing does, through ``calc_refl``); its model one of made-up settings with a counting stand-in reduction; what the
    root logger is told, recorded."""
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
    gui.liqref = _model()
    results.use(gui.liqref)
    said = Said()
    logger = logging.getLogger()
    level = logger.level
    logger.setLevel(logging.INFO)
    logger.addHandler(said)
    try:
        yield SimpleNamespace(gui=gui, asked=asked, said=said.messages, drawings=drawings)
    finally:
        logger.removeHandler(said)
        logger.setLevel(level)
        gui.close()
        app.processEvents()
        if os.path.exists(STATE):
            os.remove(STATE)


def _sequence_settings():
    """B6's to B10's sequence: position 1 peak 140 to 150, background [133, 137, 153, 157], range 50 to 200,
    subtracted; position 2 peak 141 to 152."""
    return _settings(RB_Ymin=[140, 141, 142], RB_Ymax=[150, 152, 152],
                     BkgROI=[[133, 137, 153, 157], [133, 137, 153, 157], [133, 137, 153, 157]], useBS=[1, 1, 1])


def _in_sequence(win, settings=None):
    """The window's model given B6's sequence (or ``settings``), reduced once; the first run active."""
    win.gui.liqref.set_recipe(_recipe(settings or _sequence_settings()))
    win.gui.liqref.result()
    _active(win.gui, _lr(RUNS[0]))
    return win.gui.liqref


def _visible_lines(plot, vertical):
    """The positions of a plot's visible straight lines that are not its curve: vertical (x) or horizontal (y)."""
    found = []
    for line in plot.canvas.ax.get_lines():
        x, y = (np.asarray(values, dtype=float) for values in (line.get_xdata(), line.get_ydata()))
        if not line.get_visible() or len(x) != 2:
            continue
        if vertical and x[0] == x[1]:
            found.append(round(float(x[0]), 3))
        elif not vertical and y[0] == y[1] and not (x[0] == x[1]):
            found.append(round(float(y[0]), 3))
    return sorted(found)


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(300)
def test_a_liqref_dataset_is_turned(monkeypatch):
    """T1 (B1): the LIQREF sample through NXSData is turned; the MAGREF sample is not; from_event and from_event_h5,
    the parent's constructor stood in, are turned once, after the dead-time correction; None stays None."""
    import h5py

    from quicknxs.qreduce import LRDataset, MRDataset, NXSData

    dataset = NXSData(LIQREF_SAMPLE, use_caching=False)[0]
    assert isinstance(dataset, LRDataset)
    assert (dataset.data.shape, dataset.xydata.shape, dataset.xtofdata.shape) == ((256, 304, 2001), (304, 256),
                                                                                (256, 2001))
    with h5py.File(LIQREF_SAMPLE, "r") as handle:
        bank = handle[dataset.origin[1]]["bank1"]
        assert np.array_equal(dataset.xtofdata, bank["data_y_time_of_flight"][()])
        assert np.array_equal(dataset.xydata, bank["data_x_y"][()])
        assert np.array_equal(dataset.data, bank["data"][()].transpose(1, 0, 2))
    sizes = (MRDataset.det_size_x, MRDataset.det_size_y)  # the detector's own, as the base's class holds them
    assert (dataset.det_size_x, dataset.det_size_y) == pytest.approx(sizes[::-1])
    assert int(np.argmax(dataset.xdata)) == 129
    magref = NXSData(MAGREF_FILE, use_caching=False)[0]
    assert (magref.data.shape, magref.xydata.shape, magref.xtofdata.shape) == ((304, 256, 114), (256, 304), (304, 114))
    assert (magref.det_size_x, magref.det_size_y) == pytest.approx(sizes)

    def stand_in(cls, *args, **named):
        made = LRDataset()
        data = np.arange(24.0).reshape(2, 3, 4)
        made.data, made.xydata, made.xtofdata = data, data.sum(axis=2).transpose(), data.sum(axis=1)
        made.det_size_x, made.det_size_y = 0.5, 0.25
        made._active_area_x, made._active_area_y = (1, 2), None
        made.tof_edges = np.linspace(1.0, 5.0, 5)
        return made

    original = np.arange(24.0).reshape(2, 3, 4)
    monkeypatch.setattr(LRDataset, "_apply_dead_time_correction", classmethod(lambda cls, data, edges:
                                                                            np.array([1.0, 2.0, 1.0, 1.0])))
    for name in ("from_event", "from_event_h5"):
        monkeypatch.setattr(MRDataset, name, classmethod(stand_in))
        made = getattr(LRDataset, name)(None, {})
        expected = original.transpose(1, 0, 2) * (np.array([1.0, 2.0, 1.0, 1.0]) if name == "from_event_h5" else 1.0)
        assert made.data.shape == (3, 2, 4), name
        assert np.array_equal(made.data, expected), name
        assert np.array_equal(made.xydata, expected.sum(axis=2).transpose()), name
        assert np.array_equal(made.xtofdata, expected.sum(axis=1)), name
        assert (made.det_size_x, made.det_size_y) == (0.25, 0.5), name
        assert (made._active_area_x, made._active_area_y) == (None, (1, 2)), name
        if name == "from_event_h5":
            assert np.array_equal(made.data[:, :, 1], 2 * original.transpose(1, 0, 2)[:, :, 1])
        monkeypatch.setattr(MRDataset, name, classmethod(lambda cls, *args, **named: None))
        assert getattr(LRDataset, name)(None, {}) is None, name


# ------------------------------------------------------------------------------------------------ T2
def _labels(gui):
    return {"x_project": gui.ui.x_project.canvas.ax.get_xlabel(), "y_project": gui.ui.y_project.canvas.ax.get_xlabel(),
            "label_4": gui.ui.label_4.text(), "label_3": gui.ui.label_3.text(), "bgActive": gui.ui.bgActive.text(),
            "label_4 tip": gui.ui.label_4.toolTip(), "label_3 tip": gui.ui.label_3.toolTip()}


@pytest.mark.timeout(300)
def test_each_axis_is_named_as_the_detectors(window):
    """T2 (B2): a MAGREF file, a made-up LIQREF dataset whose first axis has 304 pixels, the MAGREF file again: the
    projection's label and the form's texts at each; the overview's and the tabs' labels; the angles' option."""
    gui = window.gui
    gui.fileOpen(MAGREF_FILE)
    magref = (gui.active_data, gui.active_channel, list(gui.channels))
    gui.plot_projections()
    first = _labels(gui)
    assert first == {"x_project": "x [pix]", "y_project": "y [pix]", "label_4": "X", "label_3": "Y",
                     "bgActive": "BG X", "label_4 tip": "X Pixel Window", "label_3 tip": "Y Pixel Window"}, first
    _active(gui, _lr(run=RUNS[2] + 100))  # no run of the sequence
    gui.plot_projections()
    gui.plot_overview()
    gui.plot_xy()
    gui.plot_xtof()
    liqref = _labels(gui)
    assert liqref == {"x_project": "detector y [pix]", "y_project": "detector x [pix]", "label_4": "Det Y",
                      "label_3": "Det X", "bgActive": "BG Det Y",
                      "label_4 tip": "Detector Y pixel window: the axis LIQREF resolves along",
                      "label_3 tip": "Detector X pixel window: LIQREF's low-resolution range"}, liqref
    ui = gui.ui
    assert (ui.xy_overview.canvas.ax.get_xlabel(), ui.xy_overview.canvas.ax.get_ylabel()) == ("detector y [pix]",
                                                                                             "detector x [pix]")
    assert ui.xtof_overview.canvas.ax.get_ylabel() == "detector y [pix]"
    assert (ui.xy_pp.canvas.ax.get_xlabel(), ui.xy_pp.canvas.ax.get_ylabel()) == ("detector y [pix]",
                                                                                 "detector x [pix]")
    assert ui.xtof_pp.canvas.ax.get_ylabel() == "detector y [pix]"
    gui.active_data, gui.active_channel, gui.channels = magref
    gui.calcReflParams()
    gui.plot_projections()
    gui.plot_overview()
    gui.plot_xtof()
    assert _labels(gui) == first
    assert (ui.xy_overview.canvas.ax.get_xlabel(), ui.xtof_overview.canvas.ax.get_ylabel()) == ("x [pix]", "x [pix]")
    assert ui.xtof_pp.canvas.ax.get_ylabel() == "x [pix]"
    lr = _lr(run=RUNS[2] + 100)
    lr.dangle, lr.dangle0, lr.dist_sam_det, lr.det_size_x = 1.0, 0.0, 1.5, 0.2
    _active(gui, lr)
    ui.tthPhi.setChecked(True)
    gui.plot_xy()  # the angles' option: the X-Y plot's labels are the angles' (the overview is not drawn here: with
    # the option on after a drawing in pixels, the base's plot_overview raises IndexError, overview_lines[-4])
    assert (ui.xy_pp.canvas.ax.get_xlabel(), ui.xy_pp.canvas.ax.get_ylabel()) == (u"2$\\Theta{}$ [°]",
                                                                                 u"$\\phi{}$ [°]")


# ------------------------------------------------------------------------------------------------ T3, T4
@pytest.mark.timeout(60)
def test_the_bands_of_a_position():
    """T3 (B3): the values of each member at each position, and each form that is not taken."""
    from quicknxs.liqref import bands
    from quicknxs.liqref.adapter import LiqrefError

    settings = _settings()
    one, two, three = (bands.read(settings, position) for position in (1, 2, 3))
    assert (one.peak, one.background, one.subtract, one.low_resolution) == ((140, 150), (153, 150, 133, 137), True,
                                                                             (50, 200))
    assert bands.bounds(one.background, one.peak) == (133, 137, 150, 153)
    assert (two.peak, two.background, two.subtract, two.low_resolution) == ((141, 151), (137, 153, 0, 0), False,
                                                                             (50, 200))
    assert all(type(value) is int for value in two.peak)
    assert bands.bounds(two.background, two.peak) == (137, 141, 151, 153)
    assert (three.peak, three.background, three.subtract, three.low_resolution) == (None, None, None, (50, 200))
    for low in (140.5, True):
        assert bands.read(_settings(RB_Ymin=[low, 141]), 1).peak is None, low
    assert bands.read(_settings(RB_Ymin=[150, 141]), 1).peak is None
    assert bands.read(_settings(RB_Ymax=[304, 151]), 1).peak is None
    for entry in ([137, 153], [137, 0, 153, 157], [0, 0, 0, 0], [133, 137, 153, 304], [133.5, 137, 153, 157]):
        assert bands.read(_settings(BkgROI=[entry, entry]), 1).background is None, entry
    for entry in ("1", 1.0):
        assert bands.read(_settings(useBS=[entry, 0]), 1).subtract is None, entry
    for absent in (None, []):
        assert bands.read(_settings(useBS=absent), 2).subtract is True
    settings = _settings()
    del settings["useBS"]
    assert bands.read(settings, 2).subtract is True
    for span in ([50, 256], [200, 50], [50, 200, 0]):
        assert bands.read(_settings(data_x_range=span), 1).low_resolution is None, span
    settings = _settings()
    del settings["data_x_range"]
    assert bands.read(settings, 1).low_resolution is None
    for position in (0, -1, 1.0, True):
        with pytest.raises(LiqrefError):
            bands.read(_settings(), position)
    assert bands.bounds(None, (140, 150)) is None and bands.bounds((137, 153, 0, 0), None) is None


@pytest.mark.timeout(60)
def test_between_the_fields_and_whole_pixels():
    """T4 (B4): each row of the table, and `bound`'s values."""
    from quicknxs.liqref import bands

    table = [((145.0, 10.0), (140, 150), (145.0, 10.0)), ((145.0, 11.0), (140, 151), (145.5, 11.0)),
             ((145.3, 10.0), (140, 150), (145.0, 10.0)), ((145.5, 10.0), (141, 151), (146.0, 10.0)),
             ((130.2, 5.4), (128, 133), (130.5, 5.0)), ((2.0, 10.0), (0, 7), (3.5, 7.0)),
             ((301.0, 10.0), (296, 303), (299.5, 7.0)), ((350.0, 10.0), (302, 303), (302.5, 1.0)),
             ((0.2, 1.0), (0, 1), (0.5, 1.0))]
    for (center, width), ends, fields in table:
        assert bands.ends(center, width, 303) == ends, (center, width)
        assert all(type(value) is int for value in bands.ends(center, width, 303))
        assert bands.fields(*ends) == fields, ends
    for x, bound in ((0.2, 1), (-3.2, 1), (153.4, 153), (155.5, 156), (400.0, 303)):
        assert bands.bound(x, 303) == bound, x
    assert (bands.RESOLVED, bands.ACROSS) == (304, 256)


# ------------------------------------------------------------------------------------------------ T5
def _state(model):
    return (model.recipe, model.reductions, model.opened_curve, model.opened_said, model.pending)


@pytest.mark.timeout(60)
def test_the_model_changes_a_positions_bands():
    """T5 (B5): the values; each refusal leaves the model what it was; nothing reduces."""
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.model import Model, _same

    model = _model()
    first = model.recipe
    model.result()
    sentinel = object()
    model.opened_curve = sentinel
    assert model.position(RUNS[1]) == 2 and model.position(5) is None and model.bands(5) is None
    assert model.bands(RUNS[0]).peak == (140, 150) and model.reductions == 1
    got = model.set_bands(RUNS[0], peak=(141, 151))
    settings = model.recipe.settings
    assert settings["RB_Ymin"] == [141, 141.0] and type(settings["RB_Ymin"][1]) is float
    assert settings["RB_Ymax"] == [151, 151] and type(settings["RB_Ymax"][0]) is int
    for name in ("BkgROI", "useBS", "data_x_range"):
        assert repr(settings[name]) == repr(first.settings[name]), name
    assert model.pending and model.reductions == 1 and got.peak == (141, 151)
    assert model.opened_curve is sentinel
    model.set_bands(RUNS[0], peak=(140, 150))
    assert _same(model.recipe, first) and not model.pending
    model.set_bands(RUNS[1], peak=(141, 151))
    assert type(model.recipe.settings["RB_Ymin"][1]) is float and not model.pending
    model.set_bands(RUNS[1], subtract=True)
    assert model.recipe.settings["useBS"] == [1, 1]
    settings = _settings()
    del settings["useBS"]
    absent = _model(settings)
    absent.set_bands(RUNS[1], subtract=False)
    assert absent.recipe.settings["useBS"] == [1, 0, 1]
    model = _model()
    model.result()
    before = _state(model)
    with pytest.raises(LiqrefError, match="background"):
        model.set_bands(RUNS[0], peak=(141, 151), background=(133, 137, 153, 0))
    assert model.recipe.settings["RB_Ymin"][0] == 140 and _same(model.recipe, before[0])
    for call in (dict(peak=(150, 140)), dict(peak=(140.5, 150)), dict(peak=(True, 150)), dict(peak=(140, 304)),
                 dict(background=(137, 0, 153, 157)), dict(subtract=1), dict(low_resolution=(50, 256))):
        with pytest.raises(LiqrefError, match=list(call)[0]):
            model.set_bands(RUNS[0], **call)
        after = _state(model)
        assert _same(after[0], before[0]) and after[1:] == before[1:], call
    for run in (5, True, "7"):
        with pytest.raises(LiqrefError):
            model.set_bands(run, peak=(141, 151))
    with pytest.raises(LiqrefError):
        Model(reduce=Reducer()).set_bands(RUNS[0], peak=(141, 151))
    model.set_bands(RUNS[0], low_resolution=(60, 190))
    assert model.recipe.settings["data_x_range"] == [60, 190] and model.bands(RUNS[1]).low_resolution == (60, 190)
    assert model.reductions == 1
    settings = _settings()
    del settings["data_x_range"]
    added = _model(settings)
    added.set_bands(RUNS[0], low_resolution=(60, 190))
    assert added.recipe.settings["data_x_range"] == [60, 190]


# ------------------------------------------------------------------------------------------------ T6
@pytest.mark.timeout(300)
def test_sequence_mode_entered_and_left(window):
    """T6 (B6): the fields, the enabled states, the keyboard's tracking and the tooltips, step by step; becoming
    active leaves the recipe and the reductions what they were; the role is not asked for a LIQREF dataset."""
    from quicknxs.liqref.model import _same

    gui, ui = window.gui, window.gui.ui
    _set_fields(gui, (101.5, 17.0, 120.0, 55.0, 30.0, 8.0), False)
    gui.liqref.set_recipe(_recipe(_sequence_settings()))
    gui.liqref.result()
    first = gui.liqref.recipe
    four = (ui.refXPos, ui.refXWidth, ui.refYPos, ui.refYWidth)
    _active(gui, _lr(RUNS[0]))
    assert _same(gui.liqref.recipe, first) and gui.liqref.reductions == 1 and not gui.liqref.pending
    assert _fields(gui) == (145.0, 10.0, 125.0, 150.0, 30.0, 8.0) and ui.bgActive.isChecked()
    assert not ui.bgCenter.isEnabled() and not ui.bgWidth.isEnabled()
    assert (ui.bgCenter.toolTip(), ui.bgWidth.toolTip()) == (BOUNDS_TIP, BOUNDS_TIP)
    assert not any(field.keyboardTracking() for field in four)
    _active(gui, _lr(RUNS[1]))
    assert _fields(gui)[:2] == (146.5, 11.0)
    _active(gui, _lr(RUNS[2] + 100))
    assert _fields(gui) == (101.5, 17.0, 120.0, 55.0, 30.0, 8.0) and not ui.bgActive.isChecked()
    assert all(field.isEnabled() for field in four + (ui.bgCenter, ui.bgWidth, ui.bgActive))
    assert all(field.keyboardTracking() for field in four)
    assert (ui.bgCenter.toolTip(), ui.bgWidth.toolTip()) == FORM_TIPS
    from quicknxs.liqref.model import NOT_AVAILABLE

    assert window.said[-1] == NOT_AVAILABLE["automatic regions"]
    import dataclasses

    gui.ref_norm = {str(RUNS[0]): object()}
    gui.region_db = dataclasses.replace(gui._read_region_from_ui(), x_pos=60.0, x_width=6.0, y_pos=70.0, y_width=7.0)
    kept = copy.copy(gui.region_db)
    _active(gui, _lr(RUNS[0]))
    assert _fields(gui)[:4] == (145.0, 10.0, 125.0, 150.0)
    assert gui._active_file_role() is None and gui.region_db == kept
    settings = _sequence_settings()
    settings["BkgROI"] = [[133, 137, 0, 0]] * 3
    settings["RB_Ymin"] = [140.5, 141, 142]
    gui.ref_norm = {}
    gui.liqref.set_recipe(_recipe(settings))
    _active(gui, _lr(RUNS[0]))
    assert not ui.refXPos.isEnabled() and not ui.refXWidth.isEnabled()
    assert ui.bgCenter.toolTip() == "LIQREF's background is not shown for this run."


@pytest.mark.timeout(300)
def test_leaving_draws_only_at_the_leaving(window):
    """T6, T10 (B6 left, v2): in the window's own mode, deciding the mode asks for no drawing: the repository's MAGREF
    file, five calcReflParams, none of the four band plots drawn; one more fileOpen of it, each drawn once (the base's
    counts); a LIQREF dataset of no sequence, likewise none. Leaving the sequence's mode draws each once, and the two
    lines more are then not visible; the next calcReflParams draws none."""
    gui, ui = window.gui, window.gui.ui
    names = ("x_project", "y_project", "xy_overview", "xtof_overview")
    counts = dict.fromkeys(names, 0)
    for name in names:
        plot = getattr(ui, name)

        def counting(*args, _name=name, _real=plot.draw, **named):
            counts[_name] += 1
            return _real(*args, **named)

        plot.draw = counting

    def drawn():
        got = dict(counts)
        counts.update(dict.fromkeys(names, 0))
        return got

    none, once = dict.fromkeys(names, 0), dict.fromkeys(names, 1)
    gui.fileOpen(MAGREF_FILE)
    magref = (gui.active_data, gui.active_channel, list(gui.channels))
    assert gui._band_run is None  # the window's own mode
    drawn()
    for _ in range(5):
        gui.calcReflParams()
    assert drawn() == none
    gui.fileOpen(MAGREF_FILE)
    assert drawn() == once
    magref = (gui.active_data, gui.active_channel, list(gui.channels))
    _active(gui, _lr(RUNS[2] + 100))
    drawn()
    for _ in range(5):
        gui.calcReflParams()
    assert drawn() == none
    gui.active_data, gui.active_channel, gui.channels = magref
    gui.calcReflParams()
    gui.plot_projections()
    gui.liqref.set_recipe(_recipe(_sequence_settings()))
    _active(gui, _lr(RUNS[0]))
    gui.plot_projections()
    assert len(_visible_lines(ui.x_project, True)) == 7  # the two lines more, visible
    gui.active_data, gui.active_channel, gui.channels = magref
    drawn()
    gui.calcReflParams()
    assert drawn() == once and len(_visible_lines(ui.x_project, True)) == 5
    gui.calcReflParams()
    assert drawn() == none


# ------------------------------------------------------------------------------------------------ T7
def _set_bands_spy(model):
    calls = []
    real = model.set_bands

    def spy(run, **named):
        calls.append((run, dict(named)))
        return real(run, **named)

    model.set_bands = spy
    return calls


@pytest.mark.timeout(300)
def test_a_field_changed_in_sequence_mode(window):
    """T7 (B7): a value between two pixels; a change; the width; typed keys and the Return key; a member not taken; the
    other axis's band alone; refScale; the refusal's sentence and the mode after it."""
    from qtpy.QtCore import Qt
    from qtpy.QtTest import QTest

    from quicknxs.liqref.model import _same

    gui, ui = window.gui, window.gui.ui
    _set_fields(gui, (101.5, 17.0, 120.0, 55.0, 30.0, 8.0), False)
    model = _in_sequence(window)
    first = model.recipe
    calls = _set_bands_spy(model)
    window.drawings.clear()
    ui.refXPos.setValue(145.3)
    assert ui.refXPos.value() == 145.0 and _same(model.recipe, first) and calls == []
    assert window.drawings == ["initiateReflectivityPlot"] and model.reductions == 1
    ui.refXPos.setValue(146.0)
    assert calls == [(RUNS[0], {"peak": (141, 151)})] and model.bands(RUNS[0]).peak == (141, 151)
    assert window.drawings.count("initiateReflectivityPlot") == 2 and model.reductions == 2
    assert window.said[-1].startswith("LIQREF run %d, position 1 of 3: peak 141 to 151;" % RUNS[0])
    ui.refXPos.setValue(145.0)
    ui.refXWidth.setValue(11.0)
    assert model.bands(RUNS[0]).peak == (140, 151) and ui.refXPos.value() == 145.5
    del calls[:]
    editor = ui.refXPos.lineEdit()
    editor.selectAll()
    for key in (Qt.Key_1, Qt.Key_4, Qt.Key_1):
        QTest.keyClick(ui.refXPos, key)
        assert model.bands(RUNS[0]).peak == (140, 151) and calls == []
    QTest.keyClick(ui.refXPos, Qt.Key_Return)
    assert len(calls) == 1 and model.bands(RUNS[0]).peak == (136, 147)  # 141.0 and the width 11.0
    # the other axis's band alone: one member written; position 2's float entry kept
    settings = _sequence_settings()
    settings["RB_Ymin"] = [140, 141.0, 142]
    model.set_recipe(_recipe(settings))
    _active(gui, _lr(RUNS[1]))
    del calls[:]
    ui.refYPos.setValue(126.0)
    assert calls == [(RUNS[1], {"low_resolution": (51, 201)})], calls
    assert type(model.recipe.settings["RB_Ymin"][1]) is float
    del calls[:]
    window.drawings.clear()
    ui.refScale.setValue(ui.refScale.value() + 0.5)
    assert calls == [] and window.drawings == ["initiateReflectivityPlot"]
    # a member not taken is not written
    settings = _sequence_settings()
    settings["useBS"] = ["1", "1", "1"]
    model.set_recipe(_recipe(settings))
    _active(gui, _lr(RUNS[0]))
    del calls[:]
    ui.refXPos.setValue(146.0)
    assert calls == [(RUNS[0], {"peak": (141, 151)})] and model.recipe.settings["useBS"] == ["1", "1", "1"]
    # the model refuses: one sentence at INFO, no dialog, the mode decided again
    _set_fields(gui, (101.5, 17.0, 120.0, 55.0, 30.0, 8.0), False)
    _active(gui, _lr(RUNS[2] + 100))
    model.set_recipe(_recipe(_sequence_settings()))
    _active(gui, _lr(RUNS[0]))
    model.set_recipe(_recipe(_sequence_settings(), runs=[RUNS[1], RUNS[2]]))
    ui.refXPos.setValue(147.0)
    assert any(message.startswith("LIQREF: the bands are not changed: ") for message in window.said), window.said
    assert window.asked == [] and _fields(gui) == (101.5, 17.0, 120.0, 55.0, 30.0, 8.0)
    assert ui.bgCenter.isEnabled() and ui.refXPos.keyboardTracking()
    # window mode: a typed key changes the value at once, as it does today
    seen = []
    ui.refXPos.valueChanged.connect(seen.append)
    ui.refXPos.lineEdit().selectAll()
    QTest.keyClick(ui.refXPos, Qt.Key_1)
    assert seen == [1.0]


# ------------------------------------------------------------------------------------------------ T8
def _drag(gui, handler, button, places, axis="x"):
    for place in places:
        handler(_event(button, **{axis: place}))


@pytest.mark.timeout(300)
def test_the_mouse_in_sequence_mode(window):
    """T8 (B8): each row of the gestures' table, with made events; the entry of two zeros."""
    gui, ui = window.gui, window.gui.ui
    model = _in_sequence(window)
    gui.plot_projections()
    gui.plot_overview()
    calls = _set_bands_spy(model)

    def at_release(expected, reductions_grow=True):
        before, drawn = model.reductions, window.drawings.count("initiateReflectivityPlot")
        gui.plotRelese(_event(None))
        assert calls == ([(RUNS[0], expected)] if expected else []), calls
        assert window.drawings.count("initiateReflectivityPlot") == drawn + (1 if expected else 0)
        assert model.reductions == before + (1 if expected and reductions_grow else 0)
        del calls[:]

    window.drawings.clear()
    gui.plotPickX(_event(1, 152.6))
    gui.plotPickX(_event(1, 154.4))
    assert 154.0 in _visible_lines(ui.x_project, True)
    gui.plotPickX(_event(1, 155.5))
    assert 156.0 in _visible_lines(ui.x_project, True) and 153.0 not in _visible_lines(ui.x_project, True)
    assert calls == [] and window.drawings == [] and model.reductions == 1
    at_release({"background": (133, 137, 156, 157)})
    model.set_bands(RUNS[0], background=(133, 137, 153, 157))
    del calls[:]
    gui.calc_refl()
    _active(gui, _lr(RUNS[0]))  # the model changed from outside the window: the mode decided again (B6)
    drawn, reductions = len(window.drawings), model.reductions
    gui.plotPickX(_event(1, 146.0))
    gui.plotPickX(_event(1, 147.2))
    assert _fields(gui)[:2] == (147.0, 10.0) and calls == []
    assert len(window.drawings) == drawn and model.reductions == reductions  # no drawing asked for during the drag
    at_release({"peak": (142, 152)})
    model.set_bands(RUNS[0], peak=(140, 150))
    del calls[:]
    _active(gui, _lr(RUNS[0]))
    gui.plotPickX(_event(3, 151.0))
    assert _fields(gui)[:2] == (145.0, 12.0)
    at_release({"peak": (139, 151)})
    model.set_bands(RUNS[0], peak=(140, 150))
    del calls[:]
    _active(gui, _lr(RUNS[0]))
    gui.plotPickXToF(_event(1, y=137.3))
    gui.plotPickXToF(_event(1, y=135.8))
    assert 136.0 in _visible_lines(ui.xtof_overview, False)
    at_release({"background": (133, 136, 153, 157)})
    model.set_bands(RUNS[0], background=(133, 137, 153, 157))
    del calls[:]
    _active(gui, _lr(RUNS[0]))
    gui.plotPickY(_event(1, 52.2))
    gui.plotPickY(_event(1, 60.4))
    assert _fields(gui)[2:4] == (130.0, 140.0)
    at_release({"low_resolution": (60, 200)})
    model.set_bands(RUNS[0], low_resolution=(50, 200))
    del calls[:]
    _active(gui, _lr(RUNS[0]))
    gui.plotPickX(_event(1, 145.0))
    assert _fields(gui)[:2] == (145.0, 10.0)
    at_release(None)
    gui.plotPickX(_event(1, 146.0))
    gui.plotPickX(_event(1, 147.2))
    drawn = window.drawings.count("initiateReflectivityPlot")
    gui.plotPickX(_event(None, 150.0))  # a motion with no button: the release that did not arrive
    assert calls == [(RUNS[0], {"peak": (142, 152)})] and window.drawings.count("initiateReflectivityPlot") == drawn + 1
    # the entry of two zeros
    settings = _sequence_settings()
    settings["BkgROI"] = [[137, 153, 0, 0]] * 3
    model.set_recipe(_recipe(settings))
    _active(gui, _lr(RUNS[0]))
    gui.plot_projections()
    gui.plot_overview()
    assert sorted(set(_visible_lines(ui.xtof_overview, False))) == [137.0, 140.0, 150.0, 153.0]
    del calls[:]
    gui.plotPickX(_event(1, 139.0))  # nearer 137 than the centre: the bound 137 is held
    gui.plotPickX(_event(1, 135.6))
    gui.plotRelese(_event(None))
    assert calls == [(RUNS[0], {"background": (136, 153, 0, 0)})], calls
    del calls[:]
    ui.refXPos.setValue(146.0)
    assert sorted(set(_visible_lines(ui.xtof_overview, False))) == [136.0, 141.0, 151.0, 153.0]
    assert model.recipe.settings["BkgROI"][0] == [136, 153, 0, 0]


def _send(plot, name, place, button=None, **named):
    """A mouse event at the data place ``place`` on ``plot``'s axes, made and sent through matplotlib's own processing
    (``MouseEvent(...)._process()``, as the canvas's own handlers send it): matplotlib fills in what the window gets."""
    from matplotlib.backend_bases import MouseEvent

    ax = plot.canvas.ax
    low, high = ax.get_ylim()
    x, y = ax.transData.transform((place, (low + high) / 2.0))
    MouseEvent(name, plot.canvas, x, y, button=button, **named)._process()


@pytest.mark.timeout(300)
def test_the_mouse_through_matplotlib(window):
    """T8 (B8 (b), v2): events through matplotlib's own processing. A motion with no button held after a press, the
    release lost, arrives with the last press's button and an empty set of buttons: it ends the drag as the release
    does, once, and takes nothing after; a motion sent without `buttons` is given the empty set."""
    from matplotlib.backend_bases import MouseButton

    gui, ui = window.gui, window.gui.ui
    model = _in_sequence(window)
    gui.plot_projections()
    gui.plot_overview()
    calls = _set_bands_spy(model)
    plot, seen = ui.x_project, []
    plot.canvas.mpl_connect("motion_notify_event", lambda event: seen.append((event.button, event.buttons)))
    window.drawings.clear()
    _send(plot, "button_press_event", 146.0, button=MouseButton.LEFT)
    _send(plot, "motion_notify_event", 147.2, buttons={MouseButton.LEFT})
    assert _fields(gui)[:2] == (147.0, 10.0) and calls == []
    _send(plot, "motion_notify_event", 150.0, buttons=set())
    assert seen[-1][0] == 1 and seen[-1][1] == frozenset(), seen[-1]  # what the handler received
    assert calls == [(RUNS[0], {"peak": (142, 152)})], calls
    assert window.drawings.count("initiateReflectivityPlot") == 1
    _send(plot, "motion_notify_event", 152.0, buttons=set())
    assert len(calls) == 1 and _visible_lines(plot, True) == [133.0, 137.0, 142.0, 147.0, 152.0, 153.0, 157.0]
    _send(plot, "motion_notify_event", 152.4, buttons=set())
    assert len(calls) == 1
    model.set_bands(RUNS[0], peak=(140, 150))
    _active(gui, _lr(RUNS[0]))
    del calls[:]
    _send(plot, "button_press_event", 145.0, button=MouseButton.LEFT)
    _send(plot, "motion_notify_event", 147.2)  # sent without `buttons`
    assert seen[-1][1] == frozenset(), seen[-1]
    assert _fields(gui)[:2] == (145.0, 10.0) and calls == []


# ------------------------------------------------------------------------------------------------ T9
@pytest.mark.timeout(300)
def test_what_is_said(window):
    """T9 (B9): the sentence; each part not taken; K20's sentence for a run of no sequence and not for one of a
    sequence."""
    from quicknxs.liqref import bands
    from quicknxs.liqref.model import NOT_AVAILABLE

    value = ("LIQREF run 7, position 1 of 3: peak 140 to 150; background 133 to 137 and 153 to 157, subtracted; "
             "low-resolution range 50 to 200, one for the sequence.")
    taken = bands.Bands((140, 150), (133, 137, 153, 157), True, (50, 200))
    assert bands.said(7, 1, 3, taken) == value
    parts = {
        "peak": (taken._replace(peak=None), "peak not shown (RB_Ymin and RB_Ymax hold no two whole pixels within 0 to "
                                            "303 at this position, the first below the second)"),
        "background": (taken._replace(background=None), "background not shown (BkgROI holds no four whole pixels "
                                                        "within 0 to 303 at this position, none of them 0 or two of "
                                                        "them 0)"),
        "against": (taken._replace(peak=None, background=(137, 153, 0, 0)),
                    "background not shown (it lies against the peak band, which is not shown)"),
        "not subtracted": (taken._replace(subtract=False), ", not subtracted;"),
        "subtract": (taken._replace(subtract=None), ", useBS at this position is neither a truth value nor a whole "
                                                    "number;"),
        "low": (taken._replace(low_resolution=None), "low-resolution range not shown (data_x_range holds no two whole "
                                                     "pixels within 0 to 255, the first below the second)."),
    }
    for name, (made, text) in parts.items():
        assert text in bands.said(7, 1, 3, made), name
    assert NOT_AVAILABLE["automatic regions"] == (
        "The automatic search for the peak and the regions is not available for LIQREF: a LIQREF run's bands are its "
        "sequence's settings; for a run of no sequence the band widgets are left as they are.")
    gui = window.gui
    gui.liqref.set_recipe(_recipe(_sequence_settings()))
    del window.said[:]
    _active(gui, _lr(RUNS[0]))
    assert window.said == ["LIQREF run %d, position 1 of 3: peak 140 to 150; background 133 to 137 and 153 to 157, "
                           "subtracted; low-resolution range 50 to 200, one for the sequence." % RUNS[0]], window.said
    del window.said[:]
    _active(gui, _lr(RUNS[2] + 100))
    assert window.said == [NOT_AVAILABLE["automatic regions"]], window.said


# ------------------------------------------------------------------------------------------------ T10
@pytest.mark.timeout(300)
def test_the_lines(window):
    """T10 (B10): the visible lines, read from the plots, in sequence mode and after it is left."""
    gui, ui = window.gui, window.gui.ui
    _set_fields(gui, (101.5, 17.0, 120.0, 55.0, 30.0, 8.0), False)
    _in_sequence(window)
    gui.plot_projections()
    gui.plot_overview()
    assert _visible_lines(ui.x_project, True) == [133.0, 137.0, 140.0, 145.0, 150.0, 153.0, 157.0]
    assert _visible_lines(ui.xtof_overview, False) == [133.0, 137.0, 140.0, 150.0, 153.0, 157.0]
    assert _visible_lines(ui.y_project, True) == [50.0, 200.0]
    assert _visible_lines(ui.xy_overview, True) == [140.0, 150.0] and _visible_lines(ui.xy_overview, False) == \
        [50.0, 200.0]
    _active(gui, _lr(RUNS[2] + 100))
    gui.plot_projections()
    gui.plot_overview()
    assert _visible_lines(ui.x_project, True) == [26.0, 34.0, 93.0, 101.5, 110.0]
    assert len(_visible_lines(ui.xtof_overview, False)) == 4


# ------------------------------------------------------------------------------------------------ T11
@pytest.mark.timeout(300)
def test_the_leg(window, tmp_path, monkeypatch):
    """T11 (B11): the leg is found, named and ordered; the walk of one row (``bands_truth.walk``, given the window, the
    positions and the two functions that give a run's path and compare a curve) with the window's reduction stood in:
    three positions pass; a stand-in that gives the same curve after the move fails at step 2; an `RB_Ymin` entry 140.5
    fails naming the member; each detail holds the manifest row and the position and no number of four digits or
    more."""
    import dataclasses

    from gate import bands_truth, runner
    from quicknxs import results

    legs = {leg.NAME: leg for leg in runner.discover()}
    assert not any(isinstance(leg, runner.LoadFailure) for leg in legs.values())
    assert legs["ground-truth-window-bands"].ORDER == 35
    assert (legs["ground-truth-window-from-file"].ORDER, legs["reference-leak"].ORDER) == (33, 40)
    gui = window.gui
    paths = {"/made/up/REF_L_%d.nxs.h5" % run: run for run in RUNS}
    monkeypatch.setattr(gui, "fileOpen", lambda path, do_plot=True: _active(gui, _lr(paths[path])))
    positions = list(enumerate(RUNS, 1))
    reference = _result(RUNS)

    def moved(recipe):
        """The stand-in reduction: the reference's curves, each doubled where the peak is not the given one."""
        got = _result(list(recipe.runs))
        if recipe.settings["RB_Ymin"] != _sequence_settings()["RB_Ymin"]:
            got = dataclasses.replace(got, angles=tuple(dataclasses.replace(angle, R=angle.R * 2.0)
                                                         for angle in got.angles))
        return got

    def compare(position, path):
        return np.allclose(np.loadtxt(path)[:, 1], reference.angles[position - 1].R)

    def walk(settings, reduce, scratch):
        gui.liqref = _model(settings)
        gui.liqref._reduce = reduce
        results.use(gui.liqref)
        os.makedirs(str(tmp_path / scratch))
        return bands_truth.walk(gui, 7, gui.liqref.recipe, positions, lambda run: "/made/up/REF_L_%d.nxs.h5" % run,
                                compare, str(tmp_path / scratch))

    assert walk(_sequence_settings(), moved, "passes") == []
    assert gui.liqref.reductions == 2
    problems = walk(_sequence_settings(), lambda recipe: _result(list(recipe.runs)), "same")
    assert problems and "position 3" in problems[0] and "the moved curve" in problems[0], problems
    settings = _sequence_settings()
    settings["RB_Ymin"] = [140.5, 141, 142]
    member = walk(settings, moved, "member")
    assert member and "position 1" in member[0] and "peak" in member[0], member
    for detail in problems + member + [bands_truth.failing(7, 3, "made up")]:
        assert "manifest row 7" in detail and not re.search(r"\d{4,}", detail), detail


# ------------------------------------------------------------------------------------------------ T12
@pytest.mark.timeout(120)
def test_the_bands_against_the_library():
    """T12 (V3 to V5): `bounds` against the library's own sorter for each taken form of V4; the library's mask for 140
    and 150 holds eleven pixels; RESOLVED and ACROSS are the literals of the library's class."""
    import inspect

    import quicknxs.liqref_engine  # noqa: F401 -- the library's copy, as `lr_reduction`
    from lr_reduction.nr_reduction_calc import NR_Reduction

    from quicknxs.liqref import bands

    sorter = NR_Reduction._background_roi_sorter
    for entry in ([133, 137, 153, 157], [153, 150, 133, 137], [137, 153, 0, 0], [0, 0, 137, 153], [130, 135, 0, 0]):
        assert bands.bounds(tuple(entry), (140, 150)) == tuple(int(v) for v in sorter(None, list(entry), 140, 150)), \
            entry
    ypix = np.linspace(303, 0, 304)
    assert int(((ypix >= 140) & (ypix <= 150)).sum()) == 11
    source = inspect.getsource(NR_Reduction)
    assert "n_y=%d" % bands.RESOLVED in source.replace(" ", "") and "n_x=%d" % bands.ACROSS in source.replace(" ", "")
    # V2, run (the plan amended at the build): the library's pixel number is the reader's index, turned as B1 turns it.
    # Made-up events at one pixel, x 100 and y 40, far from the middle of both axes, numbered as a file of the new
    # format numbers them (x * 304 + y)
    from lr_reduction import binary_processing

    from quicknxs.qreduce import LRDataset, MRDataset

    x, y, count = 100, 40, 500
    ids = np.full(count, x * bands.RESOLVED + y, dtype=int)
    tofs = np.linspace(12500.0, 22500.0, count)
    _tof, y_tof, _errors = binary_processing.get_y_tof(np.arange(0, 31000, 50), ids, tofs, [50, 200], np.array([1.0]),
                                                       bands.RESOLVED, bands.ACROSS)
    rows = np.flipud(y_tof)  # the library's rows turned over and numbered as its reduction numbers them
    numbers = np.linspace(bands.RESOLVED - 1, 0, bands.RESOLVED)
    assert sorted(int(v) for v in numbers[rows.sum(axis=1) > 0]) == [y]
    assert rows[(numbers >= 38) & (numbers <= 42)].sum() == pytest.approx(count)
    assert rows[(numbers >= 261) & (numbers <= 265)].sum() == 0  # the band mirrored about the middle
    binned = MRDataset.bin_events(ids, tofs, np.linspace(11500.0, 23500.0, 13), (bands.ACROSS, bands.RESOLVED))
    assert np.flatnonzero(binned.sum(axis=(0, 2))).tolist() == [y]
    assert np.flatnonzero(binned.sum(axis=(1, 2))).tolist() == [x]
    dataset = LRDataset()
    dataset.data = binned.astype(float)
    dataset.xydata, dataset.xtofdata = binned.sum(axis=2).transpose(), binned.sum(axis=1)
    turned = LRDataset._turned(dataset)
    assert np.flatnonzero(turned.data.sum(axis=(1, 2))).tolist() == [y]  # the first axis: the library's number
    lines = inspect.getsource(NR_Reduction._load_and_extract_lambda)
    assert "RB = np.flipud(nRB)" in lines
    assert "ypix = np.linspace(self.settings['num_y_pixels'] - 1, 0, self.settings['num_y_pixels'])" in lines
