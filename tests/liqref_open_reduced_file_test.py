"""A reduced file of the new workflow opened in the window, as a whole or not at all (K11, liqref-open-reduced-file):
the reader's own look (B1), the library's own two directories and a run's file's name (B2), the reads of one open
tied to one file (B3), `Model.open_file` (B4), "Load Extraction" choosing the reader and what the window does then
(B5 to B7), and the gate's leg (B10). B9's test is in tests/responsiveness_test.py. Every number and every name here is
made up and was checked against the exported reference before use, but the run of the repository's own LIQREF file.
"""
import json
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _library_file(tmp_path, name="library", **change):
    """A combined file written by the library's own writer (as K4's tests write theirs); its `# Config:` object
    changed by ``change`` (a key given None is taken out)."""
    from tests.liqref_reduced_file_test import write_sequence

    path = write_sequence(tmp_path / name)
    if change:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
        for index, line in enumerate(lines):
            if line.startswith("# Config: "):
                config = json.loads(line[len("# Config: "):])
                for key, value in change.items():
                    if value is None:
                        config.pop(key, None)
                    else:
                        config[key] = value
                lines[index] = "# Config: " + json.dumps(config)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
    return path


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(60)
def test_the_look(tmp_path, monkeypatch):
    """T1 (B1): the library's own file gives Looked with its experiment; its experiment taken out, empty, a number:
    Looked(None); None for a text of QuickNXS's own format, an empty file, a path not there, a directory, a Config line
    of no JSON, a named pipe, a path with a NUL character, a path the system cannot encode; `_header` stood in: two
    values or three give Looked("E"), K2's error gives None, it was called once with the path, nothing was opened."""
    from tests.liqref_reduced_file_test import EXPERIMENT

    from quicknxs.liqref import files, reduced_file
    from quicknxs.liqref.adapter import LiqrefError

    assert reduced_file.look(_library_file(tmp_path)) == reduced_file.Looked(EXPERIMENT)
    for number, value in enumerate((None, "", 7)):
        changed = _library_file(tmp_path, "changed-%d" % number, experiment_id=value)
        with open(changed, encoding="utf-8") as handle:
            assert ('"experiment_id": %s' % json.dumps(value)) in handle.read() or value is None, value
        assert reduced_file.look(changed) == reduced_file.Looked(None), value
    own = tmp_path / "own.dat"
    own.write_text("# Datafile created by QuickNXS 1.0 (made up)\n# Date: made up\n0.01\t1.0\t0.1\t0.001\n")
    empty = tmp_path / "empty.dat"
    empty.write_text("")
    no_json = tmp_path / "no-json.dat"
    no_json.write_text("# Config: {made up\n0.01\t1.0\t0.1\t0.001\n")
    pipe = tmp_path / "pipe.dat"
    os.mkfifo(str(pipe))
    for path in (str(own), str(empty), str(tmp_path / "absent.dat"), str(tmp_path), str(no_json), str(pipe),
                 str(tmp_path / "a\x00b.dat"), str(tmp_path) + "/\ud800.dat"):
        assert reduced_file.look(path) is None, path
    calls, opened = [], []
    real_file = _library_file(tmp_path, "stood-in")  # a real file of the new workflow: the look must not read it itself
    monkeypatch.setattr(files, "open_regular", lambda *args, **named: opened.append(args))
    for answer, expected in ((({"experiment_id": "E"}, 0.0), reduced_file.Looked("E")),
                             (({"experiment_id": "E"}, 0.0, None), reduced_file.Looked("E")),
                             (LiqrefError("made up: refused"), None),
                             (ValueError("made up: a NUL character"), None),  # B1: the system cannot take the path
                             (UnicodeEncodeError("utf-8", "made up", 0, 1, "made up"), None)):
        def header(path, answer=answer):
            calls.append(path)
            if isinstance(answer, Exception):
                raise answer
            return answer

        monkeypatch.setattr(reduced_file, "_header", header)
        del calls[:]
        assert reduced_file.look(real_file) == expected, answer
        assert calls == [real_file]
    assert opened == []


