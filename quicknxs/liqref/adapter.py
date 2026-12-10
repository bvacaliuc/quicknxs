"""The LIQREF adapter (K2): a recipe in, arrays out.

``reduce_recipe(recipe)`` reduces one sequence of runs with the scientists' library and returns plain arrays. It is
QuickNXS's one way into the library, and it reaches it only through ``quicknxs.liqref_engine`` (K1's copy, loaded as
``lr_reduction``): the library's modules are imported under the library's own name, at the first call, through
``_library()``. Importing this module imports neither the library, nor pyplot, nor Qt, nor ``quicknxs.config``, nor
Mantid, and creates no file (tests/liqref_adapter_test.py, T2).

B2. A ``Recipe`` is plain data and every path in it is explicit: the runs in the order they are to be reduced, the
settings under the names of the library's configuration, the experiment, the directory of the raw runs and the
directory of the direct-beam files. A recipe without runs, without either directory, or with a setting the
configuration does not have, is refused before the library is called. The adapter sets the runs, the experiment, the
plotting switch and all four path settings on every call (``OWNED``); a recipe's settings may give one of them only
the value the adapter sets (the two output paths: none), and the configuration's five path properties not at all
(T3 gives each). The two
output paths point into a scratch directory of the adapter's own, which is removed when the call returns.

B3. The library's class is called with the runs as given, nothing saved and nothing plotted
(``reduce(save=False, save_all=False, plot=False)``); ``reduce_from_file`` is not used, and the runs are not
re-ordered, grouped or padded here.

B4. A call does not change the caller's recipe: every setting is deep-copied onto a fresh configuration, so what the
library changes in it (V6 of the plan: ScaleFactor multiplied inside its list, among others) is not the recipe's.

B5. A ``Result`` is plain data: each angle's Q, R, dR, dQ with its position and run; the combined Q, R, dR, dQ exactly
as the library returned them, in its row order (not sorted, de-duplicated or rebuilt: rows at equal Q come back in
the order the library gave them); the settings as the library left them; the library's version and the copy's
commit; and what the library printed. Arrays are copies; no part of a result is of a type the library defines.

B6. What the library prints through Python's standard output during a call is kept in the result and does not reach
the caller's (while a call runs, what another thread of the process prints there is taken too, as the standard
output is the process's: inferred, not run). The figures pyplot holds after a call are the ones it held before: any
figure the call left is closed. The scratch directory is removed. What a compiled library writes to the process's
output by itself is not caught and is not claimed.

B7. One call at a time: a call that arrives in the same process while another is running waits for it.

B8. One error type, ``LiqrefError``: an exception the library raises during a call is raised as it, with the library's
message, the library's exception as its cause, and the run it belongs to when it was raised while that run was
reduced (the adapter notes the run the library's class takes up, through the class's ``_reduce_single_run(i,
rb_num)``; T1 pins that seam). A refusal of B2 is raised as it too, with no cause. An interrupt or an exit of the
interpreter passes through unchanged. Nothing is retried, no angle is left out, no setting is dropped.
"""
import contextlib
import copy
import dataclasses
import io
import os
import shutil
import tempfile
import threading

# The settings the adapter sets on every call (B2).
OWNED = ("RBnum", "experiment_id", "plotON", "_NEXUSpathRB_override", "_DBpath_override", "_Spath_override",
         "_BINpath_override")
# The configuration's properties that read or set a path: a recipe gives none of them.
PATH_PROPERTIES = ("Spath", "BINpath", "NEXUSpathRB", "DBpath", "base_path")
_LOCK = threading.Lock()


class LiqrefError(Exception):
    """The adapter's one error: a refused recipe, or what the library raised during a call (its cause)."""

    def __init__(self, message, run=None):
        Exception.__init__(self, message if run is None else "run %s: %s" % (run, message))
        self.message, self.run = message, run


