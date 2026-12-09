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
