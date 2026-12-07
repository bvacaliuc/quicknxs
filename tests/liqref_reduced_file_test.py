"""The reader of a reduced file of the new workflow (quicknxs/liqref/reduced_file.py; K4, B1 to B10): the pins that
need no facility. The fixtures are written by the library's own writer (save_reduced_data.save_results) on made-up
arrays, so that they carry the header's real shape. Every number here is made up and was checked against the
exported reference before use.
"""
import builtins
import os
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEQUENCE = "86460"
RUNS = [86461, 86462, 86463]
EXPERIMENT = "IPTS-97571"
OWNED = ("RBnum", "experiment_id", "plotON", "_NEXUSpathRB_override", "_DBpath_override", "_Spath_override",
         "_BINpath_override")
COMPLETED = ("tof_min", "tof_max", "ThetaShift", "ScaleFactor", "useBS")
# The nine kinds of note, as this test writes them (B8): a kind renamed or added in the module goes red here.
KINDS = ("runs from the per-angle files", "runs from the header", "runs that differ from the header",
         "a list completed", "settings left to the adapter", "the header's directories not used",
         "a direct-beam file found", "a direct-beam file missing", "the writer not stated")


def _library():
    import quicknxs.liqref_engine  # noqa: F401 -- the copy, as `lr_reduction`
    from lr_reduction import save_reduced_data
    from lr_reduction.nr_reduction_config import NRReductionConfig

    return save_reduced_data, NRReductionConfig


def write_sequence(directory, runs=RUNS, sequence=SEQUENCE, suffix="", angles=True, settings=None, beams=None):
    """A sequence as the library writes it: the combined file and, if ``angles``, one file per angle; ``settings``
    set on the configuration before writing. Returns the combined file's path."""
    save, configuration = _library()
    directory = str(directory)
    os.makedirs(directory, exist_ok=True)
    config = configuration()
    n = len(runs)
    config.RBnum, config.experiment_id, config.plotON = list(runs), EXPERIMENT, False
    config.DBname = beams if beams is not None else ["DB_made_up_%d.txt" % (i % 2 + 1) for i in range(n)]
    config.RB_Ymin, config.RB_Ymax = [120] * n, [140] * n
    config.tof_min, config.tof_max = [1000.0] * n, [99000.0] * n
    config.ThetaShift, config.ScaleFactor, config.useBS = [0.0] * n, [1.0] * n, [1] * n
    config.method_per_run, config.subname = ["meantheta"] * n, suffix
    config._Spath_override = directory
    # the four path settings go into the header after the writing, so that the library writes here
    paths = {name: value for name, value in (settings or {}).items() if name in OWNED[3:]}
    for name, value in (settings or {}).items():
        if name not in paths:
            setattr(config, name, value)
    logs = {"ths": [0.5] * n, "thi": [0.5] * n, "ThCen": [0.0] * n, "title": ["made up"] * n}
    q = np.array([0.01, 0.02, 0.03])
    curve = {"Q": q, "R": np.array([1.0, 0.5, 0.25]), "dR": q / 10, "dQ": q / 20}
    save.save_results(curve, config, logs, sname="REFL_%s_combined%s" % (sequence, suffix), full=True)
    combined = os.path.join(directory, "REFL_%s_combined%s.dat" % (sequence, suffix))
    for name, value in paths.items():
        _rewrite(combined, lambda text, name=name, value=value: _edit_config(text, name, value))
    if angles:
        for position, run in enumerate(runs, 1):
            save.save_results(curve, config, logs, sname="REFL_%s_%d_%s%s" % (sequence, position, run, suffix))
    return os.path.join(directory, "REFL_%s_combined%s.dat" % (sequence, suffix))


@pytest.fixture
def reader():
    from quicknxs.liqref import reduced_file

    return reduced_file


@pytest.fixture
def places(tmp_path):
    raw, beams = tmp_path / "raw", tmp_path / "beams"
    raw.mkdir()
    beams.mkdir()
    for name in ("DB_made_up_1.txt", "DB_made_up_2.txt"):
        (beams / name).write_text("made up\n")
    return str(raw), str(beams)


