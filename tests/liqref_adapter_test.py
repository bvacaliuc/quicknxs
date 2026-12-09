"""The LIQREF adapter (quicknxs/liqref/adapter.py; K2, B1 to B8): the pins that need no facility.

The repository's CI has no facility data, so the suite cannot reduce a run. Here the library's class is replaced, by
patching the one seam through which the adapter imports the library (``adapter._library``), with a stand-in that
behaves as the plan's section 2 says the class behaves; the adapter gets no argument that exists only for tests. The
real class and configuration are held by T1 and T10. Every number here is made up and was checked against the
exported reference before use.
"""
import copy
import inspect
import os
import subprocess
import sys
import threading
import time

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = [86441, 86442]
EXPERIMENT = "IPTS-97561"
PATH_SETTINGS = ("_Spath_override", "_BINpath_override", "_NEXUSpathRB_override", "_DBpath_override")


def _real_config():
    import quicknxs.liqref_engine  # noqa: F401 -- the copy, as `lr_reduction`
    from lr_reduction.nr_reduction_config import NRReductionConfig

    return NRReductionConfig


class StandIn(object):
    """The library's class as section 2 of the plan says it behaves (V1, V2, V5, V6, V7, V8, V10), recording what it
    is given. ``behaviour`` is set by a test: "raise" (where, exception), "leave_figure", "write", "slow"."""

    behaviour = {}
    calls = []

    def __init__(self, config):
        self.config = config
        StandIn.calls.append(("init", threading.get_ident(), time.monotonic()))
        if StandIn.behaviour.get("raise", (None,))[0] == "init":
            raise StandIn.behaviour["raise"][1]
        n = len(config.RBnum)
        if not config.method_per_run:
            config.method_per_run = ["meantheta"] * n
        config.subname = "_%s" % config.subname if config.subname else ""
        config.useCalcTheta = "detector_angle" if config.useCalcTheta is True else config.useCalcTheta
        if not config.ScaleFactor:
            config.ScaleFactor = [1] * n
        if not config.ThetaShift:
            config.ThetaShift = [0] * n

    def _reduce_single_run(self, i, rb_num):
        where, error = StandIn.behaviour.get("raise", (None, None))
        if where == rb_num:
            raise error
        q = np.array([0.01, 0.02, 0.03]) + 0.02 * i
        r = np.array([1.0, 0.7, 0.5]) if i == 0 else np.array([0.9, 0.3, 0.2])
        return {"q": q, "r": r, "dr": r / 10, "dq": q / 20}, self.config, {"thi": 0.5, "ths": 0.6, "ThCen": 0.0}

    def reduce(self, save=True, save_all=True, plot=None, eight_col=None, save_pdf_summary=False):
        import matplotlib.pyplot as plt

        entered = time.monotonic()
        seen = {name: getattr(self.config, name) for name in PATH_SETTINGS}
        StandIn.calls.append(("reduce", dict(save=save, save_all=save_all, plot=plot, runs=list(self.config.RBnum),
                                             experiment=self.config.experiment_id, **seen)))
        if StandIn.behaviour.get("raise", (None,))[0] == "reduce":
            raise StandIn.behaviour["raise"][1]
        if plot is not None:
            self.config.plotON = plot
        print("stand-in: reducing %d runs" % len(self.config.RBnum))
        Q, R, dR, dQ = [], [], [], []
        for i, rb_num in enumerate(self.config.RBnum):
            result, _config, _logs = self._reduce_single_run(i, rb_num)
            self.config.ScaleFactor[i] *= 2.0
            Q.append(result["q"]), R.append(result["r"]), dR.append(result["dr"]), dQ.append(result["dq"])
            print("Completed reduction for run", rb_num)
        if StandIn.behaviour.get("slow"):
            time.sleep(StandIn.behaviour["slow"])
        self.config.LambdaMinUse, self.config.IncidentTheta = [2.5, 2.5], 4.0
        # the combined rows in the library's order; two rows share Q = 0.03 (one of each angle), the larger R first,
        # which a sort by Q and then R would swap
        order = [0, 1, 3, 2, 4, 5]
        Qc, Rc, dRc, dQc = (np.concatenate(arrays)[order] for arrays in (Q, R, dR, dQ))
        fig, _axes = plt.subplots()
        if not StandIn.behaviour.get("leave_figure"):
            plt.close()
        if StandIn.behaviour.get("write"):
            for name in ("_Spath_override", "_BINpath_override"):
                with open(os.path.join(getattr(self.config, name), "made-up-%s.dat" % name), "w") as handle:
                    handle.write("made up\n")
        StandIn.calls.append(("exit", threading.get_ident(), entered, time.monotonic()))
        if StandIn.behaviour.get("short"):
            Q, R, dR, dQ = Q[:-1], R[:-1], dR[:-1], dQ[:-1]
        StandIn.returned = {"Q": Qc, "Q_per_run": Q}
        return {"Q": Qc, "R": Rc, "dR": dRc, "dQ": dQc, "Q_per_run": Q, "R_per_run": R, "dR_per_run": dR,
                "dQ_per_run": dQ, "config": self.config, "figures": [fig], "used_log_vals": {"thi": [0.5, 0.5]},
                "L": Qc, "dL": Qc, "T": Qc, "dT": Qc, "L_per_run": Q, "T_per_run": Q, "dL_per_run": Q, "dT_per_run": Q}


