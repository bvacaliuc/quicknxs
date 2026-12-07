"""The direct beam read from a spectrum file (quicknxs/liqref/direct_beam.py; K5, B1 to B9): the pins that need no
facility. The fixtures are written as the library's direct-beam maker writes them (`np.savetxt` with its header
lines, direct_beam_maker.py), on made-up arrays. Every number and every name here is made up and was checked against
the exported reference before use.
"""
import builtins
import hashlib
import os
import subprocess
import sys

import numpy as np
import pytest

RUNS_TEXT = "[86471, 86472]"
HEADER = {"Cd attenuator": "[0, 0]", "db_runs": RUNS_TEXT, "db_pixel": "142.25", "db_pixel_err": "0.5",
          "tthd": "-0.75", "tthd_err": "0.01"}


def write_beam(path, header=HEADER, rows=None, extra=()):
    """A spectrum file as the library's maker writes it: its header lines, then rows of three numbers."""
    lines = ["Processed DB spectrum from spectrum maker"]
    lines += ["%s = %s" % (key, value) for key, value in header.items()]
    lines += list(extra) + ["columns = lambda intensity error"]
    data = rows if rows is not None else np.column_stack((np.array([2.5, 3.0, 3.5]), np.array([10.0, 20.0, 15.0]),
                                                           np.array([1.0, 2.0, 1.5])))
    os.makedirs(os.path.dirname(str(path)), exist_ok=True)
    np.savetxt(str(path), data, header="\n".join(lines), delimiter="\t")
    return str(path)


def _bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha1(path):
    with open(path, "rb") as handle:
        return hashlib.sha1(handle.read()).hexdigest()


@pytest.fixture
def beam():
    from quicknxs.liqref import direct_beam

    return direct_beam


def _refused(call, says):
    from quicknxs.liqref.adapter import LiqrefError

    with pytest.raises(LiqrefError) as raised:
        call()
    assert says in str(raised.value), (says, str(raised.value))
    return raised.value


