"""The direct beam read from a spectrum file (quicknxs/liqref/direct_beam.py; K5, B1 to B9): the pins that need no
facility. The fixtures are written as the library's direct-beam maker writes them (`np.savetxt` with its header
lines, direct_beam_maker.py), on made-up arrays. Every number and every name here is made up and was checked against
the exported reference before use.
"""
import errno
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
    real_open = os.open

    def counting(file, *args, **named):
        if not isinstance(file, int) and os.fspath(file) == path:
            opened.append(file)
        return real_open(file, *args, **named)

    monkeypatch.setattr(os, "open", counting)
    read = beam.read_direct_beam(path)
    monkeypatch.setattr(os, "open", real_open)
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
    real_listdir, real_scandir, real_open = os.listdir, os.scandir, os.open
    monkeypatch.setattr(os, "listdir", lambda p=".": (listed.append(os.fspath(p)), real_listdir(p))[1])
    monkeypatch.setattr(os, "scandir", lambda p=".": (listed.append(os.fspath(p)), real_scandir(p))[1])
    monkeypatch.setattr(os, "open", lambda f, *a, **k: (opened.append(f), real_open(f, *a, **k))[1])
    answers = [beam.tell(beam.Record("DB_made_up_1.txt", sha1=digest), str(directory)),
               beam.tell(beam.Record("DB_made_up_1.txt", path=path, sha1=digest), str(tmp_path / "elsewhere")),
               beam.tell(beam.Record("DB_made_up_1.txt"), str(directory)),
               beam.tell(beam.Record("DB_made_up_1.txt", path=path, db_runs=RUNS_TEXT), str(tmp_path / "elsewhere"))]
    monkeypatch.setattr(os, "listdir", real_listdir)
    monkeypatch.setattr(os, "scandir", real_scandir)
    monkeypatch.setattr(os, "open", real_open)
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
    real = beam._bytes_of
    monkeypatch.setattr(beam, "_bytes_of", lambda path: (reads.append(path), real(path))[1])
    answer = beam.tell_sequence([86471, 86472, 86473], ["DB_made_up_1.txt"] * 3, str(directory), records)
    assert [case for _run, case in answer.cases] == ["verified"] * 3 and answer.stopped == []
    assert len(reads) == 1, reads
    records["DB_made_up_2.txt"] = beam.Record("DB_made_up_2.txt", sha1="0" * 40)
    answer = beam.tell_sequence([86471, 86472, 86473], ["DB_made_up_1.txt", "DB_made_up_2.txt", "DB_made_up_1.txt"],
                                str(directory), records)
    assert [case for _run, case in answer.cases] == ["verified", "gone", "verified"] and answer.stopped == [86472]


# ------------------------------------------------------------------------------------------------ v2
AUDIT = r"""
import os, sys
path = sys.argv[1]
seen = []
sys.addaudithook(lambda event, args: seen.append(os.fspath(args[0])) if event == "open" and args and
                 isinstance(args[0], (str, bytes, os.PathLike)) else None)
from quicknxs.liqref import direct_beam
direct_beam.read_direct_beam(path)
print("opened:", sum(1 for p in seen if os.path.abspath(str(p)) == os.path.abspath(path)))
"""


@pytest.mark.timeout(120)
def test_v2_the_object_read_once_and_refused_as_one_type(tmp_path, beam):
    """T2 (v2; B2, D-6): the file read once by any way of opening (an audit hook on `open` in a child); a header
    without the two errors: both absent; the time of modification is the file's (set to a made-up past time first).
    A byte that is not UTF-8 in a header, a row that holds text, rows of different lengths: K2's error with the
    parser's or the decoder's error as its cause; two columns: K2's error."""
    from quicknxs.liqref.adapter import LiqrefError

    path = write_beam(tmp_path / "a" / "DB_made_up_1.txt")
    done = subprocess.run([sys.executable, "-c", AUDIT, path], capture_output=True, text=True, timeout=100)
    assert done.returncode == 0 and done.stdout.strip() == "opened: 1", (done.stdout, done.stderr[-500:])
    header = {key: value for key, value in HEADER.items() if key not in ("db_pixel_err", "tthd_err")}
    read = beam.read_direct_beam(write_beam(tmp_path / "b" / "DB_made_up_1.txt", header=header))
    assert read.db_pixel_err is None and read.tthd_err is None
    os.utime(path, (946684800.0, 946684800.0))
    assert beam.read_direct_beam(path).origin.mtime == 946684800.0
    for case, change, cause in (("latin", lambda b: b.replace(b"spectrum", b"spectr\xfcm", 1), UnicodeDecodeError),
                                ("text", lambda b: b.rstrip(b"\n") + b"\n1.0\tmade\t2.0\n", ValueError),
                                ("ragged", lambda b: b.rstrip(b"\n") + b"\n1.0\t2.0\n", ValueError)):
        target = write_beam(tmp_path / case / "DB_made_up_1.txt")
        content = _bytes(target)
        with open(target, "wb") as handle:
            handle.write(change(content))
        with pytest.raises(LiqrefError) as raised:
            beam.read_direct_beam(target)
        assert isinstance(raised.value.__cause__, cause), (case, raised.value.__cause__)
    _refused(lambda: beam.read_direct_beam(write_beam(tmp_path / "two" / "DB_made_up_1.txt",
                                                      rows=np.ones((3, 2)))), "three columns")