@pytest.fixture
def adapter(monkeypatch):
    from quicknxs.liqref import adapter

    StandIn.behaviour, StandIn.calls = {}, []
    monkeypatch.setattr(adapter, "_library", lambda: (StandIn, _real_config(), "made-up", "0" * 40))
    return adapter


@pytest.fixture
def recipe(tmp_path, adapter):
    raw, beams = tmp_path / "raw", tmp_path / "beams"
    raw.mkdir()
    beams.mkdir()
    return adapter.Recipe(runs=list(RUNS), experiment=EXPERIMENT, raw_directory=str(raw),
                          direct_beam_directory=str(beams),
                          settings={"DBname": ["made_up_db_1.txt", "made_up_db_2.txt"], "RB_Ymin": [120, 121],
                                    "RB_Ymax": [140, 141], "ScaleFactor": [1.0, 1.0], "AutoScale": True,
                                    "method_per_run": [], "subname": "made_up"})


@pytest.mark.timeout(60)
def test_library_seam():
    """T1 (V1, V9): after quicknxs.liqref_engine is imported, the class and the configuration import from the library;
    `reduce` takes save, save_all and plot; the class reduces each run through `_reduce_single_run(i, rb_num)`; the
    configuration has the four path settings and every attribute the adapter sets; the adapter's real seam gives
    them."""
    from quicknxs.liqref import adapter

    import quicknxs.liqref_engine  # noqa: F401
    from lr_reduction.nr_reduction_calc import NR_Reduction
    from lr_reduction.nr_reduction_config import NRReductionConfig

    parameters = inspect.signature(NR_Reduction.reduce).parameters
    assert {"save", "save_all", "plot"} <= set(parameters), list(parameters)
    seam = inspect.signature(NR_Reduction._reduce_single_run).parameters
    assert list(seam)[:3] == ["self", "i", "rb_num"], list(seam)
    assert all(parameter.default is not inspect.Parameter.empty for parameter in list(seam.values())[3:]), seam
    config = vars(NRReductionConfig())
    for name in PATH_SETTINGS + ("RBnum", "experiment_id", "plotON"):
        assert name in config, name
    assert set(adapter.OWNED) == set(PATH_SETTINGS + ("RBnum", "experiment_id", "plotON")), adapter.OWNED
    library, configuration, version, commit = adapter._library()
    assert library is NR_Reduction and configuration is NRReductionConfig, (library, configuration)
    assert commit == quicknxs.liqref_engine.COMMIT and isinstance(version, str), (version, commit)