CLEAN_IMPORT = r"""
import os, sys
home = os.environ["HOME"]
before = sorted(os.listdir(home)), sorted(os.listdir("."))
import quicknxs.liqref.direct_beam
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


@pytest.mark.timeout(60)
def test_the_object_is_what_the_library_reads(tmp_path, beam, monkeypatch):
    """T2 (B2): a complete header: the arrays and the header texts are the ones the library's load_db_file returns, the
    numbers as numbers, the hash that of the file's content, the file read once. Without db_pixel, without tthd,
    without the two errors: None there. A value that is not a number (refused, the key named); a line without `=`
    (passed over). Rows of three columns; of another number (refused); none (refused)."""
    import quicknxs.liqref_engine  # noqa: F401
    from lr_reduction.nr_tools import load_db_file

    path = write_beam(tmp_path / "a" / "DB_made_up_1.txt", extra=["a line without an equals sign"])
    opened = []
    real_open = builtins.open

    def counting(file, *args, **named):
        if not isinstance(file, int) and os.fspath(file) == path:
            opened.append(file)
        return real_open(file, *args, **named)

    monkeypatch.setattr(builtins, "open", counting)
    read = beam.read_direct_beam(path)
    monkeypatch.setattr(builtins, "open", real_open)
    assert len(opened) == 1, opened
    wavelength, intensity, error, meta = load_db_file(os.path.dirname(path), "DB_made_up_1.txt")
    for mine, theirs in ((read.wavelength, wavelength), (read.intensity, intensity), (read.error, error)):
        assert np.array_equal(mine, theirs)
    assert read.header == meta
    assert (read.db_pixel, read.db_pixel_err, read.tthd, read.tthd_err) == (142.25, 0.5, -0.75, 0.01)
    assert read.db_runs == RUNS_TEXT and read.attenuator == "[0, 0]"
    assert read.origin.sha1 == _sha1(path)
    for missing in ("db_pixel", "tthd", "db_pixel_err"):
        header = {key: value for key, value in HEADER.items() if key != missing}
        if missing == "db_pixel_err":
            header.pop("tthd_err")
        read = beam.read_direct_beam(write_beam(tmp_path / ("no-" + missing) / "DB_made_up_1.txt", header=header))
        assert getattr(read, missing) is None, missing
    _refused(lambda: beam.read_direct_beam(write_beam(tmp_path / "nan" / "DB_made_up_1.txt",
                                                      header=dict(HEADER, db_pixel="left"))), "db_pixel")
    _refused(lambda: beam.read_direct_beam(write_beam(tmp_path / "cols" / "DB_made_up_1.txt",
                                                      rows=np.ones((3, 4)))), "three columns")
    _refused(lambda: beam.read_direct_beam(write_beam(tmp_path / "rows" / "DB_made_up_1.txt",
                                                      rows=np.ones((0, 3)))), "no rows")


@pytest.mark.timeout(60)
def test_the_origin_tells_two_files_apart(tmp_path, beam):
    """T3 (B3): one file's origin: its name, absolute path, SHA-1, size, time of modification and source runs. Two
    files of one name with the same content: one hash, two paths. Two of one name with different content: two."""
    one = write_beam(tmp_path / "one" / "DB_made_up_1.txt")
    origin = beam.read_direct_beam(one).origin
    assert (origin.name, origin.path, origin.sha1) == ("DB_made_up_1.txt", os.path.abspath(one), _sha1(one))
    assert origin.size == os.path.getsize(one) and origin.mtime == os.path.getmtime(one)
    assert origin.db_runs == RUNS_TEXT
    two = write_beam(tmp_path / "two" / "DB_made_up_1.txt")
    other = beam.read_direct_beam(two).origin
    assert other.sha1 == origin.sha1 and other.path != origin.path
    three = write_beam(tmp_path / "three" / "DB_made_up_1.txt", header=dict(HEADER, db_pixel="143.0"))
    assert beam.read_direct_beam(three).origin.sha1 != origin.sha1


@pytest.mark.timeout(60)
def test_the_two_common_cases_go_on(tmp_path, beam, monkeypatch):
    """T4 (B4, B5 (1), (2)): records with the name only, with a hash, with a path, with source runs. Verified by path
    and by name (goes on, nothing said); no hash, by path and by name (goes on, marked "direct beam not verified"). No
    other directory is listed and no other file opened (the calls are counted)."""
    directory = tmp_path / "beams"
    path = write_beam(directory / "DB_made_up_1.txt")
    write_beam(tmp_path / "elsewhere" / "DB_made_up_1.txt", header=dict(HEADER, db_pixel="150.0"))
    digest = _sha1(path)
    listed, opened = [], []
    real_listdir, real_scandir, real_open = os.listdir, os.scandir, builtins.open
    monkeypatch.setattr(os, "listdir", lambda p=".": (listed.append(os.fspath(p)), real_listdir(p))[1])
    monkeypatch.setattr(os, "scandir", lambda p=".": (listed.append(os.fspath(p)), real_scandir(p))[1])
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (opened.append(f), real_open(f, *a, **k))[1])
    answers = [beam.tell(beam.Record("DB_made_up_1.txt", sha1=digest), str(directory)),
               beam.tell(beam.Record("DB_made_up_1.txt", path=path, sha1=digest), str(tmp_path / "elsewhere")),
               beam.tell(beam.Record("DB_made_up_1.txt"), str(directory)),
               beam.tell(beam.Record("DB_made_up_1.txt", path=path, db_runs=RUNS_TEXT), str(tmp_path / "elsewhere"))]
    monkeypatch.setattr(os, "listdir", real_listdir)
    monkeypatch.setattr(os, "scandir", real_scandir)
    monkeypatch.setattr(builtins, "open", real_open)
    assert [(a.case, a.goes_on) for a in answers] == [("verified", True), ("verified", True),
                                                      ("not verified", True), ("not verified", True)], answers
    assert answers[0].said == "" and "direct beam not verified" in answers[2].said
    assert all(answer.beam.origin.path == os.path.abspath(path) for answer in answers), answers
    assert listed == [] and {os.fspath(f) for f in opened if not isinstance(f, int)} == {path}, (listed, opened)


@pytest.mark.timeout(60)
def test_the_cases_that_stop(tmp_path, beam):
    """T5 (B5 (3), (4), (5), B6): changed, with a recorded time and without one (stops, with the file, both hashes and
    both times); the answer "use it all the same" given (used though changed, holding the same) and not given. Gone,
    with source runs and without (stops, says whether it could be made again). Lacking the direct pixel, the detector
    angle, both (stops, says which and why). A path that is a directory; a file unreadable by its own mode; one in a
    directory that cannot be searched: the one error type, the system's error as its cause."""
    directory = tmp_path / "beams"
    path = write_beam(directory / "DB_made_up_1.txt")
    for mtime in (None, 1700000000.0):
        record = beam.Record("DB_made_up_1.txt", sha1="0" * 40, mtime=mtime)
        answer = beam.tell(record, str(directory))
        assert (answer.case, answer.goes_on) == ("changed", False), answer
        for shown in (_sha1(path), "0" * 40, "DB_made_up_1.txt"):
            assert shown in answer.said, (shown, answer.said)
        assert ("recorded time" in answer.said) == (mtime is not None), answer.said
        used = beam.tell(record, str(directory), use_changed=True)
        assert (used.case, used.goes_on) == ("used though changed", True) and _sha1(path) in used.said
    for runs, says in (("[86473]", "could be made again from its source runs"), (None, "no source runs")):
        answer = beam.tell(beam.Record("DB_made_up_9.txt", sha1="0" * 40, db_runs=runs), str(directory))
        assert (answer.case, answer.goes_on) == ("gone", False) and says in answer.said, answer
    for lacking in (("db_pixel",), ("tthd",), ("db_pixel", "tthd")):
        header = {key: value for key, value in HEADER.items() if key not in lacking}
        lacks = write_beam(tmp_path / "-".join(lacking) / "DB_made_up_1.txt", header=header)
        answer = beam.tell(beam.Record("DB_made_up_1.txt"), os.path.dirname(lacks))
        assert answer.case == "lacks the direct pixel or the detector angle" and not answer.goes_on, answer
        assert all(key in answer.said for key in lacking) and "the reduction reads" in answer.said, answer.said
    folder = tmp_path / "folder" / "DB_made_up_1.txt"
    folder.mkdir(parents=True)
    assert isinstance(_refused(lambda: beam.tell(beam.Record("DB_made_up_1.txt"), str(folder.parent)), "")
                      .__cause__, IsADirectoryError)
    if os.geteuid() == 0:
        pytest.skip("permissions do not bind for the superuser: the remaining values are not run")
    for target, mode in ((path, 0), (str(directory), 0o600)):
        before = os.stat(target).st_mode & 0o7777
        os.chmod(target, mode)
        try:
            error = _refused(lambda: beam.tell(beam.Record("DB_made_up_1.txt"), str(directory)), "")
            assert isinstance(error.__cause__, PermissionError), (target, error.__cause__)
        finally:
            os.chmod(target, before)