@pytest.mark.timeout(60)
def test_v2_a_name_is_a_name(tmp_path, beam, monkeypatch):
    """T4 (v2; B5, D-6): a record named `../x`, `a/b`, by an absolute path, or holding a NUL: K2's error, and nothing
    is looked at (the calls are counted). A record with only a name whose file is gone, a file of that name in a
    directory beside the one given: "gone", nothing else looked into."""
    directory = tmp_path / "beams"
    directory.mkdir()
    write_beam(tmp_path / "beside" / "DB_made_up_1.txt")
    looked = []
    for name in ("os.lstat", "os.stat", "os.listdir", "os.scandir"):
        module, function = name.split(".")
        real = getattr(os, function)
        monkeypatch.setattr(os, function, lambda *a, real=real, **k: (looked.append(a[0] if a else None),
                                                                       real(*a, **k))[1])
    for name in ("../DB_made_up_1.txt", "beside/DB_made_up_1.txt", str(tmp_path / "beside" / "DB_made_up_1.txt"),
                 "DB_made\x00_up.txt"):
        looked.clear()
        _refused(lambda name=name: beam.tell(beam.Record(name), str(directory)), "")
        assert looked == [], (name, looked)
    looked.clear()
    answer = beam.tell(beam.Record("DB_made_up_1.txt"), str(directory))
    assert answer.case == "gone"
    assert all(os.path.dirname(os.fspath(p)) == str(directory) for p in looked if p is not None), looked


@pytest.mark.timeout(60)
def test_v2_the_hash_comes_first_and_each_field_is_shown(tmp_path, beam):
    """T5 (v2; B5, B6, B10): a record with a hash and a copy that no longer parses (a letter in a row; a fourth
    column): "changed", with both hashes, not the parser's error. Each stop holds its fields, asserted by value, with
    a recorded time that is not the file's: changed (name, path, the file's hash, the recorded hash, the file's time,
    the recorded time), gone (name, source runs), lacking (what is lacking)."""
    directory = tmp_path / "beams"
    path = write_beam(directory / "DB_made_up_1.txt")
    good = _sha1(path)
    os.utime(path, (946684800.0, 946684800.0))
    for case, change in (("letter", lambda b: b.rstrip(b"\n") + b"\n1.0\tx\t2.0\n"),
                         ("fourth", lambda b: b.replace(b"\t1.5", b"\t1.5\t9.0"))):
        bad = write_beam(tmp_path / case / "DB_made_up_1.txt")
        with open(bad, "wb") as handle:
            handle.write(change(_bytes(bad)))
        answer = beam.tell(beam.Record("DB_made_up_1.txt", sha1=good), os.path.dirname(bad))
        assert answer.case == "changed" and not answer.goes_on, (case, answer)
        assert answer.details["file_sha1"] == _sha1(bad) and answer.details["recorded_sha1"] == good, answer.details
    record = beam.Record("DB_made_up_1.txt", sha1="0" * 40, mtime=1500000000.0)
    answer = beam.tell(record, str(directory))
    assert answer.details == {"name": "DB_made_up_1.txt", "path": os.path.abspath(path), "file_sha1": good,
                              "recorded_sha1": "0" * 40, "file_mtime": 946684800.0,
                              "recorded_mtime": 1500000000.0}, answer.details
    answer = beam.tell(beam.Record("DB_made_up_9.txt", db_runs="[86473]"), str(directory))
    assert answer.details == {"name": "DB_made_up_9.txt", "db_runs": "[86473]"}, answer.details
    header = {key: value for key, value in HEADER.items() if key != "tthd"}
    lacks = write_beam(tmp_path / "lacks" / "DB_made_up_1.txt", header=header)
    answer = beam.tell(beam.Record("DB_made_up_1.txt"), os.path.dirname(lacks))
    assert answer.details == {"name": "DB_made_up_1.txt", "lacking": ["tthd"]}, answer.details


