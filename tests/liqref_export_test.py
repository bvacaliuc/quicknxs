"""A reduction saved as the files the library itself wrote, with one line more (K6, liqref-export): the adapter's
`keep_files` (B1), `quicknxs/liqref/export.py` (B2 to B6, B9), K4's reader of QuickNXS's line (B7) and the gate's leg
(B8). The pins that need no facility. The library's class is a stand-in that makes made-up curves and saves them with
the library's own `save_reduced_data.save_results`, at the moments and under the names the library's `reduce` saves
(V3), so that the bytes are the library's; it records each file's bytes as it writes them. Every number and every name
here is made up and was checked against the exported reference before use.
"""
import os
import sys

import numpy as np
import pytest

RUNS = [86511, 86512, 86513]
EXPERIMENT = "IPTS-97591"


def _real_config():
    import quicknxs.liqref_engine  # noqa: F401 -- the copy, as `lr_reduction`
    from lr_reduction.nr_reduction_config import NRReductionConfig

    return NRReductionConfig


class Library(object):
    """The library's class as V3 says it saves: the constructor settles `subname`; `reduce` saves each angle (with
    `save_all`) and the combined curve (with `save` or `save_all`) through the library's `save_results`, and the
    eight-column variants where `save8col` is true. `written` records each file's bytes as it is written; `calls`
    each call of `reduce`; `behaviour` is set by a test ("fail": a run)."""

    behaviour, calls, written, given = {}, [], {}, []

    def __init__(self, config):
        self.config = config
        n = len(config.RBnum)
        if config.subname is None or config.subname == "":
            config.subname = ""
        elif not config.subname.startswith("_"):
            config.subname = "_%s" % config.subname
        if not config.method_per_run:
            config.method_per_run = ["meantheta"] * n
        if not config.ScaleFactor:
            config.ScaleFactor = [1.0] * n

    def _reduce_single_run(self, i, rb_num):
        if Library.behaviour.get("fail") == rb_num:
            raise ValueError("made up: no points left for run %s" % rb_num)
        q = np.array([0.01, 0.02, 0.03]) + 0.02 * i
        r = np.array([1.0, 1.0 / 3.0, 0.25]) / (i + 1)  # 1/3: more digits than a default formatting gives
        result = {"q": q, "r": r, "dr": r / 10, "dq": q / 20, "l": q * 100, "dl": q, "t": q * 1000, "dt": q}
        return result, self.config, {"thi": 0.5 + i, "ths": 0.6 + i, "ThCen": 0.0}

    def _save(self, results, sname, eight_column=False, used=None):
        from lr_reduction import save_reduced_data

        save_reduced_data.save_results(results, self.config, used, sname=sname, eight_column=eight_column)
        name = "%s%s.dat" % (sname, "_8col" if eight_column else "")
        with open(os.path.join(str(self.config.Spath), name), "rb") as handle:
            Library.written[name] = handle.read()

    def reduce(self, save=True, save_all=True, plot=None, eight_col=None, save_pdf_summary=False):
        Library.calls.append({"save": save, "save_all": save_all, "Spath": str(self.config.Spath)})
        eight_col = eight_col or self.config.save8col
        used = {"thi": [], "ths": [], "ThCen": [], "title": []}
        Q, R, dR, dQ = [], [], [], []
        for i, rb_num in enumerate(self.config.RBnum):
            if rb_num is None:
                continue
            result, _config, logs = self._reduce_single_run(i, rb_num)
            self.config.ScaleFactor[i] *= 2.0 + i  # the scale factors change as the angles go (V3)
            for key in ("thi", "ths", "ThCen"):
                used[key].append(np.round(logs[key], 3))
            used["title"].append("made up")
            Q.append(result["q"]), R.append(result["r"]), dR.append(result["dr"]), dQ.append(result["dq"])
            if save_all:
                out = {"Q": result["q"], "R": result["r"], "dR": result["dr"], "dQ": result["dq"], "L": result["l"],
                       "dL": result["dl"], "T": result["t"], "dT": result["dt"]}
                sname = "%s_%d_%s%s" % (self.config.Sname, i + 1, rb_num, self.config.subname)
                self._save(out, sname, used=used)
                if eight_col:
                    self._save(out, sname, eight_column=True, used=used)
        order = np.argsort(np.concatenate(Q), kind="stable")
        Qc, Rc, dRc, dQc = (np.concatenate(arrays)[order] for arrays in (Q, R, dR, dQ))
        if save or save_all:
            combined = {"Q": Qc, "R": Rc, "dR": dRc, "dQ": dQc, "L": Qc, "dL": Qc, "T": Qc, "dT": Qc}
            sname = "%s_combined%s" % (self.config.Sname, self.config.subname)
            self._save(combined, sname, used=used)
            if eight_col:
                self._save(combined, sname, eight_column=True, used=used)
        return {"Q": Qc, "R": Rc, "dR": dRc, "dQ": dQc, "Q_per_run": Q, "R_per_run": R, "dR_per_run": dR,
                "dQ_per_run": dQ, "config": self.config}


@pytest.fixture
def adapter(monkeypatch):
    from quicknxs.liqref import adapter

    Library.behaviour, Library.calls, Library.written = {}, [], {}
    monkeypatch.setattr(adapter, "_library", lambda: (Library, _real_config(), "0.0.0-made-up", "1" * 40))
    return adapter


def recipe_of(adapter, tmp_path, runs=RUNS, **settings):
    raw, beams = tmp_path / "raw", tmp_path / "beams"
    raw.mkdir(exist_ok=True)
    beams.mkdir(exist_ok=True)
    n = len(runs)
    base = {"Sname": "REFL_86510", "DBname": ["DB_made_up_%d.txt" % (i + 1) for i in range(n)],
            "ScaleFactor": [1.0] * n, "method_per_run": ["meantheta"] * n, "subname": ""}
    base.update(settings)
    return adapter.Recipe(runs=list(runs), settings=base, experiment=EXPERIMENT, raw_directory=str(raw),
                          direct_beam_directory=str(beams))