@pytest.mark.timeout(60)
def test_a_direct_pixel_that_disagrees(tmp_path, beam):
    """T6 (B7): the rule (FACTOR times the larger of the two errors; FLOOR pixels when the file has no error), both
    marked proposed; below, at and above it, with the file's error larger and with the computed one larger; the file
    without an error, below, at ("at least one pixel": disagrees) and above one pixel; nothing handed in (nothing
    compared); where nobody answers the
    file's value is used and the choice recorded with both values and the one not taken; a named choice recorded."""
    assert beam.FACTOR == 3 and beam.FLOOR == 1.0 and "proposed" in beam.RULE_STATUS
    read = beam.read_direct_beam(write_beam(tmp_path / "a" / "DB_made_up_1.txt"))  # 142.25 +- 0.5
    for computed, error, disagree in ((143.7, 0.1, False), (143.75, 0.1, False), (143.8, 0.1, True),
                                      (142.25 + 2.9, 1.0, False), (142.25 + 3.1, 1.0, True)):
        answer = beam.compare_pixel(read, computed, error)
        assert answer.disagree is disagree, (computed, error, answer)
        assert answer.used == 142.25 and answer.chosen_by == "nobody answered" and answer.not_taken == computed
        assert answer.file == (142.25, 0.5) and answer.computed == (computed, error)
    plain = beam.read_direct_beam(write_beam(tmp_path / "b" / "DB_made_up_1.txt",
                                             header={k: v for k, v in HEADER.items() if k != "db_pixel_err"}))
    for computed, disagree in ((143.0, False), (143.25, True), (143.5, True)):
        assert beam.compare_pixel(plain, computed, 0.0).disagree is disagree, computed
    assert beam.compare_pixel(read, None, None) is None
    named = beam.compare_pixel(read, 150.0, 0.1, choice="the computed one")
    assert named.chosen_by == "the computed one" and named.used == 150.0 and named.not_taken == 142.25
    assert read.db_pixel == 142.25