@dataclasses.dataclass
class Recipe:
    """What one reduction needs, every path explicit (B2)."""

    runs: list
    settings: dict
    experiment: str
    raw_directory: str
    direct_beam_directory: str


@dataclasses.dataclass(frozen=True, eq=False)
class Curve:
    Q: object
    R: object
    dR: object
    dQ: object


@dataclasses.dataclass(frozen=True, eq=False)
class Angle:
    position: int
    run: int
    Q: object
    R: object
    dR: object
    dQ: object


@dataclasses.dataclass(frozen=True, eq=False)
class Result:
    angles: tuple
    combined: Curve
    settings: dict
    version: str
    commit: str
    printed: str


def _library():
    """(the class, the configuration's class, the library's version, the copy's commit), imported under the
    library's own name through K1's copy."""
    import quicknxs.liqref_engine as engine

    import lr_reduction
    from lr_reduction.nr_reduction_calc import NR_Reduction
    from lr_reduction.nr_reduction_config import NRReductionConfig

    return NR_Reduction, NRReductionConfig, str(getattr(lr_reduction, "__version__", "unknown")), engine.COMMIT


def default_directories(experiment):
    """``(raw_directory, direct_beam_directory)``: the library's own two places for ``experiment``, as text (K11,
    B2). An experiment that is not one name is refused with K2's error before the library is asked; otherwise a
    configuration of the library's class is made, its ``experiment_id`` set and nothing else, and the two are its
    ``NEXUSpathRB`` and ``DBpath``. An Exception raised while the library is imported or asked is raised as K2's
    error with it as the cause; an interrupt passes through. QuickNXS writes no place of its own."""
    one_name = isinstance(experiment, str) and experiment not in ("", ".", "..") and \
        not any(mark and mark in experiment for mark in ("/", os.sep, os.altsep, "\x00"))  # one name, as B2 says
    if not one_name:
        raise LiqrefError("the experiment the file names is not one name (%s): no directory is asked for it" %
                          type(experiment).__name__)
    try:
        _class, configuration, _version, _commit = _library()
        config = configuration()
        config.experiment_id = experiment
        return os.fspath(config.NEXUSpathRB), os.fspath(config.DBpath)
    except Exception as error:  # noqa: BLE001 -- the library's import or its configuration: K2's error, its cause kept
        raise LiqrefError("the library's own directories for the experiment could not be asked (%s)" %
                          type(error).__name__) from error


def unknown_settings(settings):
    """The names of ``settings`` that are no attribute of a new configuration of the library's class and none of
    ``PATH_PROPERTIES``, in the settings' order; ``()`` for None or no settings (K12, B5). Only the configuration's
    class is asked, through K1's copy; the class that reduces is not loaded."""
    if not settings:
        return ()
    import quicknxs.liqref_engine  # noqa: F401 -- K1's copy, as `lr_reduction`

    from lr_reduction.nr_reduction_config import NRReductionConfig

    known = vars(NRReductionConfig())
    return tuple(name for name in settings if name not in known and name not in PATH_PROPERTIES)


def raw_file(raw_directory, run):
    """The path under which the library reads ``run`` (a whole number) in ``raw_directory`` (K11, B2; V7)."""
    return os.path.join(os.fspath(raw_directory), "REF_L_%d.nxs.h5" % run)


def _same(name, given, wanted):
    if name in ("_NEXUSpathRB_override", "_DBpath_override") and given is not None:
        return os.path.normpath(os.fspath(given)) == os.path.normpath(os.fspath(wanted))
    if name == "RBnum":
        return isinstance(given, (list, tuple)) and list(given) == list(wanted)
    return given == wanted and type(given) is type(wanted)


