"""A LIQREF angle that fails is left out, named with its reason, and the other angles reduce; a setting the library
does not know is not given to it; no dialog (K12): a background that is not given to the library, the reduction of what
reduces, the cause of a failure under normalization and the sentences (B1 to B4, quicknxs/liqref/failures.py); what
the library does not know (B5); the model and the window (B6, B7); the gate's leg (B8). What reduces is stood in; K8's
window fixture and stand-ins are imported from K8's test module, not copied. No number here is of four digits or more.
"""
import copy

import pytest

from tests.liqref_settings_panel_test import Reducer, window  # noqa: F401 -- K8's window fixture, imported

RUNS = [7, 8, 9]
_MISSING = object()


def _f(**changed):
    """The plan's made-up sequence F; ``changed`` names settings to replace (``_MISSING``: to take out)."""
    settings = {"DBname": ["a.txt", "b.txt", "c.txt"], "useCalcTheta": False, "Normalize": False, "Qnorm": 0.012,
                "AutoScale": False, "dqbin": 0.024, "qmin": 0.002, "qmax": 0.4, "DetResFn": "gaussian",
                "DetSigma": 0.7, "tof_bin": 40, "RB_Ymin": [40, 41, 42], "RB_Ymax": [46, 47, 48], "useBS": [1, 1, 1],
                "BkgROI": [[20, 30, 55, 65], [21, 31, 56, 66], [22, 32, 57, 67]]}
    for name, value in changed.items():
        if value is _MISSING:
            settings.pop(name, None)
        else:
            settings[name] = value
    return settings


def _background(first=None, second=None, third=None, **changed):
    """F with the given backgrounds at positions 1, 2 and 3 (None: as F holds it)."""
    settings = _f(**changed)
    for index, entry in enumerate((first, second, third)):
        if entry is not None:
            settings["BkgROI"][index] = entry
    return settings


def _recipe(settings=None, runs=None):
    from quicknxs.liqref.adapter import Recipe

    return Recipe(runs=list(RUNS if runs is None else runs), settings=_f() if settings is None else settings,
                  experiment="made-up", raw_directory="/made/up/raw", direct_beam_directory="/made/up/beams")


class Library(Reducer):
    """The plan's stand-in reduction, on K8's (its factors kept): for each run that is not None, an angle at its
    position ``p`` with Q ``[0.01p, 0.012p]`` and R ``[1/p, 0.5/p]``; it counts its calls and keeps each recipe it is
    given. ``fail``: the runs it refuses while the recipe holds them, in the recipe's order. ``first``: position 1's R,
    on Q ``[0.01, 0.012, 0.02]`` cut to its length. ``negative``: K2's error of the library's last figure while
    ``Normalize`` is True. ``every``: every call fails, numbered. ``raises``: that object raised. Before anything
    else it refuses, as K2's adapter does, a recipe whose settings hold ``RBnum`` that is not a list or a tuple equal to
    its runs (the amendment, A-155)."""

    def __init__(self, fail=(), first=None, negative=False, every=False, raises=None):
        Reducer.__init__(self)
        self.fail, self.r_first, self.negative, self.every, self.raising = tuple(fail), first, negative, every, raises
        self.recipes = []

    def __call__(self, recipe):
        import numpy as np

        from quicknxs.liqref.adapter import Angle, Curve, LiqrefError, Result

        self.calls += 1
        self.given = copy.deepcopy(recipe)
        self.recipes.append(copy.deepcopy(recipe))
        held = recipe.settings.get("RBnum", _MISSING)
        if held is not _MISSING and not (isinstance(held, (list, tuple)) and list(held) == list(recipe.runs)):
            raise LiqrefError(RBNUM)
        if self.raising is not None:
            raise self.raising
        if self.every:
            raise LiqrefError("made up: the library refused, call %d" % self.calls)
        for run in recipe.runs:
            if run is not None and run in self.fail:
                raise LiqrefError("ValueError: made up: the library refused run %d" % run, run=run)
        if self.negative and recipe.settings.get("Normalize") is True:
            raise LiqrefError("ValueError: 'yerr' must not contain negative values")
        angles = []
        for position, run in enumerate(recipe.runs, 1):
            if run is None:
                continue
            if position == 1 and self.r_first is not None:
                R = np.array(self.r_first, dtype=float)
                Q = np.array([0.01, 0.012, 0.02][:len(R)])
            else:
                Q, R = np.array([0.01, 0.012]) * position, np.array([1.0, 0.5]) / position
            angles.append(Angle(position, run, Q, R, np.full(len(R), 0.1), np.full(len(R), 0.001)))
        return Result(tuple(angles), Curve(np.array([0.01]), np.array([1.0]), np.array([0.1]), np.array([0.001])),
                      {"ScaleFactor": list(self.factors)}, "made-up", "1" * 40, "")


