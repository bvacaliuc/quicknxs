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
    sentence = ("normalization found no point at or below the normalization limit: the first angle's curve is not a "
                "number")
    nan = _model(_but(Normalize=True), Reducer(first=[np.nan, np.nan]))
    assert nan.curve(7).said == sentence and nan.curve(8).said is None
    for first in ([np.nan, 1.0], []):
        assert _model(_but(Normalize=True), Reducer(first=first)).curve(7).said is None, first
    for given in (_p(), _but(Normalize=1)):
        assert _model(given, Reducer(first=[np.nan, np.nan])).curve(7).said is None