# ------------------------------------------------------------------------------------------------ T2
@pytest.mark.timeout(120)
def test_the_librarys_own_directories(monkeypatch):
    """T2 (B2): for one name, the pair is the library's configuration's two properties, text, different, each
    holding the experiment; with a made-up class, its two paths; refused before the library is asked, each of ten
    values that are not one name; the library's import failing: K2's error, its cause; raw_file, and the library's
    own name of a run's file."""
    from quicknxs.liqref import adapter
    from quicknxs.liqref.adapter import LiqrefError

    _class, configuration, _version, _commit = adapter._library()
    config = configuration()
    config.experiment_id = "IPTS-97591"
    pair = adapter.default_directories("IPTS-97591")
    assert pair == (os.fspath(config.NEXUSpathRB), os.fspath(config.DBpath))
    assert all(isinstance(path, str) and "IPTS-97591" in path.split(os.sep) for path in pair) and pair[0] != pair[1]

    class MadeUp(object):
        experiment_id = None

        @property
        def NEXUSpathRB(self):  # noqa: N802 -- the library's own name
            return "/made/up/raw/" + self.experiment_id

        @property
        def DBpath(self):  # noqa: N802 -- the library's own name
            return "/made/up/beams/" + self.experiment_id

    asked = []
    monkeypatch.setattr(adapter, "_library", lambda: asked.append(1) or (None, MadeUp, "made-up", "1" * 40))
    assert adapter.default_directories("E") == ("/made/up/raw/E", "/made/up/beams/E") and asked == [1]
    for value in ("/tmp/x", "../x", "a/b", "", ".", "..", "a\x00b", None, 7, b"E"):
        del asked[:]
        with pytest.raises(LiqrefError):
            adapter.default_directories(value)
        assert asked == [], value

    def failing():
        raise ImportError("made up: no library")

    monkeypatch.setattr(adapter, "_library", failing)
    with pytest.raises(LiqrefError) as raised:
        adapter.default_directories("E")
    assert isinstance(raised.value.__cause__, ImportError)
    assert adapter.raw_file("/made/up", 7) == os.path.join("/made/up", "REF_L_7.nxs.h5")
    with open(os.path.join(REPO, "quicknxs", "liqref_engine", "lr_reduction", "nr_reduction_calc.py"),
              encoding="utf-8") as handle:
        assert "REF_L_{rb_num}.nxs.h5" in handle.read()  # when the library names a run's file otherwise, this says so


# ------------------------------------------------------------------------------------------------ T3, T4
class Reducer(object):
    """A stand-in for K2's reduce_recipe that counts its calls (nothing is reduced here)."""

    def __init__(self):
        self.calls = 0

    def __call__(self, recipe):
        import numpy as np

        from quicknxs.liqref.adapter import Angle, Curve, Result

        self.calls += 1
        angles = tuple(Angle(position, run, np.array([0.01, 0.02]), np.array([1.0, 0.5]), np.array([0.1, 0.05]),
                             np.array([0.001, 0.002])) for position, run in enumerate(recipe.runs, 1))
        first = angles[0]
        return Result(angles, Curve(first.Q, first.R, first.dR, first.dQ), {}, "made-up", "1" * 40, "")


def _held(tmp_path):
    """A model holding a sequence, a kept result and an opened curve (shown), and what it holds."""
    from quicknxs.liqref.model import Model

    model = Model(reduce=Reducer())
    first = _library_file(tmp_path, "held")
    places = [str(tmp_path / "held" / name) for name in ("raw", "beams")]
    for place in places:
        os.makedirs(place)
    model.open(first, *places)
    model.result()
    assert model.recipe is not None and model.opened_curve is not None and model.reductions == 1
    assert model.pending is False
    return model, _state(model)


def _state(model):
    return (model.recipe, model._kept, model.reductions, model.opened_curve, model.opened_said)


def _same_state(model, state):
    recipe, kept, reductions, curve, said = _state(model)
    return (recipe.runs, recipe.settings, kept is state[1], reductions, curve is state[3], said) == \
        (state[0].runs, state[0].settings, True, state[2], True, state[4])