def _refused(call, says=""):
    from quicknxs.liqref.adapter import LiqrefError

    with pytest.raises(LiqrefError) as raised:
        call()
    assert says in str(raised.value), (says, str(raised.value))
    return raised.value


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(60)
def test_the_adapter_keeps_the_files_the_library_writes(adapter, tmp_path, monkeypatch):
    """T1 (B1): with `keep_files`, one `Kept` for each angle in the order of `Result.angles`, then the combined one,
    each the bytes the library's writer wrote; one angle; a position without a run; `save8col` (eight written, four
    kept); a failing angle (K2's error, the scratch gone); a kept file over the bound; the library given `save` and
    `save_all`; names refused before `reduce` (no call, nothing made where the name points); without the option no
    files."""
    result = adapter.reduce_recipe(recipe_of(adapter, tmp_path), keep_files=True)
    assert [(kept.position, kept.run) for kept in result.files] == [(1, RUNS[0]), (2, RUNS[1]), (3, RUNS[2]),
                                                                    (None, None)]
    names = ["REFL_86510_%d_%d.dat" % (p, r) for p, r in zip((1, 2, 3), RUNS)] + ["REFL_86510_combined.dat"]
    assert [kept.content for kept in result.files] == [Library.written[name] for name in names]
    assert Library.calls[-1]["save"] is True and Library.calls[-1]["save_all"] is True
    assert not os.path.exists(Library.calls[-1]["Spath"])  # the scratch is gone
    assert [kept.position for kept in result.files[:-1]] == [angle.position for angle in result.angles]
    one = adapter.reduce_recipe(recipe_of(adapter, tmp_path, runs=RUNS[:1]), keep_files=True)
    assert [(kept.position, kept.run) for kept in one.files] == [(1, RUNS[0]), (None, None)]
    gap = adapter.reduce_recipe(recipe_of(adapter, tmp_path, runs=[RUNS[0], None, RUNS[2]]), keep_files=True)
    assert [(kept.position, kept.run) for kept in gap.files] == [(1, RUNS[0]), (3, RUNS[2]), (None, None)]
    Library.written = {}
    eight = adapter.reduce_recipe(recipe_of(adapter, tmp_path, save8col=True), keep_files=True)
    assert len(Library.written) == 8 and len(eight.files) == 4, sorted(Library.written)
    Library.behaviour = {"fail": RUNS[1]}
    _refused(lambda: adapter.reduce_recipe(recipe_of(adapter, tmp_path), keep_files=True), "no points left")
    assert not os.path.exists(Library.calls[-1]["Spath"])
    Library.behaviour = {}
    monkeypatch.setattr(adapter, "KEPT_BOUND", 100)
    _refused(lambda: adapter.reduce_recipe(recipe_of(adapter, tmp_path), keep_files=True), "larger than 100 bytes")
    monkeypatch.undo()
    from quicknxs.liqref import adapter as real_adapter

    monkeypatch.setattr(real_adapter, "_library", lambda: (Library, _real_config(), "0.0.0-made-up", "1" * 40))
    outside = tmp_path / "outside"
    outside.mkdir()
    for settings, runs in (({"Sname": str(outside / "REFL_86510")}, RUNS), ({"Sname": "../../made-up"}, RUNS),
                           ({"subname": "_a/b"}, RUNS), ({"Sname": "REFL_86\x0010"}, RUNS), ({}, ["7/8"])):
        before = len(Library.calls)
        _refused(lambda settings=settings, runs=runs: real_adapter.reduce_recipe(
            recipe_of(real_adapter, tmp_path, runs=runs, **settings), keep_files=True), "not a file's name")
        assert len(Library.calls) == before, settings  # `reduce` not called
    assert os.listdir(str(outside)) == []
    plain = real_adapter.reduce_recipe(recipe_of(real_adapter, tmp_path))
    assert plain.files == () and Library.calls[-1]["save"] is False and Library.calls[-1]["save_all"] is False


# ------------------------------------------------------------------------------------------------ T6
NAMES = ("made-up-1.dat", "made-up-2.dat", "made-up-3.dat")
CONTENTS = (b"made up one\n", b"made up two\n" * 3, b"made up three\n")


def _export():
    from quicknxs.liqref import export

    return export


def _state_of(directory):
    """{name: bytes, or the kind of what stands there} of a directory, links not followed."""
    import stat as kinds

    seen = {}
    for name in sorted(os.listdir(directory)):
        path = os.path.join(directory, name)
        mode = os.lstat(path).st_mode
        if kinds.S_ISLNK(mode):
            seen[name] = "link to %s" % os.readlink(path)
        elif kinds.S_ISREG(mode):
            with open(path, "rb") as handle:
                seen[name] = handle.read()
        else:
            seen[name] = "directory" if kinds.S_ISDIR(mode) else "other"
    return seen


def _made_up(directory):
    return [name for name in os.listdir(directory) if name.startswith(".quicknxs-saving-")]


def _put_three(export, directory, overwrite=False):
    return export.put_files(directory, list(zip(NAMES, CONTENTS)), overwrite=overwrite)


def _stand(kind, path, tmp_path):
    if kind == "a regular file":
        with open(path, "wb") as handle:
            handle.write(b"made up: what stood there")
    elif kind == "a directory":
        os.mkdir(path)
    elif kind == "a link to a file":
        target = tmp_path / "link-target.dat"
        target.write_bytes(b"made up: the link's target")
        os.symlink(str(target), path)
    elif kind == "a link to a directory":
        (tmp_path / "link-target-dir").mkdir(exist_ok=True)
        os.symlink(str(tmp_path / "link-target-dir"), path)
    elif kind == "a link to nothing":
        os.symlink(str(tmp_path / "nowhere"), path)
    elif kind == "a named pipe":
        os.mkfifo(path)


@pytest.mark.timeout(120)
def test_files_are_put_whole_at_the_look(tmp_path):
    """T6 (B6, the first table): each case standing at the second of three names at the look, with and without
    `overwrite`; in each refused cell the directory's listing and what stood there are what they were."""
    export = _export()
    cells = (("a regular file", "refused", "replaced"), ("a directory", "refused", "refused"),
             ("a link to a file", "refused", "refused"), ("a link to a directory", "refused", "refused"),
             ("a link to nothing", "refused", "refused"), ("a named pipe", "refused", "refused"))
    out = tmp_path / "nothing"
    out.mkdir()
    assert _put_three(export, str(out)) == [str(out / name) for name in NAMES]
    assert _state_of(str(out)) == dict(zip(NAMES, CONTENTS))
    out = tmp_path / "the-look-errs"  # (v2) an error of the system at the look at the second name
    out.mkdir()
    before, real_lstat = _state_of(str(out)), os.lstat
    second = os.path.join(str(out), NAMES[1])

    def lstat(path, *args, **named):
        if os.fspath(path) == second:
            raise PermissionError(13, "made up", second)
        return real_lstat(path, *args, **named)

    os.lstat = lstat
    try:
        error = _refused(lambda: _put_three(export, str(out)))
    finally:
        os.lstat = real_lstat
    assert isinstance(error.__cause__, PermissionError) and _made_up(str(out)) == []
    assert _state_of(str(out)) == before
    for number, (kind, plain, over) in enumerate(cells):
        for overwrite, expected in ((False, plain), (True, over)):
            out = tmp_path / ("look-%d-%s" % (number, overwrite))
            out.mkdir()
            _stand(kind, str(out / NAMES[1]), tmp_path)
            before = _state_of(str(out))
            if expected == "refused":
                _refused(lambda out=out, overwrite=overwrite: _put_three(export, str(out), overwrite))
                assert _state_of(str(out)) == before, (kind, overwrite)
            else:
                _put_three(export, str(out), overwrite)
                assert _state_of(str(out)) == dict(zip(NAMES, CONTENTS)), (kind, overwrite)