def _kinds(opened):
    return [note.kind for note in opened.notes]


def _refused(reader, path, places, says, **options):
    from quicknxs.liqref.adapter import LiqrefError

    with pytest.raises(LiqrefError) as raised:
        reader.open_reduced_file(str(path), places[0], places[1], **options)
    assert says in str(raised.value), (says, str(raised.value))
    return raised.value


def _rewrite(path, change):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(change(text))


@pytest.mark.timeout(60)
def test_opens_a_sequence(tmp_path, reader, places):
    """T1 (B1, B3, B4, B8): a made-up sequence of three angles: the recipe holds the three runs in the order of the
    positions, the settings but for the seven, the header's experiment and the caller's two directories; the sequence
    and the suffix are the name's."""
    path = write_sequence(tmp_path / "stored", suffix="_auto")
    opened = reader.open_reduced_file(path, *places)
    assert opened.recipe.runs == RUNS and opened.sequence == SEQUENCE and opened.suffix == "_auto"
    assert opened.recipe.experiment == EXPERIMENT
    assert (opened.recipe.raw_directory, opened.recipe.direct_beam_directory) == places
    assert not set(OWNED) & set(opened.recipe.settings), sorted(opened.recipe.settings)
    assert opened.recipe.settings["DBname"] == ["DB_made_up_1.txt", "DB_made_up_2.txt", "DB_made_up_1.txt"]
    assert "runs from the per-angle files" in _kinds(opened)


CLEAN_IMPORT = r"""
import os, sys
home = os.environ["HOME"]
before = sorted(os.listdir(home)), sorted(os.listdir("."))
import quicknxs.liqref.reduced_file
after = sorted(os.listdir(home)), sorted(os.listdir("."))
banned = sorted(m for m in sys.modules if m.split(".")[0] in ("PyQt5", "PyQt6", "PySide2", "PySide6", "mantid",
                                                             "lr_reduction")
                or m in ("quicknxs.config", "matplotlib.pyplot") or m.startswith("quicknxs.config."))
print("files", before == after)
print("banned", banned)
"""


@pytest.mark.timeout(120)
def test_import_is_clean(tmp_path):
    """T2 (B1): in a child process whose home and working directory are a scratch directory, importing the reader
    leaves Qt, quicknxs.config, mantid, the library and pyplot out of the loaded modules and creates no file."""
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-c", CLEAN_IMPORT], cwd=str(home), env=env, capture_output=True,
                          text=True, timeout=100)
    assert done.returncode == 0, done.stderr[-2000:]
    lines = dict(line.split(" ", 1) for line in done.stdout.splitlines() if " " in line)
    assert lines["files"] == "True" and lines["banned"] == "[]", lines


