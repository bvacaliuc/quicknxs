"""The window makes a result at one place, and for LIQREF that place answers from a model (K20): the seam
(quicknxs/results.py, B1), the window (B4 to B7) and the gate's leg (B8). A LIQREF dataset is an `LRDataset` made in
the test without a file, and what reduces is stood in. The window is made as tests/main_gui_test.py makes it. Every
number and every name here is made up and was checked against the exported reference before use.
"""
import os
import re

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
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
    on a second call; a model given is the one; the four files of V1 hold no call of the class."""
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
    for path in CALLERS:
        with open(os.path.join(REPO, path), encoding="utf-8") as handle:
            text = handle.read()
        assert not re.search(r"(?<![.\w])Reflectivity\(", text), path