@pytest.mark.timeout(120)
def test_files_are_put_whole_after_the_look(tmp_path, monkeypatch):
    """T6 (B6, the second table): a regular file, a link and a directory put at the second name after the look
    (from inside a function in the place of `os.lstat`, once the last name has been looked at)."""
    export = _export()
    real_lstat = os.lstat
    for kind, overwrite in (("a regular file", False), ("a regular file", True), ("a link to a file", False),
                            ("a link to a file", True), ("a directory", False), ("a directory", True)):
        out = tmp_path / ("after-%s-%s" % (kind.replace(" ", "-"), overwrite))
        out.mkdir()
        second, last, done = str(out / NAMES[1]), str(out / NAMES[2]), []

        def looked_then_put(path, *args, second=second, last=last, done=done, kind=kind, **named):
            try:
                return real_lstat(path, *args, **named)
            finally:
                if not done and os.fspath(path) == last:
                    done.append(True)
                    _stand(kind, second, tmp_path)

        with monkeypatch.context() as patch:
            patch.setattr(os, "lstat", looked_then_put)
            if kind == "a regular file" and overwrite:
                _put_three(export, str(out), overwrite)
                assert _state_of(str(out)) == dict(zip(NAMES, CONTENTS))
                continue
            if kind == "a link to a file" and overwrite:
                _put_three(export, str(out), overwrite)
                assert _state_of(str(out))[NAMES[1]] == CONTENTS[1]  # the link replaced, not what it points to
                assert (tmp_path / "link-target.dat").read_bytes() == b"made up: the link's target"
                continue
            error = _refused(lambda out=out, overwrite=overwrite: _put_three(export, str(out), overwrite))
        assert done, kind
        state = _state_of(str(out))
        if kind == "a regular file":
            assert "appeared" in str(error) and state[NAMES[1]] == b"made up: what stood there", (str(error), state)
        elif kind == "a link to a file":
            assert state[NAMES[1]].startswith("link to "), state
        else:
            assert state[NAMES[1]] == "directory", state
        assert not _made_up(str(out)), state


@pytest.mark.timeout(180)
def test_files_are_put_whole_through_errors(tmp_path, monkeypatch):
    """T6 (B6): a name with a separator; one name twice; a directory that is not there; an error put into the open,
    the write, the fsync and the close of the second made-up file; into the second placing (link and replace); a link
    or a replacement made and an error then reported, with and without another file at the name; the removal of a
    made-up name refused after every file was put and after a refused link; fsync once on each made-up file before
    its close; the first argument of each placing in the directory given."""
    import builtins
    import errno

    export = _export()
    out = tmp_path / "names"
    out.mkdir()
    _refused(lambda: export.put_files(str(out), [("a/b.dat", b"x")]), "not a file's name")
    _refused(lambda: export.put_files(str(out), [("a.dat", b"x"), ("a.dat", b"y")]), "twice")
    _refused(lambda: export.put_files(str(tmp_path / "absent"), [("a.dat", b"x")]), "does not exist")
    assert not os.path.exists(str(tmp_path / "absent")) and os.listdir(str(out)) == []
    real_open = builtins.open

    class Failing(object):
        def __init__(self, handle, at):
            self.handle, self.at = handle, at

        def write(self, data):
            if self.at == "write":
                raise OSError(errno.ENOSPC, "made up")
            return self.handle.write(data)

        def flush(self):
            return self.handle.flush()

        def fileno(self):
            return self.handle.fileno()

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.handle.close()
            if self.at == "close":
                raise OSError(errno.EIO, "made up")
            return False

    for at in ("open", "write", "fsync", "close"):
        out = tmp_path / ("writing-" + at)
        out.mkdir()
        count = []

        def opened(file, *args, at=at, count=count, **named):
            if isinstance(file, str) and os.path.basename(file).startswith(".quicknxs-saving-"):
                count.append(file)
                if len(count) == 2:
                    if at == "open":
                        raise OSError(errno.ENOSPC, "made up")
                    return Failing(real_open(file, *args, **named), at)
            return real_open(file, *args, **named)

        real_fsync = os.fsync

        def synced(fd, at=at, count=count):
            if at == "fsync" and len(count) == 2:
                raise OSError(errno.EIO, "made up")
            return real_fsync(fd)

        with monkeypatch.context() as patch:
            patch.setattr(builtins, "open", opened)
            patch.setattr(os, "fsync", synced)
            error = _refused(lambda out=out: _put_three(export, str(out)))
        assert isinstance(error.__cause__, OSError), (at, error.__cause__)
        assert os.listdir(str(out)) == [], (at, os.listdir(str(out)))
        _put_three(export, str(out))
        assert _state_of(str(out)) == dict(zip(NAMES, CONTENTS)), at
    for placing in ("link", "replace"):
        out = tmp_path / ("placing-" + placing)
        out.mkdir()
        real = getattr(os, placing)
        calls = []

        def second_fails(source, target, *args, real=real, calls=calls, **named):
            calls.append(source)
            if len(calls) == 2:
                raise OSError(errno.EIO, "made up")
            return real(source, target, *args, **named)

        with monkeypatch.context() as patch:
            patch.setattr(os, placing, second_fails)
            error = _refused(lambda out=out, placing=placing: _put_three(export, str(out), placing == "replace"))
        assert _state_of(str(out)) == {NAMES[0]: CONTENTS[0]}, (placing, _state_of(str(out)))
        text = str(error)
        assert NAMES[0] in text and NAMES[1] in text and NAMES[2] in text, text
        assert all(os.path.dirname(source) == str(out) for source in calls), calls
    for placing, reported in (("link", FileExistsError), ("link", OSError), ("replace", FileExistsError),
                              ("replace", OSError)):
        out = tmp_path / ("reported-%s-%s" % (placing, reported.__name__))
        out.mkdir()
        real = getattr(os, placing)

        def made_then_reported(source, target, *args, real=real, reported=reported, **named):
            real(source, target, *args, **named)
            raise reported(errno.EEXIST if reported is FileExistsError else errno.EIO, "made up")

        with monkeypatch.context() as patch:
            patch.setattr(os, placing, made_then_reported)
            _put_three(export, str(out), placing == "replace")
        assert _state_of(str(out)) == dict(zip(NAMES, CONTENTS)), (placing, reported)
        other = tmp_path / ("other-%s-%s" % (placing, reported.__name__))
        other.mkdir()

        def another_then_reported(source, target, *args, reported=reported, **named):
            with real_open(target, "wb") as handle:
                handle.write(b"made up: another file")
            raise reported(errno.EEXIST if reported is FileExistsError else errno.EIO, "made up")

        with monkeypatch.context() as patch:
            patch.setattr(os, placing, another_then_reported)
            _refused(lambda other=other, placing=placing: _put_three(export, str(other), placing == "replace"))
        assert _state_of(str(other))[NAMES[0]] == b"made up: another file", _state_of(str(other))
    # (v3) the link of the second name refused, and the look after it refused too: K2's error, its cause the link's
    out = tmp_path / "placing-and-look-refused"
    out.mkdir()
    second, linked = str(out / NAMES[1]), []
    real_link_v3, real_lstat = os.link, os.lstat

    def link_refused(source, target, *args, **named):
        if os.fspath(target) == second:
            linked.append(OSError(errno.EIO, "made up: the link"))
            raise linked[-1]
        return real_link_v3(source, target, *args, **named)

    def look_refused(path, *args, **named):
        if os.fspath(path) == second and linked:
            raise OSError(errno.EACCES, "made up: the look")
        return real_lstat(path, *args, **named)

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", link_refused)
        patch.setattr(os, "lstat", look_refused)
        error = _refused(lambda: _put_three(export, str(out)))
    assert len(linked) == 1 and error.__cause__ is linked[0], error.__cause__
    assert _state_of(str(out)) == {NAMES[0]: CONTENTS[0]} and _made_up(str(out)) == []
    # (v3) os.fstat of the second made-up file's descriptor
    out = tmp_path / "fstat-refused"
    out.mkdir()
    real_fstat, stats, raised = os.fstat, [], []

    def fstat_refused(fd, *args, **named):
        if os.path.basename(os.readlink("/proc/self/fd/%d" % fd)).startswith(".quicknxs-saving-"):
            stats.append(fd)
            if len(stats) == 2:
                raised.append(OSError(errno.EIO, "made up: fstat"))
                raise raised[-1]
        return real_fstat(fd, *args, **named)

    with monkeypatch.context() as patch:
        patch.setattr(os, "fstat", fstat_refused)
        error = _refused(lambda: _put_three(export, str(out)), NAMES[1] + " could not be written")  # its own sentence
    assert raised and error.__cause__ is raised[0], error.__cause__
    assert os.listdir(str(out)) == []
    real_unlink, real_link = os.unlink, os.link

    def unlink_refused(path, *args, **named):
        if os.path.basename(os.fspath(path)).startswith(".quicknxs-saving-"):
            raise OSError(errno.EIO, "made up")
        return real_unlink(path, *args, **named)

    out = tmp_path / "removal-after-put"
    out.mkdir()
    with monkeypatch.context() as patch:
        patch.setattr(os, "unlink", unlink_refused)
        error = _refused(lambda: _put_three(export, str(out)), "saved")
    left = _made_up(str(out))
    assert left and all(name in str(error) for name in left), (left, str(error))
    assert str(error).index("saved") < str(error).index(left[0])
    assert all(_state_of(str(out))[name] == content for name, content in zip(NAMES, CONTENTS))
    out = tmp_path / "removal-after-refusal"
    out.mkdir()

    def link_after_another(source, target, *args, **named):
        if os.path.basename(target) == NAMES[1]:
            with real_open(target, "wb") as handle:
                handle.write(b"made up: another file")
        return real_link(source, target, *args, **named)

    with monkeypatch.context() as patch:
        patch.setattr(os, "unlink", unlink_refused)
        patch.setattr(os, "link", link_after_another)
        error = _refused(lambda: _put_three(export, str(out)), "appeared")
    left = _made_up(str(out))
    assert left and all(name in str(error) for name in left), (left, str(error))
    assert str(error).index("appeared") < str(error).index(left[0])
    out = tmp_path / "fsync"
    out.mkdir()
    synced_paths = []
    real_fsync = os.fsync

    def fsync_recorded(fd):
        synced_paths.append(os.readlink("/proc/self/fd/%d" % fd))
        return real_fsync(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "fsync", fsync_recorded)
        _put_three(export, str(out))
    assert len(synced_paths) == 3 and all(os.path.basename(path).startswith(".quicknxs-saving-") and
                                          os.path.dirname(path) == str(out) for path in synced_paths), synced_paths