@pytest.mark.timeout(60)
def test_what_is_not_such_a_file_is_refused(tmp_path, reader, places):
    """T3 (B2): the name with a suffix, without one, with pattern characters in it (opened); a name of another form
    (refused). The `# Config:` line absent (not a file of the new workflow), twice (the first wins), not JSON, JSON that
    is a list, a number, a string, and a `# Config:` line only after the data (refused). The header with no data line
    after it, a header line longer than the
    reader's bound, an empty file (refused). Each refusal is the one error type and says what is wrong."""
    for suffix in ("", "_auto", "_a.b+c(d)"):
        opened = reader.open_reduced_file(write_sequence(tmp_path / ("s" + str(len(suffix))), suffix=suffix), *places)
        assert opened.suffix == suffix and opened.recipe.runs == RUNS, suffix
    other = tmp_path / "other"
    path = write_sequence(other)
    os.rename(path, str(other / "REFL_combined_86460.dat"))
    _refused(reader, other / "REFL_combined_86460.dat", places, "name")
    for case, change, says in (
            ("absent", lambda t: t.replace("# Config: ", "# Konfig: "), "not a file of the new workflow"),
            ("after-data", _config_after_data, "not a file of the new workflow"),
            ("not-json", lambda t: t.replace("# Config: {", "# Config: {{"), "JSON"),
            ("a-list", lambda t: _config_as(t, "[1, 2]"), "JSON object"),
            ("a-number", lambda t: _config_as(t, "3"), "JSON object"),
            ("a-string", lambda t: _config_as(t, '"made up"'), "JSON object"),
            ("no-data", lambda t: "\n".join(line for line in t.splitlines() if line.startswith("#")) + "\n", "no data"),
            ("long-line", lambda t: t.replace("# Config: ", "# " + "x" * (reader.LINE_BOUND + 1) + "\n# Config: "),
             "longer than"),
            ("empty", lambda t: "", "empty")):
        path = write_sequence(tmp_path / case)
        _rewrite(path, change)
        _refused(reader, path, places, says)
    # (v2) an object nested deeper than the parser goes, in a line inside the bound: the one error type
    path = write_sequence(tmp_path / "nested")
    _rewrite(path, lambda t: _config_as(t, '{"a": ' * 100000 + "1" + "}" * 100000))
    _refused(reader, path, places, "JSON object")
    # (v2) a name that holds the form and then more; a name whose digits are of another script
    for name in ("REFL_86460_combined.dat.orig", "REFL_86460_combined.dat~",
                 "REFL_\u0668\u0666\u0664\u0666\u0660_combined.dat"):
        _refused(reader, tmp_path / name, places, "name")
    # (v2) a suffix holding `.`, `+` or `(`, with per-angle runs unlike the header's: the per-angle files' runs
    for character in (".", "+", "("):
        path = write_sequence(tmp_path / ("suffix" + str(ord(character))), suffix="_x%sy" % character)
        _rewrite(path, lambda t: _edit_config(t, "RBnum", [86464, 86465, 86466]))
        opened = reader.open_reduced_file(path, *places)
        assert opened.recipe.runs == RUNS and "runs that differ from the header" in _kinds(opened), character
    path = write_sequence(tmp_path / "twice")
    _rewrite(path, _config_twice)
    assert reader.open_reduced_file(path, *places).recipe.settings.get("made_up_first") == 1


def _config_after_data(text):
    """The `# Config:` line moved after the data: it is no header line."""
    lines = text.splitlines()
    index = next(i for i, line in enumerate(lines) if line.startswith("# Config:"))
    config = lines.pop(index)
    return "\n".join(lines + [config]) + "\n"


def _config_twice(text):
    """The `# Config:` line twice, the first copy with one more entry."""
    import json

    lines = text.splitlines()
    index = next(i for i, line in enumerate(lines) if line.startswith("# Config:"))
    first = dict(json.loads(lines[index][len("# Config: "):]), made_up_first=1)
    lines.insert(index, "# Config: " + json.dumps(first))
    return "\n".join(lines) + "\n"


def _config_as(text, value):
    lines = text.splitlines()
    index = next(i for i, line in enumerate(lines) if line.startswith("# Config:"))
    lines[index] = "# Config: " + value
    return "\n".join(lines) + "\n"


