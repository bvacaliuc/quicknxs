"""A direct beam made from runs (quicknxs/liqref/beam_maker.py; K14, B1 to B9), the gate's leg for it
(gate/made_truth.py; B10) and the machinery's telling of a task (gate/rows.py, ``outcome_of``; B11): the pins that need
no facility. The library's maker is a stand-in that stands at ``beam_maker._library`` and writes its file as the maker
does (`np.savetxt` with the maker's header lines, direct_beam_maker.py), on made-up arrays. Every number and every name
here is made up and was checked against the exported reference before use.
"""
import errno
import os
import subprocess
import sys
import tempfile
import threading

import numpy as np
import pytest

EXPERIMENT = "IPTS-97581"
SET_RUNS = (86491, 86492, 86493)
PURPOSE = "liqref-cadmium-series"
CD_DEFAULT = "made-up-cd-mu.dat"

# The stand-in for the library, as a module that the gate's spawned worker can import too (T11): its directory is put
# on the path the workers inherit. ``library()`` is what ``beam_maker._library`` returns; ``task(task)`` installs it in
# a worker, in the way the environment variable QUICKNXS_TEST_MAKER_MODE says, and runs the leg's own task.
STANDIN = r'''
import errno
import os

import numpy as np

STATE = {}


def reset(angles, starts=None, cd_files=None, mode="identical", order=None, during=None, header=None,
          raise_log=None, raise_maker=None, figure=False):
    STATE.clear()
    STATE.update(angles=dict(angles), starts=dict(starts or {}), cd_files=dict(cd_files or {}), mode=mode,
                 order=order, during=during, header=header, raise_log=raise_log, raise_maker=raise_maker,
                 figure=figure, constructed=[], calls=[], log_calls=[], settings_calls=[], mu_read=[])
    return STATE


def _run_of(fname):
    return int(os.path.basename(str(fname))[len("REF_L_"):-len(".nxs.h5")])


def log_values(fname):
    run = _run_of(fname)
    STATE["log_calls"].append(run)
    if STATE.get("raise_log") is not None and STATE["raise_log"][0] == run:
        raise STATE["raise_log"][1]
    return {"tthd": np.float64(STATE["angles"][run]), "start_time": STATE["starts"].get(run, "2025-10-01T10:00:00")}


def settings(time):
    STATE["settings_calls"].append(time)
    return {"cd-attenuator-correction-file": STATE["cd_files"].get(time, STATE.get("cd_default"))}


class Maker:
    def __init__(self, experiment_id=None, NEXUSpath=None, savepath=None):  # noqa: N803 -- the library's names
        STATE["constructed"].append({"experiment_id": experiment_id, "NEXUSpath": NEXUSpath, "savepath": savepath})
        self.savepath = savepath

    def create_db(self, run_list, save_name, plot=True, mu_file=None, flip_atten=False, return_traces=False,
                  experiment_id=None):
        call = {"run_list": list(run_list), "run_types": [type(run) for run in run_list], "save_name": save_name,
                "plot": plot, "mu_file": mu_file, "flip_atten": flip_atten, "return_traces": return_traces,
                "experiment_id": experiment_id}
        STATE["calls"].append(call)
        if STATE.get("during"):
            STATE["during"](self, call)
        if mu_file is not None:
            with open(mu_file, "rb") as handle:
                STATE["mu_read"].append(handle.read())
        print("made up: the maker ran")
        if STATE.get("figure"):
            import matplotlib.pyplot as plt

            plt.figure()
        if STATE.get("raise_maker") is not None:
            raise STATE["raise_maker"]
        mode = STATE["mode"]
        direct = mu_file is None  # the leg's direct call of the library's maker hands no attenuation file
        order = STATE.get("order") or list(run_list)
        lam = np.array([2.5, 3.0, 3.5])
        intensity = np.array([10.0, 20.0, 15.0])
        if direct and mode == "nine":
            intensity = np.array([10.0, 20.00000000002, 15.0])
        if direct and mode == "differs":
            intensity = np.array([10.0, 20.0001, 15.0])
        error = np.array([1.0, 2.0, 1.5])
        tthd = STATE["angles"][order[-1]]
        header = {"Cd attenuator": "[0. 0.]", "db_runs": str(np.array(order)), "db_pixel": "142.25",
                  "db_pixel_err": "0.0", "tthd": "%.2f" % tthd, "tthd_err": "0.0"}
        if direct and mode == "tthd":
            header["tthd"] = "%.2f" % (tthd - 0.01)
        header.update(STATE.get("header") or {})
        traces = [(lam + index, intensity * (index + 1), np.int64(run)) for index, run in enumerate(order)]
        if mode != "no file":
            lines = ["Processed DB spectrum from spectrum maker"]
            lines += ["%s = %s" % (key, value) for key, value in header.items() if value is not None]
            lines += ["columns = lambda intensity error"]
            columns = (lam, intensity) if mode == "two columns" else (lam, intensity, error)
            os.makedirs(self.savepath, exist_ok=True)
            np.savetxt(os.path.join(self.savepath, save_name), np.column_stack(columns), header="\n".join(lines),
                       delimiter="\t")
        if return_traces:
            return lam, intensity, error, traces
        return lam, intensity, error


def library():
    from quicknxs.liqref import beam_maker

    return beam_maker.Library(Maker, log_values, settings, "0.0.0-made-up", "made-up-commit")


def task(made_task):
    """The leg's task in a spawned worker, with this stand-in in the library's place."""
    from gate import made_truth
    from quicknxs.liqref import beam_maker

    mode = os.environ.get("QUICKNXS_TEST_MAKER_MODE", "identical")
    raised = None
    if mode == "eio":
        raised = OSError(errno.EIO, "made up: could not read /mount/IPTS-97581/nexus/REF_L_86492.nxs.h5")
    elif mode == "eacces":
        raised = PermissionError(errno.EACCES, "made up: run 86492 of IPTS-97581 could not be opened")
    reset({run: 0.75 for run in made_task.runs}, mode=mode, raise_maker=raised)
    STATE["cd_default"] = os.environ["QUICKNXS_TEST_MAKER_CD"]
    beam_maker._library = library
    if mode == "saved":
        save = beam_maker.save_direct_beam

        def save_altered(made, directory, name=None):
            path = save(made, directory, name)
            with open(path, "rb") as handle:
                content = handle.read()
            with open(path, "wb") as handle:
                handle.write(content.replace(b"2.000000000000000000e+01", b"2.000100000000000000e+01"))
            return path

        beam_maker.save_direct_beam = save_altered
    return made_truth.make_and_compare(made_task)
'''