@pytest.mark.timeout(60)
def test_the_mode_of_a_saved_file(tmp_path):
    """T6 (B6): each saved file's mode is the mode Python's `open` gives, with the mask set inside the test to 022,
    077 and 002."""
    export = _export()
    for mask in (0o022, 0o077, 0o002):
        out = tmp_path / ("mask-%o" % mask)
        out.mkdir()
        old = os.umask(mask)
        try:
            _put_three(export, str(out))
            with open(str(out / "by-open.dat"), "wb") as handle:
                handle.write(b"made up")
        finally:
            os.umask(old)
        modes = {os.stat(str(out / name)).st_mode for name in NAMES}
        assert modes == {os.stat(str(out / "by-open.dat")).st_mode} and modes == {0o100666 & ~mask}, (mask, modes)


LIMITED = r"""
import os, resource, signal, sys
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
limit = int(sys.argv[2])
resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))
plain = os.path.join(sys.argv[1], "plain-under-the-limit.dat")
try:
    with open(plain, "wb") as handle:
        handle.write(b"x" * (limit + 1))
    print("plain write: no error")
except OSError as error:
    print("plain write:", type(error).__name__)
os.remove(plain)
from quicknxs.liqref import export
from quicknxs.liqref.adapter import LiqrefError
try:
    export.put_files(sys.argv[1], [("made-up-1.dat", b"a" * 100), ("made-up-2.dat", b"b" * (2 * limit)),
                                   ("made-up-3.dat", b"c" * 100)])
    print("put")
except LiqrefError as error:
    print("refused", type(error.__cause__).__name__)
print("left", sorted(os.listdir(sys.argv[1])))
"""


@pytest.mark.timeout(120)
def test_files_are_put_whole_under_a_size_limit(tmp_path):
    """T6 (B6): a limit on a file's size below the second content's size, in a child with the signal ignored (a plain
    write under the limit is shown first to fail): K2's error, no file under a name, no made-up name left."""
    import subprocess
    import sys

    out = tmp_path / "limited"
    out.mkdir()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-c", LIMITED, str(out), "4096"], capture_output=True, text=True,
                          timeout=100, env=env)
    lines = done.stdout.splitlines()
    assert lines[:3] == ["plain write: OSError", "refused OSError", "left []"], (done.stdout, done.stderr[-1500:])


# ------------------------------------------------------------------------------------------------ cycle 3: save
STARTS = ("# NR_runs = ", "# Run Title: ", "# DB = ", "# Method = ", "# Normalize = ", "# Autoscale = ",
          "# Scaling factors = ", "# Lambda Range = ", "# Angles: ", "# ---", "# Config: ", "# ---", "# columns = ",
          "# ---")
OVERRIDES = ("_Spath_override", "_BINpath_override", "_NEXUSpathRB_override", "_DBpath_override")


def _made(adapter, tmp_path, runs=RUNS, **settings):
    return adapter.reduce_recipe(recipe_of(adapter, tmp_path, runs=runs, **settings), keep_files=True)


def _header(content):
    lines = content.decode("utf-8").split("\n")
    head = []
    for line in lines:
        if not line.startswith("#"):
            break
        head.append(line)
    return head, [line for line in lines[len(head):]]


def _saved_names(result, suffix=""):
    names = ["REFL_86510_%d_%s%s.dat" % (angle.position, angle.run, suffix) for angle in result.angles]
    return names + ["REFL_86510_combined%s.dat" % suffix]


def _replace_files(result, change):
    import dataclasses

    return dataclasses.replace(result, files=tuple(change(list(result.files))))


CLEAN_IMPORT = r"""
import os, sys, tempfile
places = (os.environ["HOME"], ".", tempfile.gettempdir())
before = [sorted(os.listdir(place)) for place in places]
import quicknxs.liqref.export
after = [sorted(os.listdir(place)) for place in places]
banned = sorted(m for m in sys.modules if m.split(".")[0] in ("PyQt5", "PyQt6", "PySide2", "PySide6", "mantid",
                                                             "lr_reduction")
                or m in ("quicknxs.config", "matplotlib.pyplot") or m.startswith("quicknxs.config."))
print("files", before == after)
print("banned", banned)
"""


@pytest.mark.timeout(120)
def test_import_is_clean(tmp_path):
    """T0: importing quicknxs.liqref.export in a fresh interpreter imports neither Qt, nor quicknxs.config, nor Mantid,
    nor the library, nor pyplot, and creates no file in a home, a working directory and a temporary directory made
    for the test."""
    import subprocess
    import sys

    home, work, temp = tmp_path / "home", tmp_path / "work", tmp_path / "temp"
    for place in (home, work, temp):
        place.mkdir()
    env = dict(os.environ, HOME=str(home), TMPDIR=str(temp), PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-c", CLEAN_IMPORT], cwd=str(work), env=env, capture_output=True,
                          text=True, timeout=100)
    assert done.returncode == 0, done.stderr[-1500:]
    lines = dict(line.split(" ", 1) for line in done.stdout.splitlines() if " " in line)
    assert lines["files"] == "True" and lines["banned"] == "[]", lines