@pytest.mark.timeout(60)
def test_runs_from_the_per_angle_files(tmp_path, reader, places):
    """T4 (B3): per-angle files forming 1 to n (taken, in position order); a gap and a doubled position (refused,
    naming the positions); files of another sequence, of another suffix and eight-column files beside them (not
    counted); none (the header's list: taken if as long as the direct-beam names, refused if shorter, absent or not a
    list). Both there: equal (no note), different (the per-angle files' runs, and a note)."""
    directory = tmp_path / "ok"
    path = write_sequence(directory)
    for extra in ("REFL_86469_1_86461.dat", "REFL_%s_4_86464_other.dat" % SEQUENCE,
                  "REFL_%s_4_86464_8col.dat" % SEQUENCE):
        (directory / extra).write_text("# made up\n1 2 3 4\n")
    opened = reader.open_reduced_file(path, *places)
    assert opened.recipe.runs == RUNS and "runs that differ from the header" not in _kinds(opened)
    # (v2) runs that do not rise with their positions: the order of the positions
    unordered = [86463, 86461, 86462]
    assert reader.open_reduced_file(write_sequence(tmp_path / "unordered", runs=unordered), *places).recipe.runs \
        == unordered
    # (v2) a per-angle file whose run is written in another script's digits is not counted
    path = write_sequence(tmp_path / "script")
    with open(os.path.join(os.path.dirname(path), "REFL_%s_4_\u0668\u0666\u0664\u0666\u0664.dat" % SEQUENCE),
              "w") as handle:
        handle.write("# made up\n1 2 3 4\n")
    assert reader.open_reduced_file(path, *places).recipe.runs == RUNS
    # (v2) a gap at position 1; a file of position 0
    path = write_sequence(tmp_path / "gap-one")
    os.remove(os.path.join(os.path.dirname(path), "REFL_%s_1_%s.dat" % (SEQUENCE, RUNS[0])))
    _refused(reader, path, places, "position 1")
    path = write_sequence(tmp_path / "zero")
    with open(os.path.join(os.path.dirname(path), "REFL_%s_0_86464.dat" % SEQUENCE), "w") as handle:
        handle.write("# made up\n1 2 3 4\n")
    _refused(reader, path, places, "position 0")
    path = write_sequence(tmp_path / "gap")
    os.remove(os.path.join(os.path.dirname(path), "REFL_%s_2_%s.dat" % (SEQUENCE, RUNS[1])))
    _refused(reader, path, places, "position 2")
    path = write_sequence(tmp_path / "twice")
    with open(os.path.join(os.path.dirname(path), "REFL_%s_2_86464.dat" % SEQUENCE), "w") as handle:
        handle.write("# made up\n1 2 3 4\n")
    _refused(reader, path, places, "position 2")
    path = write_sequence(tmp_path / "header-only", angles=False)
    opened = reader.open_reduced_file(path, *places)
    assert opened.recipe.runs == RUNS and "runs from the header" in _kinds(opened)
    path = write_sequence(tmp_path / "header-short", angles=False, beams=["DB_made_up_1.txt"] * 4)
    _refused(reader, path, places, "shorter")
    for case, value in (("header-absent", None), ("header-not-a-list", "86461")):
        path = write_sequence(tmp_path / case, angles=False)
        _rewrite(path, lambda t, value=value: _edit_config(t, "RBnum", value))
        _refused(reader, path, places, "RBnum")
    path = write_sequence(tmp_path / "differ")
    _rewrite(path, lambda t: _edit_config(t, "RBnum", [86461, 86462, 86464]))
    opened = reader.open_reduced_file(path, *places)
    assert opened.recipe.runs == RUNS and "runs that differ from the header" in _kinds(opened)


def _edit_config(text, name, value):
    import json

    lines = text.splitlines()
    index = next(i for i, line in enumerate(lines) if line.startswith("# Config:"))
    config = json.loads(lines[index][len("# Config: "):])
    if value is None:
        config.pop(name, None)
    else:
        config[name] = value
    lines[index] = "# Config: " + json.dumps(config)
    return "\n".join(lines) + "\n"


