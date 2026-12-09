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
    monkeypatch.setattr(files, "open_regular", lambda *args, **named: opened.append(args))
    for answer, expected in ((({"experiment_id": "E"}, 0.0), reduced_file.Looked("E")),
                             (({"experiment_id": "E"}, 0.0, None), reduced_file.Looked("E")),
                             (LiqrefError("made up: refused"), None)):
        def header(path, answer=answer):
            calls.append(path)
            if isinstance(answer, Exception):
                raise answer
            return answer

        monkeypatch.setattr(reduced_file, "_header", header)
        del calls[:]
        assert reduced_file.look("/made/up/REFL_1_combined.dat") == expected, answer
        assert calls == ["/made/up/REFL_1_combined.dat"]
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