@pytest.mark.timeout(60)
def test_v2_the_rule_exactly(tmp_path, beam):
    """T6 (v2; B7, D-6): "at" values binary numbers do not hold exactly; the floor only for a file without an error;
    a file without an error, three times the computed error and one pixel each binding; an error that is not finite
    or below zero refused; a file without a direct pixel refused (K2's error)."""
    def read(pixel, error):
        header = dict(HEADER, db_pixel=pixel)
        if error is None:
            header.pop("db_pixel_err")
        else:
            header["db_pixel_err"] = error
        return beam.read_direct_beam(write_beam(tmp_path / ("%s-%s" % (pixel, error)) / "DB_made_up_1.txt",
                                                header=header))

    assert beam.TOLERANCE == 1e-9
    for (pixel, error), computed, computed_error, disagree in (
            (("142.25", "0.30"), 143.15, 0.10, False), (("127.01", None), 128.01, 0.0, True),
            (("142.25", "0.1"), 142.75, 0.1, True),
            (("142.25", None), 143.45, 0.5, False), (("142.25", None), 142.75, 0.1, False),
            (("142.25", None), 143.25, 0.1, True)):
        answer = beam.compare_pixel(read(pixel, error), computed, computed_error)
        assert answer.disagree is disagree, (pixel, error, computed, computed_error, answer)
    plain = read("142.25", "0.5")
    for computed, computed_error in ((143.0, float("nan")), (143.0, float("inf")), (143.0, -0.1),
                                     (float("nan"), 0.1)):
        _refused(lambda c=computed, e=computed_error: beam.compare_pixel(plain, c, e), "")
    lacking = beam.read_direct_beam(write_beam(tmp_path / "nopixel" / "DB_made_up_1.txt",
                                               header={k: v for k, v in HEADER.items() if k != "db_pixel"}))
    _refused(lambda: beam.compare_pixel(lacking, 143.0, 0.1), "direct pixel")


@pytest.mark.timeout(60)
def test_v2_staging_refuses_and_writes_nothing_else(tmp_path, beam):
    """T7 (v2; B8, D-6): staging into a directory that does not exist (refused, none made), into one that cannot be
    written (K2's error, the system's as its cause); a file of that name already there holding other bytes (refused,
    its bytes as they were); read, tell apart, stage: the directory read from lists as before."""
    source = tmp_path / "experiment"
    path = write_beam(source / "DB_made_up_1.txt")
    before = sorted(os.listdir(str(source)))
    answer = beam.tell(beam.Record("DB_made_up_1.txt", sha1=_sha1(path)), str(source))
    _refused(lambda: beam.stage([answer.beam], str(tmp_path / "nowhere")), "does not exist")
    assert not (tmp_path / "nowhere").exists()
    taken = tmp_path / "taken"
    taken.mkdir()
    (taken / "DB_made_up_1.txt").write_bytes(b"other bytes\n")
    _refused(lambda: beam.stage([answer.beam], str(taken)), "already")
    assert _bytes(str(taken / "DB_made_up_1.txt")) == b"other bytes\n"
    staged = tmp_path / "staged"
    staged.mkdir()
    beam.stage([answer.beam], str(staged))
    assert sorted(os.listdir(str(source))) == before
    if os.geteuid() == 0:
        pytest.skip("permissions do not bind for the superuser: the unwritable value is not run")
    locked = tmp_path / "locked"
    locked.mkdir()
    os.chmod(str(locked), 0o500)
    try:
        error = _refused(lambda: beam.stage([answer.beam], str(locked)), "")
        assert isinstance(error.__cause__, PermissionError), error.__cause__
    finally:
        os.chmod(str(locked), 0o700)


@pytest.mark.timeout(60)
def test_v2_a_sequence_names_every_stopped_run(tmp_path, beam):
    """T8 (v2; B9): runs and names of different lengths: refused; a name shared by several runs that stops: every one
    of its runs is named."""
    directory = tmp_path / "beams"
    write_beam(directory / "DB_made_up_1.txt")
    _refused(lambda: beam.tell_sequence([86471, 86472], ["DB_made_up_1.txt"], str(directory), {}), "lengths")
    answer = beam.tell_sequence([86471, 86472, 86473], ["DB_made_up_1.txt", "DB_made_up_2.txt", "DB_made_up_2.txt"],
                                str(directory), {})
    assert answer.stopped == [86472, 86473], answer


@pytest.mark.timeout(60)
def test_the_leg_says_changed_for_a_copy_that_no_longer_parses(tmp_path):
    """T9 (v2; B5, B10): a made-up manifest row whose direct-beam copy in the cache was changed so that it no longer
    parses: the leg's outcome is the case's ("not as recorded", the case not verified), not the parser's error, and
    its detail names the row and no file's name or value."""
    import json

    from gate import beam_truth, rows

    cache, mount, scratch = tmp_path / "cache", tmp_path / "REF_L", tmp_path / "scratch"
    beams = cache / "direct-beam" / "IPTS-97581"
    mount.mkdir()
    scratch.mkdir()
    good = write_beam(beams / "DB_made_up_1.txt")
    recorded = _sha1(good)
    with open(good, "ab") as handle:
        handle.write(b"1.0\tx\t2.0\n")
    recipe = {"ipts": "IPTS-97581", "runs": [86471], "config": {},
              "direct_beam": [{"name": "DB_made_up_1.txt", "sha1": recorded, "db_pixel": "142.25",
                               "tthd": "-0.75", "db_runs": RUNS_TEXT}]}
    path = tmp_path / "recipe.json"
    path.write_text(json.dumps(recipe))
    outcome, detail = beam_truth.reduce_row(rows.Row(4, str(path), str(cache), str(mount), str(scratch)))
    assert outcome == "not as recorded" and detail == "manifest row 4: a direct beam's case is not verified", detail