@pytest.mark.timeout(60)
def test_settings_experiment_and_directories(tmp_path, reader, places):
    """T5 (B4): each of the seven settings the adapter sets, present, is left out and named in a note; all absent, no
    such note. The experiment: the header's only, the caller's only, both (the caller's wins), neither (refused). The
    header's directories: present (a note, not used), empty and absent (no note)."""
    path = write_sequence(tmp_path / "seven")
    opened = reader.open_reduced_file(path, *places)
    left = [note for note in opened.notes if note.kind == "settings left to the adapter"]
    assert left and all(name in left[0].sentence for name in OWNED), left
    for name in OWNED:
        assert name not in opened.recipe.settings, name
    path = write_sequence(tmp_path / "none-of-seven")
    _rewrite(path, lambda t: _drop(t, OWNED))
    opened = reader.open_reduced_file(path, *places, experiment=EXPERIMENT)
    assert "settings left to the adapter" not in _kinds(opened)
    opened = reader.open_reduced_file(write_sequence(tmp_path / "e1"), *places)
    assert opened.recipe.experiment == EXPERIMENT
    opened = reader.open_reduced_file(path, *places, experiment="IPTS-97572")
    assert opened.recipe.experiment == "IPTS-97572"
    opened = reader.open_reduced_file(write_sequence(tmp_path / "e3"), *places, experiment="IPTS-97572")
    assert opened.recipe.experiment == "IPTS-97572"
    _refused(reader, path, places, "experiment")
    four = {"_NEXUSpathRB_override": "/made/up/nexus", "_DBpath_override": "/made/up/beams",
            "_Spath_override": "/made/up/save", "_BINpath_override": "/made/up/binary"}
    path = write_sequence(tmp_path / "directories", settings=four)
    opened = reader.open_reduced_file(path, *places)
    assert sorted(note.about for note in opened.notes if note.kind == "the header's directories not used") == \
        sorted(four), opened.notes
    assert (opened.recipe.raw_directory, opened.recipe.direct_beam_directory) == places
    path = write_sequence(tmp_path / "directories-empty", settings={"_NEXUSpathRB_override": ""})
    _rewrite(path, lambda t: _edit_config(t, "_Spath_override", None))
    assert "the header's directories not used" not in _kinds(reader.open_reduced_file(path, *places))


def _drop(text, names):
    for name in names:
        text = _edit_config(text, name, None)
    return text


@pytest.mark.timeout(60)
def test_a_short_list_is_completed_and_marked(tmp_path, reader, places):
    """T6 (B5): each of the five per-run lists at a length of 0, 1, one less than the runs, as many, one more, and a
    value that is not a list: completed with its last entry, with a note naming it and its lengths, only for a length
    of 1 or one less; another per-run list too short (RB_Ymin) is left as it is."""
    n = len(RUNS)
    for name in COMPLETED:
        for length in (0, 1, n - 1, n, n + 1):
            value = [7.0 + i for i in range(length)]
            path = write_sequence(tmp_path / ("%s-%d" % (name, length)))
            _rewrite(path, lambda t, name=name, value=value: _edit_config(t, name, value))
            opened = reader.open_reduced_file(path, *places)
            notes = [note for note in opened.notes if note.kind == "a list completed" and note.about == name]
            if 1 <= length < n:
                assert opened.recipe.settings[name] == value + [value[-1]] * (n - length), (name, length)
                assert len(notes) == 1 and "%d" % length in notes[0].sentence and "%d" % n in notes[0].sentence
                import re

                form = re.search(r"had (\d+) entries for (\d+) runs", notes[0].sentence)
                assert form and form.groups() == (str(length), str(n)), notes[0].sentence
            else:
                assert opened.recipe.settings[name] == value and not notes, (name, length)
        path = write_sequence(tmp_path / ("%s-scalar" % name))
        _rewrite(path, lambda t, name=name: _edit_config(t, name, 5.0))
        assert reader.open_reduced_file(path, *places).recipe.settings[name] == 5.0
    path = write_sequence(tmp_path / "rb-ymin")
    _rewrite(path, lambda t: _edit_config(t, "RB_Ymin", [120]))
    opened = reader.open_reduced_file(path, *places)
    assert opened.recipe.settings["RB_Ymin"] == [120] and "a list completed" not in _kinds(opened)


AUDIT = r"""
import os, sys
path, raw, beams = sys.argv[1:4]
seen = []
sys.addaudithook(lambda event, args: seen.append(os.fspath(args[0])) if event == "open" and args and
                 isinstance(args[0], (str, bytes, os.PathLike)) else None)
from quicknxs.liqref import reduced_file
reduced_file.open_reduced_file(path, raw, beams)
print("opened under the direct-beam directory:", [p for p in seen if str(p).startswith(beams)])
"""


