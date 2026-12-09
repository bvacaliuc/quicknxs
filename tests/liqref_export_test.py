"""A reduction saved as the files the library itself wrote, with one line more (K6, liqref-export): the adapter's
`keep_files` (B1), `quicknxs/liqref/export.py` (B2 to B6, B9), K4's reader of QuickNXS's line (B7) and the gate's leg
(B8). The pins that need no facility. The library's class is a stand-in that makes made-up curves and saves them with
the library's own `save_reduced_data.save_results`, at the moments and under the names the library's `reduce` saves
(V3), so that the bytes are the library's; it records each file's bytes as it writes them. Every number and every name
here is made up and was checked against the exported reference before use.
"""
import os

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