# ------------------------------------------------------------------------------------------------ v3
TELL_AUDIT = r"""
import os, sys
directory, name, sha1, use = sys.argv[1], sys.argv[2], sys.argv[3] or None, sys.argv[4] == "use"
seen = []
sys.addaudithook(lambda event, args: seen.append(os.fspath(args[0])) if event == "open" and args and
                 isinstance(args[0], (str, bytes, os.PathLike)) else None)
from quicknxs.liqref import direct_beam
answer = direct_beam.tell(direct_beam.Record(name, sha1=sha1), directory, use_changed=use)
path = os.path.join(directory, name)
print(answer.case, "|", sum(1 for p in seen if os.path.abspath(str(p)) == os.path.abspath(path)))
"""


def _changed_copy(tmp_path, case, header=HEADER, extra=b""):
    path = write_beam(tmp_path / case / "DB_made_up_1.txt", header=header)
    if extra:
        with open(path, "ab") as handle:
            handle.write(extra)
    os.utime(path, (1700000000.0, 946684800.0))
    return path


@pytest.mark.timeout(60)
def test_v3_case_five_on_every_path(tmp_path, beam):
    """T5 (v3; B5 (5), B6, B7): a recorded hash, a changed copy that lacks the direct pixel (then the detector angle),
    and the caller's word to use it: case (5), it does not go on. A changed copy that no longer parses, used: K2's
    error. A direct pixel written `nan`, `inf`, a detector angle `nan`: case (5). What "changed" and "used though
    changed" show, each field by its value in the text and the details, with a recorded time not the file's."""
    for lacking in ("db_pixel", "tthd"):
        path = _changed_copy(tmp_path, "lacks-" + lacking, {k: v for k, v in HEADER.items() if k != lacking})
        answer = beam.tell(beam.Record("DB_made_up_1.txt", sha1="0" * 40), os.path.dirname(path), use_changed=True)
        assert answer.case == "lacks the direct pixel or the detector angle" and not answer.goes_on, answer
    path = _changed_copy(tmp_path, "unparsed", extra=b"1.0\tx\t2.0\n")
    _refused(lambda: beam.tell(beam.Record("DB_made_up_1.txt", sha1="0" * 40), os.path.dirname(path),
                               use_changed=True), "")
    for key, value in (("db_pixel", "nan"), ("db_pixel", "inf"), ("tthd", "nan")):
        path = write_beam(tmp_path / ("%s-%s" % (key, value)) / "DB_made_up_1.txt", header=dict(HEADER, **{key: value}))
        answer = beam.tell(beam.Record("DB_made_up_1.txt"), os.path.dirname(path))
        assert answer.case == "lacks the direct pixel or the detector angle", (key, value, answer)
    path = _changed_copy(tmp_path, "shown")
    digest = _sha1(path)
    for use in (False, True):
        answer = beam.tell(beam.Record("DB_made_up_1.txt", sha1="0" * 40, mtime=1500000000.0),
                           os.path.dirname(path), use_changed=use)
        assert answer.case == ("used though changed" if use else "changed"), answer
        assert answer.details["file_sha1"] == digest and answer.details["recorded_sha1"] == "0" * 40
        assert answer.details["file_mtime"] == 946684800.0 and answer.details["recorded_mtime"] == 1500000000.0
        for shown in (digest, "0" * 40, "946684800.0", "1500000000.0"):
            assert shown in answer.said, (use, shown, answer.said)


@pytest.mark.timeout(60)
def test_v3_the_file_pixel_and_errors_and_the_tolerance(tmp_path, beam):
    """T6 (v3; B7): a file's pixel that is not finite: refused; the file's error `nan`, `inf`, `-0.1`: refused; a file
    at 120.02 without an error against a computed 121.04 with error 0.34: they agree (1.02 is three times 0.34, the
    tolerance holding it)."""
    for key, value in (("db_pixel", "nan"), ("db_pixel_err", "nan"), ("db_pixel_err", "inf"),
                       ("db_pixel_err", "-0.1")):
        read = beam.read_direct_beam(write_beam(tmp_path / ("%s-%s" % (key, value)) / "DB_made_up_1.txt",
                                                header=dict(HEADER, **{key: value})))
        _refused(lambda read=read: beam.compare_pixel(read, 143.0, 0.1), "")
    plain = beam.read_direct_beam(write_beam(tmp_path / "plain" / "DB_made_up_1.txt",
                                             header=dict({k: v for k, v in HEADER.items() if k != "db_pixel_err"},
                                                         db_pixel="120.02")))
    assert beam.compare_pixel(plain, 121.04, 0.34).disagree is False
    assert "proposed" in beam.RULE_STATUS and "TOLERANCE" in beam.__doc__