@pytest.fixture(scope="session")
def standin(tmp_path_factory):
    import importlib

    directory = tmp_path_factory.mktemp("maker-standin")
    (directory / "liqref_maker_standin.py").write_text(STANDIN)
    sys.path.insert(0, str(directory))
    return importlib.import_module("liqref_maker_standin")


@pytest.fixture
def maker(monkeypatch, standin):
    from quicknxs.liqref import beam_maker

    monkeypatch.setattr(beam_maker, "_library", standin.library)
    return beam_maker


@pytest.fixture
def place(tmp_path, monkeypatch):
    """A raw directory with made-up run files, a cadmium file, and a temporary root of the test's own."""
    raw = tmp_path / "raw"
    raw.mkdir()
    for run in (7, 8, 9) + SET_RUNS:
        (raw / ("REF_L_%d.nxs.h5" % run)).write_bytes(b"made up")
    cd = tmp_path / "cd" / CD_DEFAULT
    cd.parent.mkdir()
    cd.write_bytes(b"lambda mu\n1.0 2.0\n2.0 3.0\n")
    root = tmp_path / "tmproot"
    root.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(root))
    return {"raw": str(raw), "cd": str(cd), "root": str(root)}


def _state(standin, place, angles=None, **options):
    state = standin.reset(angles or {7: 0.75, 8: 0.75, 9: 0.75}, **options)
    state["cd_default"] = place["cd"]
    return state


def _bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def _refused(call, says=""):
    from quicknxs.liqref.adapter import LiqrefError

    with pytest.raises(LiqrefError) as raised:
        call()
    assert says in str(raised.value), (says, str(raised.value))
    return raised.value


# ------------------------------------------------------------------------------------------------ T1
CLEAN_IMPORT = r"""
import os, sys
home = os.environ["HOME"]
before = sorted(os.listdir(home)), sorted(os.listdir("."))
import quicknxs.liqref.beam_maker
after = sorted(os.listdir(home)), sorted(os.listdir("."))
banned = sorted(m for m in sys.modules if m.split(".")[0] in ("PyQt5", "PyQt6", "PySide2", "PySide6", "mantid",
                                                             "lr_reduction")
                or m in ("quicknxs.config", "matplotlib.pyplot") or m.startswith("quicknxs.config."))
print("files", before == after)
print("banned", banned)
"""


@pytest.mark.timeout(120)
def test_import_is_clean(tmp_path):
    """T1 (B1): in a child process whose home and working directory are a scratch directory, importing the module
    leaves Qt, quicknxs.config, mantid, the library and pyplot out of the loaded modules and creates no file."""
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-c", CLEAN_IMPORT], cwd=str(home), env=env, capture_output=True,
                          text=True, timeout=100)
    assert done.returncode == 0, done.stderr[-2000:]
    lines = dict(line.split(" ", 1) for line in done.stdout.splitlines() if " " in line)
    assert lines["files"] == "True" and lines["banned"] == "[]", lines


# ------------------------------------------------------------------------------------------------ T2
@pytest.mark.timeout(60)
def test_what_is_refused_before_the_library(tmp_path, maker, standin, place, monkeypatch):
    """T2 (B2): each value is refused as K2's error without a cause; the stand-in is neither constructed nor asked for
    a log; no directory is made under the temporary root; the raw directory is not listed (the listing calls are
    counted, and the count is shown to rise when the test lists it)."""
    listed = []
    real_listdir, real_scandir = os.listdir, os.scandir

    def listdir(path="."):
        listed.append(path if isinstance(path, int) else os.fspath(path))  # a descriptor too (shutil.rmtree)
        return real_listdir(path)

    def scandir(path="."):
        listed.append(path if isinstance(path, int) else os.fspath(path))
        return real_scandir(path)

    monkeypatch.setattr(os, "listdir", listdir)
    monkeypatch.setattr(os, "scandir", scandir)
    os.listdir(place["raw"])
    assert listed == [place["raw"]]
    del listed[:]
    state = _state(standin, place)
    raw, a_file = place["raw"], os.path.join(place["raw"], "REF_L_7.nxs.h5")
    (tmp_path / "a-directory").mkdir()
    for run in (0, -1, 1):  # so that a run's own refusal, and not its file's, is what refuses these values
        with open(os.path.join(raw, "REF_L_%d.nxs.h5" % run), "wb") as handle:
            handle.write(b"made up")
    monkeypatch.chdir(raw)  # so that "" as the raw directory would find the run's file, if (d) let it through
    whole = "a run is a whole number above zero"
    calls = [(([], raw), {}, "no runs")]  # (a)
    calls += [(([run], raw), {}, whole) for run in (0, -1, 1.0, "7", True, None)]  # (b)
    calls += [(([7, 8, 7], raw), {}, "a run given twice: 7")]  # (c)
    calls += [(([7], directory), {}, "the raw directory is not a directory") for directory in (None, "", a_file)]  # (d)
    calls += [(([3, 7], raw), {}, "run 3: its file"), (([7, 3], raw), {}, "run 3: its file")]  # (e)
    calls += [(([7], raw), {"name": name}, "not a file's name")  # (f)
              for name in ("a/b", os.path.abspath("x"), "..", "", "a\x00b")]
    calls += [(([7], raw), {"attenuation_file": given}, "the attenuation file given is not a file")  # (g)
              for given in (str(tmp_path / "absent.dat"), str(tmp_path / "a-directory"))]
    for args, named, says in calls:
        error = _refused(lambda args=args, named=named: maker.make_direct_beam(*args, **named), says)
        assert error.__cause__ is None, (args, named, error.__cause__)
    assert listed == [], listed  # the raw directory was not listed (nor any other)
    assert state["constructed"] == [] and state["log_calls"] == [] and state["settings_calls"] == []
    assert real_listdir(place["root"]) == [], real_listdir(place["root"])
    made = maker.make_direct_beam([np.int64(7)], raw)  # numpy's whole number is taken
    assert made.runs == (7,) and type(made.runs[0]) is int