def _swap_same_size_and_time(path):
    """Another file renamed into ``path``'s place: the same size and time of modification, other data."""
    with open(path, "rb") as handle:
        data = handle.read()
    last = data.rstrip().rsplit(b"\n", 1)[1]
    changed = last[:-1] + (b"1" if last[-1:] != b"1" else b"2")
    other = data.replace(last, changed)
    assert len(other) == len(data) and other != data
    status = os.stat(path)
    aside, new = path + ".aside", path + ".new"
    with open(new, "wb") as handle:
        handle.write(other)
    os.utime(new, ns=(status.st_atime_ns, status.st_mtime_ns))
    os.rename(path, aside)
    os.rename(new, path)


def _write_again(path):
    """The file written again in its place, with one data line more."""
    with open(path, "rb") as handle:
        data = handle.read()
    with open(path, "ab") as handle:
        handle.write(data.rstrip().rsplit(b"\n", 1)[1] + b"\n")


@pytest.mark.timeout(120)
def test_the_reads_of_an_open_are_of_one_file(tmp_path, monkeypatch):
    """T3 (B3): inside a stand-in for the reader, after the real reader has returned, the file put aside and another
    of the same size and time renamed into its place; or written again with a line more: K2's error, the model what it
    was; not changed: the open stands, the curve its columns; the model's own read raising K2's error: the open
    stands, no curve, opened_said."""
    import numpy as np

    from quicknxs.liqref import files, reduced_file
    from quicknxs.liqref.adapter import LiqrefError

    real = reduced_file.open_reduced_file
    for number, change in enumerate((_swap_same_size_and_time, _write_again)):
        model, state = _held(tmp_path / ("change-%d" % number))
        path = _library_file(tmp_path, "changing-%d" % number)

        def reading(*args, change=change, path=path, **named):
            opened = real(*args, **named)
            change(path)
            return opened

        monkeypatch.setattr(reduced_file, "open_reduced_file", reading)
        with pytest.raises(LiqrefError) as raised:
            model.open(path, str(tmp_path), str(tmp_path))
        assert "changed while it was opened" in str(raised.value) and _same_state(model, state), change.__name__
        monkeypatch.setattr(reduced_file, "open_reduced_file", real)
    model, _state_before = _held(tmp_path / "unchanged")
    path = _library_file(tmp_path, "unchanged-file")
    opened = model.open(path, str(tmp_path), str(tmp_path))
    assert model.recipe.runs == opened.recipe.runs and np.array_equal(model.opened_curve.Q, np.loadtxt(path)[:, 0])

    def refusing(*args, **named):
        raise LiqrefError("made up: the read refused")

    monkeypatch.setattr(files, "read_regular", refusing)
    again = _library_file(tmp_path, "read-refused")
    opened = model.open(again, str(tmp_path), str(tmp_path))
    assert model.recipe.runs == opened.recipe.runs and model.opened_curve is None
    assert "made up: the read refused" in model.opened_said


def _ready(tmp_path, name):
    """A file of the new workflow with its per-angle files, its two directories and its first run's file there."""
    from quicknxs.liqref.reduced_file import open_reduced_file

    path = _library_file(tmp_path, name)
    raw, beams = str(tmp_path / name / "raw"), str(tmp_path / name / "beams")
    os.makedirs(raw)
    os.makedirs(beams)
    first = open_reduced_file(path, raw, beams).recipe.runs[0]
    from quicknxs.liqref.adapter import raw_file

    with open(raw_file(raw, first), "wb") as handle:
        handle.write(b"made up: a run's file")
    return path, raw, beams, first


