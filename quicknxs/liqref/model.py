"""The model that holds a LIQREF sequence for the window (K20, B2, B3). No Qt, no library, no pyplot at import.

``Model(reduce=None)`` holds one recipe (K2's ``Recipe``, a deep copy) and reduces it through K2's ``reduce_recipe``
(or the ``reduce`` given), keeping what came -- a ``Result`` or K2's error -- until the recipe changes. Two recipes
are the same when their runs, experiment and two directories are equal and their settings are equal key by key, each
value of the same type as well as equal, through lists and dictionaries: a recipe that differs in a type alone is
another recipe (reducing once too often is safe, once too seldom is not). ``curve(run)`` gives the
``LiqrefReflectivity`` of the first position of the sequence that holds ``run``, and does not raise for a run: with no
recipe, a run the sequence does not hold, a run that is not an integer, or a reduction that failed (K2's error, or an
error of another type: each is kept as a result is; an interrupt or an exit of the interpreter passes through, and
nothing is kept for it), it gives a result with no points and a sentence that says which. ``open(...)`` opens a reduced
file with K4's reader and makes its recipe the model's; if the reader refuses, the model is what it was.

``LiqrefReflectivity`` is what a reader of the curve needs and no more: ``Q``, ``R``, ``dR``, ``dQ`` (copies, in the
library's order), ``options`` (a dictionary of its own: ``Reflectivity.DEFAULT_OPTIONS`` with their defaults, and
``number``, ``P0``, ``PN``, ``scale`` and ``normalization`` set), ``said`` (None, or why there are no points),
``origin`` and ``read_options`` (the dataset's, put on by the seam, ``quicknxs/results.py``). Each of the old engine's
inner arrays raises ``NotAvailable``, an ``AttributeError``, whose text is the sentence for "inner arrays".
``NOT_AVAILABLE`` is the closed list of the sentences, by key, of what the window does not do for LIQREF.

Unlike the package's other modules, a ``Model`` holds state: one recipe and what its reduction gave.
"""
import copy

from quicknxs.liqref.adapter import LiqrefError

NOT_AVAILABLE = {
    "cut points": "Cutting points is not available for LIQREF: the library trims the curve by its own settings.",
    "direct beam from a run": "A direct beam from a run is not available for LIQREF: LIQREF's direct beam is a file "
                              "for each angle.",
    "total reflection": "Normalizing to total reflection is not available for LIQREF: the library scales the angles "
                        "itself.",
    "reduction table": "The reduction table is not available for LIQREF: its recipe is the old engine's options.",
    "automatic sequence": "The automatic sequence is not available for LIQREF: it reads the old engine's angle.",
    "automatic extraction": "Automatic extraction is not available for LIQREF: it reads the old engine's angle.",
    "raw export": "Exporting the raw data is not available for LIQREF: it reads the old engine's inner arrays.",
    "advanced background": "The advanced background is not available for LIQREF: it reads the old engine's inner "
                           "arrays.",
    "raw comparison": "The raw comparison is not available for LIQREF: it reads the old engine's inner arrays.",
    "GISANS": "GISANS is not available for LIQREF.",
    "normalized image": "The normalized image is not available for LIQREF: it reads the direct beam's raw spectrum; "
                        "the image is drawn without the normalization.",
    "automatic regions": "The automatic search for the peak and the regions is not available for LIQREF: it searches "
                         "along the detector axis LIQREF does not resolve along; the band widgets are left as they "
                         "are.",
    "inner arrays": "The old engine's inner arrays are not available for LIQREF: the library gives Q, R, dR and dQ.",
}
INNER = ("ai", "lamda", "I", "dI", "BG", "dBG", "Rraw", "Iraw", "BGraw")


class NotAvailable(AttributeError):
    """What reading one of the old engine's inner arrays of a LIQREF result raises."""


def _copy(array):
    import numpy

    return numpy.array(array, dtype=float, copy=True)