# ------------------------------------------------------------------------------------------------ T3
@pytest.mark.timeout(60)
def test_runs_of_one_angle(maker, standin, place):
    """T3 (B3): runs of one angle within SAME_ANGLE, a difference at the bound taken by the tolerance; runs of two
    angles refused with each run and its angle in the order given; the ends compared, not the neighbours; an angle that
    is not a finite number refused, the run named; one run; the reader asked once for each run."""
    raw = place["raw"]
    assert maker.SAME_ANGLE == 0.01 and maker.ANGLE_TOLERANCE == 1e-9 and "proposed" in maker.RULE_STATUS
    for angles in ({7: 4.0, 8: 4.0}, {7: 4.0, 8: 4.01}, {7: 0.29, 8: 0.30}):
        state = _state(standin, place, angles)
        made = maker.make_direct_beam([7, 8], raw)
        assert state["log_calls"] == [7, 8] and len(state["calls"]) == 1, angles
        assert dict(made.angles) == angles
    assert 0.30 - 0.29 > 0.01  # the difference a binary number holds is a little more than the bound
    state = _state(standin, place, {7: 4.0, 8: 4.011})
    error = str(_refused(lambda: maker.make_direct_beam([7, 8], raw), "run 7 at 4.000"))
    assert "run 8 at 4.011" in error and error.index("run 7 at 4.000") < error.index("run 8 at 4.011"), error
    assert state["calls"] == []
    state = _state(standin, place, {7: 0.0, 8: 0.008, 9: 0.016})
    _refused(lambda: maker.make_direct_beam([7, 8, 9], raw), "run 9 at 0.016")
    for value in (float("nan"), float("inf")):
        state = _state(standin, place, {7: 0.75, 8: value})
        _refused(lambda: maker.make_direct_beam([7, 8], raw), "run 8: its detector angle is not a finite number")
        assert state["calls"] == []
    state = _state(standin, place, {7: 0.75})
    maker.make_direct_beam([7], raw)
    assert state["log_calls"] == [7]


# ------------------------------------------------------------------------------------------------ T4
@pytest.mark.timeout(60)
def test_the_call_of_the_maker(maker, standin, place, monkeypatch):
    """T4 (B4): the maker constructed with the raw directory, a scratch directory and no experiment; called once with
    the runs as Python ints in the order given, a file name, no plot, the copy of the cadmium data, flip_atten as
    given, the traces asked for and no experiment; one library call at a time with K2's reductions, both ways."""
    from quicknxs.liqref import adapter

    raw = place["raw"]
    state = _state(standin, place)
    made = maker.make_direct_beam([np.int64(9), 7, 8], raw, flip_attenuators=True)
    (built,) = state["constructed"]
    assert built["experiment_id"] is None and built["NEXUSpath"] == raw, built
    assert os.path.dirname(built["savepath"]).startswith(place["root"]), built
    (call,) = state["calls"]
    assert call["run_list"] == [9, 7, 8] and call["run_types"] == [int, int, int], call
    assert call["save_name"] == made.beam.origin.name and call["plot"] is False and call["flip_atten"] is True
    assert call["return_traces"] is True and call["experiment_id"] is None, call
    assert call["mu_file"] != place["cd"] and call["mu_file"].startswith(place["root"]), call
    # a making started while a reduction holds the lock waits for it
    held, release, reached = threading.Event(), threading.Event(), []

    def reduction_library():
        reached.append("reduction")
        held.set()
        release.wait(20)
        raise RuntimeError("made up: the reduction ends here")

    monkeypatch.setattr(adapter, "_library", reduction_library)
    state = _state(standin, place, during=lambda _maker, _call: reached.append("maker"))
    real_log = standin.log_values
    monkeypatch.setattr(standin, "log_values", lambda fname: (reached.append("reader"), real_log(fname))[1])
    reduction = threading.Thread(target=lambda: _quietly(lambda: adapter.reduce_recipe(_recipe(raw))))
    reduction.start()
    assert held.wait(20)
    making = threading.Thread(target=lambda: maker.make_direct_beam([7], raw))
    making.start()
    making.join(1.0)
    assert reached == ["reduction"] and making.is_alive(), reached
    release.set()
    reduction.join(20)
    making.join(20)
    assert reached == ["reduction", "reader", "maker"], reached
    # and a reduction started while a making holds the lock waits for it
    del reached[:]
    held.clear()
    release.clear()

    def holding(_maker, _call):
        reached.append("maker")
        held.set()
        release.wait(20)

    def reduction_reached():
        reached.append("reduction")
        raise RuntimeError("made up: the reduction ends here")

    monkeypatch.setattr(adapter, "_library", reduction_reached)
    state = _state(standin, place, during=holding)
    making = threading.Thread(target=lambda: maker.make_direct_beam([7], raw))
    making.start()
    assert held.wait(20)
    reduction = threading.Thread(target=lambda: _quietly(lambda: adapter.reduce_recipe(_recipe(raw))))
    reduction.start()
    reduction.join(1.0)
    assert "reduction" not in reached and reduction.is_alive(), reached
    release.set()
    making.join(20)
    reduction.join(20)
    assert reached == ["reader", "maker", "reduction"], reached


def _quietly(call):
    try:
        call()
    except Exception:  # noqa: BLE001 -- the made-up reduction ends by raising
        pass


def _recipe(raw):
    from quicknxs.liqref.adapter import Recipe

    return Recipe(runs=[7], settings={}, experiment=EXPERIMENT, raw_directory=raw, direct_beam_directory=raw)


# ------------------------------------------------------------------------------------------------ T5
@pytest.mark.timeout(60)
def test_the_cadmium_data_are_what_was_hashed(tmp_path, maker, standin, place):
    """T5 (B5): not given, the runs naming one file (the settings asked once for each run, with its start time); two
    runs naming two files (refused, both named); given; the file written again on disk after it was read (the maker
    reads the first content); absent (the cause is FileNotFoundError); a directory."""
    import hashlib

    raw = place["raw"]
    state = _state(standin, place, starts={7: "2025-10-01T10:00:00", 8: "2025-10-02T10:00:00"})
    made = maker.make_direct_beam([7, 8], raw)
    assert state["settings_calls"] == ["2025-10-01T10:00:00", "2025-10-02T10:00:00"], state["settings_calls"]
    with open(place["cd"], "rb") as handle:
        content = handle.read()
    record = made.attenuation
    assert (record.path, record.sha1, record.size, record.given) == \
        (place["cd"], hashlib.sha1(content).hexdigest(), len(content), False), record
    other = tmp_path / "cd" / "made-up-cd-mu-other.dat"
    other.write_bytes(b"lambda mu\n1.0 9.0\n")
    state = _state(standin, place, starts={7: "t-one", 8: "t-two"}, cd_files={"t-one": place["cd"],
                                                                              "t-two": str(other)})
    error = str(_refused(lambda: maker.make_direct_beam([7, 8], raw), place["cd"]))
    assert str(other) in error and state["calls"] == [], error
    state = _state(standin, place)
    made = maker.make_direct_beam([7], raw, attenuation_file=str(other))
    assert made.attenuation.path == str(other) and made.attenuation.given is True
    assert state["settings_calls"] == [] and state["mu_read"] == [other.read_bytes()]

    def rewrite(_maker, _call):
        with open(place["cd"], "wb") as handle:
            handle.write(b"lambda mu\n5.0 5.0\n")

    state = _state(standin, place, during=rewrite)
    made = maker.make_direct_beam([7], raw)
    with open(place["cd"], "rb") as handle:
        assert handle.read() != content  # the file on disk did change
    assert state["mu_read"] == [content] and made.attenuation.sha1 == hashlib.sha1(content).hexdigest()
    os.remove(place["cd"])
    _state(standin, place)
    error = _refused(lambda: maker.make_direct_beam([7], raw), "can be given")
    assert isinstance(error.__cause__, FileNotFoundError), error.__cause__
    os.makedirs(place["cd"])
    error = _refused(lambda: maker.make_direct_beam([7], raw), "can be given")
    assert isinstance(error.__cause__, IsADirectoryError), error.__cause__