RBNUM = "the recipe's settings give RBnum another value than the adapter sets (it is the recipe's own runs)"


def _refused(run):
    return "ValueError: made up: the library refused run %d" % run


def _band(low, high, peak):
    return ("its background is one band, %s to %s, that does not reach beyond the peak (%s to %s) on both sides: the "
            "library would take pixels of the peak as background" % (low, high, peak[0], peak[1]))


def _zeros(count):
    return "its background holds %d zero%s, and the library takes a background with no zero or with two" % (
        count, "" if count == 1 else "s")


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(60)
def test_a_background_that_is_not_given_to_the_library():
    """T1 (B1): each row of B1's table; the settings equal a copy kept before."""
    from quicknxs.liqref.failures import background_refusal

    def given(entry, position=1, **changed):
        settings = _f(**changed)
        if entry is not _MISSING:
            settings["BkgROI"][position - 1] = entry
        kept = copy.deepcopy(settings)
        found = background_refusal(settings, position)
        assert settings == kept and repr(settings) == repr(kept), "the settings given are changed"
        return found

    for entry in ([20, 30, 55, 65], [20, 65, 0, 0], [0, 0, 20, 65], [39, 47, 0, 0]):
        assert given(entry) is None, entry
    assert given([20, 30, 0, 0]) == _band(20, 30, (40, 46))
    for entry, band in (([55, 65, 0, 0], "55 to 65"), ([40, 65, 0, 0], "40 to 65"), ([20, 46, 0, 0], "20 to 46"),
                        ([42, 44, 0, 0], "42 to 44"), ([20.0, 30.5, 0, 0], "20.0 to 30.5")):
        assert given(entry) == _band(*band.split(" to "), (40, 46)), entry
    assert given([0, 30, 55, 65]) == _zeros(1)
    assert given([0, 0, 0, 65]) == _zeros(3) and given([0, 0, 0, 0]) == _zeros(4)
    assert _zeros(1) == "its background holds 1 zero, and the library takes a background with no zero or with two"
    for entry in ([20, 30, 55], "x", [20, 30, 0, True]):
        assert given(entry) is None, entry
    assert given([20, 30, 0, 0], useBS=[0, 1, 1]) is None
    assert given([20, 30, 0, 0], RB_Ymin=["x", 41, 42]) is None
    settings = _f(BkgROI=[])
    assert background_refusal(settings, 1) is None and settings == _f(BkgROI=[])
    assert given([20, 30, 0, 0], useBS=_MISSING) == _band(20, 30, (40, 46))
    assert given([22, 32, 0, 0], position=3) == _band(22, 32, (42, 48))
    assert given([20, 30, 0, 0], RB_Ymin=[46, 41, 42]) is None  # the peak's first not below its second


# ------------------------------------------------------------------------------------------------ T2
def _outcome(library, settings=None, runs=None, unknown=(), limit=None):
    from quicknxs.liqref.failures import reduce_what_reduces

    recipe = _recipe(settings, runs)
    kept = copy.deepcopy(recipe)
    outcome = reduce_what_reduces(library, recipe, unknown, limit)
    assert recipe == kept, "the recipe given is changed"
    return outcome


def _calls(library):
    return [list(recipe.runs) for recipe in library.recipes]


def _positions(outcome):
    return [angle.position for angle in outcome.result.angles] if outcome.result is not None else None