@pytest.mark.timeout(60)
def test_direct_beams_are_found_by_name(tmp_path, reader, places, monkeypatch):
    """T7 (B6): every name found; one missing (a note, not a refusal); a name used by several angles (looked for
    once); the list absent or not a list (refused); a name with a directory in it (refused). No direct-beam file is
    opened (the opening calls are counted)."""
    opened_paths, looked = [], []
    real_open, real_isfile = builtins.open, os.path.isfile

    def counting_open(file, *args, **named):
        if not isinstance(file, int):
            opened_paths.append(os.fspath(file))
        return real_open(file, *args, **named)

    def counting_isfile(path):
        looked.append(os.fspath(path))
        return real_isfile(path)

    path = write_sequence(tmp_path / "found")
    monkeypatch.setattr(builtins, "open", counting_open)
    monkeypatch.setattr(os.path, "isfile", counting_isfile)
    opened = reader.open_reduced_file(path, *places)
    monkeypatch.setattr(builtins, "open", real_open)
    monkeypatch.setattr(os.path, "isfile", real_isfile)
    assert [note.about for note in opened.notes if note.kind == "a direct-beam file found"] == [
        "DB_made_up_1.txt", "DB_made_up_2.txt"]
    assert not [p for p in opened_paths if p.startswith(places[1])], opened_paths
    assert sum(1 for p in looked if p.endswith("DB_made_up_1.txt")) == 1, looked
    # (v2) by any way of opening: the interpreter's own audit of `open`, in a child process
    done = subprocess.run([sys.executable, "-c", AUDIT, path, places[0], places[1]], capture_output=True, text=True,
                          timeout=100)
    assert done.returncode == 0, done.stderr[-2000:]
    assert done.stdout.strip() == "opened under the direct-beam directory: []", done.stdout
    path = write_sequence(tmp_path / "missing", beams=["DB_made_up_1.txt", "DB_made_up_3.txt", "DB_made_up_1.txt"])
    opened = reader.open_reduced_file(path, *places)
    assert [note.about for note in opened.notes if note.kind == "a direct-beam file missing"] == ["DB_made_up_3.txt"]
    for case, value, says in (("absent", None, "DBname"), ("not-a-list", "DB_made_up_1.txt", "DBname"),
                              ("a-path", ["beams/DB_made_up_1.txt"] * 3, "a file's name")):
        path = write_sequence(tmp_path / ("beams-" + case))
        _rewrite(path, lambda t, value=value: _edit_config(t, "DBname", value))
        _refused(reader, path, places, says)


@pytest.mark.timeout(60)
def test_notes_are_a_closed_list(tmp_path, reader, places):
    """T8 (B7, B8): each kind of the closed list is produced by an opened file; a note holds its kind, what it is about
    and a sentence; the writer's note gives the file's time of modification."""
    seen = set()
    path = write_sequence(tmp_path / "a", settings={"_NEXUSpathRB_override": "/made/up/nexus",
                                                    "tof_min": [1000.0]},
                          beams=["DB_made_up_1.txt", "DB_made_up_3.txt", "DB_made_up_1.txt"])
    _rewrite(path, lambda t: _edit_config(t, "RBnum", [86461, 86462, 86464]))
    opened = reader.open_reduced_file(path, *places)
    seen.update(_kinds(opened))
    seen.update(_kinds(reader.open_reduced_file(write_sequence(tmp_path / "b", angles=False), *places)))
    assert seen == set(KINDS) and set(reader.KINDS) == set(KINDS), (set(KINDS) - seen, reader.KINDS)
    for note in opened.notes:
        assert note.kind in reader.KINDS and isinstance(note.about, str) and note.sentence, note
    os.utime(path, (946684800, 946684800))  # (v2) a fixed past time: 2000-01-01 00:00:00 UTC
    opened = reader.open_reduced_file(path, *places)
    writer = [note for note in opened.notes if note.kind == "the writer not stated"][0]
    assert "2000-01-01 00:00:00" in writer.sentence, writer.sentence