# ------------------------------------------------------------------------------------------------ T6
@pytest.mark.timeout(60)
def test_the_object_is_the_makers_file(maker, standin, place, monkeypatch):
    """T6 (B6): the object read from the maker's file with K5's reader, with an origin of its own: the name given, or
    DB_<run>.txt and DB_<lowest>-<highest>.txt; no path, no time; the content the maker's bytes; K2's error when the
    maker leaves no file, a file K5 refuses, one without the direct pixel or the angle, or with either not finite."""
    import hashlib

    raw = place["raw"]
    seen = {}
    real = standin.Maker.create_db

    def create_db(self, run_list, save_name, **named):
        out = real(self, run_list, save_name, **named)
        seen["content"] = _bytes(os.path.join(self.savepath, save_name))  # the maker's bytes, before the scratch goes
        return out

    _state(standin, place)
    monkeypatch.setattr(standin.Maker, "create_db", create_db)
    made = maker.make_direct_beam([7], raw, name="made-up-beam.txt")
    monkeypatch.setattr(standin.Maker, "create_db", real)
    content = seen["content"]
    assert made.beam.content == content and made.beam.origin.name == "made-up-beam.txt"
    origin = made.beam.origin
    assert (origin.path, origin.mtime, origin.sha1, origin.size) == (None, None, hashlib.sha1(content).hexdigest(),
                                                                     len(content)), origin
    assert origin.db_runs == made.beam.db_runs and made.beam.db_pixel == 142.25
    _state(standin, place)
    assert maker.make_direct_beam([7], raw).beam.origin.name == "DB_7.txt"
    _state(standin, place)
    assert maker.make_direct_beam([9, 7, 8], raw).beam.origin.name == "DB_7-9.txt"
    for options, says in (({"mode": "no file"}, "no file"), ({"mode": "two columns"}, ""),
                          ({"header": {"db_pixel": None}}, "direct pixel"), ({"header": {"tthd": None}}, "angle"),
                          ({"header": {"db_pixel": "nan"}}, "direct pixel"), ({"header": {"tthd": "inf"}}, "angle")):
        _state(standin, place, **options)
        _refused(lambda: maker.make_direct_beam([7], raw), says)


# ------------------------------------------------------------------------------------------------ T7
@pytest.mark.timeout(60)
def test_what_the_result_holds(maker, standin, place):
    """T7 (B7): plain data, no type of the library's: the beam, the runs as given, the maker's order from its traces,
    each run's angle, each trace as copies, the cadmium record, flip_attenuators, the library's version and the copy's
    commit, what the library printed."""
    raw = place["raw"]
    state = _state(standin, place, {7: 0.75, 8: 0.751, 9: 0.752}, order=[8, 9, 7])
    made = maker.make_direct_beam([7, 9, 8], raw, flip_attenuators=True)
    assert made.runs == (7, 9, 8) and made.order == (8, 9, 7), (made.runs, made.order)
    assert made.angles == ((7, 0.75), (9, 0.752), (8, 0.751)) and all(type(angle) is float for _r, angle in made.angles)
    assert [trace.run for trace in made.traces] == [8, 9, 7] and all(type(trace.run) is int for trace in made.traces)
    assert made.flip_attenuators is True and made.version == "0.0.0-made-up" and made.commit == "made-up-commit"
    assert "made up: the maker ran" in made.printed and len(state["calls"]) == 1
    assert (made.traces[0].wavelength == np.array([2.5, 3.0, 3.5])).all()
    assert (made.traces[1].intensity == np.array([20.0, 40.0, 30.0])).all()
    for trace in made.traces:
        assert type(trace.wavelength) is np.ndarray and type(trace.intensity) is np.ndarray
    record = made.attenuation
    assert (record.path, record.given) == (place["cd"], False) and type(record.size) is int


@pytest.mark.timeout(60)
def test_the_result_holds_copies(maker, standin, place, monkeypatch):
    """T7 (B7): an array of the stand-in changed after the call, and the result's unchanged."""
    raw = place["raw"]
    _state(standin, place)
    kept = {}
    real = standin.Maker.create_db

    def create_db(self, *args, **named):
        out = real(self, *args, **named)
        kept["traces"] = out[3]
        return out

    monkeypatch.setattr(standin.Maker, "create_db", create_db)
    made = maker.make_direct_beam([7, 8], raw)
    before = made.traces[0].wavelength.copy(), made.traces[0].intensity.copy()
    kept["traces"][0][0][:] = -7.0
    kept["traces"][0][1][:] = -7.0
    assert (made.traces[0].wavelength == before[0]).all() and (made.traces[0].intensity == before[1]).all()