@pytest.mark.timeout(60)
def test_the_reduction_of_what_reduces():
    """T2 (B2): each row of B2's table: the calls' count, what each call was given, the outcome; the recipe given equal
    to a copy kept before."""
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.failures import Left, Outcome

    library = Library()
    outcome = _outcome(library)
    assert _calls(library) == [RUNS] and library.recipes[0].settings == _f()
    assert isinstance(outcome, Outcome) and _positions(outcome) == [1, 2, 3]
    assert (outcome.error, outcome.left, outcome.dropped, outcome.cause) == (None, (), (), None)

    library = Library(fail=(8,))
    outcome = _outcome(library)
    assert _calls(library) == [RUNS, [7, None, 9]] and all(recipe.settings == _f() for recipe in library.recipes)
    assert _positions(outcome) == [1, 3] and outcome.error is None
    assert outcome.left == (Left(2, 8, _refused(8)),)
    assert outcome.left[0].reason == "ValueError: made up: the library refused run 8"

    library = Library(fail=(7, 9))
    outcome = _outcome(library)
    assert _calls(library) == [RUNS, [None, 8, 9], [None, 8, None]]
    assert _positions(outcome) == [2] and [left.position for left in outcome.left] == [1, 3]

    library = Library(fail=(7, 8, 9))
    outcome = _outcome(library)
    assert library.calls == 3 and outcome.result is None and isinstance(outcome.error, LiqrefError)
    assert outcome.error.run == 9 and [left.position for left in outcome.left] == [1, 2]

    library = Library(fail=(7,))
    outcome = _outcome(library, runs=[7])
    assert library.calls == 1 and outcome.result is None and outcome.error.run == 7 and outcome.left == ()

    for error in (LiqrefError("made up: the library refused"), RuntimeError("made up: another failure"),
                  LiqrefError("made up", run=5)):
        library = Library(raises=error)
        outcome = _outcome(library)
        assert library.calls == 1 and outcome.error is error and outcome.left == () and outcome.result is None

    library = Library(fail=(7,))
    outcome = _outcome(library, runs=[7, 8, 7])
    assert library.calls == 1 and outcome.error.run == 7 and outcome.left == ()

    library = Library(fail=(9,))
    outcome = _outcome(library, runs=[7, None, 9])
    assert library.calls == 2 and _positions(outcome) == [1] and [left.position for left in outcome.left] == [3]

    library = Library(raises=KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        _outcome(library)
    assert library.calls == 1

    library = Library()
    settings = _f(made_up_setting=1, another=[2])
    outcome = _outcome(library, settings, unknown=("made_up_setting", "another", "not_held"))
    assert library.calls == 1 and library.recipes[0].settings == _f()
    assert outcome.dropped == ("made_up_setting", "another") and settings["made_up_setting"] == 1
    assert settings["another"] == [2]

    library = Library()
    outcome = _outcome(library, _background(second=[21, 31, 0, 0]))
    assert _calls(library) == [[7, None, 9]] and library.recipes[0].settings["BkgROI"][1] == [21, 31, 0, 0]
    assert _positions(outcome) == [1, 3] and outcome.left == (Left(2, 8, _band(21, 31, (41, 47))),)

    library = Library()
    outcome = _outcome(library, _background([20, 30, 0, 0], [21, 31, 0, 0], [0, 32, 57, 67]))
    assert library.calls == 0 and outcome.result is None and isinstance(outcome.error, LiqrefError)
    assert str(outcome.error) == "no angle is left to reduce" and outcome.error.run is None
    assert [left.position for left in outcome.left] == [1, 2, 3]

    library = Library(fail=(7,))
    outcome = _outcome(library, _background(third=[22, 32, 0, 0]))
    assert _calls(library) == [[7, 8, None], [None, 8, None]] and _positions(outcome) == [2]
    assert [left.position for left in outcome.left] == [1, 3]

    library = Library(fail=(8,))
    settings = _f(RBnum=[7, 8, 9])
    outcome = _outcome(library, settings)
    assert library.calls == 2 and library.recipes[1].runs == [7, None, 9]
    assert library.recipes[1].settings["RBnum"] == [7, None, 9] and _positions(outcome) == [1, 3]
    assert [left.position for left in outcome.left] == [2] and settings["RBnum"] == [7, 8, 9]

    library = Library(fail=(8,))
    outcome = _outcome(library, _f(RBnum=(7, 8, 9)))
    assert library.calls == 2 and library.recipes[1].settings["RBnum"] == [7, None, 9]
    assert type(library.recipes[1].settings["RBnum"]) is list and _positions(outcome) == [1, 3]

    library = Library()
    outcome = _outcome(library, _background(second=[21, 31, 0, 0], RBnum=[7, 8, 9]))
    assert library.calls == 1 and library.recipes[0].runs == [7, None, 9]
    assert library.recipes[0].settings["RBnum"] == [7, None, 9] and _positions(outcome) == [1, 3]
    assert [left.position for left in outcome.left] == [2]

    library = Library(fail=(8,))
    outcome = _outcome(library, _f(RBnum=[7]))
    assert library.calls == 1 and outcome.result is None and str(outcome.error) == RBNUM
    assert outcome.error.run is None and outcome.left == () and library.recipes[0].settings["RBnum"] == [7]

    library = Library(fail=(9,))
    outcome = _outcome(library, _background([20, 30, 0, 0], made_up_setting=1), unknown=("made_up_setting",))
    assert _calls(library) == [[None, 8, 9], [None, 8, None]] and _positions(outcome) == [2]
    assert [left.position for left in outcome.left] == [1, 3] and outcome.dropped == ("made_up_setting",)
    assert all("made_up_setting" not in recipe.settings for recipe in library.recipes)


# ------------------------------------------------------------------------------------------------ T3
@pytest.mark.timeout(60)
def test_the_cause_of_a_failure_under_normalization():
    """T3 (B3): each row of B3's table."""
    from quicknxs.liqref.adapter import LiqrefError

    def asked(library, limit=0.012, normalize=True, runs=None):
        return _outcome(library, _f(Normalize=normalize), runs, limit=limit)

    library = Library(negative=True, first=[-2.0, -1.0, 4.0])
    outcome = asked(library)
    assert library.calls == 2 and [recipe.settings["Normalize"] for recipe in library.recipes] == [True, False]
    assert outcome.cause == (0.012, -1.5) and outcome.result is None
    assert str(outcome.error) == "ValueError: 'yerr' must not contain negative values"
    library = Library(negative=True, first=[-1.0, 1.0, 4.0])
    assert asked(library).cause == (0.012, 0.0) and library.calls == 2
    library = Library(negative=True, first=[2.0, 1.0, 4.0])
    assert asked(library).cause is None and library.calls == 2
    library = Library(negative=True, first=[-2.0, -1.0, 4.0])
    assert asked(library, limit=0.005).cause is None and library.calls == 2
    library = Library(every=True)
    outcome = asked(library)
    assert library.calls == 2 and outcome.cause is None and str(outcome.error) == "made up: the library refused, call 1"
    for normalize in (1, False):
        library = Library(raises=LiqrefError("made up: the library refused"))
        assert asked(library, normalize=normalize).cause is None and library.calls == 1, normalize
    library = Library(negative=True, first=[-2.0, -1.0])
    assert asked(library, limit=None).cause is None and library.calls == 1
    library = Library(fail=(7, 8, 9))
    assert asked(library).cause is None and library.calls == 3
    library = Library(fail=(7,))  # a run's failure with position 1 held: not asked again (B3; shows M3d)
    outcome = asked(library, runs=[7])
    assert library.calls == 1 and outcome.cause is None and outcome.error.run == 7
    library = Library(negative=True, fail=(7,))
    outcome = asked(library)
    assert _calls(library) == [RUNS, [None, 8, 9]] and outcome.cause is None and outcome.result is None
    assert [left.position for left in outcome.left] == [1]


# ------------------------------------------------------------------------------------------------ T4
@pytest.mark.timeout(60)
def test_the_sentences():
    """T4 (B4): each row of B4's table, the whole text; and a cause of (0.012, -1.4999999) says ``is -1.5,``."""
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.failures import Outcome, said_dropped, said_failed, said_left_out, said_reduced

    assert said_dropped(("a",)) == "the setting a is not a setting of this library and was not given to it"
    assert said_dropped(("a", "b")) == "the settings a and b are not settings of this library and were not given to it"
    assert said_dropped(("a", "b", "c")) == \
        "the settings a, b and c are not settings of this library and were not given to it"
    assert said_dropped(()) is None
    left_8 = "left out of the reduction: position 2 (run 8): " + _refused(8)
    outcome = _outcome(Library(fail=(8,)))
    assert said_left_out(outcome, 2, 3) == "run 8 (position 2 of 3) is left out of the reduction: " + _refused(8)
    assert said_reduced(outcome, _f()) == left_8
    assert said_reduced(outcome, _f(AutoScale=True)) == left_8 + "; scaling between angles skips what is left out"
    assert said_reduced(outcome, _f(Normalize=True)) == left_8
    outcome = _outcome(Library(fail=(9,)))
    assert said_reduced(outcome, _f(AutoScale=True)) == "left out of the reduction: position 3 (run 9): " + _refused(9)
    outcome = _outcome(Library(fail=(7,)))
    assert said_reduced(outcome, _f(AutoScale=True, Normalize=True)) == (
        "left out of the reduction: position 1 (run 7): " + _refused(7) + "; scaling between angles skips what is "
        "left out; nothing is normalized, as normalization acts on position 1")
    assert said_reduced(outcome, _f(AutoScale=1, Normalize=1)) == "left out of the reduction: position 1 (run 7): " + \
        _refused(7)
    outcome = _outcome(Library(), _f(made_up_setting=1), unknown=("made_up_setting",))
    assert said_reduced(outcome, _f(made_up_setting=1)) == \
        "the setting made_up_setting is not a setting of this library and was not given to it"
    assert said_reduced(_outcome(Library()), _f()) is None
    settings = _background([20, 30, 0, 0], made_up_setting=1)
    outcome = _outcome(Library(fail=(9,)), settings, unknown=("made_up_setting",))
    assert said_reduced(outcome, settings) == (
        "left out of the reduction: position 1 (run 7): " + _band(20, 30, (40, 46)) + "; position 3 (run 9): " +
        _refused(9) + "; the setting made_up_setting is not a setting of this library and was not given to it")
    assert said_left_out(outcome, 1, 3) == (
        "run 7 (position 1 of 3) is left out of the reduction: " + _band(20, 30, (40, 46)) + "; the setting "
        "made_up_setting is not a setting of this library and was not given to it")
    assert said_failed(_outcome(Library(raises=LiqrefError("made up: the library refused")))) == \
        "the reduction of the sequence failed: LiqrefError: made up: the library refused"
    assert said_failed(_outcome(Library(raises=RuntimeError("made up: another failure")))) == \
        "the reduction of the sequence failed: RuntimeError: made up: another failure"
    assert said_failed(_outcome(Library(fail=(7, 8, 9)))) == (
        "the reduction of the sequence failed: LiqrefError: run 9: " + _refused(9) + "; left out before it: position 1 "
        "(run 7): " + _refused(7) + "; position 2 (run 8): " + _refused(8))
    text = said_failed(_outcome(Library(), _background([20, 30, 0, 0], [21, 31, 0, 0], [0, 32, 57, 67])))
    assert text.startswith("the reduction of the sequence failed: LiqrefError: no angle is left to reduce; left out "
                           "before it: position 1 (run 7): its background is one band, 20 to 30,"), text
    assert text.endswith("position 3 (run 9): its background holds 1 zero, and the library takes a background with no "
                         "zero or with two"), text
    outcome = _outcome(Library(negative=True, first=[-2.0, -1.0, 4.0]), _f(Normalize=True), limit=0.012)
    assert said_failed(outcome) == (
        "the reduction of the sequence failed: with normalization on, the mean of the first angle at and below the "
        "normalization limit 0.012 is -1.5, not above 0, and normalization divides by it (the library's message: "
        "LiqrefError: ValueError: 'yerr' must not contain negative values)")
    near = Outcome(None, outcome.error, (), (), (0.012, -1.4999999))
    assert "limit 0.012 is -1.5, not above 0," in said_failed(near), said_failed(near)
    outcome = _outcome(Library())
    assert said_reduced(outcome, _f(), (0.012, 0.02)) == (
        "with normalization on, the first angle's curve is not a number: the normalization limit is 0.012 and the "
        "angle's lowest Q is 0.02 (normalization divides by the mean of the points at and below the limit)")
    assert said_reduced(outcome, _f(), (None, 0.0123456)) == (
        "with normalization on, the first angle's curve is not a number: the normalization limit is not a number above "
        "0 and the angle's lowest Q is 0.01235 (normalization divides by the mean of the points at and below the "
        "limit)")


# ------------------------------------------------------------------------------------------------ T5
import os  # noqa: E402 -- the parts of the file that start an interpreter or a window
import subprocess  # noqa: E402
import sys  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _new_interpreter(code, home):
    """``code`` run in a new interpreter from the repository's root, ``home`` its HOME; what it prints."""
    env = dict(os.environ, HOME=str(home), QT_QPA_PLATFORM="offscreen")
    done = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r)\n%s" % (REPO, code)], cwd=REPO,
                          env=env, capture_output=True, text=True, timeout=240)
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout.strip().splitlines()[-1]