CLEAN_IMPORT = r"""
import os, sys
home = os.environ["HOME"]
before = sorted(os.listdir(home)), sorted(os.listdir("."))
import quicknxs.liqref.adapter as adapter
after = sorted(os.listdir(home)), sorted(os.listdir("."))
banned = sorted(m for m in sys.modules if m.split(".")[0] in ("PyQt5", "PyQt6", "PySide2", "PySide6", "mantid",
                                                             "lr_reduction")
                or m in ("quicknxs.config", "matplotlib.pyplot") or m.startswith("quicknxs.config."))
print("files", before == after, after)
print("banned", banned)
adapter._library()
second = sorted(m for m in sys.modules if m.startswith("quicknxs.liqref_engine.lr_reduction"))
print("second", second, "lr_reduction.nr_reduction_calc" in sys.modules)
"""


@pytest.mark.timeout(120)
def test_import_is_clean(tmp_path):
    """T2 (B1): in a child process whose home and working directory are a scratch directory, importing the adapter
    creates no file there and leaves Qt, quicknxs.config, mantid, the library and pyplot out of the loaded modules;
    once the adapter has
    loaded the library, no module of it is loaded under a second name (the copy's package path)."""
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
    env.pop("MPLCONFIGDIR", None)
    done = subprocess.run([sys.executable, "-c", CLEAN_IMPORT], cwd=str(home), env=env, capture_output=True,
                          text=True, timeout=100)
    assert done.returncode == 0, done.stderr[-2000:]
    lines = dict(line.split(" ", 1) for line in done.stdout.splitlines() if " " in line)
    assert lines["files"].startswith("True"), lines["files"]
    assert lines["banned"] == "[]", lines["banned"]
    assert lines["second"] == "[] True", lines["second"]


@pytest.mark.timeout(60)
def test_refused_recipes(adapter, recipe):
    """T3 (B2): no runs; no raw directory; no direct-beam directory; a setting the configuration lacks, named in the
    error; a path setting, an output path, a run list, an experiment or a plotting switch inside the settings that
    disagrees. Each is the adapter's error, and the stand-in is not called. Settings that agree are taken."""
    cases = [dict(runs=[]), dict(raw_directory=None), dict(raw_directory=""), dict(direct_beam_directory=None),
             dict(settings=dict(recipe.settings, made_up_setting=1)),
             dict(settings=dict(recipe.settings, _NEXUSpathRB_override="/made/up/elsewhere")),
             dict(settings=dict(recipe.settings, _DBpath_override="/made/up/elsewhere")),
             dict(settings=dict(recipe.settings, _Spath_override="/made/up/out")),
             dict(settings=dict(recipe.settings, _BINpath_override="/made/up/out")),
             dict(settings=dict(recipe.settings, Spath="/made/up/out")),
             dict(settings=dict(recipe.settings, BINpath="/made/up/out")),
             dict(settings=dict(recipe.settings, NEXUSpathRB=recipe.raw_directory)),
             dict(settings=dict(recipe.settings, DBpath=recipe.direct_beam_directory)),
             dict(settings=dict(recipe.settings, base_path="/made/up")),
             dict(settings=dict(recipe.settings, RBnum=list(reversed(RUNS)))),
             dict(settings=dict(recipe.settings, experiment_id="IPTS-97562")),
             dict(settings=dict(recipe.settings, plotON=True))]
    says = ["runs", "raw", "raw", "direct-beam", "made_up_setting", "_NEXUSpathRB_override", "_DBpath_override",
            "_Spath_override", "_BINpath_override", "Spath, a path setting", "BINpath, a path setting",
            "NEXUSpathRB, a path setting", "DBpath, a path setting", "base_path, a path setting", "RBnum",
            "experiment_id", "plotON"]
    for change, word in zip(cases, says):
        bad = copy.deepcopy(recipe)
        for name, value in change.items():
            setattr(bad, name, value)
        with pytest.raises(adapter.LiqrefError) as raised:
            adapter.reduce_recipe(bad)
        assert word in str(raised.value), (change, str(raised.value))
        assert StandIn.calls == [], (change, StandIn.calls)
    agreeing = copy.deepcopy(recipe)
    agreeing.settings.update(RBnum=list(RUNS), experiment_id=EXPERIMENT, plotON=False,
                             _NEXUSpathRB_override=recipe.raw_directory, _DBpath_override=recipe.direct_beam_directory,
                             _Spath_override=None, _BINpath_override=None)
    adapter.reduce_recipe(agreeing)
    assert StandIn.calls, "settings that agree were refused"