# ------------------------------------------------------------------------------------------------ T8
@pytest.mark.timeout(60)
def test_errors_output_figures_scratch(maker, standin, place, capsys, monkeypatch):
    """T8 (B8): the maker raising ValueError, and an OSError with EIO (found in the chain by K1's describe);
    KeyboardInterrupt coming through as itself; the reader raising KeyError for the second run (the error's run); a
    printed line kept from the caller's output; a figure closed; the scratch directory absent after each of five ways
    of returning (and there during the call)."""
    import matplotlib.pyplot as plt

    from gate import rows

    raw = place["raw"]
    during = []

    def look(made_by, _call):
        during.append(os.path.isdir(os.path.dirname(made_by.savepath)))

    _state(standin, place, raise_maker=ValueError("made up: no points left"), during=look)
    error = _refused(lambda: maker.make_direct_beam([7], raw), "no points left")
    assert isinstance(error.__cause__, ValueError)
    _state(standin, place, raise_maker=OSError(errno.EIO, "made up"), during=look)
    error = _refused(lambda: maker.make_direct_beam([7], raw))
    assert errno.EIO in [link["errno"] for link in rows.describe(error)["chain"]]
    _state(standin, place, raise_maker=KeyboardInterrupt(), during=look)
    with pytest.raises(KeyboardInterrupt):
        maker.make_direct_beam([7], raw)
    _state(standin, place, raise_log=(8, KeyError("made up")))
    error = _refused(lambda: maker.make_direct_beam([7, 8], raw))
    assert error.run == 8 and isinstance(error.__cause__, KeyError), (error.run, error.__cause__)
    figures = set(plt.get_fignums())
    _state(standin, place, figure=True, during=look)
    capsys.readouterr()
    made = maker.make_direct_beam([7], raw)
    assert "made up: the maker ran" not in capsys.readouterr().out and "the maker ran" in made.printed
    assert set(plt.get_fignums()) == figures
    real_log = standin.log_values
    monkeypatch.setattr(standin, "log_values", lambda fname: (during.append(bool(os.listdir(place["root"]))),
                                                              real_log(fname))[1])
    _state(standin, place, {7: 0.75, 8: 0.9})  # a refusal of B3
    _refused(lambda: maker.make_direct_beam([7, 8], raw), "run 8 at 0.900")
    _state(standin, place, starts={7: "t-one", 8: "t-two"}, cd_files={"t-one": place["cd"], "t-two": "other"})
    _refused(lambda: maker.make_direct_beam([7, 8], raw), "other")  # a refusal of B5
    monkeypatch.setattr(standin, "log_values", real_log)
    _state(standin, place, mode="no file", during=look)
    _refused(lambda: maker.make_direct_beam([7], raw))  # a refusal of B6
    assert during and all(during), during
    assert os.listdir(place["root"]) == [], os.listdir(place["root"])


# ------------------------------------------------------------------------------------------------ T9
def _listing(directory):
    return sorted((name, os.stat(os.path.join(directory, name)).st_size,
                   os.stat(os.path.join(directory, name)).st_mtime_ns) for name in os.listdir(directory))


@pytest.mark.timeout(60)
def test_making_writes_nothing(tmp_path, maker, standin, place, monkeypatch):
    """T9 (B9, making): the raw directory, the working directory and the cadmium file's directory, listed with each
    file's size and time before and after, are equal (and the listing differs when a file is added)."""
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    places = (place["raw"], str(work), os.path.dirname(place["cd"]))
    before = [_listing(directory) for directory in places]
    (work / "added").write_text("made up")
    assert _listing(str(work)) != before[1]
    os.remove(str(work / "added"))
    _state(standin, place)
    maker.make_direct_beam([7, 8], place["raw"])
    assert [_listing(directory) for directory in places] == before


# ------------------------------------------------------------------------------------------------ T10
@pytest.mark.timeout(60)
def test_saving_writes_one_file_and_over_nothing(tmp_path, maker, standin, place):
    """T10 (B9, saving): the file's bytes the content; another name; a directory that does not exist (refused, still
    not there); a name already there as a file, a directory and a dangling link (refused); a name with a directory in
    it (refused); the object handed in unchanged."""
    _state(standin, place)
    made = maker.make_direct_beam([7], place["raw"])
    origin = made.beam.origin
    out = tmp_path / "out"
    out.mkdir()
    path = maker.save_direct_beam(made, str(out))
    assert path == str(out / "DB_7.txt") and _bytes(path) == made.beam.content
    path = maker.save_direct_beam(made, str(out), name="made-up-other.txt")
    assert path == str(out / "made-up-other.txt") and _bytes(path) == made.beam.content
    assert made.beam.origin == origin and made.beam.origin.name == "DB_7.txt"
    _refused(lambda: maker.save_direct_beam(made, str(tmp_path / "absent")))
    assert not os.path.exists(str(tmp_path / "absent"))
    for there in ("a-file", "a-directory", "a-link"):
        target = out / there
        if there == "a-file":
            target.write_text("made up")
        elif there == "a-directory":
            target.mkdir()
        else:
            os.symlink(str(tmp_path / "nowhere"), str(target))
        before = os.lstat(str(target))
        _refused(lambda there=there: maker.save_direct_beam(made, str(out), name=there))
        assert os.lstat(str(target)) == before
    (out / "sub").mkdir()  # so that the name would be written, if the rule for a name let it through
    _refused(lambda: maker.save_direct_beam(made, str(out), name="sub/b.txt"), "not a file's name")
    assert os.listdir(str(out / "sub")) == []


# ------------------------------------------------------------------------------------------------ T11
def _made_reference(tmp_path, with_set=True, runs=SET_RUNS):
    reference = tmp_path / "reference"
    (reference / "reference").mkdir(parents=True)
    lines = ["\t".join(("purpose", "instrument", "experiment", "runs", "direct_beam_experiment", "direct_beam_runs",
                        "what_a_test_does_with_it")),
             "made-up-other\tREF_L\t%s\t1\t\t\tmade up" % EXPERIMENT]
    if with_set:
        lines.append("%s\tREF_L\t%s\t%s\t\t\tmade up" % (PURPOSE, EXPERIMENT, ",".join(str(run) for run in runs)))
    (reference / "reference" / "test-runs.tsv").write_text("\n".join(lines) + "\n")
    mount = tmp_path / "SNS"
    nexus = mount / "REF_L" / EXPERIMENT / "nexus"
    nexus.mkdir(parents=True)
    for run in runs:
        (nexus / ("REF_L_%d.nxs.h5" % run)).write_bytes(b"made up")
    return str(reference), str(mount)


def _tokens_in(text):
    return [token for token in [str(run) for run in SET_RUNS] + [EXPERIMENT, "97581", "REF_L_", ".nxs.h5", "DB_",
                                                                 CD_DEFAULT] if token in text]