@pytest.mark.timeout(300)
def test_what_the_library_does_not_know(tmp_path):
    """T5 (B5): B5's values; in a new interpreter, after the call, the class that reduces is not loaded; the adapter
    refuses the same name."""
    from quicknxs.liqref.adapter import LiqrefError, reduce_recipe, unknown_settings

    assert unknown_settings(_f()) == ()
    assert unknown_settings(_f(made_up_setting=1)) == ("made_up_setting",)
    assert unknown_settings({"b_made_up": 1, "Qnorm": 0.01, "a_made_up": 2}) == ("b_made_up", "a_made_up")
    for settings in ({"Spath": "x"}, {"RBnum": [1]}, None, {}):
        assert unknown_settings(settings) == (), settings
    assert _new_interpreter(
        "from quicknxs.liqref.adapter import unknown_settings\n"
        "assert unknown_settings({'made_up_setting': 1}) == ('made_up_setting',)\n"
        "print(sorted(name for name in sys.modules if name.startswith('lr_reduction')))", tmp_path) == \
        "['lr_reduction', 'lr_reduction.nr_reduction_config']"
    with pytest.raises(LiqrefError) as refused:
        reduce_recipe(_recipe(_f(made_up_setting=1)))
    assert str(refused.value) == "made_up_setting is not a setting of the library's configuration"