@pytest.mark.timeout(180)
def test_a_file_is_opened_as_a_whole_or_not_at_all(tmp_path, monkeypatch):
    """T4 (B4): rows 2 to 8 each made wrong: K2's error, the model what it was; in rows 2 to 4 the reader not called;
    row 4 names the directory and which; row 1 (QuickNXS's own format): None, nothing asked; row 9: the pair, the
    recipe, the function asked once with the recipe's experiment, the first run's file, the curve, pending; with no
    function given, the adapter's default_directories asked once."""
    import glob
    import shutil

    import numpy as np

    from tests.liqref_reduced_file_test import EXPERIMENT

    from quicknxs.liqref import adapter, reduced_file
    from quicknxs.liqref.adapter import LiqrefError
    from quicknxs.liqref.model import Model

    real, read = reduced_file.open_reduced_file, []

    def counting(*args, **named):
        read.append(args)
        return real(*args, **named)

    monkeypatch.setattr(reduced_file, "open_reduced_file", counting)

    def model_with(directories):
        model, state = _held(tmp_path / ("held-%d" % len(os.listdir(str(tmp_path)))))
        model._directories = directories
        return model, state

    path, raw, beams, first = _ready(tmp_path, "ready")
    asked = []
    given = lambda experiment: asked.append(experiment) or (raw, beams)  # noqa: E731
    # row 2: no experiment
    nameless = _library_file(tmp_path, "nameless", experiment_id=None)
    for row, (target, directories, says) in enumerate((
            (nameless, given, "names no experiment"),
            (path, lambda experiment: (_ for _ in ()).throw(LiqrefError("made up: refused")), "made up: refused"),
            (path, lambda experiment: (str(tmp_path / "no-raw"), beams), "raw runs"),
            (path, lambda experiment: (raw, str(tmp_path / "no-beams")), "direct beams")), 2):
        model, state = model_with(directories)
        del read[:]
        with pytest.raises(LiqrefError) as raised:
            model.open_file(target)
        assert says in str(raised.value) and _same_state(model, state) and read == [], (row, str(raised.value))
        if "no-raw" in str(raised.value) or "no-beams" in str(raised.value):
            assert str(tmp_path) in str(raised.value)
    # row 5: the reader refuses (a position claimed twice)
    twice, raw5, beams5, _first5 = _ready(tmp_path, "twice")
    angle = sorted(glob.glob(os.path.join(os.path.dirname(twice), "*_1_*.dat")))[0]
    shutil.copy(angle, angle.replace("_1_", "_1_9"))  # another run claims the position 1
    model, state = model_with(lambda experiment: (raw5, beams5))
    with pytest.raises(LiqrefError):
        model.open_file(twice)
    assert _same_state(model, state)
    # row 6: no whole number among the runs
    from tests.liqref_reduced_file_test import write_sequence

    textual = write_sequence(tmp_path / "textual", angles=False, settings={"RBnum": ["a", "b", "c"]})
    model, state = model_with(lambda experiment: (raw, beams))
    with pytest.raises(LiqrefError) as raised:
        model.open_file(textual)
    assert "whole number" in str(raised.value) and _same_state(model, state)
    # row 7: the first run's file not there
    model, state = model_with(lambda experiment: (str(tmp_path / "ready"), beams))
    with pytest.raises(LiqrefError) as raised:
        model.open_file(path)
    assert adapter.raw_file(str(tmp_path / "ready"), first) in str(raised.value) and _same_state(model, state)
    # row 8: the file changed inside a stand-in for the reader
    changing, raw8, beams8, _first8 = _ready(tmp_path, "changing")

    def changed(*args, **named):
        opened = real(*args, **named)
        _write_again(changing)
        return opened

    monkeypatch.setattr(reduced_file, "open_reduced_file", changed)
    model, state = model_with(lambda experiment: (raw8, beams8))
    with pytest.raises(LiqrefError) as raised:
        model.open_file(changing)
    assert "changed while it was opened" in str(raised.value) and _same_state(model, state)
    monkeypatch.setattr(reduced_file, "open_reduced_file", counting)
    # row 1: a text of QuickNXS's own format
    own = tmp_path / "own.dat"
    own.write_text("# Datafile created by QuickNXS 1.0 (made up)\n0.01\t1.0\t0.1\t0.001\n")
    model, state = model_with(given)
    del asked[:], read[:]
    assert model.open_file(str(own)) is None and asked == [] and read == [] and _same_state(model, state)
    # row 9: opened
    model, state = model_with(given)
    del asked[:]
    opened, run_file = model.open_file(path)
    recipe = model.recipe
    assert asked == [EXPERIMENT] and recipe.experiment == EXPERIMENT == opened.recipe.experiment
    assert (recipe.raw_directory, recipe.direct_beam_directory) == (raw, beams) and recipe.runs == opened.recipe.runs
    assert run_file == adapter.raw_file(raw, recipe.runs[0]) and recipe.runs[0] == first
    assert np.array_equal(model.opened_curve.R, np.loadtxt(path)[:, 1])
    assert model.pending is True and model.reductions == state[2]
    # no function given: the adapter's own
    defaults = []
    monkeypatch.setattr(adapter, "default_directories", lambda experiment: defaults.append(experiment) or (raw, beams))
    plain = Model(reduce=Reducer())
    plain.open_file(path)
    assert defaults == [EXPERIMENT]