@pytest.mark.timeout(300)
def test_the_legs_task_and_its_telling(tmp_path, standin, place, monkeypatch):
    """T11 (B10): with the stand-in in a spawned worker, on a made-up set under a made-up mount: both forms identical;
    equal to nine digits; the library's file differing within nine digits (a mismatch that says which comparison); in
    the header's tthd only; the maker raising EIO (a host error) and EACCES (a failed set); a reference without the
    set (cannot run); the texts read for the made-up runs, experiment and file names."""
    from gate import made_truth, runner
    from gate.legs import direct_beam_from_runs

    assert (direct_beam_from_runs.NAME, direct_beam_from_runs.ORDER) == ("direct-beam-from-runs", 31)
    reference, mount = _made_reference(tmp_path)
    monkeypatch.setenv("QUICKNXS_TEST_MAKER_CD", place["cd"])
    ctx = runner.Context(repo=str(tmp_path / "repo"), reference=reference, data_root=mount, jobs=1, row_bound=120)
    seen = {}
    for mode in ("identical", "nine", "differs", "tthd", "eio", "eacces"):
        monkeypatch.setenv("QUICKNXS_TEST_MAKER_MODE", mode)
        try:
            seen[mode] = made_truth.run_leg(ctx, task=standin.task)
        except runner.HostError as error:
            seen[mode] = error
    assert seen["identical"].passed and "2 identical" in seen["identical"].summary, seen["identical"].summary
    assert seen["nine"].passed and "equal to nine digits" in seen["nine"].summary, seen["nine"].summary
    for mode, says in (("differs", "rows of numbers"), ("tthd", "tthd")):
        result = seen[mode]
        assert not result.passed and len(result.details) == 2, (mode, result.details)
        assert all(says in detail and PURPOSE in detail for detail in result.details), (mode, result.details)
        assert not any(_tokens_in(detail) for detail in result.details), (mode, result.details)
        assert all("db_pixel" not in detail for detail in result.details) or mode != "tthd", result.details
    own = {}
    from quicknxs.liqref import beam_maker

    for mode in ("differs", "tthd", "saved"):  # the texts the task itself returns, before any redaction
        monkeypatch.setenv("QUICKNXS_TEST_MAKER_MODE", mode)
        monkeypatch.setattr(beam_maker, "_library", beam_maker._library)
        monkeypatch.setattr(beam_maker, "save_direct_beam", beam_maker.save_direct_beam)
        scratch = tmp_path / ("task-" + mode)
        own[mode] = standin.task(made_truth.Task("the set %s" % PURPOSE, SET_RUNS,
                                                 os.path.join(mount, "REF_L", EXPERIMENT, "nexus"), str(scratch)))
        assert own[mode][0] == "differs" and PURPOSE in own[mode][1] and not _tokens_in(own[mode][1]), own[mode]
        assert not any(character.isdigit() for character in own[mode][1]), own[mode]
    assert "the saved file" in own["saved"][1] and "the made direct beam" not in own["saved"][1], own["saved"]
    assert "the made direct beam" in own["differs"][1] and "rows of numbers" not in own["tthd"][1], own
    assert isinstance(seen["eio"], runner.HostError) and "EIO" in str(seen["eio"]), seen["eio"]
    assert not _tokens_in(str(seen["eio"]).replace(mount, "")), str(seen["eio"])
    failed = seen["eacces"]
    assert not failed.passed and all("PermissionError" in detail and "EACCES" in detail
                                     for detail in failed.details), failed.details
    raw_message = str(PermissionError(errno.EACCES, "made up: run 86492 of IPTS-97581 could not be opened"))
    assert "86492" in raw_message and EXPERIMENT in raw_message  # what the leg was given held them
    assert not any(_tokens_in(detail) for detail in failed.details), failed.details
    reference, _mount = _made_reference(tmp_path / "without", with_set=False)
    with pytest.raises(runner.CannotRun):
        made_truth.run_leg(runner.Context(repo=str(tmp_path / "repo"), reference=reference, data_root=mount, jobs=1),
                           task=standin.task)
    reference, _mount = _made_reference(tmp_path / "no-runs", runs=())
    with pytest.raises(runner.CannotRun):
        made_truth.run_leg(runner.Context(repo=str(tmp_path / "repo"), reference=reference, data_root=mount, jobs=1),
                           task=standin.task)


# ------------------------------------------------------------------------------------------------ T12
def _described(*links, message="made up"):
    return {"type": links[0][0] if links else "KeyError", "message": message,
            "chain": [{"type": kind, "errno": number, "filename": False} for kind, number in links]
            or [{"type": "KeyError", "errno": None, "filename": False}]}


@pytest.mark.timeout(60)
def test_the_machinery_tells_any_task():
    """T12 (B11): each line of the table, by outcome and by text."""
    from gate import rows

    label = "the made-up task"
    tell = rows.outcome_of
    assert tell(label, "ok", ("identical", None), None) == ("identical", None)
    assert tell(label, "ok", ("differs", "%s: 12345 differs" % label), None) == ("differs", "%s: <n> differs" % label)
    for state in ("answers", "silent", None):
        assert tell(label, "raised", _described(("LiqrefError", None), ("OSError", errno.EIO)), state) == \
            ("host", "%s: LiqrefError (EIO)" % label)
        assert tell(label, "raised", _described(("PermissionError", errno.EACCES), message="run 86492 denied"),
                    state) == ("failed", "%s: PermissionError (EACCES): run <n> denied" % label)
    assert tell(label, "raised", _described(message="IPTS-97581 gone"), "answers") == \
        ("failed", "%s: KeyError: IPTS-<n> gone" % label)
    for state, said in (("absent", "is absent"), ("error", "raised an error"), ("silent", "did not answer")):
        assert tell(label, "raised", _described(), state) == \
            ("host", "%s: KeyError, and the directory it was reading %s" % (label, said))
        assert tell(label, "timeout", 600.0, state) == \
            ("host", "%s: did not end within 600 s, and the directory it was reading %s" % (label, said))
    assert tell(label, "timeout", 600.0, "answers") == ("failed", "%s: did not end within 600 s" % label)
    assert tell(label, "died", -9, None) == ("failed", "%s: its worker died (exit code -9)" % label)


# ------------------------------------------------------------------------------------------------ v2
class _Standing:
    """A file stood in the place of the one the module writes: the error of the system at its open, its write or
    its close."""

    def __init__(self, at):
        self.at = at
        if at == "open":
            raise OSError(errno.ENOSPC, "made up: no space left")

    def write(self, data):
        if self.at == "write":
            raise OSError(errno.ENOSPC, "made up: no space left")
        return len(data)

    def close(self):
        if self.at == "close":
            raise OSError(errno.EIO, "made up: input/output error")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


COPY_LIMITED = r"""
import os, resource, signal, sys
sys.path.insert(0, sys.argv[1])
import liqref_maker_standin as standin
from quicknxs.liqref import beam_maker
from quicknxs.liqref.adapter import LiqrefError
beam_maker._library = standin.library
standin.reset({7: 0.75})
standin.STATE["cd_default"] = sys.argv[3]
import matplotlib.pyplot  # noqa: F401 -- loaded before the limit, as the module loads it
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
resource.setrlimit(resource.RLIMIT_FSIZE, (int(sys.argv[4]), int(sys.argv[4])))
try:
    beam_maker.make_direct_beam([7], sys.argv[2])
    print("made")
except LiqrefError as error:
    cause = error.__cause__
    print("refused |", type(cause).__name__ if cause else None, "|", cause)
"""