def _configure(recipe, configuration, scratch):
    """A fresh configuration for ``recipe`` (B2, B4), or LiqrefError naming what is refused."""
    if not recipe.runs:
        raise LiqrefError("the recipe has no runs")
    if not recipe.raw_directory:
        raise LiqrefError("the recipe names no raw directory (the directory of the raw runs)")
    if not recipe.direct_beam_directory:
        raise LiqrefError("the recipe names no direct-beam directory")
    config = configuration()
    known = vars(config)
    runs = copy.deepcopy(list(recipe.runs))
    owned = {"RBnum": runs, "experiment_id": recipe.experiment, "plotON": False,
             "_NEXUSpathRB_override": recipe.raw_directory, "_DBpath_override": recipe.direct_beam_directory,
             "_Spath_override": None, "_BINpath_override": None}
    for name, value in (recipe.settings or {}).items():
        if name in PATH_PROPERTIES:
            raise LiqrefError("the recipe's settings give %s, a path setting: the adapter sets every path" % name)
        if name in owned:
            if not _same(name, value, owned[name]):
                raise LiqrefError("the recipe's settings give %s another value than the adapter sets (%s)"
                                  % (name, "a recipe has no output path" if owned[name] is None else
                                     "it is the recipe's own %s" % ("runs" if name == "RBnum" else "value")))
            continue
        if name not in known:
            raise LiqrefError("%s is not a setting of the library's configuration" % name)
        setattr(config, name, copy.deepcopy(value))
    reduced, binary = os.path.join(scratch, "reduced"), os.path.join(scratch, "binary")
    os.makedirs(reduced)
    os.makedirs(binary)
    config.RBnum, config.experiment_id, config.plotON = runs, recipe.experiment, False
    config._NEXUSpathRB_override = os.fspath(recipe.raw_directory)
    config._DBpath_override = os.fspath(recipe.direct_beam_directory)
    config._Spath_override, config._BINpath_override = reduced, binary
    return config


def _copy(array):
    import numpy

    return numpy.array(array, copy=True)


def _result(returned, config, runs, version, commit, printed):
    valid = [(position, run) for position, run in enumerate(runs, 1) if run is not None]
    per_run = [returned[name] for name in ("Q_per_run", "R_per_run", "dR_per_run", "dQ_per_run")]
    if any(len(arrays) != len(valid) for arrays in per_run):
        raise LiqrefError("the library returned %s angles for %d runs" % ([len(arrays) for arrays in per_run],
                                                                        len(valid)))
    angles = tuple(Angle(position, run, *(_copy(arrays[index]) for arrays in per_run))
                   for index, (position, run) in enumerate(valid))
    combined = Curve(*(_copy(returned[name]) for name in ("Q", "R", "dR", "dQ")))
    settings = copy.deepcopy(dict(vars(returned.get("config", config))))
    return Result(angles, combined, settings, version, commit, printed)


def reduce_recipe(recipe):
    """Reduce ``recipe`` with the library's class; return a Result. Raises LiqrefError (B8)."""
    with _LOCK:
        library, configuration, version, commit = _library()
        import matplotlib.pyplot as plt

        figures = set(plt.get_fignums())
        scratch = tempfile.mkdtemp(prefix="quicknxs-liqref-")
        printed, taken = io.StringIO(), {"run": None}
        try:
            config = _configure(recipe, configuration, scratch)
            runs = list(config.RBnum)
            try:
                with contextlib.redirect_stdout(printed):
                    reducer = library(config)
                    original = reducer._reduce_single_run

                    def one_run(i, rb_num, *more, **named):
                        taken["run"] = rb_num
                        out = original(i, rb_num, *more, **named)
                        taken["run"] = None
                        return out

                    reducer._reduce_single_run = one_run
                    returned = reducer.reduce(save=False, save_all=False, plot=False, save_pdf_summary=False)
            except Exception as error:  # noqa: BLE001 -- every library error is the adapter's one error type (B8)
                raise LiqrefError("%s: %s" % (type(error).__name__, error), run=taken["run"]) from error
            return _result(returned, config, runs, version, commit, printed.getvalue())
        finally:
            for number in set(plt.get_fignums()) - figures:
                plt.close(number)
            shutil.rmtree(scratch, ignore_errors=True)