# ------------------------------------------------------------------------------------------------ the window
STATE = os.path.join(os.path.expanduser("~/.quicknxs"), "run_state.dat")
MAGREF_FILE = os.path.join(REPO, "tests", "test1_histo.nxs")
LIQREF_SAMPLE = os.path.join(REPO, "tests", "test_refl_histo.nxs")


@pytest.fixture
def window(monkeypatch):
    """The window without a display, as tests/main_gui_test.py makes it; its model the seam's; every QMessageBox
    recorded (no dialog waits for a click); the log's records at INFO and up recorded; errors raised in a slot
    recorded."""
    import logging
    import sys
    from types import SimpleNamespace
    from unittest.mock import patch

    from qtpy.QtWidgets import QApplication, QMessageBox

    from quicknxs import results
    from quicknxs.main_gui import MainGUI

    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(results, "_held", {})
    if os.path.exists(STATE):
        os.remove(STATE)
    with patch.object(QMessageBox, "warning", return_value=QMessageBox.No):
        gui = MainGUI([])
    gui.trigger.stay_alive = False
    gui.trigger.wait()
    gui.trigger = lambda action, *args: gui.processDelayedTrigger(action, args)
    seen = SimpleNamespace(dialogs=[], records=[], raised=[])
    for name in ("warning", "critical", "question", "information"):
        monkeypatch.setattr(QMessageBox, name, lambda parent, title, text, *rest, _n=name, **named:
                            seen.dialogs.append((_n, text)) or QMessageBox.No)
    monkeypatch.setattr(sys, "excepthook", lambda kind, value, trace: seen.raised.append(kind.__name__))

    class Records(logging.Handler):
        def emit(self, record):
            seen.records.append((record.levelno, record.getMessage()))

    logger, handler = logging.getLogger(), Records()
    level = logger.level
    logger.setLevel(logging.INFO)  # as the program's start sets it
    logger.addHandler(handler)
    try:
        yield gui, seen
    finally:
        logger.removeHandler(handler)
        logger.setLevel(level)
        gui.close()
        app.processEvents()
        if os.path.exists(STATE):
            os.remove(STATE)


def _sample_run():
    """The run number of the repository's own LIQREF file, read from it."""
    from quicknxs.qreduce import NXSData

    return NXSData(LIQREF_SAMPLE)[0].number


def _sequence_for_the_window(tmp_path, name="window", beams_there=3, first=None):
    """A made-up sequence of three runs with its per-angle files, its first run the repository's LIQREF file under
    the library's name in a raw directory, its direct-beam files (``beams_there`` of three) in a beam directory."""
    import shutil

    from tests.liqref_reduced_file_test import _edit_config, _rewrite, write_sequence

    from quicknxs.liqref import adapter

    first = _sample_run() if first is None else first
    names = ["DB_made_up_a.txt", "DB_made_up_b.txt", "DB_made_up_c.txt"]
    path = write_sequence(tmp_path / name, runs=[first, 86517, 86516], beams=names)
    _rewrite(path, lambda text: _edit_config(text, "_Spath_override", None))  # no directory in the header, as V8
    raw, beams = str(tmp_path / name / "raw"), str(tmp_path / name / "beams")
    os.makedirs(raw)
    os.makedirs(beams)
    shutil.copy(LIQREF_SAMPLE, adapter.raw_file(raw, first))
    for beam in names[:beams_there]:
        with open(os.path.join(beams, beam), "w", encoding="utf-8") as handle:
            handle.write("made up\n")
    return path, raw, beams, first


def _give_model(gui, raw, beams, reduce=None):
    """The window given a model whose directories are ``raw`` and ``beams`` (as the leg gives one)."""
    from quicknxs import results
    from quicknxs.liqref.model import Model

    model = Model(reduce=reduce, directories=lambda experiment: (raw, beams))
    gui.liqref = model
    results.use(model)
    return model