@pytest.mark.timeout(120)
def test_v2_the_copy_of_the_cadmium_data_is_held_to_the_one_error(tmp_path, maker, standin, place, monkeypatch):
    """T8 (v2; B5, B8, D-9): an error of the system put into the opening, the writing and the closing of the copy
    (a file stood in the place of the one the module writes): K2's error, the system's its cause, no scratch
    directory afterwards; the same from the system itself, in a child limited below the cadmium file's size with
    the signal ignored: K2's error whose cause says the file is too large."""
    import builtins

    real_open = builtins.open
    for at in ("open", "write", "close"):
        _state(standin, place)

        def opened(file, *args, at=at, **named):
            if not isinstance(file, int) and os.path.basename(os.fspath(file)) == "cadmium-attenuation.dat":
                return _Standing(at)
            return real_open(file, *args, **named)

        with monkeypatch.context() as patch:
            patch.setattr(builtins, "open", opened)
            error = _refused(lambda: maker.make_direct_beam([7], place["raw"]))
        assert isinstance(error.__cause__, OSError), (at, error.__cause__)
        assert os.listdir(place["root"]) == [], (at, os.listdir(place["root"]))
    large = tmp_path / "large-cd.dat"
    large.write_bytes(b"lambda mu\n" + b"1.0 2.0\n" * 2048)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", TMPDIR=place["root"])
    done = subprocess.run([sys.executable, "-c", COPY_LIMITED, os.path.dirname(standin.__file__), place["raw"],
                           str(large), "4096"], capture_output=True, text=True, timeout=100, env=env)
    assert done.stdout.startswith("refused | OSError |") and "too large" in done.stdout, (done.stdout,
                                                                                         done.stderr[-1500:])


SAVE_LIMITED = r"""
import os, pickle, resource, signal, sys
with open(sys.argv[1], "rb") as handle:
    made = pickle.load(handle)
from quicknxs.liqref import beam_maker
from quicknxs.liqref.adapter import LiqrefError
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
resource.setrlimit(resource.RLIMIT_FSIZE, (int(sys.argv[3]), int(sys.argv[3])))
try:
    beam_maker.save_direct_beam(made, sys.argv[2])
    print("saved")
except LiqrefError as error:
    cause = error.__cause__
    print("refused |", type(cause).__name__ if cause else None, "|", cause)
"""


@pytest.mark.timeout(120)
def test_v2_a_save_puts_the_whole_file_or_nothing(tmp_path, maker, standin, place, monkeypatch):
    """T10 (v2; B9, D-5, D-6): a save whose writing fails part way (a child limited below the content's size): K2's
    error with the system's as its cause, no file of the name and no other new file, then the same save succeeds; a
    file of the name that appears just before the link: refused, its bytes kept, no made-up name left; a filesystem
    that refuses the link: K2's error, nothing left; the saved file's mode is that of a file made with Python's
    `open` there; a beam whose own name holds a directory: refused, nothing written."""
    import dataclasses
    import pickle

    _state(standin, place)
    made = maker.make_direct_beam([7], place["raw"])
    content = made.beam.content
    out = tmp_path / "out"
    out.mkdir()
    pickled = tmp_path / "made.pickle"
    pickled.write_bytes(pickle.dumps(made))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-c", SAVE_LIMITED, str(pickled), str(out), str(len(content) // 2)],
                          capture_output=True, text=True, timeout=100, env=env)
    assert done.stdout.startswith("refused | OSError |"), (done.stdout, done.stderr[-1500:])
    assert os.listdir(str(out)) == [], os.listdir(str(out))
    path = maker.save_direct_beam(made, str(out))
    assert path == str(out / "DB_7.txt") and _bytes(path) == content and os.listdir(str(out)) == ["DB_7.txt"]
    reference = out / "made-by-open.txt"
    with open(str(reference), "wb") as handle:
        handle.write(b"made up")
    assert os.stat(path).st_mode == os.stat(str(reference)).st_mode
    raced = tmp_path / "raced"
    raced.mkdir()
    real_link = os.link

    def link_after_another(source, target, *args, **named):
        with open(target, "wb") as handle:
            handle.write(b"made up: another file of the name")
        return real_link(source, target, *args, **named)

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", link_after_another)
        _refused(lambda: maker.save_direct_beam(made, str(raced)))
    assert os.listdir(str(raced)) == ["DB_7.txt"] and _bytes(str(raced / "DB_7.txt")) == \
        b"made up: another file of the name"
    refused = tmp_path / "no-links"
    refused.mkdir()

    def no_link(*args, **named):
        raise OSError(errno.EPERM, "made up: this filesystem makes no links")

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", no_link)
        error = _refused(lambda: maker.save_direct_beam(made, str(refused)))
    assert isinstance(error.__cause__, OSError) and error.__cause__.errno == errno.EPERM, error.__cause__
    assert os.listdir(str(refused)) == [], os.listdir(str(refused))
    nested = tmp_path / "nested"
    (nested / "sub").mkdir(parents=True)
    odd = dataclasses.replace(made, beam=dataclasses.replace(
        made.beam, origin=dataclasses.replace(made.beam.origin, name="sub/b.txt")))
    _refused(lambda: maker.save_direct_beam(odd, str(nested)), "not a file's name")
    assert os.listdir(str(nested)) == ["sub"] and os.listdir(str(nested / "sub")) == []


@pytest.mark.timeout(60)
def test_v2_the_angles_flip_the_lock_and_one_open(maker, standin, place, monkeypatch):
    """T3, T4, T5 (v2; B3, B4, B5): runs given with the largest angle first and the smallest second (refused); 8 then
    7 at 4.011 and 4.000 (the text in the order given); flip_attenuators false reaches the maker as false; between
    the last run's logs and the maker, K2's lock is held (another thread does not get it without waiting); the
    cadmium file opened once."""
    import builtins

    from quicknxs.liqref import adapter

    raw = place["raw"]
    _state(standin, place, {7: 0.016, 8: 0.0, 9: 0.008})
    _refused(lambda: maker.make_direct_beam([7, 8, 9], raw), "run 7 at 0.016, run 8 at 0.000, run 9 at 0.008")
    _state(standin, place, {7: 4.0, 8: 4.011})
    error = str(_refused(lambda: maker.make_direct_beam([8, 7], raw), "run 8 at 4.011"))
    assert error.index("run 8 at 4.011") < error.index("run 7 at 4.000"), error
    state = _state(standin, place)
    maker.make_direct_beam([7], raw, flip_attenuators=False)
    assert state["calls"][0]["flip_atten"] is False
    taken, real_settings = [], standin.settings

    def settings(time):
        box = []
        thread = threading.Thread(target=lambda: box.append(adapter._LOCK.acquire(blocking=False)))
        thread.start()
        thread.join(5)
        if box and box[0]:
            adapter._LOCK.release()
        taken.append(box[0] if box else None)
        return real_settings(time)

    monkeypatch.setattr(standin, "settings", settings)
    opens, real_open = [], builtins.open

    def counting(file, *args, **named):
        if not isinstance(file, int) and os.fspath(file) == place["cd"]:
            opens.append(file)
        return real_open(file, *args, **named)

    state = _state(standin, place)
    monkeypatch.setattr(builtins, "open", counting)
    maker.make_direct_beam([7, 8], raw)
    monkeypatch.setattr(builtins, "open", real_open)
    assert taken == [False, False] and len(state["calls"]) == 1, taken
    assert len(opens) == 1, opens