@pytest.mark.timeout(120)
def test_v3_tell_reads_once_on_every_answer(tmp_path, beam):
    """T4 (v3; B2): through `tell` the file is read once, by any way of opening, for each answer: verified, not
    verified, changed, used though changed, lacking (an audit hook on `open` in a child process)."""
    good = write_beam(tmp_path / "good" / "DB_made_up_1.txt")
    lacks = write_beam(tmp_path / "lacks" / "DB_made_up_1.txt", header={k: v for k, v in HEADER.items()
                                                                         if k != "tthd"})
    for directory, sha1, use, case in ((os.path.dirname(good), _sha1(good), "", "verified"),
                                       (os.path.dirname(good), "", "", "not"),
                                       (os.path.dirname(good), "0" * 40, "", "changed"),
                                       (os.path.dirname(good), "0" * 40, "use", "used"),
                                       (os.path.dirname(lacks), "", "", "lacks")):
        done = subprocess.run([sys.executable, "-c", TELL_AUDIT, directory, "DB_made_up_1.txt", sha1, use],
                              capture_output=True, text=True, timeout=100)
        assert done.returncode == 0, done.stderr[-500:]
        answered, count = done.stdout.strip().split(" | ")
        assert answered.startswith(case) and count == "1", (case, done.stdout)


@pytest.mark.timeout(60)
def test_v3_the_leg_prints_an_errors_type_only(tmp_path):
    """T9 (v3; B10): made-up rows whose copy is in a directory that cannot be searched, and whose copy's directory is
    a file: the leg's text gives the error's type and no file's name."""
    import json

    from gate import beam_truth, rows

    if os.geteuid() == 0:
        pytest.skip("permissions do not bind for the superuser: not run")
    for case in ("no-search", "a-file"):
        root = tmp_path / case
        cache, mount, scratch = root / "cache", root / "REF_L", root / "scratch"
        mount.mkdir(parents=True)
        scratch.mkdir()
        beams = cache / "direct-beam" / "IPTS-97581"
        if case == "a-file":
            beams.parent.mkdir(parents=True)
            beams.write_text("made up\n")
        else:
            write_beam(beams / "DB_made_up_1.txt")
        recipe = {"ipts": "IPTS-97581", "runs": [86471], "config": {},
                  "direct_beam": [{"name": "DB_made_up_1.txt", "sha1": "0" * 40, "db_pixel": "142.25",
                                   "tthd": "-0.75", "db_runs": RUNS_TEXT}]}
        (root / "recipe.json").write_text(json.dumps(recipe))
        row = rows.Row(5, str(root / "recipe.json"), str(cache), str(mount), str(scratch))
        if case == "no-search":
            os.chmod(str(beams), 0o600)
        try:
            outcome, detail = beam_truth.reduce_row(row)
        finally:
            if case == "no-search":
                os.chmod(str(beams), 0o700)
        assert detail.startswith("manifest row 5: a direct beam could not be read ("), (case, detail)
        assert "DB_made_up" not in detail and "IPTS" not in detail and str(tmp_path) not in detail, detail


@pytest.mark.timeout(60)
def test_v3_line_ends_staging_and_the_access_time(tmp_path, beam):
    """B2 (narrowed in v3): a file with line ends other than a line feed (with or without a carriage return before it)
    is refused, saying so. T7 (v3; B8): staging leaves the directory above the one given as it was. T3 (v3; B3): the
    fixture's time of access set apart from its time of modification: the origin's time is the modification's."""
    for separator in ("\r", "\x0b", " "):
        path = write_beam(tmp_path / ("ends-%d" % ord(separator)) / "DB_made_up_1.txt")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text.replace("\n", separator, 2))
        _refused(lambda path=path: beam.read_direct_beam(path), "line ends")
    path = write_beam(tmp_path / "crlf" / "DB_made_up_1.txt")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text.replace("\n", "\r\n"))
    assert beam.read_direct_beam(path).db_pixel == 142.25
    source = write_beam(tmp_path / "source" / "DB_made_up_1.txt")
    os.utime(source, (1700000000.0, 946684800.0))
    read = beam.read_direct_beam(source)
    assert read.origin.mtime == 946684800.0
    holder = tmp_path / "holder"
    (holder / "staged").mkdir(parents=True)
    before = sorted(os.listdir(str(holder)))
    beam.stage([read], str(holder / "staged"))
    assert sorted(os.listdir(str(holder))) == before == ["staged"]