def _reducing(monkeypatch, raises=None):
    """K2's reduce_recipe stood in: a made-up result of points for each run, or K2's error."""
    import numpy as np

    from quicknxs.liqref.adapter import Angle, Curve, LiqrefError, Result

    calls = []

    def reduce_recipe(recipe):
        calls.append(1)
        if raises:
            raise LiqrefError("made up: the library refused")
        angles = tuple(Angle(position, run, np.array([0.01, 0.02]) * position, np.array([1.0, 0.5]),
                             np.array([0.1, 0.05]), np.array([0.001, 0.002]))
                       for position, run in enumerate(recipe.runs, 1))
        first = angles[0]
        return Result(angles, Curve(first.Q, first.R, first.dR, first.dQ), {}, "made-up", "1" * 40, "")

    monkeypatch.setattr("quicknxs.liqref.adapter.reduce_recipe", reduce_recipe)
    return calls


def _magref_extraction(gui, tmp_path):
    """A MAGREF extraction loaded the base's way (as LoadExtractionRoundTrip makes one); both lists hold entries."""
    from quicknxs.qio import Exporter
    from quicknxs.qreduce import NXSData, Reflectivity

    data = NXSData(MAGREF_FILE, use_caching=False)
    norm = Reflectivity(data[0])
    reflectivity = Reflectivity(data[0], normalization=norm)
    data[0].read_options = dict(data[0].read_options)
    exporter = Exporter(list(data.keys()), [reflectivity])
    exporter.extract_reflectivity()
    out = tmp_path / "magref-extraction"
    out.mkdir()
    exporter.export_data(str(out), "made_up_{instrument}_{item}_{state}_{numbers}.{type}", multi_ascii=True,
                         combined_ascii=False, matlab_data=False, numpy_data=False)
    path = str(out / [name for name in os.listdir(str(out)) if name.endswith(".dat")][0])
    gui.loadExtraction(path)
    assert gui.reduction_list and gui.ref_norm  # both lists hold entries
    return path


@pytest.mark.timeout(600)
def test_load_extraction_chooses_the_reader(window, tmp_path, monkeypatch):
    """T5 (B5, B8): a file of QuickNXS's own format: open_file asked once, the reduction list filled, the model's
    recipe None; a pending header and a cancelled dialog: not asked; a MAGREF extraction loaded, then a file of the
    new workflow: neither list cleared, HeaderParser not called; the new workflow under another name goes the LIQREF
    way (one dialog, the reader's sentence about the name), QuickNXS's text under the reader's name the base's way."""
    import shutil
    from unittest.mock import patch

    import quicknxs.main_gui as mg
    from qtpy.QtWidgets import QFileDialog

    gui, seen = window
    asked, real_open = [], gui.liqref.open_file

    def asking(path):
        asked.append(path)
        return real_open(path)

    monkeypatch.setattr(gui.liqref, "open_file", asking)
    own = _magref_extraction(gui, tmp_path)
    assert asked == [own] and gui.reduction_list and gui.liqref.recipe is None
    del asked[:]
    gui._pending_header = "# made up: a pending header"
    with patch.object(mg, "HeaderParser", side_effect=RuntimeError("made up: stop here")):
        try:
            gui.loadExtraction()
        except RuntimeError:
            pass
    assert asked == []
    gui._pending_header = None
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args, **named: ("", ""))
    gui.loadExtraction()
    assert asked == []
    path, raw, beams, _first = _sequence_for_the_window(tmp_path)
    _give_model(gui, raw, beams)
    lists = (list(gui.reduction_list), dict(gui.ref_norm))
    cleared, parsed = [], []
    with patch.object(gui, "clearRefList", side_effect=lambda *a, **k: cleared.append("ref")), \
            patch.object(gui, "clearNormList", side_effect=lambda *a, **k: cleared.append("norm")), \
            patch.object(mg, "HeaderParser", side_effect=lambda *a, **k: parsed.append(1) or 1 / 0):
        _reducing(monkeypatch)
        gui.loadExtraction(path)
        assert cleared == [] and parsed == [] and (list(gui.reduction_list), dict(gui.ref_norm)) == lists
        renamed = str(tmp_path / "renamed.dat")
        shutil.copy(path, renamed)
        del seen.dialogs[:]
        gui.loadExtraction(renamed)
        assert parsed == [] and len(seen.dialogs) == 1 and "REFL_<sequence>_combined" in seen.dialogs[0][1]
        own_named = tmp_path / "REFL_1_combined.dat"
        own_named.write_text("# Datafile created by QuickNXS 1.0 (made up)\n0.01\t1.0\t0.1\t0.001\n")
        gui.loadExtraction(str(own_named))
        assert parsed == [1]