@pytest.mark.timeout(60)
def test_recipe_is_not_changed(adapter, recipe):
    """T4 (B4): the stand-in changes the configuration it is given as V6 lists, the multiplication inside the
    ScaleFactor list included; after the call the recipe equals its deep copy; two calls return equal arrays."""
    before = copy.deepcopy(recipe)
    first = adapter.reduce_recipe(recipe)
    assert recipe == before, (recipe, before)
    second = adapter.reduce_recipe(recipe)
    assert recipe == before
    for one, two in zip(first.angles + (first.combined,), second.angles + (second.combined,)):
        for name in ("Q", "R", "dR", "dQ"):
            assert np.array_equal(getattr(one, name), getattr(two, name)), name
    assert first.settings["ScaleFactor"] == second.settings["ScaleFactor"] == [2.0, 2.0], first.settings


def _types(value, seen=None):
    """Every type reachable from ``value`` through attributes, items and elements."""
    seen = set() if seen is None else seen
    if id(value) in seen:
        return set()
    seen.add(id(value))
    found = {type(value)}
    if isinstance(value, dict):
        for key, item in value.items():
            found |= _types(key, seen) | _types(item, seen)
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            found |= _types(item, seen)
    elif hasattr(value, "__dict__") and not isinstance(value, type):
        for item in vars(value).values():
            found |= _types(item, seen)
    return found


@pytest.mark.timeout(60)
def test_result_is_plain_and_in_order(adapter, recipe):
    """T5 (B5): the arrays equal the stand-in's; the combined rows come back in the stand-in's order, which has two
    rows at equal Q in an order a sort by Q and then R would change; no part of the result has a type from the
    library or from the stand-in; the settings as the library left them and the version are there; each angle carries
    its position and its run; the arrays are copies, not the library's own; fewer angles returned than runs given is
    the adapter's error."""
    result = adapter.reduce_recipe(recipe)
    q0, q1 = np.array([0.01, 0.02, 0.03]), np.array([0.03, 0.04, 0.05])
    assert [(angle.position, angle.run) for angle in result.angles] == [(1, RUNS[0]), (2, RUNS[1])]
    assert np.array_equal(result.angles[0].Q, q0) and np.array_equal(result.angles[1].Q, q1)
    assert np.array_equal(result.angles[1].R, [0.9, 0.3, 0.2])
    combined_r = np.array([1.0, 0.7, 0.9, 0.5, 0.3, 0.2])
    assert np.array_equal(result.combined.Q, [0.01, 0.02, 0.03, 0.03, 0.04, 0.05]), result.combined.Q
    assert np.array_equal(result.combined.R, combined_r), result.combined.R
    assert np.array_equal(result.combined.dR, combined_r / 10)
    assert np.lexsort((result.combined.R, result.combined.Q)).tolist() != list(range(6))
    assert result.settings["LambdaMinUse"] == [2.5, 2.5] and result.settings["IncidentTheta"] == 4.0
    assert result.version == "made-up" and result.commit == "0" * 40
    foreign = [kind for kind in _types(result) if kind.__module__.startswith(("lr_reduction", "matplotlib")) or
               kind in (StandIn, _real_config())]
    assert foreign == [], foreign
    # the arrays are copies, not the library's own
    assert not np.shares_memory(result.combined.Q, StandIn.returned["Q"])
    assert not np.shares_memory(result.angles[0].Q, StandIn.returned["Q_per_run"][0])
    # fewer angles returned than runs given: the adapter's error, not a shorter result
    StandIn.behaviour = {"short": True}
    with pytest.raises(adapter.LiqrefError) as raised:
        adapter.reduce_recipe(recipe)
    assert "angles for 2 runs" in str(raised.value), str(raised.value)