# ------------------------------------------------------------------------------------------------ v3
def _made_up_names(directory):
    return [name for name in os.listdir(directory) if name.startswith(".quicknxs-saving-")]


@pytest.mark.timeout(60)
def test_v3_the_clean_up_of_the_made_up_name(tmp_path, maker, standin, place, monkeypatch):
    """T10 (v3; B9 step 5, D-9): the file put under the name, then the removal of the made-up name refused: K2's
    error saying the beam is saved, naming the made-up file, the system's error its cause, the whole content under the
    name, the made-up file still there; the link refused (a file of the name appeared), then the removal refused: K2's
    error that nothing is written over, its own text and after it the made-up file's name, the other file unchanged;
    the made-up name gone before the removal: the save returns the path."""
    _state(standin, place)
    made = maker.make_direct_beam([7], place["raw"])
    content = made.beam.content
    real_unlink, real_link = os.unlink, os.link

    def unlink_refused(path, *args, **named):
        if os.path.basename(os.fspath(path)).startswith(".quicknxs-saving-"):
            raise OSError(errno.EIO, "made up: input/output error at the removal")
        return real_unlink(path, *args, **named)

    saved = tmp_path / "saved"
    saved.mkdir()
    with monkeypatch.context() as patch:
        patch.setattr(os, "unlink", unlink_refused)
        error = _refused(lambda: maker.save_direct_beam(made, str(saved)), "saved under its name")
    left = _made_up_names(str(saved))
    assert len(left) == 1 and left[0] in str(error), (left, str(error))
    assert isinstance(error.__cause__, OSError) and error.__cause__.errno == errno.EIO, error.__cause__
    assert _bytes(str(saved / "DB_7.txt")) == content
    raced = tmp_path / "raced"
    raced.mkdir()

    def link_after_another(source, target, *args, **named):
        with open(target, "wb") as handle:
            handle.write(b"made up: another file of the name")
        return real_link(source, target, *args, **named)

    with monkeypatch.context() as patch:
        patch.setattr(os, "unlink", unlink_refused)
        patch.setattr(os, "link", link_after_another)
        error = _refused(lambda: maker.save_direct_beam(made, str(raced)),
                         "a file named DB_7.txt is already in the directory: nothing is written over")
    left = _made_up_names(str(raced))
    assert len(left) == 1 and left[0] in str(error), (left, str(error))
    assert str(error).index("nothing is written over") < str(error).index(left[0]), str(error)
    assert _bytes(str(raced / "DB_7.txt")) == b"made up: another file of the name"
    gone = tmp_path / "gone"
    gone.mkdir()

    def link_then_remove(source, target, *args, **named):
        real_link(source, target, *args, **named)
        real_unlink(source)

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", link_then_remove)
        path = maker.save_direct_beam(made, str(gone))
    assert path == str(gone / "DB_7.txt") and _bytes(path) == content and os.listdir(str(gone)) == ["DB_7.txt"]


class _RecordingLock:
    """A lock that records, in order, when it is taken and let go."""

    def __init__(self, record):
        self.lock, self.record = threading.Lock(), record

    def acquire(self, *args, **named):
        taken = self.lock.acquire(*args, **named)
        if taken:
            self.record.append("acquire")
        return taken

    def release(self):
        self.record.append("release")
        self.lock.release()

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, *exc):
        self.release()
        return False


@pytest.mark.timeout(60)
def test_v3_one_hold_of_the_lock_around_the_reading_and_the_making(maker, standin, place, monkeypatch):
    """T4 (v3; B4): a recording object in the place of K2's lock, for one making of two runs with a recording stand-in:
    the lock is taken once and let go once, and every reading of a run's logs, every call of the settings, the maker's
    construction and its call stand between the two. No thread."""
    from quicknxs.liqref import adapter

    record = []
    monkeypatch.setattr(adapter, "_LOCK", _RecordingLock(record))
    real_log, real_settings, real_init, real_create = (standin.log_values, standin.settings, standin.Maker.__init__,
                                                       standin.Maker.create_db)
    monkeypatch.setattr(standin, "log_values", lambda fname: (record.append("log"), real_log(fname))[1])
    monkeypatch.setattr(standin, "settings", lambda time: (record.append("settings"), real_settings(time))[1])

    def init(self, *args, **named):
        record.append("construct")
        real_init(self, *args, **named)

    def create(self, *args, **named):
        record.append("call")
        return real_create(self, *args, **named)

    monkeypatch.setattr(standin.Maker, "__init__", init)
    monkeypatch.setattr(standin.Maker, "create_db", create)
    _state(standin, place)
    maker.make_direct_beam([7, 8], place["raw"])
    assert record == ["acquire", "log", "log", "settings", "settings", "construct", "call", "release"], record


_AUDIT = {"on": False, "path": None, "opens": [], "hooked": False}


def _audited(event, args):
    if _AUDIT["on"] and event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        if os.path.abspath(os.fsdecode(args[0])) == _AUDIT["path"]:
            _AUDIT["opens"].append(args[0])


@pytest.mark.timeout(60)
def test_v3_the_cadmium_file_opened_once_whatever_the_way(maker, standin, place):
    """T5 (v3; B5): the opens of the cadmium file's path during one making, counted by an audit hook on the `open`
    event (Python's `open`, `io`, `os` and `pathlib` all raise it), only while the test's flag is set: one open."""
    if not _AUDIT["hooked"]:
        sys.addaudithook(_audited)  # stays for the process; it counts only while the flag is set
        _AUDIT["hooked"] = True
    with open(place["cd"], "rb"):
        pass  # the hook is shown to see an open: none counted with the flag down
    _AUDIT.update(on=True, path=os.path.abspath(place["cd"]), opens=[])
    import pathlib

    pathlib.Path(place["cd"]).read_bytes()
    assert len(_AUDIT["opens"]) == 1  # ... and one with it up, through pathlib
    _AUDIT["opens"] = []
    _state(standin, place)
    try:
        maker.make_direct_beam([7, 8], place["raw"])
    finally:
        _AUDIT["on"] = False
    assert len(_AUDIT["opens"]) == 1, _AUDIT["opens"]