@pytest.mark.timeout(60)
def test_what_is_reduced_is_what_was_read(tmp_path, beam, monkeypatch):
    """T7 (B8): one object; several of different names; two of one name and one hash (written once); two of one name
    and two hashes (refused); a directory that holds a file of that name already (refused). A file changed on disk
    after it was read is staged with the content read. The directory read from lists as it did before, after reading,
    telling apart, staging and a reduction through K2's adapter with a stand-in for the library; nothing is written
    beside the directory given."""
    from quicknxs.liqref import adapter

    from tests.liqref_adapter_test import StandIn, _real_config

    source = tmp_path / "experiment"
    one = write_beam(source / "DB_made_up_1.txt")
    two = write_beam(source / "DB_made_up_2.txt", header=dict(HEADER, db_pixel="150.0"))
    before = sorted(os.listdir(str(source)))
    first, second = beam.read_direct_beam(one), beam.read_direct_beam(two)
    content = _bytes(one)
    write_beam(source / "DB_made_up_1.txt", header=dict(HEADER, db_pixel="999.0"))
    staged = tmp_path / "staged"
    staged.mkdir()
    beam.stage([first, second, first], str(staged))
    assert sorted(os.listdir(str(staged))) == ["DB_made_up_1.txt", "DB_made_up_2.txt"]
    assert _bytes(str(staged / "DB_made_up_1.txt")) == content
    assert sorted(os.listdir(str(tmp_path))) == ["experiment", "staged"]
    other = beam.read_direct_beam(write_beam(tmp_path / "x" / "DB_made_up_1.txt", header=dict(HEADER, tthd="1.0")))
    _refused(lambda: beam.stage([first, other], str(tmp_path / "staged-2")), "two contents")
    _refused(lambda: beam.stage([first], str(staged)), "already")
    StandIn.behaviour, StandIn.calls = {}, []
    monkeypatch.setattr(adapter, "_library", lambda: (StandIn, _real_config(), "made-up", "0" * 40))
    raw = tmp_path / "raw"
    raw.mkdir()
    recipe = adapter.Recipe(runs=[86471, 86472], experiment="IPTS-97581", raw_directory=str(raw),
                            direct_beam_directory=str(staged),
                            settings={"DBname": ["DB_made_up_1.txt", "DB_made_up_2.txt"], "RB_Ymin": [120, 121],
                                      "RB_Ymax": [140, 141]})
    adapter.reduce_recipe(recipe)
    assert sorted(os.listdir(str(source))) == before
    assert [call for call in StandIn.calls if call[0] == "reduce"][0][1]["_DBpath_override"] == str(staged)


@pytest.mark.timeout(60)
def test_a_sequence_of_direct_beams(tmp_path, beam, monkeypatch):
    """T8 (B9): every run verified; one run of several stopped (every run's case answered, the stopped runs named);
    a name used by several runs (read once)."""
    directory = tmp_path / "beams"
    one = write_beam(directory / "DB_made_up_1.txt")
    digest = _sha1(one)
    records = {"DB_made_up_1.txt": beam.Record("DB_made_up_1.txt", sha1=digest)}
    reads = []
    real = beam.read_direct_beam
    monkeypatch.setattr(beam, "read_direct_beam", lambda path: (reads.append(path), real(path))[1])
    answer = beam.tell_sequence([86471, 86472, 86473], ["DB_made_up_1.txt"] * 3, str(directory), records)
    assert [case for _run, case in answer.cases] == ["verified"] * 3 and answer.stopped == []
    assert len(reads) == 1, reads
    records["DB_made_up_2.txt"] = beam.Record("DB_made_up_2.txt", sha1="0" * 40)
    answer = beam.tell_sequence([86471, 86472, 86473], ["DB_made_up_1.txt", "DB_made_up_2.txt", "DB_made_up_1.txt"],
                                str(directory), records)
    assert [case for _run, case in answer.cases] == ["verified", "gone", "verified"] and answer.stopped == [86472]