# ------------------------------------------------------------------------------------------------ v4
def _made_up_row(root, sha1="0" * 40):
    """A made-up manifest row 5 whose recipe names one direct-beam copy, DB_made_up_1.txt, in its cache."""
    import json

    from gate import rows

    cache, mount, scratch = root / "cache", root / "REF_L", root / "scratch"
    mount.mkdir(parents=True)
    scratch.mkdir()
    recipe = {"ipts": "IPTS-97581", "runs": [86471], "config": {},
              "direct_beam": [{"name": "DB_made_up_1.txt", "sha1": sha1, "db_pixel": "142.25", "tthd": "-0.75",
                               "db_runs": RUNS_TEXT}]}
    (root / "recipe.json").write_text(json.dumps(recipe))
    return rows.Row(5, str(root / "recipe.json"), str(cache), str(mount), str(scratch)), \
        cache / "direct-beam" / "IPTS-97581"


@pytest.mark.timeout(60)
def test_v4_a_hosts_fault_is_the_machinerys(tmp_path, monkeypatch, beam):
    """T9 (v4; B10, section 5 row 11): a copy whose read raises an input/output error (put into the `open` the module
    reads a copy with), and a chain that holds a permission error with an input/output error under it: the leg raises
    K2's error, which names no file, and the machinery reads what was raised as the host's. v3's two rows and a copy
    that is not text, recorded under its own hash: "not as recorded" with the error's type, nothing raised."""
    import errno

    from gate import beam_truth, rows
    from quicknxs.liqref.adapter import LiqrefError

    real_os_open = os.open

    def put(error_of):
        def opened(path, *args, **kwargs):
            if os.path.basename(str(path)) == "DB_made_up_1.txt":
                seen.append(str(path))
                raise error_of()
            return real_os_open(path, *args, **kwargs)
        return opened

    def eio():
        return OSError(errno.EIO, "made up")

    def denied_over_eio():
        try:
            raise OSError(errno.EIO, "made up")
        except OSError as under:
            try:
                raise PermissionError(errno.EACCES, "made up") from under
            except PermissionError as error:
                return error

    for case, error_of in (("eio", eio), ("denied-over-eio", denied_over_eio)):
        seen = []
        row, beams = _made_up_row(tmp_path / case)
        copy = write_beam(beams / "DB_made_up_1.txt")
        monkeypatch.setattr(os, "open", put(error_of))
        try:
            with pytest.raises(LiqrefError) as raised:
                beam_truth.reduce_row(row)
        finally:
            monkeypatch.setattr(os, "open", real_os_open)
        assert seen == [copy], (case, seen)  # the copy's read is what raised
        described = rows.describe(raised.value)
        numbers = [link["errno"] for link in described["chain"]]
        assert errno.EIO in numbers and (case == "eio" or numbers.index(errno.EACCES) < numbers.index(errno.EIO))
        assert rows.classify(described, "answers") == "host", (case, described)
        assert "DB_made_up" not in str(raised.value) and str(tmp_path) not in str(raised.value), str(raised.value)
    if os.geteuid() == 0:
        pytest.skip("permissions do not bind for the superuser: the rows of v3 not run")
    for case in ("no-search", "a-file", "not-text"):
        root = tmp_path / case
        if case == "not-text":
            copy = root / "cache" / "direct-beam" / "IPTS-97581" / "DB_made_up_1.txt"
            copy.parent.mkdir(parents=True)
            copy.write_bytes(b"# db_pixel = 1\xff\xfe\n")
            row, beams = _made_up_row(root, sha1=_sha1(str(copy)))
        else:
            row, beams = _made_up_row(root)
            if case == "a-file":
                beams.parent.mkdir(parents=True)
                beams.write_text("made up\n")
            else:
                write_beam(beams / "DB_made_up_1.txt")
                os.chmod(str(beams), 0o600)
        try:
            outcome, detail = beam_truth.reduce_row(row)
        finally:
            if case == "no-search":
                os.chmod(str(beams), 0o700)
        expected = {"no-search": "PermissionError", "a-file": "NotADirectoryError", "not-text": "UnicodeDecodeError"}
        assert (outcome, detail) == ("not as recorded", "manifest row 5: a direct beam could not be read (%s)"
                                     % expected[case]), case


TABLE = (  # T5's table (v4): the copy, the record's hash, the caller's word, the answer (None: K2's error), goes on
    ("gone", None, False, "gone", False), ("gone", None, True, "gone", False),
    ("gone", "recorded", False, "gone", False), ("gone", "recorded", True, "gone", False),
    ("whole", None, False, "not verified", True), ("whole", None, True, "not verified", True),
    ("whole", "equal", False, "verified", True), ("whole", "equal", True, "verified", True),
    ("whole", "different", False, "changed", False), ("whole", "different", True, "used though changed", True),
    ("lacks", None, False, "lacks", False), ("lacks", None, True, "lacks", False),
    ("lacks", "equal", False, "lacks", False), ("lacks", "equal", True, "lacks", False),
    ("lacks", "different", False, "changed", False), ("lacks", "different", True, "lacks", False),
    ("does not parse", None, False, None, None), ("does not parse", None, True, None, None),
    ("does not parse", "equal", False, None, None), ("does not parse", "equal", True, None, None),
    ("does not parse", "different", False, "changed", False), ("does not parse", "different", True, None, None))


