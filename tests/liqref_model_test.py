"""The model that holds a LIQREF sequence (quicknxs/liqref/model.py; K20, B2, B3): the pins that need no facility. What
reduces is a stand-in that counts its calls and gives a made-up `Result`. Every number and every name here is made up
and was checked against the exported reference before use.
"""
import copy
import os
import subprocess
import sys

import numpy as np
import pytest

RUNS = [86511, 86512, 86513]
EXPERIMENT = "IPTS-97591"


def _result(runs=RUNS):
    from quicknxs.liqref.adapter import Angle, Curve, Result

    angles = tuple(Angle(position, run, np.array([0.01, 0.02]) * position, np.array([1.0, 0.5]) / position,
                         np.array([0.1, 0.05]), np.array([0.001, 0.002]))
                   for position, run in enumerate(runs, 1) if run is not None)
    combined = Curve(np.array([0.01]), np.array([1.0]), np.array([0.1]), np.array([0.001]))
    return Result(angles, combined, {}, "0.0.0-made-up", "1" * 40, "")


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

    base = {"ScaleFactor": [1.0, 1.0, 1.0], "DBname": ["DB_made_up_%d.txt" % (i + 1) for i in range(len(runs))]}
    base.update(settings)
    return Recipe(runs=list(runs), settings=base, experiment=EXPERIMENT, raw_directory="/made/up/raw",
                  direct_beam_directory="/made/up/beams")


@pytest.fixture
def model():
    from quicknxs.liqref import model

    return model


CLEAN_IMPORT = r"""
import sys
import %s
banned = sorted(m for m in sys.modules if m.split(".")[0] in ("PyQt5", "PyQt6", "PySide2", "PySide6", "qtpy")
                or (%s and (m.split(".")[0] == "lr_reduction" or m == "matplotlib.pyplot")))
print("banned", banned)
"""