@pytest.mark.timeout(120)
def test_what_is_saved_and_under_which_names(adapter, tmp_path):
    """T2 (B2): saved: three angles, one, a position without a run, no suffix given, `_second`, the empty suffix;
    refused with nothing written: no files, files in another order, one too few, `Sname` made_up and REFL_12x, a run
    True, -3, "7", an `RBnum` naming another run, the suffixes `second`, `_a/b`, a NUL and the number 2."""
    import dataclasses

    export = _export()
    cases = ((_made(adapter, tmp_path), None, ""), (_made(adapter, tmp_path, runs=RUNS[:1]), None, ""),
             (_made(adapter, tmp_path, runs=[RUNS[0], None, RUNS[2]]), None, ""),
             (_made(adapter, tmp_path, subname="first"), None, "_first"),
             (_made(adapter, tmp_path), "_second", "_second"), (_made(adapter, tmp_path, subname="x"), "", ""))
    for number, (result, suffix, written) in enumerate(cases):
        out = tmp_path / ("saved-%d" % number)
        out.mkdir()
        paths = export.save(result, str(out), suffix=suffix)
        assert paths == [str(out / name) for name in _saved_names(result, written)], (number, paths)
        assert sorted(os.listdir(str(out))) == sorted(_saved_names(result, written)), number
    result = _made(adapter, tmp_path)
    plain = adapter.reduce_recipe(recipe_of(adapter, tmp_path))

    def angle_run(value):
        angles = tuple(dataclasses.replace(angle, run=value) if angle.position == 2 else angle
                       for angle in result.angles)
        kept = tuple(dataclasses.replace(k, run=value) if k.position == 2 else k for k in result.files)
        return dataclasses.replace(result, angles=angles, files=kept)

    refused = [(plain, {}, "keep_files"), (_replace_files(result, lambda f: [f[1], f[0]] + f[2:]), {}, "files"),
               (_replace_files(result, lambda f: f[:2] + f[3:]), {}, "files"),
               (dataclasses.replace(result, settings=dict(result.settings, Sname="made_up")), {}, "Sname"),
               (dataclasses.replace(result, settings=dict(result.settings, Sname="REFL_12x")), {}, "Sname"),
               (angle_run(True), {}, "run"), (angle_run(-3), {}, "run"), (angle_run("7"), {}, "run"),
               (dataclasses.replace(result, settings=dict(result.settings, RBnum=[RUNS[0], 86599, RUNS[2]])), {},
                "RBnum")]
    refused += [(result, {"suffix": suffix}, "suffix") for suffix in ("second", "_a/b", "_a\x00b", 2)]
    for number, (bad, options, says) in enumerate(refused):
        out = tmp_path / ("refused-%d" % number)
        out.mkdir()
        _refused(lambda bad=bad, out=out, options=options: export.save(bad, str(out), **options), says)
        assert os.listdir(str(out)) == [], (number, os.listdir(str(out)))


@pytest.mark.timeout(60)
def test_the_data_block_is_the_librarys(adapter, tmp_path):
    """T3 (B3): in each saved file of three angles, the lines that do not start with `#` are the library's, byte for
    byte, in the library's order."""
    result = _made(adapter, tmp_path)
    out = tmp_path / "saved"
    out.mkdir()
    for kept, path in zip(result.files, _export().save(result, str(out))):
        with open(path, "rb") as handle:
            saved = handle.read()
        library = [line for line in kept.content.split(b"\n") if not line.startswith(b"#")]
        assert [line for line in saved.split(b"\n") if not line.startswith(b"#")] == library
    # the fixture holds a number whose text has more digits than a default formatting gives (the first angle's 1/3)
    assert b"3.333333333333333148e-01" in result.files[0].content


@pytest.mark.timeout(120)
def test_the_header_is_the_librarys_but_for_five_settings(adapter, tmp_path):
    """T4 (B4): for each file of three angles: the four overrides (a scratch path in the library's file, null in the
    saved one), `subname` (no suffix given, and one given), every other key and their order, and each of the thirteen
    other header lines; the library's own loader takes each saved file. Refused, nothing written: fifteen header lines
    (the library's own writer, `Normalize` holding a line break), thirteen, a line 11 that is not JSON, an object
    without `subname`."""
    import json

    import quicknxs.liqref_engine  # noqa: F401
    from lr_reduction import new_reduction_from_file

    export = _export()
    result = _made(adapter, tmp_path)
    objects = [json.loads(_header(kept.content)[0][10][len("# Config: "):]) for kept in result.files]
    assert objects[0]["ScaleFactor"] != objects[1]["ScaleFactor"]  # each angle's line is its own
    for suffix, written in ((None, ""), ("_second", "_second")):
        out = tmp_path / ("header-%s" % suffix)
        out.mkdir()
        for kept, path, library_object in zip(result.files, export.save(result, str(out), suffix=suffix), objects):
            library_head = _header(kept.content)[0]
            with open(path, "rb") as handle:
                saved_head = _header(handle.read())[0]
            config_line = library_head[10][len("# Config: "):]
            assert json.dumps(json.loads(config_line)) == config_line  # what follows compares bytes
            assert all(library_object[key] for key in OVERRIDES[:1])  # a scratch path in the library's file
            expected = dict(library_object, subname=written, **{key: None for key in OVERRIDES})
            assert saved_head[10] == "# Config: " + json.dumps(expected), path
            assert list(json.loads(saved_head[10][len("# Config: "):])) == list(library_object)
            assert saved_head[:10] + saved_head[11:14] == library_head[:10] + library_head[11:14]
            new_reduction_from_file.load_from_file(path)
    bad = {"fifteen": None, "thirteen": lambda c: c.replace(c.split(b"\n")[3] + b"\n", b"", 1),
           "not JSON": lambda c: c.replace(b"# Config: {", b"# Config: {{", 1),
           "no subname": lambda c: c.replace(b'"subname": ', b'"made_up_name": ', 1)}
    fifteen = _made(adapter, tmp_path, Normalize="True\nConfig: {}")
    assert len(_header(fifteen.files[0].content)[0]) == 15  # the library's writer wrote fifteen
    for what, change in bad.items():
        source = fifteen if change is None else _replace_files(
            result, lambda f, change=change: [type(f[0])(f[0].position, f[0].run, change(f[0].content))] + f[1:])
        out = tmp_path / ("bad-" + what.replace(" ", "-"))
        out.mkdir()
        says = {"fifteen": "not the library's fourteen lines (line 6)", "thirteen": "not the library's fourteen lines",
                "not JSON": "does not hold JSON", "no subname": "the four overrides and subname"}[what]
        _refused(lambda source=source, out=out: export.save(source, str(out)), says)  # each refused by its own check
        assert os.listdir(str(out)) == [], what
    # (v2) the header's shape, line by line: each of the fourteen starts changed in turn, fourteen lines kept; then a
    # fifteenth line after the library's fourteen
    library_lines = result.files[0].content.split(b"\n")
    assert len(_header(result.files[0].content)[0]) == 14  # the library's file has fourteen header lines

    def changed(lines):
        return _replace_files(result, lambda f: [type(f[0])(f[0].position, f[0].run, b"\n".join(lines))] + f[1:])

    for number in range(1, 15):
        lines = list(library_lines)
        lines[number - 1] = b"# made-up start " + lines[number - 1][len(STARTS[number - 1]):]
        assert len(_header(b"\n".join(lines))[0]) == 14, number
        out = tmp_path / ("start-%d" % number)
        out.mkdir()
        _refused(lambda lines=lines, out=out: export.save(changed(lines), str(out)), "(line %d)" % number)
        assert os.listdir(str(out)) == [], number
    lines = library_lines[:14] + [b"# made up: a fifteenth line"] + library_lines[14:]
    out = tmp_path / "a-fifteenth-line"
    out.mkdir()
    _refused(lambda: export.save(changed(lines), str(out)), "not the library's fourteen lines")
    assert os.listdir(str(out)) == []