@pytest.mark.timeout(60)
def test_system_errors_carry_their_cause(tmp_path, reader, places):
    """T9 (B9): the file absent, a directory, unreadable by its own mode, in a directory that cannot be searched, in
    one that cannot be listed: the one error type, with the system's error as its cause. For the superuser the
    permission values are not run."""
    path = write_sequence(tmp_path / "ok")
    error = _refused(reader, os.path.join(str(tmp_path), "nowhere", "REFL_86460_combined.dat"), places, "")
    assert isinstance(error.__cause__, FileNotFoundError), error.__cause__
    folder = tmp_path / "REFL_86460_combined.dat"
    folder.mkdir()
    assert isinstance(_refused(reader, folder, places, "").__cause__, IsADirectoryError)
    if os.geteuid() == 0:
        pytest.skip("permissions do not bind for the superuser: the remaining values are not run")
    for target, mode in ((path, 0), (os.path.dirname(path), 0o600), (os.path.dirname(path), 0o311)):
        before = os.stat(target).st_mode & 0o7777
        os.chmod(target, mode)
        try:
            assert isinstance(_refused(reader, path, places, "").__cause__, PermissionError), (target, mode)
        finally:
            os.chmod(target, before)


@pytest.mark.timeout(60)
def test_nothing_of_the_file_is_run_or_followed(tmp_path, reader, places, monkeypatch):
    """T10 (B10): a setting whose text would do something if evaluated is data in the recipe, and a `# Config:` text
    that is such an expression, not JSON, is refused and not run; a header whose
    directories point at another directory: that directory is not listed (the listing calls are counted); a suffix
    with pattern characters is compared whole."""
    marker = tmp_path / "ran"
    code = "__import__('pathlib').Path(%r).touch()" % str(marker)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    path = write_sequence(tmp_path / "code", settings={"made_up_note": code, "_NEXUSpathRB_override": str(elsewhere),
                                                       "_DBpath_override": str(elsewhere)})
    listed = []
    real_listdir, real_scandir = os.listdir, os.scandir
    monkeypatch.setattr(os, "listdir", lambda p=".": (listed.append(os.fspath(p)), real_listdir(p))[1])
    monkeypatch.setattr(os, "scandir", lambda p=".": (listed.append(os.fspath(p)), real_scandir(p))[1])
    opened = reader.open_reduced_file(path, *places)
    monkeypatch.setattr(os, "listdir", real_listdir)
    monkeypatch.setattr(os, "scandir", real_scandir)
    assert opened.recipe.settings["made_up_note"] == code and not marker.exists()
    assert set(listed) <= {os.path.dirname(path)}, listed
    # (v2) the header's save and binary folders name another directory holding per-angle files of this sequence
    decoy = tmp_path / "decoy"
    write_sequence(decoy, runs=[86464, 86465, 86466])
    path = write_sequence(tmp_path / "own", settings={"_Spath_override": str(decoy), "_BINpath_override": str(decoy)})
    listed.clear()
    monkeypatch.setattr(os, "listdir", lambda p=".": (listed.append(os.fspath(p)), real_listdir(p))[1])
    monkeypatch.setattr(os, "scandir", lambda p=".": (listed.append(os.fspath(p)), real_scandir(p))[1])
    opened = reader.open_reduced_file(path, *places)
    monkeypatch.setattr(os, "listdir", real_listdir)
    monkeypatch.setattr(os, "scandir", real_scandir)
    assert opened.recipe.runs == RUNS and set(listed) == {os.path.dirname(path)}, (opened.recipe.runs, listed)
    # a `# Config:` text that is an expression, not JSON: refused, and not run
    path = write_sequence(tmp_path / "expression")
    _rewrite(path, lambda t: _config_as(t, '{"made_up": %s}' % code))
    _refused(reader, path, places, "JSON")
    assert not marker.exists()
    path = write_sequence(tmp_path / "pattern", suffix="_x.y")
    (tmp_path / "pattern" / ("REFL_%s_4_86464_xay.dat" % SEQUENCE)).write_text("# made up\n1 2 3 4\n")
    assert reader.open_reduced_file(path, *places).recipe.runs == RUNS


