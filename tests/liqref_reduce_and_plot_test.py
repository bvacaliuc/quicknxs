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