class Unconverted(float):
    """A float whose conversion to a float raises ValueError (v3: what a time is)."""

    def __float__(self):
        raise ValueError("made up: no conversion")


@pytest.mark.timeout(120)
def test_quicknxs_own_line(adapter, tmp_path):
    """T5 (B5): three angles with three records (all five fields; a name and a hash; a name alone) and without
    records; two saves into two directories give equal bytes; the line is the fifteenth and last of each header.
    Refused, nothing written: two records for three angles; a record naming another file; a `DBname` shorter than the
    positions; a `mtime` True; a `mtime` not finite; a `path` that is a number."""
    import dataclasses
    import json

    import quicknxs.version
    from quicknxs.liqref.direct_beam import Record

    export = _export()
    result = _made(adapter, tmp_path)
    names = result.settings["DBname"]
    records = (Record(names[0], path="/made/up/DB_made_up_1.txt", sha1="2" * 40, db_runs="[86514]", mtime=1.5e9),
               Record(names[1], sha1="3" * 40), Record(names[2]))
    out = tmp_path / "with-records"
    out.mkdir()
    paths = export.save(result, str(out), records=records)
    lines = []
    for path in paths:
        with open(path, "rb") as handle:
            head, rest = _header(handle.read())
        assert len(head) == 15 and head[14].startswith("# QuickNXS: ") and not rest[0].startswith("#"), path
        lines.append(head[14])
    assert len(set(lines)) == 1
    line = json.loads(lines[0][len("# QuickNXS: "):])
    assert list(line) == ["format", "runs", "direct_beams", "quicknxs", "library"]
    assert line["format"] == 1 and line["runs"] == RUNS and line["quicknxs"] == quicknxs.version.str_version
    assert line["library"] == {"version": "0.0.0-made-up", "commit": "1" * 40}
    assert line["direct_beams"] == [
        {"position": 1, "name": names[0], "path": "/made/up/DB_made_up_1.txt", "sha1": "2" * 40, "db_runs": "[86514]",
         "mtime": 1.5e9},
        {"position": 2, "name": names[1], "path": None, "sha1": "3" * 40, "db_runs": None, "mtime": None},
        {"position": 3, "name": names[2], "path": None, "sha1": None, "db_runs": None, "mtime": None}]
    one, two = tmp_path / "one", tmp_path / "two"
    one.mkdir()
    two.mkdir()
    for a, b in zip(export.save(result, str(one)), export.save(result, str(two))):
        with open(a, "rb") as first, open(b, "rb") as second:
            assert first.read() == second.read()
    with open(os.path.join(str(one), _saved_names(result)[-1]), "rb") as handle:
        bare = json.loads(_header(handle.read())[0][14][len("# QuickNXS: "):])
    assert [beam["name"] for beam in bare["direct_beams"]] == names and \
        all(beam["path"] is None and beam["sha1"] is None for beam in bare["direct_beams"])
    refused = [(result, records[:2]), (result, (Record("DB_other.txt"),) + records[1:]),
               (dataclasses.replace(result, settings=dict(result.settings, DBname=names[:2])), ()),
               (result, (dataclasses.replace(records[0], mtime=True),) + records[1:]),
               (result, (dataclasses.replace(records[0], mtime=float("nan")),) + records[1:]),
               (result, (dataclasses.replace(records[0], mtime=10 ** 400),) + records[1:]),  # (v2) no float holds it
               (result, (dataclasses.replace(records[0], mtime=10 ** 5000),) + records[1:]),  # (v3) no text holds it
               (result, (dataclasses.replace(records[0], mtime=Unconverted(1.5)),) + records[1:]),  # (v3)
               (result, (dataclasses.replace(records[0], path=7),) + records[1:])]
    for number, (bad, given) in enumerate(refused):
        out = tmp_path / ("refused-records-%d" % number)
        out.mkdir()
        _refused(lambda bad=bad, given=given, out=out: export.save(bad, str(out), records=given))
        assert os.listdir(str(out)) == [], number
    # (v3) a refused mtime is refused by its own check, whose sentence names the type (and a whole number's bit
    # length) and holds no text made from the value
    for number, (value, says) in enumerate(((10 ** 400, "int of %d bits" % (10 ** 400).bit_length()),
                                            (10 ** 5000, "int of %d bits" % (10 ** 5000).bit_length()),
                                            (Unconverted(1.5), "Unconverted"), (float("nan"), "float"))):
        out = tmp_path / ("refused-time-%d" % number)
        out.mkdir()
        error = _refused(lambda value=value, out=out: export.save(
            result, str(out), records=(dataclasses.replace(records[0], mtime=value),) + records[1:]),
            "a record's mtime is neither a finite number nor None: ")
        assert says in str(error) and "0" * 20 not in str(error), str(error)


@pytest.mark.timeout(120)
def test_nothing_is_written_anywhere_else(adapter, tmp_path, monkeypatch):
    """T6b (B6, `save`): for a save that returns, one refused at the look and one that fails at its second placing,
    the listings of the directory given, a home, a working directory and a temporary directory set for the call are
    what they were, but for the files put. A file written into each is shown first to be seen."""
    import errno
    import tempfile

    export = _export()
    result = _made(adapter, tmp_path)
    home, work, temp = tmp_path / "home", tmp_path / "work", tmp_path / "temp"
    for place in (home, work, temp):
        place.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(str(work))
    monkeypatch.setattr(tempfile, "tempdir", str(temp))
    places = (home, work, temp)

    def listings():
        return [sorted(os.listdir(str(place))) for place in places]

    before = listings()
    for place in places:
        (place / "seen.dat").write_bytes(b"made up")
    assert all("seen.dat" in listing for listing in listings())
    for place in places:
        os.remove(str(place / "seen.dat"))
    out = tmp_path / "returns"
    out.mkdir()
    export.save(result, str(out))
    assert listings() == before and sorted(os.listdir(str(out))) == sorted(_saved_names(result))
    out = tmp_path / "at-the-look"
    out.mkdir()
    (out / _saved_names(result)[1]).write_bytes(b"made up")
    _refused(lambda: export.save(result, str(out)))
    assert listings() == before and os.listdir(str(out)) == [_saved_names(result)[1]]
    out = tmp_path / "second-placing"
    out.mkdir()
    real_link, calls = os.link, []

    def second_fails(source, target, *args, **named):
        calls.append(target)
        if len(calls) == 2:
            raise OSError(errno.EIO, "made up")
        return real_link(source, target, *args, **named)

    monkeypatch.setattr(os, "link", second_fails)
    _refused(lambda: export.save(result, str(out)))
    monkeypatch.setattr(os, "link", real_link)
    assert listings() == before and os.listdir(str(out)) == [_saved_names(result)[0]]