@pytest.mark.timeout(600)
def test_an_opened_sequence_is_shown(window, tmp_path, monkeypatch):
    """T6 (B6): the first run opened with the window's own fileOpen (once, with the run's file; no search by number),
    the active data the first run's LIQREF dataset, reduced once, points, no dialog, nothing raised in a slot; the
    notes at INFO in the reader's order before fileOpen; the summary is the status bar's message; without notes it
    ends at "runs."; a reduction that fails: its own sentence, no summary; a direct-beam file not there: its note."""
    from unittest.mock import patch

    import quicknxs.main_gui as mg
    from tests.liqref_reduced_file_test import EXPERIMENT

    from quicknxs.liqref.reduced_file import open_reduced_file

    gui, seen = window
    path, raw, beams, first = _sequence_for_the_window(tmp_path)
    model = _give_model(gui, raw, beams)
    calls = _reducing(monkeypatch)
    notes = [note.sentence for note in open_reduced_file(path, raw, beams, EXPERIMENT).notes]
    assert notes  # the reader gives notes for this file
    opened_at, searched = [], []
    real = gui.fileOpen

    def opening(filename, do_plot=True):
        opened_at.append((filename, len(seen.records)))
        return real(filename, do_plot)

    with patch.object(gui, "fileOpen", opening), patch.object(gui, "openByNumber", side_effect=searched.append), \
            patch.object(mg, "locate_file", side_effect=searched.append):
        gui.loadExtraction(path)
    from quicknxs.liqref import adapter
    from quicknxs.liqref.model import LiqrefReflectivity
    from quicknxs.qreduce import LRDataset

    assert [filename for filename, _count in opened_at] == [adapter.raw_file(raw, first)] and searched == []
    data = gui.active_data[gui.active_channel]
    assert isinstance(data, LRDataset) and data.number == first and len(calls) == 1 and model.reductions == 1
    assert isinstance(gui.refl, LiqrefReflectivity) and len(gui.refl.Q) > 0
    assert seen.dialogs == [] and seen.raised == []
    infos = [message for level, message in seen.records[:opened_at[0][1]] if level == 20]
    found = [message for message in infos if message in notes]
    assert found == notes, (found, notes)
    sequence = os.path.basename(path).split("_")[1]
    summary = ("LIQREF sequence %s of %s opened: 3 runs. Notes: runs from the per-angle files; settings left to the "
               "adapter; a direct-beam file found (3); the writer not stated." % (sequence, EXPERIMENT))
    assert gui.ui.statusbar.currentMessage() == summary, gui.ui.statusbar.currentMessage()
    # without notes
    from dataclasses import replace

    plain = _give_model(gui, raw, beams)
    real_open = plain.open_file
    monkeypatch.setattr(plain, "open_file", lambda filename: (lambda found: (replace(found[0], notes=()), found[1]))(
        real_open(filename)))
    gui.loadExtraction(path)
    assert gui.ui.statusbar.currentMessage() == "LIQREF sequence %s of %s opened: 3 runs." % (sequence, EXPERIMENT)
    # a reduction that fails
    _give_model(gui, raw, beams)
    _reducing(monkeypatch, raises=True)
    del seen.records[:]
    gui.loadExtraction(path)
    assert gui.ui.statusbar.currentMessage() == gui.refl.said and "made up: the library refused" in gui.refl.said
    assert not any(message.startswith("LIQREF sequence") for _level, message in seen.records)
    # a direct-beam file not there
    path2, raw2, beams2, _first2 = _sequence_for_the_window(tmp_path, "missing-beam", beams_there=2)
    _give_model(gui, raw2, beams2)
    _reducing(monkeypatch)
    del seen.records[:]
    gui.loadExtraction(path2)
    missing = [note.sentence for note in open_reduced_file(path2, raw2, beams2, EXPERIMENT).notes
               if note.kind == "a direct-beam file missing"]
    assert missing and all(any(message == note for _level, message in seen.records) for note in missing)
    assert gui.liqref.recipe is not None