@pytest.mark.timeout(60)
def test_v4_t5s_table_by_a_path_and_by_a_name(tmp_path, beam):
    """T5 (v4; B5, B6): each of the 22 lines of T5's table, once by a record that holds a path and once by a record
    that holds only a name. The test shows first that it built each copy and each hash."""
    from quicknxs.liqref.adapter import LiqrefError

    assert len(TABLE) == 22 and len(set(line[:3] for line in TABLE)) == 22
    lacks = "lacks the direct pixel or the detector angle"
    for number, (copy, hashed, use, case, goes_on) in enumerate(TABLE):
        for by in ("path", "name"):
            where = tmp_path / ("%02d-%s" % (number, by))
            elsewhere = where / "not-here"  # the directory given with a path: nothing is looked for there
            elsewhere.mkdir(parents=True)
            path = str(where / "copy" / "DB_made_up_1.txt")
            if copy == "whole":
                write_beam(path)
                assert beam.read_direct_beam(path).db_pixel == 142.25
            elif copy == "lacks":
                write_beam(path, header={k: v for k, v in HEADER.items() if k != "db_pixel"})
                assert beam.read_direct_beam(path).db_pixel is None
            elif copy == "does not parse":
                write_beam(path)
                with open(path, "ab") as handle:
                    handle.write(b"1.0\tx\t2.0\n")
                with pytest.raises(LiqrefError):
                    beam.read_direct_beam(path)
            else:
                os.makedirs(os.path.dirname(path))
                assert not os.path.lexists(path)
            sha1 = {None: None, "recorded": "1" * 40, "different": "0" * 40}.get(hashed)
            if hashed == "equal":
                sha1 = _sha1(path)
            elif hashed == "different":
                assert sha1 != _sha1(path)
            if by == "path":
                record, directory = beam.Record("DB_made_up_1.txt", path=path, sha1=sha1), str(elsewhere)
            else:
                record, directory = beam.Record("DB_made_up_1.txt", sha1=sha1), os.path.dirname(path)
            line = (number, by, copy, hashed, use)
            if case is None:
                with pytest.raises(LiqrefError):
                    beam.tell(record, directory, use_changed=use)
                continue
            answer = beam.tell(record, directory, use_changed=use)
            assert (answer.case, answer.goes_on) == (lacks if case == "lacks" else case, goes_on), (line, answer)


@pytest.mark.timeout(60)
def test_v4_each_value_with_its_words(tmp_path, beam):
    """T5 (v4; B5, B6): in "changed" and "used though changed", with two hashes that differ and two times that
    differ, each of the four values stands in the text after its own words, and each is under its own key in the
    details."""
    path = write_beam(tmp_path / "copy" / "DB_made_up_1.txt")
    os.utime(path, (1700000000.0, 946684800.0))
    digest, recorded, recorded_time = _sha1(path), "0" * 40, 1500000000.0
    assert digest != recorded and os.stat(path).st_mtime != recorded_time
    for use, case in ((False, "changed"), (True, "used though changed")):
        answer = beam.tell(beam.Record("DB_made_up_1.txt", sha1=recorded, mtime=recorded_time),
                           os.path.dirname(path), use_changed=use)
        assert answer.case == case, answer
        for words in ("its hash is %s" % digest, "the recorded one %s" % recorded,
                      "the file's time is %s" % 946684800.0, "the recorded time %s" % recorded_time):
            assert words in answer.said, (case, words, answer.said)
        assert (answer.details["file_sha1"], answer.details["recorded_sha1"], answer.details["file_mtime"],
                answer.details["recorded_mtime"]) == (digest, recorded, 946684800.0, recorded_time), answer.details