# ------------------------------------------------------------------------------------------------ T6
def _model(settings=None, reduce=None, runs=None):
    from tests.liqref_settings_panel_test import _model as k8_model

    return k8_model(_f() if settings is None else settings, reduce or Library(), runs)


NOT_A_NUMBER = ("with normalization on, the first angle's curve is not a number: the normalization limit is %s and the "
                "angle's lowest Q is 0.01 (normalization divides by the mean of the points at and below the limit)")


@pytest.mark.timeout(60)
def test_the_model(monkeypatch):
    """T6 (B6): each row of B6's first table."""
    import numpy as np

    from quicknxs.liqref import adapter
    from quicknxs.liqref.failures import Left
    from quicknxs.liqref.model import Model

    model = _model(reduce=Library(fail=(8,)))
    curve = model.curve(7)
    assert len(curve.Q) == 2 and curve.said == "left out of the reduction: position 2 (run 8): " + _refused(8)
    assert model.reductions == 2
    curve = model.curve(8)
    assert len(curve.Q) == 0 and curve.said == "run 8 (position 2 of 3) is left out of the reduction: " + _refused(8)
    assert model.reductions == 2
    assert model.left_out() == (Left(2, 8, _refused(8)),) and model.dropped() == ()
    assert [curve.options["number"] for curve in model.curves()] == ["7", "9"] and model.recipe.runs == RUNS
    model.forget()
    assert model.left_out() == ()
    model.curve(7)
    assert model.reductions == 4
    model.set_sequence_setting("qbin", 0.016)
    assert model.pending and model.left_out() == ()
    assert (Model().left_out(), Model().dropped()) == ((), ())

    model = _model(reduce=Library(fail=(7, 8, 9)))
    every = ("the reduction of the sequence failed: LiqrefError: run 9: " + _refused(9) + "; left out before it: "
             "position 1 (run 7): " + _refused(7) + "; position 2 (run 8): " + _refused(8))
    assert [model.curve(run).said for run in RUNS] == [every] * 3
    assert model.reductions == 3 and model.curves() == []

    library = Library()
    model = _model(_f(made_up_setting=1), library)
    curve = model.curve(8)
    assert len(curve.Q) == 2 and curve.said == \
        "the setting made_up_setting is not a setting of this library and was not given to it"
    assert model.dropped() == ("made_up_setting",) and "made_up_setting" not in library.given.settings
    assert model.recipe.settings["made_up_setting"] == 1 and model.reductions == 1

    model = _model(_f(Normalize=True), Library(negative=True, first=[-2.0, -1.0, 4.0]))
    assert model.curve(7).said == (
        "the reduction of the sequence failed: with normalization on, the mean of the first angle at and below the "
        "normalization limit 0.012 is -1.5, not above 0, and normalization divides by it (the library's message: "
        "LiqrefError: ValueError: 'yerr' must not contain negative values)")
    assert model.reductions == 2

    model = _model(_f(Normalize=True), Library(first=[np.nan, np.nan]))
    assert model.curve(7).said == NOT_A_NUMBER % "0.012" and model.curve(8).said is None
    model = _model(_f(Normalize=True, Qnorm=0), Library(first=[np.nan, np.nan]))
    assert model.curve(7).said == NOT_A_NUMBER % "not a number above 0"

    def not_there(settings):
        raise RuntimeError("made up: the library is not there")

    monkeypatch.setattr(adapter, "unknown_settings", not_there)
    model = _model()
    assert model.curve(7).said == \
        "the reduction of the sequence failed: RuntimeError: made up: the library is not there"
    assert model.reductions == 0
    monkeypatch.undo()

    model = _model(reduce=Library(raises=KeyboardInterrupt()))
    for _ in range(2):
        with pytest.raises(KeyboardInterrupt):
            model.curve(7)
    assert model.reductions == 2 and model.pending and model.left_out() == ()