@pytest.mark.timeout(60)
def test_one_error_type(adapter, tmp_path, monkeypatch):
    """T8 (B9): a refusal of B2, of B4, of B5 and of B6's look are K2's error; the system's error for a directory
    that cannot be written is its cause; an interrupt during the writing passes through as itself, no made-up name
    left."""
    import dataclasses

    from quicknxs.liqref.adapter import LiqrefError

    export = _export()
    result = _made(adapter, tmp_path)
    out = tmp_path / "errors"
    out.mkdir()
    for bad, options in ((dataclasses.replace(result, settings=dict(result.settings, Sname="made_up")), {}),
                         (_replace_files(result, lambda f: [type(f[0])(f[0].position, f[0].run, b"# made up\n1 2\n")]
                                         + f[1:]), {}), (result, {"records": ("one",)})):
        with pytest.raises(LiqrefError):
            export.save(bad, str(out), **options)
    (out / _saved_names(result)[0]).mkdir()
    with pytest.raises(LiqrefError):
        export.save(result, str(out))
    if os.geteuid() != 0:
        locked = tmp_path / "locked"
        locked.mkdir()
        os.chmod(str(locked), 0o555)
        try:
            error = _refused(lambda: export.save(result, str(locked)))
            assert isinstance(error.__cause__, PermissionError), error.__cause__
        finally:
            os.chmod(str(locked), 0o755)
    # (v3) the boundary of save: a run no text holds
    with pytest.raises(ValueError):
        str(10 ** 5000)  # the interpreter refuses to make its text
    out = tmp_path / "boundary-save"
    out.mkdir()
    runs = [10 ** 5000] + list(result.settings["RBnum"][1:])  # the settings name the same runs as the angles
    huge = _replace_files(dataclasses.replace(result, settings=dict(result.settings, RBnum=runs),
                                              angles=(dataclasses.replace(result.angles[0], run=10 ** 5000),)
                                              + tuple(result.angles[1:])),
                          lambda f: [type(f[0])(f[0].position, 10 ** 5000, f[0].content)] + f[1:])
    error = _refused(lambda: export.save(huge, str(out)))
    assert isinstance(error.__cause__, ValueError) and os.listdir(str(out)) == [], error.__cause__
    # (v3) the boundary of put_files: a name no text holds; a content that is text; a directory given as bytes
    out = tmp_path / "boundary-put"
    out.mkdir()
    error = _refused(lambda: export.put_files(str(out), [(10 ** 5000, b"x")]))
    assert isinstance(error.__cause__, ValueError) and os.listdir(str(out)) == [], error.__cause__
    error = _refused(lambda: export.put_files(str(out), [("a.dat", b"x"), ("b.dat", "made up: text")]))
    assert isinstance(error.__cause__, TypeError) and os.listdir(str(out)) == [], error.__cause__
    error = _refused(lambda: export.put_files(os.fsencode(str(out)), [("a.dat", b"x")]))
    assert isinstance(error.__cause__, TypeError) and os.listdir(str(out)) == [], error.__cause__
    real_unlink = os.unlink

    def unlink_refused(path, *args, **named):
        if os.path.basename(os.fspath(path)).startswith(".quicknxs-saving-"):
            raise OSError(5, "made up")
        return real_unlink(path, *args, **named)

    with monkeypatch.context() as patch:
        patch.setattr(os, "unlink", unlink_refused)
        error = _refused(lambda: export.put_files(str(out), [("a.dat", b"x"), ("b.dat", "made up: text")]))
    left = _made_up(str(out))
    assert left and all(name in str(error) for name in left) and isinstance(error.__cause__, TypeError), str(error)
    for name in left:
        os.unlink(os.path.join(str(out), name))
    # (v3) an interrupt while the contents are built passes through save as it is
    out = tmp_path / "interrupted-building"
    out.mkdir()

    def dumps_interrupted(*args, **named):
        raise KeyboardInterrupt()

    with monkeypatch.context() as patch:
        patch.setattr(export.json, "dumps", dumps_interrupted)
        with pytest.raises(KeyboardInterrupt):
            export.save(result, str(out))
    assert os.listdir(str(out)) == []
    out = tmp_path / "interrupted"
    out.mkdir()

    def interrupted(fd):
        raise KeyboardInterrupt()

    monkeypatch.setattr(os, "fsync", interrupted)
    with pytest.raises(KeyboardInterrupt):
        export.save(result, str(out))
    assert os.listdir(str(out)) == []


# ------------------------------------------------------------------------------------------------ cycle 4: T7
def _saved(adapter, tmp_path, where, runs=RUNS, records=()):
    result = _made(adapter, tmp_path, runs=runs)
    out = tmp_path / where
    out.mkdir()
    return result, _export().save(result, str(out), records=records)


counting = {"path": None, "opens": 0}


def _count_opens(event, args):
    if event == "open" and counting["path"] is not None and args and isinstance(args[0], (str, bytes, os.PathLike)):
        if os.path.abspath(os.fsdecode(args[0])) == counting["path"]:
            counting["opens"] += 1


sys.addaudithook(_count_opens)  # an audit hook cannot be removed; it counts only while counting["path"] is set


def _with_last_line(path, line):
    """The combined file at ``path`` with its header's last line replaced by ``line`` (None: taken out)."""
    with open(path, "rb") as handle:
        lines = handle.read().split(b"\n")
    last = max(index for index, text in enumerate(lines) if text.startswith(b"#") and
               all(t.startswith(b"#") for t in lines[:index]))
    lines[last:last + 1] = [] if line is None else [line.encode("utf-8")]
    with open(path, "wb") as handle:
        handle.write(b"\n".join(lines))