@pytest.mark.timeout(60)
def test_reads_what_the_library_reads(tmp_path, reader, places):
    """T11 (B2, V2): for a file written by the library's writer, the settings the reader takes are the object the
    library's own loader returns, but for the seven the adapter sets."""
    from lr_reduction.new_reduction_from_file import load_from_file

    path = write_sequence(tmp_path / "library")
    theirs = load_from_file(path)["config"]
    opened = reader.open_reduced_file(path, *places)
    assert opened.recipe.settings == {name: value for name, value in theirs.items() if name not in OWNED}
    import json

    # (v2) as text, the keys in order: 1 and 1.0, true and 1 are told apart
    assert json.dumps(opened.recipe.settings) == json.dumps(
        {name: value for name, value in theirs.items() if name not in OWNED})


@pytest.mark.timeout(60)
def test_the_adapter_takes_what_was_opened(tmp_path, reader, places, monkeypatch):
    """T12 (B4, V4): the opened recipe is taken by K2's adapter with a stand-in for the library: no setting is
    refused. A header with a setting the configuration does not have is opened, and refused by the adapter."""
    from quicknxs.liqref import adapter

    from tests.liqref_adapter_test import StandIn, _real_config

    StandIn.behaviour, StandIn.calls = {}, []
    monkeypatch.setattr(adapter, "_library", lambda: (StandIn, _real_config(), "made-up", "0" * 40))
    opened = reader.open_reduced_file(write_sequence(tmp_path / "taken", runs=RUNS[:2]), *places)
    adapter.reduce_recipe(opened.recipe)
    path = write_sequence(tmp_path / "unknown", runs=RUNS[:2])
    _rewrite(path, lambda t: _edit_config(t, "made_up_setting", 1))
    opened = reader.open_reduced_file(path, *places)
    with pytest.raises(adapter.LiqrefError) as raised:
        adapter.reduce_recipe(opened.recipe)
    assert "made_up_setting" in str(raised.value)


@pytest.mark.timeout(60)
def test_the_leg_checks_the_cache_copies(tmp_path):
    """T13 (B11, v2): a made-up manifest row whose direct-beam copy in the seat's cache is missing, then is not the
    recorded one: the row cannot run, as K1's and K2's legs say, before its stored file is opened; the detail names
    the row and no file or value."""
    import hashlib
    import json

    from gate import file_truth, rows

    cache, mount, scratch = tmp_path / "cache", tmp_path / "REF_L", tmp_path / "scratch"
    beams = cache / "direct-beam" / EXPERIMENT
    for directory in (beams, mount, scratch):
        directory.mkdir(parents=True)
    content = b"made up\n"
    recipe = {"ipts": EXPERIMENT, "runs": RUNS, "repairs": [], "config": {},
              "source_header": "/made/up/REF_L/%s/shared/REFL_%s_combined.dat" % (EXPERIMENT, SEQUENCE),
              "direct_beam": [{"name": "DB_made_up_1.txt", "sha1": hashlib.sha1(content).hexdigest()}]}
    path = tmp_path / "recipe.json"
    path.write_text(json.dumps(recipe))
    row = rows.Row(7, str(path), str(cache), str(mount), str(scratch))
    for state in ("missing", "changed"):
        if state == "changed":
            (beams / "DB_made_up_1.txt").write_bytes(b"made up, changed\n")
        outcome, detail = file_truth.reduce_row(row)
        assert outcome == "cannot" and detail.startswith("manifest row 7:"), (state, outcome, detail)
        assert "DB_made_up" not in detail and EXPERIMENT not in detail, detail