class LiqrefReflectivity(object):
    """A LIQREF run's curve, as the library gave it (B3)."""

    def __init__(self, Q, R, dR, dQ, options, said=None):  # noqa: N803 -- the window's own names
        self.Q, self.R, self.dR, self.dQ = _copy(Q), _copy(R), _copy(dR), _copy(dQ)
        self.options, self.said = options, said
        self.origin, self.read_options = None, None

    def __getattr__(self, name):
        if name in INNER:
            raise NotAvailable(NOT_AVAILABLE["inner arrays"])
        raise AttributeError(name)


def _options(run, normalization):
    from quicknxs.qreduce import Reflectivity  # imported here: it imports quicknxs.config

    options = copy.deepcopy(dict(Reflectivity.DEFAULT_OPTIONS))
    options.update(number=str(run), P0=0, PN=0, scale=1.0, normalization=normalization)
    return options


def _empty(run, said):
    return LiqrefReflectivity([], [], [], [], _options(run, "none"), said)


def _equal(a, b):
    """Equal and of the same type, through lists, tuples and dictionaries."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[key], b[key]) for key in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def _same(a, b):
    return all(_equal(getattr(a, name), getattr(b, name)) for name in
               ("runs", "settings", "experiment", "raw_directory", "direct_beam_directory"))


class Model(object):
    """One LIQREF sequence and what its reduction gave (B2)."""

    def __init__(self, reduce=None):
        self._reduce, self._recipe, self._kept, self.reductions = reduce, None, None, 0

    def set_recipe(self, recipe):
        self._recipe = None if recipe is None else copy.deepcopy(recipe)

    @property
    def recipe(self):
        return copy.deepcopy(self._recipe)

    def open(self, path, raw_directory, direct_beam_directory, experiment=None):
        from quicknxs.liqref.reduced_file import open_reduced_file

        opened = open_reduced_file(path, raw_directory, direct_beam_directory, experiment)
        self.set_recipe(opened.recipe)
        return opened

    def forget(self):
        self._kept = None

    def result(self):
        """The kept Result for the model's recipe, reduced once; a kept error is raised again."""
        if self._recipe is None:
            raise LiqrefError("no sequence is open in the model")
        if self._kept is None or not _same(self._kept[0], self._recipe):
            reduce = self._reduce
            if reduce is None:
                from quicknxs.liqref.adapter import reduce_recipe as reduce
            self.reductions += 1
            try:
                got = reduce(copy.deepcopy(self._recipe))
            except Exception as error:  # noqa: BLE001 -- K2's error or another: kept (D-6); an interrupt passes
                got = error
            self._kept = (copy.deepcopy(self._recipe), got)
        if isinstance(self._kept[1], Exception):
            raise self._kept[1]
        return self._kept[1]

    def curve(self, run):
        """The LIQREF result of the first position that holds ``run``; never raises for a run (B2)."""
        if isinstance(run, bool) or not isinstance(run, int):
            return _empty(run, "%r is not a run number" % (run,))
        if self._recipe is None:
            return _empty(run, "no sequence is open in the model for LIQREF run %s" % run)
        runs = list(self._recipe.runs)
        if run not in runs:
            return _empty(run, "run %s is not in the model's sequence" % run)
        position = runs.index(run) + 1
        try:
            result = self.result()
        except Exception as error:  # noqa: BLE001 -- a kept error, of whichever type: no points and its sentence
            return _empty(run, "the reduction of the sequence failed: %s: %s" % (type(error).__name__, error))
        angle = next((angle for angle in result.angles if angle.position == position), None)
        if angle is None:
            return _empty(run, "the reduction gave no curve for run %s" % run)
        names = self._recipe.settings.get("DBname")
        name = names[position - 1] if isinstance(names, list) and len(names) >= position else None
        return LiqrefReflectivity(angle.Q, angle.R, angle.dR, angle.dQ,
                                  _options(run, name if isinstance(name, str) and name else "none"))