@pytest.mark.timeout(120)
def test_a_saved_file_opens_again(adapter, tmp_path):
    """T7 (B7): a saved file opens with its runs, records and both versions; a position without a run (K4's reader
    refuses the same files without the line); the per-angle files beside it as saved, one renamed, one removed, all
    removed, one more; the line not taken, each with its note; the line in the middle of the header; two lines, the
    second last; a file of the library's own."""
    import json
    import shutil

    from quicknxs.liqref import reduced_file
    from quicknxs.liqref.direct_beam import Record

    places = (str(tmp_path / "raw"), str(tmp_path / "beams"))
    records = (Record("DB_made_up_1.txt", sha1="2" * 40, mtime=1.5e9), Record("DB_made_up_2.txt"),
               Record("DB_made_up_3.txt", path="/made/up/DB_made_up_3.txt"))
    result, paths = _saved(adapter, tmp_path, "saved", records=records)
    opened = reduced_file.open_reduced_file(paths[-1], *places)
    assert opened.recipe.runs == RUNS and opened.records == records, (opened.recipe.runs, opened.records)
    assert opened.written_by == reduced_file.Writer(__import__("quicknxs.version").version.str_version,
                                                    "0.0.0-made-up", "1" * 40)
    kinds = [note.kind for note in opened.notes]
    assert "runs from QuickNXS's line" in kinds and "the writer stated" in kinds
    assert "the writer not stated" not in kinds
    assert all(kind in reduced_file.KINDS + reduced_file.KINDS_SAVED for kind in kinds)
    assert "per-angle files that differ from QuickNXS's line" not in kinds and len(reduced_file.KINDS) == 9
    _gap, gap_paths = _saved(adapter, tmp_path, "gap", runs=[RUNS[0], None, RUNS[2]])
    assert reduced_file.open_reduced_file(gap_paths[-1], *places).recipe.runs == [RUNS[0], None, RUNS[2]]
    _with_last_line(gap_paths[-1], None)
    _refused(lambda: reduced_file.open_reduced_file(gap_paths[-1], *places), "per-angle files")
    for change in ("renamed", "removed", "all removed", "one more"):
        _r, changed = _saved(adapter, tmp_path, "per-angle-" + change.replace(" ", "-"))
        if change == "renamed":
            os.rename(changed[1], changed[1].replace("_%d" % RUNS[1], "_86519"))
        elif change == "removed":
            os.remove(changed[1])
        elif change == "all removed":
            for path in changed[:-1]:
                os.remove(path)
        else:
            shutil.copyfile(changed[0], changed[0].replace("_1_%d" % RUNS[0], "_4_86519"))
        again = reduced_file.open_reduced_file(changed[-1], *places)
        assert again.recipe.runs == RUNS, change
        assert "per-angle files that differ from QuickNXS's line" in [n.kind for n in again.notes], change
    with open(paths[-1], encoding="utf-8") as handle:
        good = json.loads(handle.read().split("\n")[14][len("# QuickNXS: "):])

    def variant(**change):
        line = dict(good, **change)
        return "# QuickNXS: " + json.dumps(line)

    beams = good["direct_beams"]
    bad = {"not JSON": "# QuickNXS: {", "a list": "# QuickNXS: []",
           "a key missing": "# QuickNXS: " + json.dumps({k: v for k, v in good.items() if k != "library"}),
           "a key more": variant(made_up=1), "format 2": variant(format=2), "format true": variant(format=True),
           "runs empty": variant(runs=[]), "a run that is text": variant(runs=["86511"] + RUNS[1:]),
           "a negative run": variant(runs=[-1] + RUNS[1:]),
           "a name with a separator": variant(direct_beams=[dict(beams[0], name="a/b.txt")] + beams[1:]),
           "nested deeper": "# QuickNXS: " + "[" * 100000 + "]" * 100000}
    for what, line in bad.items():
        _r, variant_paths = _saved(adapter, tmp_path, "bad-" + what.replace(" ", "-"))
        _with_last_line(variant_paths[-1], line)
        again = reduced_file.open_reduced_file(variant_paths[-1], *places)
        kinds = [n.kind for n in again.notes]
        assert "QuickNXS's line not taken" in kinds and again.written_by is None and again.records == (), what
        assert "the writer not stated" in kinds and again.recipe.runs == RUNS, what
    _r, middle = _saved(adapter, tmp_path, "middle")
    with open(middle[-1], "rb") as handle:
        lines = handle.read().split(b"\n")
    lines.insert(3, lines[14])
    lines.pop(15)
    with open(middle[-1], "wb") as handle:
        handle.write(b"\n".join(lines))
    again = reduced_file.open_reduced_file(middle[-1], *places)
    assert again.written_by is None and "QuickNXS's line not taken" not in [n.kind for n in again.notes]
    _r, twice = _saved(adapter, tmp_path, "twice", records=records)
    with open(twice[-1], "rb") as handle:
        lines = handle.read().split(b"\n")
    first = dict(good, direct_beams=[dict(beam, sha1="4" * 40) for beam in beams])
    lines.insert(14, ("# QuickNXS: " + json.dumps(first)).encode("utf-8"))
    with open(twice[-1], "wb") as handle:
        handle.write(b"\n".join(lines))
    assert reduced_file.open_reduced_file(twice[-1], *places).records == records
    # (v2) a direct beam's mtime that is a whole number of 400 digits: the line not taken; of 20 digits: taken
    for digits, taken in ((400, False), (20, True)):
        _r, long_paths = _saved(adapter, tmp_path, "mtime-%d-digits" % digits)
        number = 10 ** (digits - 1)
        line = variant(direct_beams=[dict(beams[0], mtime=number)] + beams[1:])
        assert json.loads(line[len("# QuickNXS: "):])["direct_beams"][0]["mtime"] == number  # an integer
        _with_last_line(long_paths[-1], line)
        again = reduced_file.open_reduced_file(long_paths[-1], *places)
        kinds = [n.kind for n in again.notes]
        assert again.recipe.runs == RUNS, digits
        if taken:
            assert again.written_by is not None and again.records[0].mtime == number, digits
        else:
            assert "QuickNXS's line not taken" in kinds and again.records == () and again.written_by is None, digits
    # (v2) the file is opened once while it is opened again: every open of its path is counted (an audit hook on the
    # `open` event sees os.open, Python's open, io and pathlib)
    counting["path"], counting["opens"] = os.path.abspath(paths[-1]), 0
    try:
        reduced_file.open_reduced_file(paths[-1], *places)
    finally:
        counted, counting["path"] = counting["opens"], None
    assert counted == 1, counted
    own = tmp_path / "own"
    own.mkdir()
    for kept, name in zip(result.files, _saved_names(result)):
        (own / name).write_bytes(kept.content)
    library = reduced_file.open_reduced_file(str(own / _saved_names(result)[-1]), *places)
    assert library.records == () and library.written_by is None
    assert all(note.kind in reduced_file.KINDS for note in library.notes)
    assert "the writer not stated" in [note.kind for note in library.notes]


# ------------------------------------------------------------------------------------------------ cycle 5: T9
@pytest.mark.timeout(60)
def test_the_leg_is_found_and_ordered(tmp_path):
    """T9 (B8): the leg is found under its name, ordered after 28 and before 40; `overrides(out, beams, nexus)` holds
    the four path settings, `subname` and `plotON` and no other key, its save folder and binary folder `out`; the
    detail of a failing comparison of a made-up row names the manifest row and which comparison, and no number of
    four digits or more."""
    import re

    from gate import runner, saved_truth, truth

    found = [leg for leg in runner.discover() if getattr(leg, "NAME", None) == "ground-truth-saved"]
    assert found and 28 < found[0].ORDER < 40, found
    overrides = saved_truth.overrides("/made/up/out", "/made/up/beams", "/made/up/nexus")
    assert set(overrides) == {"_Spath_override", "_BINpath_override", "_DBpath_override", "_NEXUSpathRB_override",
                              "subname", "plotON"}, overrides
    assert overrides["_Spath_override"] == overrides["_BINpath_override"] == "/made/up/out"
    assert overrides["_DBpath_override"] == "/made/up/beams" and overrides["_NEXUSpathRB_override"] == "/made/up/nexus"
    assert overrides["plotON"] is False
    made, other = tmp_path / "made.dat", tmp_path / "other.dat"
    made.write_text("0.01\t1.0\t0.1\t0.001\n")
    other.write_text("0.01\t2.0\t0.1\t0.001\n")
    full, nine, rows = truth.data_hashes(str(made))
    compared = truth.compare_row(7, [("combined", str(other), {"sha1": full, "sha1_9digits": nine, "points": rows,
                                                                "data_sha1": full, "data_sha1_9digits": nine})])
    for which in ("saved", "opened again", "through the library"):
        outcome, detail = saved_truth.told(7, which, compared)
        assert outcome not in ("identical", "equal to nine digits"), compared
        assert "manifest row 7" in detail and which in detail and not re.search(r"\d{4,}", detail), detail