@pytest.mark.timeout(600)
def test_a_refusal_is_said_once(window, tmp_path, monkeypatch):
    """T7 (B7): the reader refusing, the first run's file not there, a directory not there, each: one warning, its
    text the sentence; the model, the active data and both MAGREF lists what they were; depth 0, no cursor,
    "Complete"; fileOpen not called."""
    import glob
    import shutil

    from qtpy.QtWidgets import QApplication

    gui, seen = window
    _magref_extraction(gui, tmp_path)
    active, lists = gui.active_data, (list(gui.reduction_list), dict(gui.ref_norm))
    cases = []
    path, raw, beams, _first = _sequence_for_the_window(tmp_path, "twice")
    angle = sorted(glob.glob(os.path.join(os.path.dirname(path), "*_1_*.dat")))[0]
    shutil.copy(angle, angle.replace("_1_", "_1_9"))  # another run claims the position 1
    cases.append((path, raw, beams))
    path, raw, beams, first = _sequence_for_the_window(tmp_path, "no-run-file")
    from quicknxs.liqref import adapter

    os.remove(adapter.raw_file(raw, first))
    cases.append((path, raw, beams))
    path, raw, beams, _first = _sequence_for_the_window(tmp_path, "no-directory")
    cases.append((path, str(tmp_path / "not-there"), beams))
    for path, raw, beams in cases:
        model = _give_model(gui, raw, beams)
        opened = []
        monkeypatch.setattr(gui, "fileOpen", lambda *args, **named: opened.append(args))
        del seen.dialogs[:]
        gui.loadExtraction(path)
        assert len(seen.dialogs) == 1 and seen.dialogs[0][0] == "warning", seen.dialogs
        text = seen.dialogs[0][1]
        assert text.startswith("LIQREF: %s is not opened: " % os.path.basename(path)), text
        assert "Error Message" not in text and "Traceback" not in text
        assert model.recipe is None and model.reductions == 0 and opened == []
        assert gui.active_data is active and (list(gui.reduction_list), dict(gui.ref_norm)) == lists
        assert gui._busy_depth == 0 and QApplication.overrideCursor() is None
        assert gui.activity_indicator.text() == "Complete"


# ------------------------------------------------------------------------------------------------ T9
@pytest.mark.timeout(120)
def test_the_leg_is_found_and_ordered(tmp_path):
    """T9 (B10): the leg ground-truth-window-from-file is found under its name, ordered over K20's leg and under the
    leak leg; the details its row function makes for a failing position of a made-up row hold the manifest row and
    the position, and no number of four digits or more; its row function is the one that loads the stored file."""
    import re

    from gate import runner, truth, window_truth

    legs = {leg.NAME: leg for leg in runner.discover()}
    assert not any(isinstance(leg, runner.LoadFailure) for leg in legs.values())
    leg = legs["ground-truth-window-from-file"]
    assert legs["ground-truth-window"].ORDER < leg.ORDER < legs["reference-leak"].ORDER
    assert callable(window_truth.window_row_from_file) and callable(window_truth.window_row)
    position_file = tmp_path / "angle-3.dat"
    position_file.write_text("0.01\t1.0\t0.1\t0.001\n0.02\t0.5\t0.05\t0.002\n")
    made_up = {"data_sha1": "0" * 40, "data_sha1_9digits": "0" * 40}
    outcome, compared = truth.compare_row(7, [(window_truth.LABEL % 3, str(position_file), made_up)])
    assert outcome == "mismatch"
    for detail in (window_truth.failing(7, 3, "the window's result has no points"), compared):
        assert "manifest row 7" in detail and "position 3" in detail and not re.search(r"\d{4,}", detail), detail