# ------------------------------------------------------------------------------------------------ T7
@pytest.mark.timeout(300)
def test_the_window_and_the_panels_lists(window, tmp_path):  # noqa: F811 -- K8's fixture, by its name
    """T7 (B6, B7): each row of B6's window table (K8's fixture, P, the stand-in told to fail run 8; nothing of
    main_gui.py changed); B7's values; in a new interpreter, the window made as the tests make it: no module of the
    library loaded."""
    from quicknxs.liqref import settings
    from quicknxs.liqref.settings_panel import SettingsPanel
    from tests.liqref_settings_panel_test import _active, _lr, _new, _p, _type

    gui, panel = window.gui, window.gui.liqrefSettings
    first = "left out of the reduction: position 2 (run 8): " + _refused(8) + "; scaling between angles skips what " \
        "is left out"
    library = Library(fail=(8,))
    _new(window, looked=7, reduce=library)
    gui.calc_refl()
    gui.plot_refl()
    assert len(gui.refl.Q) == 2 and window.said.count(first) == 1, window.said
    assert library.calls == 2 and panel.factors.text() == "1, 0.5, 0.25" and window.asked == []
    del window.said[:]
    _active(gui, _lr(8))
    gui.calc_refl()
    gui.plot_refl()
    assert len(gui.refl.Q) == 0 and window.asked == []
    assert window.said.count("run 8 (position 2 of 3) is left out of the reduction: " + _refused(8)) == 1, window.said
    _active(gui, _lr(7))
    del window.said[:]
    del window.drawings[:]
    _type(panel.qbin, "0.016")
    gui.plot_refl()
    change = "LIQREF sequence of 3 angles: Q bin 0.024 -> 0.016."
    assert window.said == [change, change, first], window.said
    assert window.drawings == ["initiateReflectivityPlot"] and window.asked == []
    library = Library()
    _new(window, dict(_p(), made_up_setting=1), looked=8, reduce=library)
    gui.calc_refl()
    gui.plot_refl()
    assert window.said.count("the setting made_up_setting is not a setting of this library and was not given to "
                             "it") == 1, window.said
    assert library.calls == 1 and "made_up_setting" not in library.given.settings
    assert gui.liqref.recipe.settings["made_up_setting"] == 1 and window.asked == []

    made = SettingsPanel()
    assert (made.angles.count(), made.resolution.count()) == (0, 0)
    read = settings.read(RUNS, _p())

    def entries(widget):
        return [widget.itemText(index) for index in range(widget.count())]

    made.fill(read, None, 3)
    assert entries(made.angles) == ["off", "detector_angle", "sample_angle"]
    assert entries(made.resolution) == ["rectangular", "gaussian"]
    made.fill(read, None, 3)
    made.fill(None, None, 0)
    assert (made.angles.count(), made.resolution.count()) == (3, 2)
    assert (made.angles.currentIndex(), made.resolution.currentIndex()) == (-1, -1)
    made.deleteLater()
    assert _new_interpreter(
        "import pytest\n"
        "from tests.liqref_settings_panel_test import _make_window\n"
        "app, gui, asked = _make_window(pytest.MonkeyPatch())\n"
        "print(sorted(name for name in sys.modules if name == 'lr_reduction' or name.startswith('lr_reduction.')))\n"
        "import os\n"
        "sys.stdout.flush()\n"
        "os._exit(0)", tmp_path) == "[]"