@pytest.mark.timeout(120)
def test_contained(adapter, recipe, tmp_path, monkeypatch, capsys):
    """T6 (B6): the stand-in prints, opens a pyplot figure and leaves it, and writes a file into each output path it
    was given. Nothing of it is on the caller's standard output, and the result holds what was printed; pyplot's list
    of figures is unchanged (a figure of the caller's own stays); no file is left in the working directory, in the
    recipe's two directories or in the adapter's scratch directory, which is gone. Under Agg and under QtAgg with
    the offscreen platform."""
    import matplotlib.pyplot as plt

    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    StandIn.behaviour = {"leave_figure": True, "write": True}
    original = plt.get_backend()
    try:
        for backend in ("Agg", "QtAgg"):
            plt.switch_backend(backend)
            own = plt.figure()
            before = plt.get_fignums()
            capsys.readouterr()
            result = adapter.reduce_recipe(recipe)
            assert capsys.readouterr().out == "", backend
            assert "stand-in: reducing 2 runs" in result.printed and "Completed reduction for run" in result.printed
            assert plt.get_fignums() == before, (backend, plt.get_fignums(), before)
            plt.close(own)
            seen = StandIn.calls[-2][1]
            scratch = os.path.dirname(seen["_Spath_override"].rstrip(os.sep))
            for path in (seen["_Spath_override"], seen["_BINpath_override"], scratch):
                assert not os.path.exists(path), (backend, path)
            for directory in (str(work), recipe.raw_directory, recipe.direct_beam_directory):
                assert os.listdir(directory) == [], (backend, directory, os.listdir(directory))
    finally:
        plt.switch_backend(original)


@pytest.mark.timeout(60)
def test_what_the_library_is_given(adapter, recipe):
    """T7 (B2, B3): the stand-in records its arguments: the runs in the recipe's order, the order unsorted (the
    recipe's runs are given in descending order here); all four path settings set, the raw and direct-beam directories
    the recipe's, the two output paths inside one scratch directory of the adapter's, outside the recipe's directories;
    save, save_all and plot false."""
    recipe.runs = list(reversed(RUNS))
    adapter.reduce_recipe(recipe)
    given = [call[1] for call in StandIn.calls if call[0] == "reduce"][0]
    assert given["runs"] == list(reversed(RUNS)), given
    assert given["save"] is False and given["save_all"] is False and given["plot"] is False, given
    assert given["experiment"] == EXPERIMENT, given
    assert given["_NEXUSpathRB_override"] == recipe.raw_directory, given
    assert given["_DBpath_override"] == recipe.direct_beam_directory, given
    outputs = [given["_Spath_override"], given["_BINpath_override"]]
    assert all(outputs) and len({os.path.dirname(path.rstrip(os.sep)) for path in outputs}) == 1, outputs
    for path in outputs:
        for directory in (recipe.raw_directory, recipe.direct_beam_directory):
            assert not os.path.realpath(path).startswith(os.path.realpath(directory)), (path, directory)