@pytest.mark.timeout(120)
def test_imports_are_clean():
    """T0: importing quicknxs.results and quicknxs.liqref.model, each in a fresh interpreter, imports no Qt; the
    second imports neither the library nor pyplot."""
    for module, strict in (("quicknxs.results", "False"), ("quicknxs.liqref.model", "True")):
        done = subprocess.run([sys.executable, "-c", CLEAN_IMPORT % (module, strict)], capture_output=True,
                              text=True, timeout=100, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        assert done.returncode == 0 and done.stdout.strip() == "banned []", (module, done.stdout, done.stderr[-800:])


@pytest.mark.timeout(60)
def test_the_model_keeps_a_result_until_the_recipe_changes(model, tmp_path):
    """T2 (B2): one reduction for three curves and two results; the same recipe again; a setting changed; a setting
    changed in its type alone; the caller's objects changed; a failed reduction kept until forget(); no recipe; a run
    the sequence does not hold; a run that is a list; a position without a run; a run twice; open, and open
    refused."""
    from quicknxs.liqref.adapter import LiqrefError

    reducer = Reducer()
    held = model.Model(reduce=reducer)
    given = _recipe()
    held.set_recipe(given)
    second = held.curve(RUNS[1])
    assert list(second.Q) == [0.02, 0.04] and list(second.R) == [0.5, 0.25] and second.said is None
    held.curve(RUNS[0]), held.curve(RUNS[2]), held.result(), held.result()
    assert held.reductions == 1 and reducer.calls == 1
    held.set_recipe(copy.deepcopy(given))
    held.curve(RUNS[0])
    assert held.reductions == 1
    held.set_recipe(_recipe(ScaleFactor=[1.0, 2.0, 1.0]))
    held.curve(RUNS[0])
    assert held.reductions == 2
    held.set_recipe(_recipe(ScaleFactor=[1.0, 2, 1.0]))  # the type of one value alone
    held.curve(RUNS[0])
    assert held.reductions == 3
    mine = _recipe()
    held.set_recipe(mine)
    held.curve(RUNS[0])
    count = held.reductions
    mine.settings["ScaleFactor"][1] = 9.0
    mine.runs.append(86519)
    assert held.recipe.settings["ScaleFactor"][1] == 1.0 and held.recipe.runs == RUNS
    held.curve(RUNS[0])
    assert held.reductions == count
    held.recipe.settings["ScaleFactor"][1] = 7.0
    held.curve(RUNS[0])
    assert held.reductions == count and held.recipe.settings["ScaleFactor"][1] == 1.0
    failing = model.Model(reduce=Reducer(raises=LiqrefError("made up: the library refused")))
    failing.set_recipe(_recipe())
    empty = failing.curve(RUNS[0])
    assert len(empty.Q) == 0 and "made up: the library refused" in empty.said
    with pytest.raises(LiqrefError):
        failing.result()
    assert failing.reductions == 1
    failing.forget()
    assert failing.recipe is not None
    with pytest.raises(LiqrefError):
        failing.result()
    assert failing.reductions == 2
    # (v2) an error of another type than K2's is kept as well; an interrupt passes through and nothing is kept
    other = RuntimeError("made up: another failure")
    kept_other = model.Model(reduce=Reducer(raises=other))
    kept_other.set_recipe(_recipe())
    empty = kept_other.curve(RUNS[0])
    assert len(empty.Q) == 0 and "RuntimeError" in empty.said and "made up: another failure" in empty.said
    with pytest.raises(RuntimeError) as raised:
        kept_other.result()
    assert raised.value is other and kept_other.reductions == 1
    interrupted = model.Model(reduce=Reducer(raises=KeyboardInterrupt()))
    interrupted.set_recipe(_recipe())
    with pytest.raises(KeyboardInterrupt):
        interrupted.curve(RUNS[0])
    with pytest.raises(KeyboardInterrupt):
        interrupted.curve(RUNS[0])
    assert interrupted.reductions == 2  # asked again, it reduces again
    # (v2) the recipe's sameness, field by field: each differing alone is another recipe
    import dataclasses

    fields, current = model.Model(reduce=Reducer()), _recipe()
    fields.set_recipe(current)
    fields.curve(RUNS[0])
    for number, change in enumerate(({"runs": RUNS[:2] + [86519]}, {"experiment": "IPTS-97592"},
                                     {"raw_directory": "/made/up/raw-2"},
                                     {"direct_beam_directory": "/made/up/beams-2"}), 2):
        current = dataclasses.replace(current, **change)  # it differs from the kept recipe in that field alone
        fields.set_recipe(current)
        fields.result()
        assert fields.reductions == number, change
    nothing = model.Model(reduce=Reducer())
    assert len(nothing.curve(7).Q) == 0 and "no sequence" in nothing.curve(7).said
    with pytest.raises(LiqrefError):
        nothing.result()
    other = held.curve(86599)
    assert len(other.Q) == 0 and "86599" in other.said
    assert len(held.curve([RUNS[0]]).Q) == 0
    gap = model.Model(reduce=Reducer())
    gap.set_recipe(_recipe(runs=[RUNS[0], None, RUNS[2]]))
    assert list(gap.curve(RUNS[0]).Q) == [0.01, 0.02] and list(gap.curve(RUNS[2]).Q) == [0.03, 0.06]
    twice = model.Model(reduce=Reducer())
    twice.set_recipe(_recipe(runs=[RUNS[0], RUNS[1], RUNS[0]]))
    assert list(twice.curve(RUNS[0]).Q) == [0.01, 0.02]  # the first position's
    from tests.liqref_reduced_file_test import write_sequence

    path = write_sequence(tmp_path / "sequence")
    raw, beams = tmp_path / "raw", tmp_path / "beams"
    raw.mkdir()
    beams.mkdir()
    opener = model.Model(reduce=Reducer())
    opened = opener.open(path, str(raw), str(beams))
    assert opener.recipe.runs == opened.recipe.runs and opener.recipe.settings == opened.recipe.settings
    before, count = opener.recipe, opener.reductions
    bad = tmp_path / "bad" / "REFL_86510_combined.dat"
    bad.parent.mkdir()
    bad.write_text("# not a file of the new workflow\n1 2 3\n")
    with pytest.raises(LiqrefError):
        opener.open(str(bad), str(raw), str(beams))
    assert opener.recipe.runs == before.runs and opener.reductions == count


@pytest.mark.timeout(60)
def test_the_liqref_result(model):
    """T3 (B3): each of the nine inner arrays raises NotAvailable with the sentence, `hasattr` false; `options` the
    class's keys and the five values; one curve's options and Q changed: another curve and the kept Result are what
    they were; not a Reflectivity; NOT_AVAILABLE's thirteen keys, each sentence with its words."""
    from quicknxs.qreduce import Reflectivity

    held = model.Model(reduce=Reducer())
    held.set_recipe(_recipe())
    curve = held.curve(RUNS[1])
    for name in ("ai", "lamda", "I", "dI", "BG", "dBG", "Rraw", "Iraw", "BGraw"):
        with pytest.raises(model.NotAvailable) as raised:
            getattr(curve, name)
        assert str(raised.value) == model.NOT_AVAILABLE["inner arrays"] and not hasattr(curve, name), name
    assert issubclass(model.NotAvailable, AttributeError) and not isinstance(curve, Reflectivity)
    assert set(curve.options) == set(Reflectivity.DEFAULT_OPTIONS), set(curve.options) ^ set(
        Reflectivity.DEFAULT_OPTIONS)
    assert (curve.options["number"], curve.options["P0"], curve.options["PN"], curve.options["scale"],
            curve.options["normalization"]) == (str(RUNS[1]), 0, 0, 1.0, "DB_made_up_2.txt")
    assert held.curve(86599).options["normalization"] == "none"
    width = Reflectivity.DEFAULT_OPTIONS["x_width"]
    curve.options["P0"] = 5  # what the window's own code does to a result's options (V4)
    curve.options["x_width"] = width + 3.5  # a key the result does not set: shared options would carry it
    curve.Q[0] = -1.0
    again = held.curve(RUNS[1])
    assert again.options is not curve.options and curve.options["P0"] == 5
    assert again.options["P0"] == 0 and again.options["x_width"] == width and again.Q[0] == 0.02
    assert Reflectivity.DEFAULT_OPTIONS["x_width"] == width and Reflectivity.DEFAULT_OPTIONS["P0"] != 5
    assert held.result().angles[1].Q[0] == 0.02  # the kept Result is what it was
    keys = {"cut points", "direct beam from a run", "total reflection", "reduction table", "automatic sequence",
            "automatic extraction", "raw export", "advanced background", "raw comparison", "GISANS",
            "normalized image", "automatic regions", "inner arrays"}
    assert set(model.NOT_AVAILABLE) == keys and len(keys) == 13
    assert all("not available for LIQREF" in sentence for sentence in model.NOT_AVAILABLE.values())