# ------------------------------------------------------------------------------------------------ T8
@pytest.mark.timeout(300)
def test_the_leg(window, tmp_path, monkeypatch):  # noqa: F811 -- K8's fixture, by its name
    """T8 (B8): the leg is found, named and ordered (38: after 37, before 40); the walk of one row
    (``failures_truth.walk``) with a made-up recipe of three runs, its settings holding RBnum as the harness's do, the
    window's reduction and the leg's own call stood in (the stand-in fails run 1, as the library fails a run without a
    file): it holds; with a reduction for the window that fails the run of the position after k instead: step 1 fails,
    naming the row and the step; with failures.background_refusal stood in to give None: step 2 fails; with
    adapter.unknown_settings stood in to give (): step 3 fails; with a model that takes the setting out of its recipe
    when it reduces: step 3 fails; a made-up recipe of one run: it holds."""
    import re

    import numpy as np

    from gate import failures_truth, runner
    from quicknxs import results
    from quicknxs.liqref import adapter, failures
    from tests.liqref_settings_panel_test import _active, _lr

    legs = {leg.NAME: leg for leg in runner.discover()}
    assert not any(isinstance(leg, runner.LoadFailure) for leg in legs.values())
    assert legs["ground-truth-window-failures"].ORDER == 38
    assert (legs["ground-truth-window-settings"].ORDER, legs["reference-leak"].ORDER) == (37, 40)
    gui = window.gui
    paths = {"/made/up/REF_L_%d.nxs.h5" % run: run for run in RUNS}
    monkeypatch.setattr(gui, "fileOpen", lambda path, do_plot=True: _active(gui, _lr(paths[path])))
    scratches = iter(range(1, 100))

    def walk(runs=RUNS, window_reduce=None):
        settings = _f(RBnum=list(runs))
        reference = Library()(_recipe(copy.deepcopy(settings), runs))

        def compare(position, path):
            angle = next(angle for angle in reference.angles if angle.position == position)
            return np.allclose(np.loadtxt(path, ndmin=2)[:, 1], angle.R)

        gui.liqref = _model(settings, window_reduce or Library(fail=(1,)), runs)
        results.use(gui.liqref)
        gui.trigger = lambda action, *args: None  # the leg's recorder: no drawing made
        scratch = tmp_path / ("walk-%d" % next(scratches))
        os.makedirs(str(scratch))
        return failures_truth.walk(gui, 7, gui.liqref.recipe, list(enumerate(runs, 1)),
                                   lambda run: "/made/up/REF_L_%d.nxs.h5" % run, Library(fail=(1,)), compare,
                                   str(scratch))

    assert walk() == []
    assert gui.liqref.reductions == 4  # step 1 twice, steps 2 and 3 once each
    problems = walk(window_reduce=Library(fail=(9,)))
    assert any(problem.startswith("manifest row 7, step 1, ") for problem in problems), problems
    every = list(problems)
    with monkeypatch.context() as patched:
        patched.setattr(failures, "background_refusal", lambda settings, position: None)
        problems = walk()
    assert any(problem.startswith("manifest row 7, step 2, ") for problem in problems), problems
    every += problems
    with monkeypatch.context() as patched:
        patched.setattr(adapter, "unknown_settings", lambda settings: ())
        problems = walk()
    assert any(problem.startswith("manifest row 7, step 3, ") for problem in problems), problems
    every += problems
    from quicknxs.liqref.model import Model

    with monkeypatch.context() as patched:  # a model whose dropped() says nothing, its sentence still said (M8c)
        patched.setattr(Model, "dropped", lambda self: ())
        problems = walk()
    assert problems and all(problem.startswith("manifest row 7, step 3, ") for problem in problems), problems
    every += problems
    library = Library(fail=(1,))

    def takes_it_out(recipe):
        gui.liqref._recipe.settings.pop("made_up_setting", None)  # a model that takes the setting out as it reduces
        return library(recipe)

    problems = walk(window_reduce=takes_it_out)
    assert any(problem.startswith("manifest row 7, step 3, the recipe") for problem in problems), problems
    every += problems
    assert walk(runs=[7]) == []
    assert gui.liqref.reductions == 2  # step 1 once, step 2 not at all, step 3 once
    for detail in every:
        assert detail.startswith("manifest row 7, step ") and not re.search(r"\d{4,}", detail), detail