@pytest.mark.timeout(60)
def test_one_call_at_a_time(adapter, recipe):
    """T8 (B7): two threads call at once; the stand-in records when each reduction enters and leaves; they do not
    overlap. Under Agg: the stand-in makes a figure, as the library does, and pyplot warns of a GUI backend outside
    the main thread."""
    import matplotlib.pyplot as plt

    StandIn.behaviour = {"slow": 0.5}
    errors = []
    original = plt.get_backend()
    plt.switch_backend("Agg")

    def call():
        try:
            adapter.reduce_recipe(copy.deepcopy(recipe))
        except Exception as error:  # noqa: BLE001 -- reported below
            errors.append(error)

    threads = [threading.Thread(target=call) for _ in range(2)]
    try:
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(30)
    finally:
        plt.switch_backend(original)
    assert not errors, errors
    spans = sorted((entered, left) for kind, _who, entered, left in
                   [call for call in StandIn.calls if call[0] == "exit"])
    assert len(spans) == 2 and spans[0][1] <= spans[1][0], spans


@pytest.mark.timeout(60)
def test_library_errors_are_wrapped(adapter, recipe):
    """T9 (B8): for each kind of V10 raised by the stand-in -- at construction, in `reduce`, and in one run's
    reduction -- the adapter's error carries the library's message, has the exception as its cause, and carries the
    run where the run is known (in a run's reduction); an interrupt and an exit raised by the stand-in come out as
    themselves."""
    for where, error, run in (("init", ValueError("made up: DBname must be set"), None),
                              ("reduce", ValueError("made up: invalid method"), None),
                              (RUNS[1], RuntimeError("made up: the reader failed"), RUNS[1]),
                              (RUNS[0], KeyError("made_up_direct_pixel"), RUNS[0]),
                              (RUNS[1], FileNotFoundError("made up: Nexus file not found"), RUNS[1])):
        StandIn.behaviour = {"raise": (where, error)}
        with pytest.raises(adapter.LiqrefError) as raised:
            adapter.reduce_recipe(recipe)
        assert raised.value.__cause__ is error, (where, raised.value.__cause__)
        assert str(error) in str(raised.value) and raised.value.run == run, (where, str(raised.value))
        if run is not None:
            assert str(run) in str(raised.value), str(raised.value)
    for interrupt in (KeyboardInterrupt(), SystemExit(3)):
        StandIn.behaviour = {"raise": ("reduce", interrupt)}
        with pytest.raises(type(interrupt)) as raised:
            adapter.reduce_recipe(recipe)
        assert raised.value is interrupt


@pytest.mark.timeout(120)
def test_real_class_missing_run(tmp_path, monkeypatch, capsys):
    """T10 (B8, B6): the real class, as far as it goes without data: a recipe of made-up settings whose first run has
    no file in an empty raw directory gives the adapter's error naming that run, with the library's FileNotFoundError
    as its cause; nothing reaches the caller's standard output, no figure is left, and no file is left in the
    working directory or the recipe's two directories."""
    import matplotlib.pyplot as plt

    from quicknxs.liqref import adapter

    raw, beams, work = tmp_path / "raw", tmp_path / "beams", tmp_path / "work"
    for directory in (raw, beams, work):
        directory.mkdir()
    monkeypatch.chdir(work)
    recipe = adapter.Recipe(runs=[RUNS[0]], experiment=EXPERIMENT, raw_directory=str(raw),
                            direct_beam_directory=str(beams),
                            settings={"DBname": ["made_up_db_1.txt"], "RB_Ymin": [120], "RB_Ymax": [140]})
    before = plt.get_fignums()
    capsys.readouterr()
    with pytest.raises(adapter.LiqrefError) as raised:
        adapter.reduce_recipe(recipe)
    assert isinstance(raised.value.__cause__, FileNotFoundError), raised.value.__cause__
    assert raised.value.run == RUNS[0] and str(RUNS[0]) in str(raised.value), str(raised.value)
    assert capsys.readouterr().out == ""
    assert plt.get_fignums() == before
    for directory in (raw, beams, work):
        assert os.listdir(str(directory)) == [], directory