# ------------------------------------------------------------------------------------------------ K25
ONE_PLACE = r"""
import builtins, errno, os, resource, shutil, socket, sys
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
from quicknxs.liqref import direct_beam
from quicknxs.liqref.adapter import LiqrefError
case, directory, source = sys.argv[1], sys.argv[2], sys.argv[3]
name = "DB_made_up_1.txt"
path = os.path.join(directory, name)
held = []


def numbers(error):
    seen, found, waiting = set(), [], [error]
    while waiting:
        current = waiting.pop(0)
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        if isinstance(current, OSError) and isinstance(current.errno, int):
            found.append(current.errno)
        waiting.extend([current.__cause__, current.__context__])
    return found


def place():
    if os.path.lexists(path):
        os.unlink(path)
    if case == "pipe":
        os.mkfifo(path)
    elif case == "device":
        os.symlink("/dev/zero", path)
    elif case == "socket":
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        here = os.getcwd()
        os.chdir(directory)
        server.bind(name)  # a short relative name: a long temporary path would be longer than a socket's address
        os.chdir(here)
        held.append(server)
    else:
        shutil.copyfile(source, path)
    if case == "pipe-after":
        real, done = os.stat, []

        def looked(target, *args, **named):
            answer = real(target, *args, **named)
            if not done and isinstance(target, (str, bytes, os.PathLike)) and os.fspath(target) == path:
                done.append(True)
                os.unlink(path)
                os.mkfifo(path)
            return answer

        os.stat = looked


if case == "over":
    direct_beam.FILE_BOUND = 16
if case == "eio":
    real_open = builtins.open

    class Failing:
        def __init__(self, handle):
            self.handle = handle

        def read(self, *args):
            raise OSError(errno.EIO, "made up")

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return self.handle.__exit__(*exc)

    def opened(file, *args, **named):
        handle = real_open(file, *args, **named)
        if "r" not in (args[0] if args else named.get("mode", "r")):
            return handle  # the child's own writing of the file is not the read under test
        if isinstance(file, int):
            same = os.path.samestat(os.fstat(file), os.stat(path))
        else:
            same = os.fspath(file) == path
        return Failing(handle) if same else handle

    builtins.open = opened
ways = (("read_direct_beam", lambda: direct_beam.read_direct_beam(path)),
        ("tell by path", lambda: direct_beam.tell(direct_beam.Record(name, path=path), os.path.join(directory, "x"))),
        ("tell by name", lambda: direct_beam.tell(direct_beam.Record(name), directory)))
for way, call in ways:
    place()
    try:
        call()
        print(way, "|", "returned", flush=True)
    except LiqrefError as error:
        print(way, "|", "refused", "|", str(error), "|", numbers(error), flush=True)
    except BaseException as error:  # noqa: BLE001
        print(way, "|", "raised", "|", type(error).__name__, flush=True)
"""


@pytest.mark.timeout(400)
def test_v5_the_module_reads_through_the_one_place(tmp_path):
    """T8 (K25, B7): through read_direct_beam, tell by a record with a path and tell by a record with a name, each in a
    child process (1 GiB of memory, a bound of 60 s): a named pipe at the path (K2's error; the module at 7e8e8bf does
    not return), a link to a device (refused; at 7e8e8bf read without end), a socket, a named pipe put there after the
    look, a file over the bound (set small), an input/output error at the read (its number in the chain)."""
    source = write_beam(tmp_path / "source" / "DB_made_up_1.txt")
    expected = {"pipe": "not a regular file", "device": "not a regular file", "socket": "not a regular file",
                "pipe-after": "not a regular file", "over": "larger than 16 bytes", "eio": "could not be read"}
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    for case, says in expected.items():
        directory = tmp_path / case
        directory.mkdir()
        try:
            done = subprocess.run([sys.executable, "-c", ONE_PLACE, case, str(directory), source],
                                  capture_output=True, text=True, timeout=60, env=env)
        except subprocess.TimeoutExpired:
            pytest.fail("%s: a way into the module did not return within 60 s" % case)
        lines = [line.split(" | ") for line in done.stdout.splitlines()]
        assert [line[0] for line in lines] == ["read_direct_beam", "tell by path", "tell by name"], \
            (case, done.stdout, done.stderr[-1500:])
        for line in lines:
            assert line[1] == "refused" and says in line[2], (case, line)
            if case == "eio":
                assert str(errno.EIO) in line[3], (case, line)



@pytest.mark.timeout(60)
def test_v5b_the_module_calls_the_one_place(tmp_path, beam, monkeypatch):
    """T8 (K25 v2, B7): a recording function in the place of `files.read_regular`: after read_direct_beam, tell by a
    record with a path and tell by a record with a name, one call each, with the file's path, FILE_BOUND and "the
    direct-beam file"; FILE_BOUND is 64 MiB."""
    from quicknxs.liqref import files

    path = write_beam(tmp_path / "beams" / "DB_made_up_1.txt")
    calls, real = [], files.read_regular

    def recording(*args, **named):
        calls.append((args, named))
        return real(*args, **named)

    monkeypatch.setattr(files, "read_regular", recording)
    for way in (lambda: beam.read_direct_beam(path),
                lambda: beam.tell(beam.Record("DB_made_up_1.txt", path=path), str(tmp_path / "elsewhere")),
                lambda: beam.tell(beam.Record("DB_made_up_1.txt"), os.path.dirname(path))):
        del calls[:]
        way()
        assert calls == [((os.path.abspath(path), 64 << 20, "the direct-beam file"), {})], calls
    assert beam.FILE_BOUND == 64 << 20
