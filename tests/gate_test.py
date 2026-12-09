"""Pins of the campaign gate and of the environment it guards (the work order liqref-engine-environment).

None of these reads the facility mount or the campaign's reference: the repository's CI has neither. What needs
them is a leg of the gate (`pixi run gate`).
"""
import contextlib
import os
import re
import shutil
import subprocess
import sys

import pytest

from gate import environment

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _lock_text():
    with open(os.path.join(REPO, "pixi.lock"), encoding="utf-8") as handle:
        return handle.read()


# ------------------------------------------------------------------------------------------------ the environment
def test_library_modules_import():
    """T1 (B1(b)): the new workflow's modules import under the library's own name, from QuickNXS's copy; the commit
    of the library is reported (the copy's constant); the library's own reader finds its settings.json."""
    report = environment.in_child(environment.LIBRARY_ENTRY + environment.LIBRARY_MODULES,
                                  versions=[environment.LIBRARY])
    assert report["error"] is None, report["error"]
    from quicknxs import liqref_engine

    assert re.fullmatch(r"[0-9a-f]{40}", liqref_engine.COMMIT), liqref_engine.COMMIT
    import lr_reduction.nr_tools as tools

    assert os.path.dirname(tools.__file__) == liqref_engine.COPY
    settings = tools.read_settings("2026-01-01T00:00:00")
    assert isinstance(settings, dict) and settings, settings


def test_library_import_loads_no_mantid():
    """T2 (B11): importing the new workflow's modules loads no Mantid module."""
    report = environment.in_child(environment.LIBRARY_ENTRY + environment.LIBRARY_MODULES)
    assert report["error"] is None, report["error"]
    assert environment.forbidden_loaded(report["loaded"]) == []


def test_environment_has_no_mantid():
    """T19 (B11): the environment finds no module `mantid`, and the lock file names no Mantid package."""
    report = environment.in_child(find=[environment.FORBIDDEN])
    assert report["found"][environment.FORBIDDEN] is False
    assert environment.forbidden_in_lock(_lock_text()) == []


def test_forbidden_in_lock_reads_names_and_urls():
    """T19's check, on made-up lock texts: a Mantid package named by a `name:` field or by a package URL is found."""
    named = "version: 6\npackages:\n- pypi: https://example.invalid/m.whl\n  name: mantid\n"
    url = "version: 6\npackages:\n- conda: https://example.invalid/linux-64/mantid-framework-6.14.0-py_0.conda\n"
    clean = "version: 6\npackages:\n- conda: https://example.invalid/linux-64/numpy-2.0-py_0.conda\n  name: numpy\n"
    assert environment.forbidden_in_lock(named) == ["mantid"]
    assert environment.forbidden_in_lock(url) == ["mantid-framework-6.14.0-py_0.conda"]
    assert environment.forbidden_in_lock(clean) == []


def test_orsopy_is_in_the_environment():
    """T20 (B12): `orsopy` imports and reports a version."""
    report = environment.in_child(["orsopy"], versions=["orsopy"])
    assert report["error"] is None, report["error"]
    assert isinstance(report["versions"]["orsopy"], str) and report["versions"]["orsopy"]


def test_lock_is_format_6_and_keeps_the_package_editable():
    """B1(a) and acceptance 8: the lock stays format 6 and its record of this package stays editable."""
    text = _lock_text()
    assert environment.lock_format(text) == 6
    assert environment.self_package_editable(text)


# ------------------------------------------------------------------------------------------------ the bootstrap
ISOLATED_GIT = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def _git(directory, *args):
    command = ("git", "-C", str(directory), "-c", "user.name=gate test", "-c", "user.email=gate@example.invalid",
               "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false") + args
    return subprocess.run(command, capture_output=True, text=True, timeout=30, check=True,
                          env=dict(os.environ, **ISOLATED_GIT)).stdout


@pytest.fixture
def isolated_git(monkeypatch):
    """The scan's own git calls read no user or system configuration either, in the leak tests."""
    for name, value in ISOLATED_GIT.items():
        monkeypatch.setenv(name, value)


def test_listing_needs_no_display():
    """T3 (B4): with no Qt platform, display or Wayland display set, and the virtual-display plug-in off, the test
    listing exits 0 and lists tests."""
    env = {name: value for name, value in os.environ.items()
           if name not in ("QT_QPA_PLATFORM", "DISPLAY", "WAYLAND_DISPLAY")}
    result = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider",
                             "-p", "no:xvfb"], cwd=REPO, env=env, capture_output=True, text=True, timeout=80)
    assert result.returncode == 0, (result.returncode, result.stdout[-1000:], result.stderr[-1000:])
    assert "tests/gate_test.py::test_listing_needs_no_display" in result.stdout


@pytest.fixture
def scratch_project(tmp_path):
    """A scratch clone of this project's version configuration: a release tag, two commits after it, and the
    protocol's tags, lightweight and annotated, on HEAD and on the commit behind it."""
    shutil.copy(os.path.join(REPO, "pyproject.toml"), tmp_path / "pyproject.toml")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "pyproject.toml")
    _git(tmp_path, "commit", "-q", "-m", "release")
    _git(tmp_path, "tag", "v1.2.0")
    for name in ("one", "two"):
        (tmp_path / name).write_text(name)
        _git(tmp_path, "add", name)
        _git(tmp_path, "commit", "-q", "-m", name)
    _git(tmp_path, "tag", "qa/made-up-leaf")
    _git(tmp_path, "tag", "-a", "-m", "made up", "review/made-up-leaf-escalate")
    _git(tmp_path, "tag", "review/made-up-leaf", "HEAD~1")
    _git(tmp_path, "tag", "-a", "-m", "made up", "qa/made-up-other", "HEAD~1")
    return tmp_path


def test_version_ignores_protocol_tags(scratch_project):
    """T16 (B7): with the protocol's tags on HEAD and behind it, the derivation gives the release tag's version."""
    result = subprocess.run([sys.executable, "-m", "versioningit", str(scratch_project)], capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0, result.stderr[-1000:]
    assert result.stdout.strip() == "1.3.0.dev2", result.stdout


def test_show_version_task_runs():
    """T17 (B7): `python -m versioningit` (the `show-version` task) exits 0 in this environment and prints a
    version."""
    result = subprocess.run([sys.executable, "-m", "versioningit"], cwd=REPO, capture_output=True, text=True,
                            timeout=60)
    assert result.returncode == 0, result.stderr[-1000:]
    assert result.stdout.strip()


def test_pixi_directory_is_ignored(tmp_path):
    """T18 (B8): this repository's .gitignore matches what pixi creates under .pixi/ and not .pixi/config.toml."""
    shutil.copy(os.path.join(REPO, ".gitignore"), tmp_path / ".gitignore")
    _git(tmp_path, "init", "-q")

    def ignored(path):
        return subprocess.run(["git", "-C", str(tmp_path), "check-ignore", "-q", path], timeout=30).returncode == 0

    assert ignored(".pixi/envs")
    assert ignored(".pixi/task-cache-v0")
    assert not ignored(".pixi/config.toml")


# ------------------------------------------------------------------------------------------------ the gate's entry
LEG_TEMPLATE = '''
NAME = {name!r}
ORDER = {order}


def run(ctx):
    from gate.runner import CannotRun, HostError, LegResult
    action = {action!r}
    if action == "pass":
        return LegResult(True, "made up: passed")
    if action == "fail":
        return LegResult(False, "made up: failed")
    if action == "cannot":
        raise CannotRun("made up: the thing it needs is missing")
    if action == "host":
        raise HostError("/made/up/mount/directory")
    if action == "write":
        with open(ctx.repo + "/written-by-a-leg.txt", "w") as handle:
            handle.write("made up")
        return LegResult(True, "made up: passed after writing into the tree")
    raise ValueError(action)
'''


def _legs(directory, *legs):
    directory.mkdir(parents=True)
    for name, order, action in legs:
        (directory / (name + ".py")).write_text(LEG_TEMPLATE.format(name=name, order=order, action=action))
    return directory


def _facility(tmp_path, release="3.1.0", python="3.11.0", numpy="1.26.4", openblas="0.3.99"):
    """A made-up facility interpreter: prints the release, its Python, its numpy and its OpenBLAS, whatever it is
    asked."""
    script = tmp_path / "facility-python"
    script.write_text("#!/bin/sh\necho %s\necho %s\necho %s\necho %s\n" % (release, python, numpy, openblas))
    script.chmod(0o755)
    return str(script)


def _upstream(tmp_path):
    """A made-up upstream with a branch `exp`; returns (url, the commit of exp)."""
    upstream = tmp_path / "upstream"
    upstream.mkdir()
    _git(upstream, "init", "-q")
    (upstream / "file").write_text("made up")
    _git(upstream, "add", "file")
    _git(upstream, "commit", "-q", "-m", "made up")
    _git(upstream, "branch", "-f", "exp")
    return str(upstream), _git(upstream, "rev-parse", "exp").strip()


def _context(tmp_path, built_under="3.1.0", upstream=None, **facility):
    """A gate context on made-up ground: a scratch repository, a cache with a build record, a made-up lock."""
    from gate import runner

    tmp_path.mkdir(parents=True, exist_ok=True)
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    (repo / "pixi.lock").write_text(
        "version: 6\npackages:\n- pypi: git+https://github.com/neutrons/LiquidsReflectometer.git?rev=%s#%s\n"
        "  name: lr-reduction\n" % ("a" * 40, "a" * 40))
    _git(repo, "add", "pixi.lock")
    _git(repo, "commit", "-q", "-m", "made up")
    cache = tmp_path / "cache"
    cache.mkdir()
    if built_under is not None:
        (cache / "BUILD.json").write_text('{"library": "%s"}' % built_under)
    url = upstream if upstream is not None else _upstream(tmp_path)[0]
    return runner.Context(repo=str(repo), reference=str(tmp_path / "reference"), cache=str(cache),
                          data_root=str(tmp_path / "mount"), facility_python=_facility(tmp_path, **facility),
                          upstream_url=url, base=None)


def _run_gate(ctx, legs_dir):
    import io

    from gate import runner

    out = io.StringIO()
    status = runner.run(ctx, str(legs_dir), out=out)
    return status, out.getvalue()


def _leg_line(text, name):
    lines = [line for line in text.splitlines() if line.startswith("leg %s:" % name)]
    assert len(lines) == 1, text
    return lines[0]


def test_gate_fails_when_a_leg_fails(tmp_path):
    """T5 (B2): one failing leg makes the exit status non-zero; the other legs still run and are printed."""
    legs = _legs(tmp_path / "legs", ("first", 10, "pass"), ("second", 20, "fail"), ("third", 30, "pass"))
    status, text = _run_gate(_context(tmp_path), legs)
    assert status != 0, text
    assert _leg_line(text, "first").startswith("leg first: PASS")
    assert _leg_line(text, "second").startswith("leg second: FAIL")
    assert _leg_line(text, "third").startswith("leg third: PASS")
    status, text = _run_gate(_context(tmp_path / "x"), _legs(tmp_path / "x" / "legs", ("first", 10, "pass")))
    assert status == 0, text


def test_no_verdict_when_releases_differ(tmp_path):
    """T7 (B2): a build record naming another release than the facility's gives a non-zero exit, the rebuild
    message, and no leg verdict."""
    legs = _legs(tmp_path / "legs", ("first", 10, "pass"))
    status, text = _run_gate(_context(tmp_path, built_under="3.0.9", release="3.1.0"), legs)
    assert status != 0, text
    assert "rebuild" in text
    assert "leg first:" not in text


def test_gate_prints_its_facts_and_leg_times(tmp_path):
    """T8 (B2): the four facts, the copy's check against upstream, and both environments' interpreter, numpy and
    OpenBLAS, in order; a wall time on each leg's line; an unreadable upstream tip is printed as such and the legs
    still run. The made-up tree has no copy, so the library's commit is the lock's and the check says so. This
    environment's OpenBLAS is expected to be the one pixi.lock names, not what the function under test says."""
    import platform

    import numpy

    url, tip = _upstream(tmp_path)
    legs = _legs(tmp_path / "legs", ("first", 10, "pass"), ("second", 20, "fail"))
    status, text = _run_gate(_context(tmp_path, upstream=url, release="3.1.0", python="3.11.7", numpy="1.26.9"),
                             legs)
    lines = text.splitlines()
    labels = [line.split(":")[0].strip() for line in lines[:8]]
    assert labels == ["facts", "facility release", "expected numbers built under", "library commit (pixi.lock)",
                      "upstream exp", "copy against upstream", "this environment", "facility environment"], text
    assert lines[1].endswith("3.1.0") and lines[2].endswith("3.1.0")
    assert lines[3].endswith("a" * 40) and lines[4].endswith(tip)
    assert "no copy" in lines[5], text
    with open(os.path.join(REPO, "pixi.lock"), encoding="utf-8") as handle:
        locked = re.findall(r"/libopenblas-(\d+(?:\.\d+)+)-", handle.read())
    assert len(set(locked)) == 1, locked
    assert lines[6].endswith("python %s, numpy %s, openblas %s" % (platform.python_version(), numpy.__version__,
                                                                    locked[0]))
    assert lines[7].endswith("python 3.11.7, numpy 1.26.9, openblas 0.3.99")
    for name in ("first", "second"):
        assert re.search(r"\(\d+\.\d s\)", _leg_line(text, name)), text
    other = tmp_path / "other"
    status, text = _run_gate(_context(other, upstream=str(tmp_path / "no-such-upstream")),
                             _legs(other / "legs", ("first", 10, "pass")))
    assert "upstream exp: unreadable" in text
    assert _leg_line(text, "first").startswith("leg first: PASS") and status == 0, text


def test_host_error_is_not_a_verdict(tmp_path):
    """T14 (B10): a leg's host error is printed as such, and the gate exits non-zero without a verdict on the
    subject; an error is the host's by its number, or, with no number, by a probe of the directory."""
    import errno

    legs = _legs(tmp_path / "legs", ("first", 10, "pass"), ("second", 20, "host"))
    status, text = _run_gate(_context(tmp_path), legs)
    assert status != 0
    line = _leg_line(text, "second")
    assert line.startswith("leg second: HOST ERROR") and "/made/up/mount/directory" in line and "FAIL" not in line
    assert "no verdict" in text.splitlines()[-1]
    from gate import rows

    def described(number):
        return rows.describe(OSError(number, "made up") if number is not None else OSError("made up"))

    assert rows.classify(described(errno.EIO), "answers") == "host"
    assert rows.classify(described(errno.ENOENT), "absent") == "failed"
    assert rows.classify(described(None), rows.probe(str(tmp_path))) == "failed"           # the directory answers
    assert rows.classify(described(None), rows.probe(str(tmp_path / "absent"))) == "host"  # it does not


def test_gate_fails_if_it_changed_the_tree(tmp_path):
    """T15 (B10): a run that changes the working tree fails, whatever its legs said."""
    legs = _legs(tmp_path / "legs", ("first", 10, "write"))
    status, text = _run_gate(_context(tmp_path), legs)
    assert status != 0, text
    assert "working tree" in text.splitlines()[-2] + text.splitlines()[-1]


def test_gate_runs_the_legs_it_finds(tmp_path):
    """T21 (B2): this work item's three legs are found in their order; a leg file added to a copy of gate/legs/
    runs with no other file changed; a leg file that does not load fails the gate."""
    from gate import runner

    legs_dir = os.path.join(REPO, "gate", "legs")
    found = [leg.NAME for leg in runner.discover(legs_dir)]
    assert found[:2] == ["suite", "ground-truth"] and found[-1] == "reference-leak", found
    assert set(found) == {"suite", "ground-truth", "reference-leak"}, found
    copy = tmp_path / "legs"
    shutil.copytree(legs_dir, copy)
    for name in os.listdir(copy):
        if name.endswith(".py") and not name.startswith("_"):
            (copy / name).write_text((copy / name).read_text().replace("def run(", "def _original_run(") +
                                     "\n\ndef run(ctx):\n    from gate.runner import LegResult\n"
                                     "    return LegResult(True, 'stood in for')\n")
    (copy / "made_up.py").write_text(LEG_TEMPLATE.format(name="made-up", order=25, action="pass"))
    status, text = _run_gate(_context(tmp_path), copy)
    assert _leg_line(text, "made-up").startswith("leg made-up: PASS") and status == 0, text
    (copy / "broken.py").write_text("NAME = 'broken'\nORDER = 5\nthis is not python\n")
    status, text = _run_gate(_context(tmp_path / "y"), copy)
    assert status != 0, text
    assert any(line.startswith("leg broken.py: FAIL") for line in text.splitlines()), text


# ------------------------------------------------------------------------------------------------ ground truth
MADE_UP_ROWS = ("# a comment line\n", "1.000000000000e-02\t2.345678912345e-01\t1.0e-03\t4.0e-04\n", "\n",
                "1.100000000000e-02\t3.456789123456e-01\t2.0e-03\t4.4e-04\n")


def _rule_hashes(path):
    """The reference's rule, written here independently of the gate: comment and blank lines left out, every value
    written as %.9e; (full-precision hash, nine-digit hash, rows), each hash the first 16 hex digits of a SHA-1."""
    import hashlib

    full, nine, rows = hashlib.sha1(), hashlib.sha1(), 0
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            full.update(line.encode())
            nine.update((" ".join("%.9e" % float(value) for value in line.split()) + "\n").encode())
            rows += 1
    return full.hexdigest()[:16], nine.hexdigest()[:16], rows


def _made_up(path, second_value="2.345678912345e-01"):
    rows = list(MADE_UP_ROWS)
    rows[1] = rows[1].replace("2.345678912345e-01", second_value)
    path.write_text("".join(rows))
    return str(path)


def test_nine_digit_comparison(tmp_path):
    """T4 (B3): identical passes; a change past the ninth decimal of the mantissa passes as equal to nine digits (the
    reference's rule writes each value as %.9e); a change at the ninth decimal or before fails and names the row and
    the file; a missing file fails; a self-check against a disagreeing second hash function fails."""
    from gate import truth

    original = _made_up(tmp_path / "original.dat")
    full, nine, _rows = _rule_hashes(original)
    expected = {"data_sha1": full, "data_sha1_9digits": nine}
    assert truth.data_hashes(original) == _rule_hashes(original)

    def outcome(value):
        path = _made_up(tmp_path / ("v%s.dat" % value), value)
        return truth.compare_row(7, [("combined", original, expected), ("angle 2", path, expected)])

    assert outcome("2.345678912345e-01") == ("identical", None)
    assert outcome("2.345678912346e-01")[0] == "equal to nine digits"    # twelfth decimal of the mantissa
    assert outcome("2.345678912445e-01")[0] == "equal to nine digits"    # tenth decimal
    status, message = outcome("2.345678913345e-01")                     # ninth decimal
    assert status == "mismatch" and "manifest row 7" in message and "angle 2" in message
    assert outcome("2.345678812345e-01")[0] == "mismatch"                # seventh decimal
    status, message = truth.compare_row(7, [("angle 3", str(tmp_path / "absent.dat"), expected)])
    assert status == "mismatch" and "manifest row 7" in message and "angle 3" in message
    assert truth.self_check(_rule_hashes) is None
    assert truth.self_check(lambda path: ("0" * 16, "0" * 16, 1)) is not None


def _made_up_reference(tmp_path):
    reference = tmp_path / "reference"
    (reference / "reference").mkdir(parents=True)
    (reference / "reference" / "manifest.tsv").write_text("ipts\tsequence\trecipe\n")
    return str(reference)


def test_leg_that_cannot_run_is_a_failure(tmp_path):
    """T6 (B2): a missing reference directory, a missing cache and a missing mount each give a failure of the
    ground-truth leg that names what is missing; the word for a pass never appears on that leg's line."""
    from gate import runner

    leg = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "ground-truth"][0]
    mount = tmp_path / "mount"
    (mount / "REF_L").mkdir(parents=True)
    cache = tmp_path / "cache"
    (cache / "direct-beam").mkdir(parents=True)
    cases = [
        (dict(reference=None, cache=str(cache), data_root=str(mount)), "QUICKNXS_LIQREF_REFERENCE"),
        (dict(reference=str(tmp_path / "absent"), cache=str(cache), data_root=str(mount)), "reference"),
        (dict(reference=_made_up_reference(tmp_path), cache=None, data_root=str(mount)), "QUICKNXS_LIQREF_CACHE"),
        (dict(reference=_made_up_reference(tmp_path / "b"), cache=str(tmp_path / "absent"), data_root=str(mount)),
         "cache"),
        (dict(reference=_made_up_reference(tmp_path / "c"), cache=str(cache), data_root=str(tmp_path / "absent")),
         "mount"),
    ]
    for fields, named in cases:
        status, _seconds, text = runner.run_leg(leg, runner.Context(**fields))
        assert status == runner.FAIL, (fields, text)
        assert named in text and "PASS" not in text, (fields, text)


# ------------------------------------------------------------------------------------------------ the reference leak
# Every token here is made up, and was checked not to occur in the campaign's reference.
LEAK_EXPERIMENT, LEAK_BASE_EXPERIMENT = "97531", "97533"
LEAK_RUNS, LEAK_BEAM_RUN = ("864201", "864202"), "864190"
LEAK_RECIPE_BEAM_RUN = "864191"  # in the made-up recipe only, in the shape the exported recipes have (one string)
LEAK_BEAM, LEAK_ANGLE_BEAM = "DB_made_up_7in_A1.txt", "A2_DB.txt"
LEAK_SHA1 = "ae2d6b1cccc2f27c58315e81d9efebfa13c005b9"
LEAK_DATA, LEAK_NINE = "2ba181f84d6ebbc5", "1dea63ed63cabd36"
LEAK_CASES = {  # class -> a line that holds one token of that class in its context, and nothing else of the reference
    "experiment": "experiment = 'IPTS-%s'" % LEAK_EXPERIMENT,
    "run (raw file name)": "path = 'REF_L_%s.nxs.h5'" % LEAK_RUNS[0],
    "run (list of runs)": "values = [%s, 70707]" % LEAK_RUNS[1],
    "run (run setting)": "run_number = %s" % LEAK_RECIPE_BEAM_RUN,
    "direct-beam file name": "beam = '%s'" % LEAK_BEAM,
    "hash (40 hex digits)": "digest = '%s'" % LEAK_SHA1,
    "hash (16 hex digits)": "digest = '%s'" % LEAK_NINE,
    "hash (12 hex digits)": "digest = '%s'" % LEAK_SHA1[:12],
}


def _leak_reference(tmp_path):
    """A made-up reference with the three files the rule reads: the manifest, one recipe, the list of test runs."""
    import json

    reference = tmp_path / "leak-reference"
    recipes = reference / "reference" / "recipes" / ("IPTS-" + LEAK_EXPERIMENT)
    recipes.mkdir(parents=True)
    recipe = {"ipts": "IPTS-" + LEAK_EXPERIMENT, "sequence": LEAK_RUNS[0], "runs": [int(run) for run in LEAK_RUNS],
              "direct_beam": [{"name": LEAK_BEAM, "sha1": LEAK_SHA1, "db_runs": "[%s %s 0 7]" % (
                                  LEAK_BEAM_RUN, LEAK_RECIPE_BEAM_RUN)},
                              {"name": LEAK_ANGLE_BEAM, "sha1": LEAK_SHA1, "db_runs": [int(LEAK_BEAM_RUN)]}],
              "expected": {"combined": {"data_sha1": LEAK_DATA, "data_sha1_9digits": LEAK_NINE},
                           "per_angle": [{"position": 1, "run": int(LEAK_RUNS[0]), "data_sha1": LEAK_DATA,
                                          "data_sha1_9digits": LEAK_NINE}]}}
    (recipes / ("REFL_%s.json" % LEAK_RUNS[0])).write_text(json.dumps(recipe))
    (reference / "reference" / "manifest.tsv").write_text(
        "ipts\tsequence\truns\tdirect_beam\tdirect_beam_sha1\tdata_sha1\tdata_sha1_9digits\trecipe\n"
        "IPTS-%s\t%s\t%s\t%s,%s\t%s,%s\t%s\t%s\trecipes/IPTS-%s/REFL_%s.json\n" % (
            LEAK_EXPERIMENT, LEAK_RUNS[0], ",".join(LEAK_RUNS), LEAK_BEAM, LEAK_ANGLE_BEAM, LEAK_SHA1[:12],
            LEAK_SHA1[:12], LEAK_DATA, LEAK_NINE, LEAK_EXPERIMENT, LEAK_RUNS[0]))
    (reference / "reference" / "test-runs.tsv").write_text(
        "purpose\tinstrument\texperiment\truns\tdirect_beam_experiment\tdirect_beam_runs\n"
        "made-up\tREF_L\tIPTS-%s\t%s\tIPTS-%s\t%s\n" % (LEAK_EXPERIMENT, ",".join(LEAK_RUNS), LEAK_BASE_EXPERIMENT,
                                                       LEAK_BEAM_RUN))
    return str(reference)


def _leak_repo(tmp_path, added_lines, message="made up"):
    """A scratch repository: a base branch whose tree already names one experiment of the reference, and a work
    branch that adds a file with ``added_lines`` in a commit with ``message``."""
    repo = tmp_path / "leak-repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "base")
    (repo / "old.py").write_text("maintainer = 'IPTS-%s'\n" % LEAK_BASE_EXPERIMENT)
    _git(repo, "add", "old.py")
    _git(repo, "commit", "-q", "-m", "the base")
    _git(repo, "checkout", "-q", "-b", "work")
    (repo / "new.py").write_text("\n".join(["# made up"] + list(added_lines)) + "\n")
    _git(repo, "add", "new.py")
    _git(repo, "commit", "-q", "-m", message)
    return str(repo)


def _scan(tmp_path, added_lines, message="made up"):
    from gate import leak

    tokens = leak.Tokens.from_reference(_leak_reference(tmp_path))
    return leak.scan(_leak_repo(tmp_path, added_lines, message), "base", tokens)


def test_leak_rule_finds_each_class(tmp_path, isolated_git):
    """T9 (B9; v4 item 3): one made-up case per class -- an experiment, a run as a raw file name, in a list and as a
    setting, a direct-beam file name, a hash at each recorded length -- is found in a file, and in a commit message
    whose token stands on a line after a line that holds a control character (U+0001)."""
    for number, (kind, line) in enumerate(sorted(LEAK_CASES.items())):
        case = tmp_path / ("case-%d" % number)
        case.mkdir()
        findings = _scan(case, [line], message="made up\n\n\x01\n" + line)
        assert any(finding.place.endswith("new.py:2") and finding.kind == kind for finding in findings), \
            (kind, findings)
        assert any(" message line " in finding.place and finding.kind == kind for finding in findings), \
            (kind, findings)


def test_leak_rule_exceptions(tmp_path, isolated_git):
    """T10 (B9): a five-digit number that is no run of the reference, a run of the reference standing alone, an
    angle-only direct-beam name, an experiment the base already names, and a number of fewer than four digits in a
    run's place (QuickNXS names an export by run 0) even where the reference holds it: none fails."""
    lines = ["timeout = 86420", "count = %s" % LEAK_RUNS[0], "beam = '%s'" % LEAK_ANGLE_BEAM,
             "experiment = 'IPTS-%s'" % LEAK_BASE_EXPERIMENT, "sizes = [86420, 70707]",
             "name = 'REF_M_0_Specular_all.dat'", "name = 'REF_M_7_Specular_all.dat'", "runs = [7]"]
    assert _scan(tmp_path, lines, message="\n".join(lines)) == []


def test_leak_report_gives_place_and_class_not_value(tmp_path, isolated_git):
    """T11 (B9): the report names the file and line, or the commit, and the class; never the token."""
    from gate import leak

    findings = _scan(tmp_path, [LEAK_CASES["run (raw file name)"], LEAK_CASES["hash (40 hex digits)"]],
                     message="made up IPTS-%s" % LEAK_EXPERIMENT)
    report = leak.report(findings)
    assert "new.py:2: run (raw file name)" in report and "new.py:3: hash (40 hex digits)" in report, report
    assert "experiment" in report and "commit " in report, report
    for token in (LEAK_RUNS[0], LEAK_SHA1, LEAK_SHA1[:12], LEAK_EXPERIMENT):
        assert token not in report, report


def test_leak_leg_cannot_run_without_the_reference(tmp_path):
    """The reference-leak leg fails, naming what is missing, without the reference (B2 for this leg)."""
    from gate import runner

    leg = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "reference-leak"][0]
    for reference in (None, str(tmp_path / "absent")):
        status, _seconds, text = runner.run_leg(leg, runner.Context(reference=reference))
        assert status == runner.FAIL and "reference" in text and "PASS" not in text, text


# ------------------------------------------------------------------------------------------------ the MAGREF baseline
def _record(directory, version, date, kind="Specular", value="1.000000e-01", extra=None):
    case = directory / "made-up-case"
    case.mkdir(parents=True)
    (case / "OUTCOME.txt").write_text("exported 1 files\nREF_M_0_Specular_all.dat\n")
    (case / "REF_M_0_Specular_all.dat").write_text(
        "# Datafile created by QuickNXS %s\n# Date: %s\n# Type: %s\n# Input file indices: 0\n"
        "1.000000e-02\t%s\t1.000000e-03\n" % (version, date, kind, value))
    if extra:
        (case / extra).write_text("made up\n")
    (directory / "record.json").write_text('{"when_utc": "%s"}' % date)
    return str(directory)


def test_baseline_comparison(tmp_path):
    """T12 (B5): two records that differ only in the version and date header lines compare equal; any other
    differing line, a header line included, is listed with its file and line; a file in one record only is
    listed."""
    from gate import magref_baseline

    one = _record(tmp_path / "one", "1.3.0.dev1", "2026-12-05 10:00:00")
    two = _record(tmp_path / "two", "1.3.0.dev9", "2026-12-06 11:11:11")
    assert magref_baseline.compare(one, two) == []
    three = _record(tmp_path / "three", "1.3.0.dev1", "2026-12-05 10:00:00", kind="OffSpec", value="2.000000e-01",
                    extra="only-here.dat")
    differences = magref_baseline.compare(one, three)
    assert "made-up-case/REF_M_0_Specular_all.dat: line 3 of A differs from line 3 of B" in differences
    assert "made-up-case/REF_M_0_Specular_all.dat: line 5 of A differs from line 5 of B" in differences
    assert any(line.startswith("made-up-case/only-here.dat: only in ") for line in differences), differences
    assert len(differences) == 3, differences


# ------------------------------------------------------------------------------------------------ the set-up check
VERIFY_SCRIPT = '''import sys
print("IPTS-%s 864201  identical")
print("verify --quick: 1 identical")
print("library: the expected numbers were built under release 3.1.0; the reference was made with 3.1.0")
sys.exit(%d)
'''


def _setup_fixture(tmp_path, verify_exit=0):
    """A made-up reference with one manifest row and a script standing in for the reference's own, and a cache
    with a build record and that row's expected files."""
    import json

    reference = tmp_path / "reference"
    recipe_dir = reference / "reference" / "recipes" / ("IPTS-" + LEAK_EXPERIMENT)
    recipe_dir.mkdir(parents=True)
    recipe = {"ipts": "IPTS-" + LEAK_EXPERIMENT, "sequence": LEAK_RUNS[0],
              "expected": {"per_angle": [{"position": 1, "run": int(LEAK_RUNS[0])}]}}
    (recipe_dir / ("REFL_%s.json" % LEAK_RUNS[0])).write_text(json.dumps(recipe))
    (reference / "reference" / "manifest.tsv").write_text(
        "ipts\tsequence\trecipe\nIPTS-%s\t%s\trecipes/IPTS-%s/REFL_%s.json\n" % (
            LEAK_EXPERIMENT, LEAK_RUNS[0], LEAK_EXPERIMENT, LEAK_RUNS[0]))
    (reference / "scripts").mkdir()
    (reference / "scripts" / "ground_truth_reference.py").write_text(VERIFY_SCRIPT % (LEAK_EXPERIMENT, verify_exit))
    cache = tmp_path / "cache"
    expected = cache / "expected" / ("IPTS-" + LEAK_EXPERIMENT) / LEAK_RUNS[0]
    expected.mkdir(parents=True)
    (expected / ("REFL_%s_combined_reference.dat" % LEAK_RUNS[0])).write_text("1 2 3 4\n")
    (expected / ("REFL_%s_1_%s_reference.dat" % (LEAK_RUNS[0], LEAK_RUNS[0]))).write_text("1 2 3 4\n")
    (cache / "BUILD.json").write_text('{"library": "3.1.0"}')
    return str(reference), str(cache), expected


def test_reference_setup_check(tmp_path):
    """T13 (B6): a made-up reference and cache pass and the tally and release are printed; each missing piece is
    named; no experiment and no run is printed."""
    from gate import reference_setup

    reference, cache, expected = _setup_fixture(tmp_path)
    ok, lines = reference_setup.check(reference, cache)
    text = "\n".join(lines)
    assert ok, text
    assert "verify --quick: 1 identical" in text and "built under release 3.1.0" in text, text
    assert LEAK_EXPERIMENT not in text and LEAK_RUNS[0] not in text, text

    def missing(reference_dir, cache_dir, named):
        ok, lines = reference_setup.check(reference_dir, cache_dir)
        text = "\n".join(lines)
        assert not ok and named in text, (named, text)
        assert LEAK_EXPERIMENT not in text and LEAK_RUNS[0] not in text, text

    missing(None, cache, "QUICKNXS_LIQREF_REFERENCE")
    missing(str(tmp_path / "absent"), cache, "manifest.tsv")
    missing(reference, None, "QUICKNXS_LIQREF_CACHE")
    os.remove(os.path.join(cache, "BUILD.json"))
    missing(reference, cache, "BUILD.json")
    (tmp_path / "cache" / "BUILD.json").write_text('{"library": "3.1.0"}')
    os.remove(str(expected / ("REFL_%s_1_%s_reference.dat" % (LEAK_RUNS[0], LEAK_RUNS[0]))))
    missing(reference, cache, "manifest row 1")
    other = tmp_path / "other"
    other.mkdir()
    reference, cache, _expected = _setup_fixture(other, verify_exit=1)
    missing(reference, cache, "verify")
    os.remove(os.path.join(reference, "reference", "recipes", "IPTS-" + LEAK_EXPERIMENT, "REFL_%s.json" % LEAK_RUNS[0]))
    missing(reference, cache, "manifest row 1")


@pytest.mark.timeout(60)
def test_ground_truth_rows_run_under_the_reference_build_conditions(monkeypatch):
    """B3: the rows are reduced in worker processes started for the leg, never in the gate's own process, and a worker
    reduces more than one row; under the reference build's run conditions -- the non-interactive plotting backend and
    one thread for each numerical library -- over a seat's own values (here OPENBLAS_NUM_THREADS=8, MKL unset); the
    gate's own environment is left as it was."""
    from gate import rows

    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "8")
    monkeypatch.delenv("MKL_NUM_THREADS", raising=False)
    with rows.run_conditions():
        for name, value in rows.RUN_CONDITIONS.items():
            assert os.environ[name] == value
        seen = [result[1] for result in rows.map_bounded(rows.worker_conditions, [None] * 3, 1, 30)]
    assert all(one["conditions"] == rows.RUN_CONDITIONS for one in seen), seen
    assert len({one["pid"] for one in seen}) == 1 and seen[0]["pid"] != os.getpid(), seen
    assert os.environ["OPENBLAS_NUM_THREADS"] == "8" and "MKL_NUM_THREADS" not in os.environ


# ------------------------------------------------------------------------------------------------ the copy
def _blob_id(path):
    """The git blob id of a file's bytes, computed here independently of the subject's code."""
    import hashlib

    with open(path, "rb") as handle:
        data = handle.read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_copied_files_equal_their_source():
    """T22 (B1, copy form): every copied file has the git blob id recorded for it at the commit the constant names;
    no file is in the copy that has no recorded id, and none is missing."""
    from quicknxs import liqref_engine

    present = sorted(name for name in os.listdir(liqref_engine.COPY)
                     if name != "__pycache__" and not name.endswith((".pyc", ".pyo")))
    assert present == sorted(liqref_engine.FILES), (present, sorted(liqref_engine.FILES))
    for name, (_upstream_path, blob) in sorted(liqref_engine.FILES.items()):
        assert _blob_id(os.path.join(liqref_engine.COPY, name)) == blob, name


def test_the_copy_is_what_lr_reduction_means(tmp_path):
    """T23 (B1, copy form): in a fresh interpreter, after `quicknxs.liqref_engine` is imported, `lr_reduction` is the
    copy; with a made-up `lr_reduction` from another place already loaded, the import raises and names both places."""
    from quicknxs import liqref_engine

    code = "import quicknxs.liqref_engine, lr_reduction, lr_reduction.nr_tools; print(lr_reduction.__file__); " \
           "print(lr_reduction.nr_tools.__file__)"
    result = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr[-1000:]
    first, second = result.stdout.split()
    assert os.path.dirname(first) == liqref_engine.COPY and os.path.dirname(second) == liqref_engine.COPY
    other = tmp_path / "elsewhere" / "lr_reduction"
    other.mkdir(parents=True)
    (other / "__init__.py").write_text("# made up\n")
    code = "import sys; sys.path.insert(0, %r); import lr_reduction; import quicknxs.liqref_engine" % str(other.parent)
    result = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True, text=True, timeout=60)
    assert result.returncode != 0
    assert "ImportError" in result.stderr and str(other) in result.stderr and liqref_engine.COPY in result.stderr, \
        result.stderr[-1000:]


def _made_up_copy(tmp_path):
    """A made-up upstream holding src/lr_reduction/ and LICENSE at one commit, and the FILES table of a copy of it."""
    upstream = tmp_path / "made-up-upstream"
    (upstream / "src" / "lr_reduction").mkdir(parents=True)
    (upstream / "src" / "lr_reduction" / "nr_tools.py").write_text("# made up\n")
    (upstream / "LICENSE").write_text("made up\n")
    _git(upstream, "init", "-q")
    _git(upstream, "config", "uploadpack.allowAnySHA1InWant", "true")
    _git(upstream, "add", "-A")
    _git(upstream, "commit", "-q", "-m", "made up")
    commit = _git(upstream, "rev-parse", "HEAD").strip()
    module = upstream / "src" / "lr_reduction" / "nr_tools.py"
    files = {"nr_tools.py": ("src/lr_reduction/nr_tools.py", _blob_id(module)),
             "LICENSE": ("LICENSE", _blob_id(upstream / "LICENSE"))}
    return "file://" + str(upstream), commit, files


def test_gate_holds_the_copy_to_upstream(tmp_path):
    """B1 (copy form): the gate's facts hold the recorded blob ids to upstream at the recorded commit; a recorded id
    upstream does not have is a problem; an upstream that cannot be read is said, and is no problem."""
    from gate import runner

    url, commit, files = _made_up_copy(tmp_path)
    value, problem = runner.copy_against_upstream(url, commit, files)
    assert problem is None and value.startswith("2 files equal at %s" % commit[:12]), (value, problem)
    changed = dict(files, LICENSE=("LICENSE", "0" * 40))
    value, problem = runner.copy_against_upstream(url, commit, changed)
    assert problem is not None and "LICENSE" in problem, (value, problem)
    value, problem = runner.copy_against_upstream("file://" + str(tmp_path / "absent"), commit, files)
    assert problem is None and value.startswith("unreadable"), (value, problem)


def test_gate_reads_the_library_commit_from_the_copy(tmp_path):
    """B2 (copy form): where the tree holds the copy, the library's commit is the copy's constant, read from its
    source without importing it, and the copy's check uses the copy's own upstream and FILES."""
    from gate import runner

    url, commit, files = _made_up_copy(tmp_path)
    ctx = _context(tmp_path / "gate")
    module = os.path.join(ctx.repo, "quicknxs", "liqref_engine", "__init__.py")
    os.makedirs(os.path.dirname(module))
    with open(module, "w") as handle:
        handle.write("raise RuntimeError('made up: never imported')\nUPSTREAM = %r\nCOMMIT = %r\nFILES = %r\n"
                     % (url, commit, files))
    known = {label: value for label, value, _problem in runner.facts(ctx)}
    assert known["library commit (quicknxs/liqref_engine)"] == commit, known
    assert known["copy against upstream"].startswith("2 files equal"), known


# ------------------------------------------------------------------------------------------------ the rows machinery
ROWS_MODULE = '''"""Made-up row reductions for tests/gate_test.py; each reads what to do from its made-up recipe."""
import json
import os
import time


def _spec(row):
    with open(row.recipe) as handle:
        return json.load(handle)


def _system_error(spec):
    if spec.get("filename"):
        return OSError(spec["errno"], spec["message"], spec["filename"])
    if spec["errno"] is None:
        return OSError(spec["message"])
    return OSError(spec["errno"], spec["message"])


def raising(row):
    """Raise as the spec says: "os" a system error itself; "context" a RuntimeError raised while a system error is
    handled (what the copied library's event read does); "cause" a RuntimeError raised from a system error; "plain" a
    RuntimeError with nothing behind it; "value" a ValueError with nothing behind it."""
    spec = _spec(row).get("raise")
    if not spec:
        return "identical", None
    if spec["kind"] == "value":
        raise ValueError(spec["message"])
    if spec["kind"] == "plain":
        raise RuntimeError(spec["message"])
    if spec["kind"] == "os":
        raise _system_error(spec)
    if spec["kind"] == "cause":
        raise RuntimeError("made up: wrapped") from _system_error(spec)
    try:
        raise _system_error(spec)
    except Exception as error:
        raise RuntimeError("Failed to compute binary data for run: %s" % error)


def windowed(row):
    """The mount in time, as the spec's "window" says, with the file "marker" standing for a mount that does not answer:
    "during" -- answering when handed out, silent while the row reads, answering again before its result;
    "after" -- answering when handed out, silent from the read on. Then raise with no number, or sleep an hour."""
    spec = _spec(row)
    time.sleep(0.5)
    with open(spec["marker"], "w") as handle:
        handle.write("silent")
    time.sleep(0.5)
    if spec["window"] == "during":
        os.remove(spec["marker"])
    if spec.get("sleep"):
        time.sleep(3600)
    raise OSError("made up: no number")


def sleeping(row):
    """Sleep an hour if the spec says "sleep"; sleep "seconds" and then write the file "marker" if it says so."""
    spec = _spec(row)
    if spec.get("sleep"):
        time.sleep(3600)
    if spec.get("seconds"):
        time.sleep(spec["seconds"])
    if spec.get("marker"):
        with open(spec["marker"], "w") as handle:
            handle.write("ended")
    if spec.get("raise"):
        return raising(row)
    return "identical", None


def recording(row):
    spec = _spec(row)
    names = ("MPLBACKEND", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
    with open(os.path.join(spec["log"], "row-%d.json" % row.number), "w") as handle:
        json.dump({"pid": os.getpid(), "scratch": row.scratch, "scratch_exists": os.path.isdir(row.scratch),
                   "conditions": {name: os.environ.get(name) for name in names}}, handle)
    return spec.get("outcome", "identical"), spec.get("detail")
'''


@pytest.fixture(scope="session")
def made_up_rows(tmp_path_factory):
    """The module of made-up row reductions, importable by the spawned workers (its directory is on the path they
    inherit)."""
    import importlib

    directory = tmp_path_factory.mktemp("made-up-rows")
    (directory / "gate_made_up_rows.py").write_text(ROWS_MODULE)
    sys.path.insert(0, str(directory))
    return importlib.import_module("gate_made_up_rows")


def _rows_context(tmp_path, specs, row_bound=None, **fields):
    """A gate context whose made-up reference has one manifest row per spec (each recipe made up, with the spec's
    keys), a cache with a direct-beam directory, and a mount with one experiment's nexus directory."""
    import json

    ctx = _context(tmp_path / "gate", **fields)
    ctx.row_bound = row_bound
    reference = tmp_path / "rows-reference"
    recipes = reference / "reference" / "recipes"
    recipes.mkdir(parents=True)
    lines = ["ipts\tsequence\trecipe"]
    for number, spec in enumerate(specs, 1):
        recipe = dict({"ipts": "IPTS-" + LEAK_EXPERIMENT}, **spec)
        (recipes / ("row-%d.json" % number)).write_text(json.dumps(recipe))
        lines.append("%s\t%d\trecipes/row-%d.json" % (recipe["ipts"], number, number))
    (reference / "reference" / "manifest.tsv").write_text("\n".join(lines) + "\n")
    os.makedirs(os.path.join(ctx.cache, "direct-beam"))
    mount = tmp_path / "rows-mount"
    (mount / "REF_L" / ("IPTS-" + LEAK_EXPERIMENT) / "nexus").mkdir(parents=True)
    ctx.reference, ctx.data_root = str(reference), str(mount)
    return ctx


def _no_token(text):
    return not any(token in text for token in (LEAK_EXPERIMENT, LEAK_BASE_EXPERIMENT) + LEAK_RUNS)


HOST_NUMBER, OTHER_NUMBER = 5, 13  # EIO, one of the host's; EACCES, not


def _raised(raiser, number, filename):
    """A real exception of the given raiser, number and file name, as a row raises it."""
    def system():
        if filename:
            return OSError(number, "made up", "/made/up/mount/run.nxs.h5")
        return OSError(number, "made up") if number is not None else OSError("made up")
    try:
        if raiser == "plain":
            raise RuntimeError("made up")
        if raiser == "os":
            raise system()
        if raiser == "cause":
            raise RuntimeError("made up") from system()
        try:
            raise system()
        except OSError as error:
            raise RuntimeError("made up: %s" % error)
    except BaseException as error:  # noqa: BLE001
        return error


@pytest.mark.timeout(150)
def test_host_error_whatever_the_error_carries(tmp_path, made_up_rows):
    """T24 (B10; v2 item 1, A; v3 items 1, 4b): the classification of every value -- the raiser (a system error
    itself; an error raised while a system error is handled, as the copied library's event read does; an error raised
    from a system error; an error with nothing behind it), the number (one of the host's, another, none), the file
    name (on the error, not on it) and the probe's four states where it is asked: a host's number anywhere in the
    chain is the host's, another number the row's, no number follows the probe. One case of each raiser is raised
    inside the leg's workers; a host error makes the gate exit non-zero with no verdict, and its text names the mount
    and the manifest rows and holds no experiment, run or directory of an experiment."""
    from gate import rows, runner

    for raiser in ("os", "context", "cause", "plain"):
        for number in ((HOST_NUMBER, OTHER_NUMBER, None) if raiser != "plain" else (None,)):
            for filename in ((True, False) if raiser != "plain" else (False,)):
                described = rows.describe(_raised(raiser, number, filename))
                for state in ("answers", "error", "silent", "absent"):
                    expected = ("host" if number == HOST_NUMBER else "failed" if number == OTHER_NUMBER else
                                "failed" if state == "answers" else "host")
                    assert rows.classify(described, state) == expected, (raiser, number, filename, state)
    run_file = "/made/up/REF_L/IPTS-%s/nexus/REF_L_%s.nxs.h5" % (LEAK_EXPERIMENT, LEAK_RUNS[0])
    specs = [{"raise": {"kind": "os", "errno": HOST_NUMBER, "message": "read failed", "filename": run_file}},
             {"raise": {"kind": "context", "errno": HOST_NUMBER, "message": "Unable to read %s" % run_file}},
             {"raise": {"kind": "cause", "errno": HOST_NUMBER, "message": "read failed", "filename": run_file}},
             {"raise": {"kind": "context", "errno": None, "message": "file read failed: %s" % run_file}},
             {"ipts": "IPTS-" + LEAK_BASE_EXPERIMENT,
              "raise": {"kind": "plain", "message": "file read failed: %s" % run_file}}]
    ctx = _rows_context(tmp_path, specs, row_bound=30)
    mount, outcomes = rows.run(ctx, made_up_rows.raising)
    # row 3 is raised from a system error that carries a host's number and its directory answers: host only if the
    # chain arrives from the worker (v4 item 5)
    assert [outcome for _number, outcome, _detail in outcomes] == ["host", "host", "host", "failed", "host"], outcomes
    assert all(_no_token(detail or "") for _number, _outcome, detail in outcomes), outcomes
    with pytest.raises(runner.HostError) as raised:
        rows.result(mount, outcomes)
    text = str(raised.value)
    assert mount in text and "manifest row 1" in text and "manifest row 5" in text and _no_token(text), text
    legs = tmp_path / "legs"
    legs.mkdir()
    (legs / "made_up_rows_leg.py").write_text(
        "NAME = 'made-up-rows'\nORDER = 10\n\n\ndef run(ctx):\n    import gate_made_up_rows\n"
        "    from gate import rows\n    return rows.leg(ctx, gate_made_up_rows.raising)\n")
    status, text = _run_gate(ctx, legs)
    assert status == runner.EXIT_HOST and "no verdict" in text.splitlines()[-1], text
    line = _leg_line(text, "made-up-rows")
    assert line.startswith("leg made-up-rows: HOST ERROR") and mount in line and _no_token(line), line


def test_absent_mount_and_erroring_mount_differ(tmp_path, monkeypatch):
    """T25 (B10; v2 item 1; v3 items 4a, 4b): through the real probe, an absent mount is a leg that cannot run and a
    directory that raises when it is read, made for real (no permissions), is a host error; a mount that does not
    answer is a host error; one that answers passes."""
    from gate import rows, runner

    ctx = _rows_context(tmp_path, [{}])
    assert rows.preconditions(ctx)[2] == os.path.join(ctx.data_root, "REF_L")
    ctx.data_root = str(tmp_path / "absent")
    with pytest.raises(runner.CannotRun):
        rows.preconditions(ctx)
    ctx = _rows_context(tmp_path / "again", [{}])
    mount = os.path.join(ctx.data_root, "REF_L")
    os.chmod(mount, 0)
    try:
        if os.access(mount, os.R_OK):
            pytest.skip("this account reads a directory without permissions (root): the real probe cannot fail here")
        assert rows.probe(mount) == "error"
        with pytest.raises(runner.HostError):
            rows.preconditions(ctx)
    finally:
        os.chmod(mount, 0o755)
    monkeypatch.setattr(rows, "probe", lambda path, bound=None: "silent")
    with pytest.raises(runner.HostError):
        rows.preconditions(ctx)


@pytest.mark.timeout(60)
def test_row_failure_text_holds_no_experiment_or_run(tmp_path, made_up_rows):
    """T32 (B3, item 7c): a row whose reduction raises with an experiment, a run and a sequence in its message is
    reported without them."""
    from gate import rows

    message = "could not read /SNS/REF_L/IPTS-%s/nexus/REF_L_%s.nxs.h5 (sequence %s)" % (
        LEAK_EXPERIMENT, LEAK_RUNS[0], LEAK_RUNS[1])
    ctx = _rows_context(tmp_path, [{"raise": {"kind": "value", "message": message}}])
    _mount, outcomes = rows.run(ctx, made_up_rows.raising, bound=30)
    (number, outcome, detail), = outcomes
    assert outcome == "failed" and detail.startswith("manifest row 1: ValueError") and _no_token(detail), detail


@pytest.mark.timeout(400)
def test_a_row_that_does_not_end_is_ended(tmp_path, made_up_rows):
    """T34 (B10; F; v3 item 4b; v4 item 4): a row reduction that does not return, under a short bound: the leg's wait
    ends -- shown by the row reported as not ended and the worker that slept gone, the test's own limit the only
    clock -- and the row is named; with the probe's four states, an answer
    makes it a failed row that says it did not end, error, silence or absence a host error."""
    import multiprocessing

    from gate import rows

    ctx = _rows_context(tmp_path, [{"sleep": True}, {}])
    for state, expected in (("answers", "failed"), ("error", "host"), ("silent", "host"), ("absent", "host")):
        _mount, outcomes = rows.run(ctx, made_up_rows.sleeping, probe_fn=lambda path, bound=None, state=state: state,
                                    bound=3)
        assert multiprocessing.active_children() == [], state
        assert outcomes[0][1] == expected and "manifest row 1" in outcomes[0][2], (state, outcomes)
        assert "did not end" in outcomes[0][2] and outcomes[1][1] == "identical", (state, outcomes)


@pytest.mark.timeout(400)
def test_the_probe_is_made_when_the_row_comes_back(tmp_path, made_up_rows):
    """T37 (B10; v3 item 2): the directory a row was reading is probed when the row's error comes back, or when the row
    is ended at its bound, before another row's result is taken. One worker: row 2 runs after row 1 and writes a
    marker when it ends; the probe answers "silent" until then. For a row that raised with no number and for a row
    ended at its bound: a mount that recovers before the row's result (the probe always answers) leaves the row's
    failure; one that recovers between the row's result and the leg's end (at the marker), or never, gives a host
    error. v4 item 1, for both kinds of row: the mount silent while the row reads and answering before its result
    leaves the row's failure; the mount answering when the row is handed out and silent before its result gives a
    host error."""
    from gate import rows

    for first in ({"raise": {"kind": "context", "errno": None, "message": "made up"}}, {"sleep": True}):
        for recovery, expected in (("before", "failed"), ("between", "host"), ("never", "host")):
            case = tmp_path / ("%s-%s" % ("sleep" if "sleep" in first else "raise", recovery))
            marker = case / "row-2-ended"
            ctx = _rows_context(case, [first, {"seconds": 1, "marker": str(marker)}])
            ctx.jobs = 1  # one worker: row 2 runs after row 1 has come back or been ended

            def probe(path, bound=None, recovery=recovery, marker=marker):
                if recovery == "before":
                    return "answers"
                if recovery == "between":
                    return "answers" if marker.exists() else "silent"
                return "silent"

            _mount, outcomes = rows.run(ctx, made_up_rows.sleeping, probe_fn=probe, bound=3)
            assert marker.exists() and outcomes[1][1] == "identical", outcomes
            assert outcomes[0][1] == expected, (first, recovery, outcomes)
    # v4 item 1: the mount silent while the row reads and answering before its result -> the row's failure; answering
    # when the row is handed out and silent before its result -> the host's. For a row that raised and one ended.
    for sleep in (False, True):
        for window, expected in (("during", "failed"), ("after", "host")):
            case = tmp_path / ("window-%s-%s" % (window, "sleep" if sleep else "raise"))
            marker = case / "silent"
            ctx = _rows_context(case, [{"window": window, "marker": str(marker), "sleep": sleep}])
            ctx.jobs = 1

            def probe(path, bound=None, marker=marker):
                return "silent" if marker.exists() else "answers"

            _mount, outcomes = rows.run(ctx, made_up_rows.windowed, probe_fn=probe, bound=3)
            assert outcomes[0][1] == expected, (window, sleep, outcomes)


@pytest.mark.timeout(80)
def test_a_later_leg_can_use_the_rows_machinery(tmp_path, made_up_rows):
    """T36 (B3, D): the machinery run with a made-up row reduction gives that reduction's outcomes, in workers, under
    the run conditions, with the scratch directory gone afterwards."""
    import json

    from gate import rows

    log = tmp_path / "log"
    log.mkdir()
    ctx = _rows_context(tmp_path, [{"log": str(log)}, {"log": str(log), "outcome": "mismatch",
                                                         "detail": "manifest row 2: combined file: made up"}])
    result = rows.leg(ctx, made_up_rows.recording, bound=30)
    assert not result.passed and result.summary == "2 manifest rows: 1 identical, 1 mismatch", result.summary
    assert result.details == ["manifest row 2: combined file: made up"], result.details
    for number in (1, 2):
        seen = json.loads((log / ("row-%d.json" % number)).read_text())
        assert seen["pid"] != os.getpid() and seen["conditions"] == rows.RUN_CONDITIONS, seen
        assert seen["scratch_exists"] and not os.path.exists(seen["scratch"]), seen


# ------------------------------------------------------------------------------------------------ the leak scan, v2
def _repo(tmp_path, name="v2-repo"):
    """A scratch repository with a base branch and a work branch cut from it."""
    repo = tmp_path / name
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "base")
    (repo / "old.py").write_text("maintainer = 'IPTS-%s'\n" % LEAK_BASE_EXPERIMENT)
    _git(repo, "add", "old.py")
    _git(repo, "commit", "-q", "-m", "the base")
    _git(repo, "checkout", "-q", "-b", "work")
    return repo


def _commit(repo, files, message="made up"):
    for name, content in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content)
        _git(repo, "add", "--", name)
    _git(repo, "commit", "-q", "-m", message)
    return _git(repo, "rev-parse", "HEAD").strip()


def _tokens(tmp_path):
    from gate import leak

    return leak.Tokens.from_reference(_leak_reference(tmp_path))


def test_every_recorded_run_is_a_token(tmp_path):
    """T27 (B9; v2 item 3; v3 item 5): the run numbers the reference records are tokens, in each shape of cell
    below. In a recipe: direct-beam runs as a list of numbers, a list of strings, one string of numbers. In made-up
    tables, in the columns named for runs, for a sequence and for files: a cell of one number; of several separated
    by commas and by spaces; of pairs of a position and a run; of a file's name with numbers in it; of a path -- in a
    table the leg was written for (known-failures.tsv, not-clean.tsv) and in one added later. An experiment that only
    the path of a made-up direct-beam file names is a token. The number of a setting (a time-of-flight limit) is not."""
    import json

    from gate import leak

    reference = _leak_reference(tmp_path)
    recipe = os.path.join(reference, "reference", "recipes", "IPTS-" + LEAK_EXPERIMENT, "REFL_%s.json" % LEAK_RUNS[0])
    with open(recipe) as handle:
        data = json.load(handle)
    data["direct_beam"] = [{"name": "A1_DB.txt", "sha1": LEAK_SHA1, "db_runs": [864211, 864212]},
                           {"name": "A2_DB.txt", "sha1": LEAK_SHA1, "db_runs": ["864213", "864214"]},
                           {"name": "A3_DB.txt", "sha1": LEAK_SHA1, "db_runs": "[864215 864216]",
                            "path": "/made/up/REF_L/IPTS-97537/shared/A3_DB.txt"}]
    data["config"] = {"tof_min": 12386, "tof_max": [12387, 12388]}
    with open(recipe, "w") as handle:
        json.dump(data, handle)
    tables = os.path.join(reference, "reference")
    with open(os.path.join(tables, "known-failures.tsv"), "w") as handle:
        handle.write("ipts\tsequence\truns\tstored_written\terror\n"
                     "IPTS-%s\t864221\t864222,864231 864232\t2026-01-01\tmade up\n" % LEAK_EXPERIMENT)
    with open(os.path.join(tables, "not-clean.tsv"), "w") as handle:
        handle.write("ipts\tsequence\tper_angle_files\tstored_written\n"
                     "IPTS-%s\t864233\t1:864234,2:864235\t2026-01-01\n" % LEAK_EXPERIMENT)
    with open(os.path.join(tables, "a-table-added-later.tsv"), "w") as handle:
        handle.write("what\trerun_runs\tsource_file\tsequence\ttof_min\n"
                     "made up\t864223\tREFL_864236_1_864237_partial.txt\t864238\t12389\n"
                     "made up\t864224\t/made/up/REF_L/IPTS-%s/shared/REFL_864239.dat\t\t\n" % LEAK_EXPERIMENT)
    tokens = leak.Tokens.from_reference(reference)
    runs = list(range(864211, 864217)) + [864221, 864222, 864223, 864224] + list(range(864231, 864240))
    for run in runs:
        assert str(run) in tokens.runs, (run, sorted(tokens.runs))
    assert "97537" in tokens.experiments, sorted(tokens.experiments)
    for setting in (12386, 12387, 12388, 12389):
        assert str(setting) not in tokens.runs, setting


V4_BEAM_SHA1 = "94cabaa6c2a735dccd028255e800f1381d218153"
V4_DATA, V4_NINE = "257cbc1ed12d6491", "b8c250ee5faf5817"
V4_ANGLE_DATA, V4_ANGLE_NINE = "85b2d10d7fa94193", "bf20a20ab762d78a"
# Each recipe field the document lists, with a made-up value of its own (v4 item 5): field -> (class, value).
RECIPE_FIELDS = {
    "the recipe's directory": ("experiments", "97539"),
    "the recipe's ipts": ("experiments", "97543"),
    "the recipe's file name": ("runs", "864251"),
    "sequence": ("runs", "864252"),
    "runs": ("runs", "864253"),
    "config.RBnum": ("runs", "864254"),
    "config.Sname": ("runs", "864255"),
    "config.DBname": ("beams", "DB_made_up_9in_A2.txt"),
    "direct_beam.name": ("beams", "DB_864256_A1.txt"),
    "direct_beam.name's numbers": ("runs", "864256"),
    "direct_beam.db_runs": ("runs", "864257"),
    "direct_beam.path's numbers": ("runs", "864258"),
    "direct_beam.path's experiment": ("experiments", "97541"),
    "direct_beam.sha1": ("hashes", V4_BEAM_SHA1),
    "expected combined hashes": ("hashes", V4_DATA),
    "expected per-angle run": ("runs", "864259"),
    "expected per-angle hashes": ("hashes", V4_ANGLE_DATA),
    "expected combined nine-digit hashes": ("hashes", V4_NINE),
    "expected per-angle nine-digit hashes": ("hashes", V4_ANGLE_NINE),
}


def test_each_listed_recipe_field_is_read(tmp_path):
    """T27, continued (B9; v4 item 5): each recipe field the document lists is pinned by a made-up value of its own,
    so that leaving that one field unread makes this test fail."""
    import json

    from gate import leak

    reference = _leak_reference(tmp_path)
    directory = os.path.join(reference, "reference", "recipes", "IPTS-97539")
    os.makedirs(directory)
    recipe = {"ipts": "IPTS-97543", "sequence": "864252", "runs": [864253],
              "config": {"RBnum": [864254], "Sname": "REFL_864255", "DBname": ["DB_made_up_9in_A2.txt"]},
              "direct_beam": [{"name": "DB_864256_A1.txt", "sha1": V4_BEAM_SHA1, "db_runs": "[864257]",
                               "path": "/made/up/REF_L/IPTS-97541/shared/864258/A1_DB.txt"}],
              "expected": {"combined": {"data_sha1": V4_DATA, "data_sha1_9digits": V4_NINE},
                           "per_angle": [{"position": 1, "run": 864259, "data_sha1": V4_ANGLE_DATA,
                                          "data_sha1_9digits": V4_ANGLE_NINE}]}}
    with open(os.path.join(directory, "REFL_864251.json"), "w") as handle:
        json.dump(recipe, handle)
    tokens = leak.Tokens.from_reference(reference)
    for field, (kind, value) in RECIPE_FIELDS.items():
        assert value.lower() in {token.lower() for token in getattr(tokens, kind)}, (field, value)


NAMES = ("plain.txt", "notes-\u00e9.txt", "tab\tname.txt", 'quote"name.txt', "back\\slash.txt")
RESPECTS = {  # the six respects of v3's item 3, each set in the scratch repository's own configuration or attributes
    "prefixes": ({"diff.noprefix": "true", "diff.mnemonicPrefix": "true"}, None),
    "quoting": ({"core.quotePath": "true"}, None),
    "textconv": ({"diff.strip.textconv": "sed -e s/IPTS-%s/made-up-removed/" % LEAK_EXPERIMENT}, "* diff=strip"),
    "external diff": ({"diff.external": "true"}, None),
    "binary attribute": ({}, "* -diff"),
    "rename detection": ({"diff.renames": "true"}, None),
}


def test_leak_scan_reads_every_name_and_configuration(tmp_path, isolated_git):
    """T26 (B9; v2 item 2; v3 items 3, 4c): a made-up experiment in files committed with five kinds of name (plain,
    non-ASCII, with a tab, with a double quote, with a backslash) is found in each, and so it is in untracked files of
    those names. Then, for each of the six respects in which what the leg reads does not depend on the seat's git --
    the prefixes a diff prints, the quoting of names, a textconv driver, an external diff driver, an attribute that
    marks a path as binary or as having no diff, rename detection -- set in the scratch repository's own
    configuration or attributes, the experiment in a committed file (one that a commit renames and changes, for
    rename detection) is found. A changed file that cannot be read makes the leg unable to run."""
    from gate import leak, runner

    tokens = _tokens(tmp_path)
    line = "experiment = 'IPTS-%s'\n" % LEAK_EXPERIMENT
    repo = _repo(tmp_path, "names")
    _commit(repo, {name: line for name in NAMES})
    found = [finding for finding in leak.scan(str(repo), "base", tokens) if finding.kind == "experiment"]
    assert len(found) == len(NAMES), found
    repo = _repo(tmp_path, "untracked")
    for name in NAMES:
        (repo / name).write_text(line)
    found = [finding for finding in leak.scan(str(repo), "base", tokens) if finding.kind == "experiment"]
    assert len(found) == len(NAMES), found
    for respect, (configuration, attributes) in RESPECTS.items():
        repo = _repo(tmp_path, "respect-" + respect.replace(" ", "-"))
        for key, value in configuration.items():
            _git(repo, "config", key, value)
        if attributes:
            (repo / ".git" / "info").mkdir(exist_ok=True)
            (repo / ".git" / "info" / "attributes").write_text(attributes + "\n")
        name = NAMES[1] if respect == "quoting" else "fixture.txt"
        if respect == "rename detection":
            body = "".join("made-up line %d\n" % index for index in range(60))  # large enough to be seen renamed
            _commit(repo, {"before.txt": body})
            _git(repo, "mv", "before.txt", name)
            (repo / name).write_text(body + line)
            _git(repo, "add", "-A")
            _git(repo, "commit", "-q", "-m", "renamed")
        else:
            _commit(repo, {name: line})
        kinds = [finding.kind for finding in leak.scan(str(repo), "base", tokens)]
        assert "experiment" in kinds, (respect, kinds)
    repo = _repo(tmp_path, "unreadable")
    _commit(repo, {"fixture.txt": "made up\n"})
    (repo / "fixture.txt").write_text(line)
    os.chmod(repo / "fixture.txt", 0)
    try:
        if os.access(repo / "fixture.txt", os.R_OK):
            pytest.skip("this account reads a file without permissions (root)")
        with pytest.raises(leak.Unattributable):
            leak.scan(str(repo), "base", tokens)
        leg = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "reference-leak"][0]
        status, _seconds, text = runner.run_leg(leg, runner.Context(repo=str(repo), reference=_leak_reference(
            tmp_path / "again"), base="base"))
        assert status == runner.FAIL and "cannot run" in text, text
    finally:
        os.chmod(repo / "fixture.txt", 0o644)


def test_paths_are_places_and_reports_show_no_token(tmp_path, isolated_git):
    """T28 (B9; v2 item 4; v3 item 4d): a made-up run in a file's name, in a directory's, in both; the file text,
    binary, untracked: the places found are exactly the ones made, the untracked one among them, and no printed place
    holds the token."""
    from gate import leak

    tokens = _tokens(tmp_path)
    repo = _repo(tmp_path)
    run, other = LEAK_RUNS
    commit = _commit(repo, {"data/REF_L_%s.txt" % run: "made up\n", "REF_L_%s/notes.txt" % other: "made up\n",
                            "REF_L_%s/REF_L_%s.bin" % (run, other): b"\0\1made up\0"})
    (repo / ("REF_L_%s_untracked.txt" % run)).write_text("made up\n")
    findings = leak.scan(str(repo), "base", tokens)
    places = sorted({finding.place for finding in findings})
    label = "commit %s path " % commit[:12]
    made = [label + "data/REF_L_\u2026.txt", label + "REF_L_\u2026/notes.txt", label + "REF_L_\u2026/REF_L_\u2026.bin",
            "working tree path REF_L_\u2026_untracked.txt"]
    assert places == sorted(made), places
    report = leak.report(findings)
    assert run not in report and other not in report, report


def test_leak_scan_reads_every_commit(tmp_path, isolated_git):
    """T29 (B9, correction B): a made-up token added in one commit and removed in the next is a finding that names
    that commit; so is one that a merge commit adds itself."""
    from gate import leak

    tokens = _tokens(tmp_path)
    repo = _repo(tmp_path)
    added = _commit(repo, {"note.txt": "experiment = 'IPTS-%s'\n" % LEAK_EXPERIMENT})
    _commit(repo, {"note.txt": "nothing here\n"})
    _git(repo, "checkout", "-q", "-b", "side")
    _commit(repo, {"side.txt": "side\n"})
    _git(repo, "checkout", "-q", "work")
    _git(repo, "merge", "-q", "--no-ff", "--no-commit", "side")
    (repo / "evil.txt").write_text("run_number = %s\n" % LEAK_RUNS[0])
    _git(repo, "add", "evil.txt")
    _git(repo, "commit", "-q", "-m", "merge side")
    evil = _git(repo, "rev-parse", "HEAD").strip()
    places = [finding.place for finding in leak.scan(str(repo), "base", tokens)]
    assert any(place.startswith("commit %s note.txt:1" % added[:12]) for place in places), places
    assert any(place.startswith("commit %s evil.txt:1" % evil[:12]) for place in places), places


def test_a_renamed_path_is_a_place(tmp_path, isolated_git):
    """T38 (B9; v3 item 4e): a commit that renames a file to a name that holds a made-up run is a finding that names
    the commit and shows the name without the token."""
    from gate import leak

    tokens = _tokens(tmp_path)
    repo = _repo(tmp_path)
    _commit(repo, {"fixture.txt": "made up\n"})
    _git(repo, "config", "diff.renames", "true")
    _git(repo, "mv", "fixture.txt", "REF_L_%s.txt" % LEAK_RUNS[0])
    _git(repo, "commit", "-q", "-m", "renamed")
    renamed = _git(repo, "rev-parse", "HEAD").strip()
    places = [finding.place for finding in leak.scan(str(repo), "base", tokens)]
    assert "commit %s path REF_L_\u2026.txt" % renamed[:12] in places, places


# ------------------------------------------------------------------------------------------------ v2 item 7 pins
def _project(tmp_path, filters, test_body):
    """A made-up project: a pyproject with the given warning filters and one test."""
    project = tmp_path / "made-up-project"
    project.mkdir(parents=True)
    (project / "pyproject.toml").write_text("[tool.pytest.ini_options]\nfilterwarnings = %r\n" % (list(filters),))
    (project / "test_made_up.py").write_text("def test_made_up():\n    %s\n" % test_body)
    return str(project)


def _suite_leg():
    from gate import runner

    return [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "suite"][0]


def test_suite_leg_fails_on_a_failing_suite(tmp_path):
    """T30 (B1(c), B2; item 7a): the suite leg on a made-up project whose one test fails does not pass; on one whose
    test passes it does."""
    from gate import runner

    status, _seconds, text = runner.run_leg(_suite_leg(), runner.Context(repo=_project(tmp_path, ["error"],
                                                                                         "assert False")))
    assert status == runner.FAIL, text
    status, _seconds, text = runner.run_leg(_suite_leg(), runner.Context(repo=_project(tmp_path / "b", ["error"],
                                                                                         "assert True")))
    assert status == runner.PASS, text


def test_suite_leg_requires_warnings_as_errors(tmp_path):
    """T31 (B1(c); item 7b): the suite leg on a made-up project whose first warning filter is not `error` does not
    pass, though its test passes."""
    from gate import runner

    project = _project(tmp_path, ["ignore::DeprecationWarning", "error"], "assert True")
    status, _seconds, text = runner.run_leg(_suite_leg(), runner.Context(repo=project))
    assert status == runner.FAIL and "warnings" in text, text


def test_gate_fails_on_a_differing_copy_and_without_the_facility_interpreter(tmp_path):
    """T33 (B1, B2, D-3; item 7d): a gate run whose copy differs from upstream, and one with no facility interpreter,
    each exits non-zero and says why, though every leg passes."""
    from gate import runner

    url, commit, files = _made_up_copy(tmp_path)
    ctx = _context(tmp_path / "copy")
    module = os.path.join(ctx.repo, "quicknxs", "liqref_engine", "__init__.py")
    os.makedirs(os.path.dirname(module))
    with open(module, "w") as handle:
        handle.write("UPSTREAM = %r\nCOMMIT = %r\nFILES = %r\n" % (url, commit, dict(files, LICENSE=("LICENSE",
                                                                                                    "0" * 40))))
    _git(ctx.repo, "add", "-A")
    _git(ctx.repo, "commit", "-q", "-m", "made up copy")
    status, text = _run_gate(ctx, _legs(tmp_path / "copy" / "legs", ("first", 10, "pass")))
    assert status == runner.EXIT_FAIL and "DIFFERS" in text and "copy against upstream" in text.splitlines()[-1], text
    ctx = _context(tmp_path / "facility")
    ctx.facility_python = None
    status, text = _run_gate(ctx, _legs(tmp_path / "facility" / "legs", ("first", 10, "pass")))
    assert status == runner.EXIT_FAIL and "QUICKNXS_LIQREF_FACILITY_PYTHON is not set" in text, text
    assert "facility release" in text.splitlines()[-1], text


# ------------------------------------------------------------------------------------------------ correction C
RECORD_CHILD = "import sys; from gate import magref_baseline as m; sys.exit(m.main(sys.argv[1:]))"


@pytest.mark.timeout(300)
def test_record_does_not_depend_on_the_clone_directory(tmp_path):
    """T35 (B5, correction C): two records of this tree, made from two directories that each hold the three sample
    files, with made-up MAGREF sets, compare with no difference."""
    from gate import magref_baseline

    reference = tmp_path / "reference"
    (reference / "reference").mkdir(parents=True)
    (reference / "reference" / "test-runs.tsv").write_text(
        "purpose\tinstrument\texperiment\truns\tdirect_beam_experiment\tdirect_beam_runs\n"
        "magref-specular\tREF_M\tIPTS-%s\t%s\tIPTS-%s\t%s\n"
        "magref-declared-correct\tREF_M\tIPTS-%s\t%s\t\t\n" % (LEAK_EXPERIMENT, LEAK_RUNS[0], LEAK_EXPERIMENT,
                                                                LEAK_BEAM_RUN, LEAK_EXPERIMENT, LEAK_RUNS[1]))
    records = []
    for name in ("one", "another"):
        clone = tmp_path / name / "clone"
        (clone / "tests").mkdir(parents=True)
        for sample in magref_baseline.SAMPLE_FILES:
            shutil.copy(os.path.join(REPO, "tests", sample), clone / "tests" / sample)
        out = tmp_path / name / "record"
        result = subprocess.run([sys.executable, "-c", RECORD_CHILD, "record", "--out", str(out), "--reference",
                                 str(reference), "--data-root", str(tmp_path / "no-mount"), "--inputs", str(clone)],
                                cwd=REPO, capture_output=True, text=True, timeout=80)
        assert result.returncode == 0, result.stderr[-2000:]
        records.append(str(out))
    assert magref_baseline.compare(*records) == []


# ------------------------------------------------------------------------------------------------ v4 item 2
@pytest.mark.timeout(60)
def test_added_content_that_cannot_be_read(tmp_path, isolated_git):
    """T39 (B9; v4 item 2): added content the leg cannot read -- a committed file (its object gone), a tracked file
    changed in the working tree, an untracked regular file -- makes the leg unable to run, and the leg names the path.
    An untracked symbolic link to a file, to a directory and to nothing is read as the path it points to, as git would
    add it: a made-up run in that path is a finding (for a link to a file too: K21, B5), and a made-up experiment in
    the file it points to is not. An
    untracked FIFO, which git cannot add, is not opened: the leg names it and goes on (this test's own limit is the
    clock that a FIFO opened would stop)."""
    from gate import leak, runner

    tokens = _tokens(tmp_path)
    reference = _leak_reference(tmp_path / "leg-reference")
    leg = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "reference-leak"][0]
    root_reads_all = os.geteuid() == 0

    def unreadable(repo, name):
        with pytest.raises(leak.Unattributable) as raised:
            leak.scan(str(repo), "base", tokens)
        assert name in str(raised.value), str(raised.value)
        status, _seconds, text = runner.run_leg(leg, runner.Context(repo=str(repo), reference=reference, base="base"))
        assert status == runner.FAIL and "cannot run" in text and name in text, text

    repo = _repo(tmp_path, "committed")
    _commit(repo, {"committed.txt": "made up\n"})
    blob = _git(repo, "rev-parse", "HEAD:committed.txt").strip()
    os.remove(repo / ".git" / "objects" / blob[:2] / blob[2:])
    unreadable(repo, "committed.txt")
    if not root_reads_all:
        repo = _repo(tmp_path, "tracked")
        _commit(repo, {"tracked.txt": "made up\n"})
        (repo / "tracked.txt").write_text("changed\n")
        os.chmod(repo / "tracked.txt", 0)
        try:
            unreadable(repo, "tracked.txt")
        finally:
            os.chmod(repo / "tracked.txt", 0o644)
        repo = _repo(tmp_path, "untracked")
        (repo / "untracked.txt").write_text("made up\n")
        os.chmod(repo / "untracked.txt", 0)
        try:
            unreadable(repo, "untracked.txt")
        finally:
            os.chmod(repo / "untracked.txt", 0o644)
    repo = _repo(tmp_path, "links")
    outside = tmp_path / "outside"
    (outside / ("REF_L_%s_dir" % LEAK_RUNS[1])).mkdir(parents=True)
    secret = outside / ("REF_L_%s_notes.txt" % LEAK_RUNS[0])
    secret.write_text("experiment = 'IPTS-%s'\n" % LEAK_EXPERIMENT)
    os.symlink(str(secret), str(repo / "to-a-file"))
    os.symlink(str(outside / ("REF_L_%s_dir" % LEAK_RUNS[1])), str(repo / "to-a-directory"))
    os.symlink("nowhere/REF_L_%s.txt" % LEAK_RUNS[0], str(repo / "to-nothing"))
    findings = leak.scan(str(repo), "base", tokens)
    places = sorted((finding.place, finding.kind) for finding in findings)
    assert places == [("to-a-directory:1", "run (raw file name)"), ("to-a-file:1", "run (raw file name)"),
                      ("to-nothing:1", "run (raw file name)")], places
    repo = _repo(tmp_path, "fifo")
    os.mkfifo(str(repo / "a-fifo"))
    named = []
    assert leak.scan(str(repo), "base", tokens, unread=named) == [] and named == ["a-fifo"], named
    status, _seconds, text = runner.run_leg(leg, runner.Context(repo=str(repo), reference=reference, base="base"))
    assert status == runner.PASS and "a-fifo" in text, text


# ------------------------------------------------------------------------------------------------ K21
@contextlib.contextmanager
def _mode(path, mode):
    """``path`` at ``mode`` for the block; its mode given back before the block ends."""
    before = os.stat(str(path)).st_mode & 0o7777
    os.chmod(str(path), mode)
    try:
        yield
    finally:
        os.chmod(str(path), before)


def _refused(leak, repo, tokens, says, **options):
    with pytest.raises(leak.Unattributable) as raised:
        leak.scan(str(repo), "base", tokens, **options)
    assert says in str(raised.value), (says, str(raised.value))
    return raised.value


def _reported_deleted(repo, path):
    """Assert that git reports ``path`` as deleted against HEAD in the working tree (the state a value names)."""
    listed = _git(repo, "diff", "--name-status", "HEAD")
    assert "D\t%s" % path in listed.splitlines(), (path, listed)


def _no_superuser():
    if os.geteuid() == 0:
        pytest.skip("permissions do not bind for the superuser: these values are not run (not passed)")


@pytest.mark.timeout(120)
def test_content_that_cannot_be_reached(tmp_path, isolated_git):
    """T40 (K21, B1): added content that cannot be read stops the leg, by each of its ways, and the path is named: a
    committed file whose content git cannot give; a tracked file changed in the working tree that cannot be read by
    its own mode, whose directory cannot be searched (git reports it deleted; the review's reproduction), whose
    directory two levels up cannot be searched, or whose directory cannot be listed (git's own notice); an untracked
    file that cannot be read by its own mode, that lies in a directory git cannot list (git's notice), or in one it
    cannot enter. A file really deleted and a directory really removed pass. A made-up run in the file's name and
    another in its directory's name: the refusal's text, and the leg's, show neither. (v2) The other ways git reports
    a path deleted pass: a file taken out of the index and still on disk (read as untracked: a made-up run in it is a
    finding), the same ignored (not read), a file that became a directory, a directory that became a file, a directory
    that became a link to one outside (git adds the link: a made-up run in the file beyond it is no finding).
    Permissions are taken away for real and given back; for the superuser the test is not run."""
    from gate import leak

    _no_superuser()
    tokens = _tokens(tmp_path)
    line = "made up\n"
    repo = _repo(tmp_path, "object-gone")
    _commit(repo, {"gone.txt": line})
    blob = _git(repo, "rev-parse", "HEAD:gone.txt").strip()
    os.remove(repo / ".git" / "objects" / blob[:2] / blob[2:])
    _refused(leak, repo, tokens, "gone.txt")
    for name, mode, says in (("own-mode", None, "d/f.txt"), ("no-search", 0o600, "d/f.txt"), ("no-list", 0o311, "d")):
        repo = _repo(tmp_path, name)
        _commit(repo, {"d/f.txt": line})
        (repo / "d" / "f.txt").write_text(line + "changed\n")
        target, how = (repo / "d" / "f.txt", 0) if mode is None else (repo / "d", mode)
        with _mode(target, how):
            _refused(leak, repo, tokens, says)
    repo = _repo(tmp_path, "two-up")
    _commit(repo, {"top/mid/f.txt": line})
    (repo / "top" / "mid" / "f.txt").write_text(line + "changed\n")
    with _mode(repo / "top", 0o600):
        _refused(leak, repo, tokens, "top/mid/f.txt")
    # a made-up run in the file's name and one in its directory's name: the refusal shows neither
    from gate import runner

    reference = _leak_reference(tmp_path / "leg-reference")
    leg = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "reference-leak"][0]
    directory, name = "REF_L_%s_dir" % LEAK_RUNS[1], "REF_L_%s_notes.txt" % LEAK_RUNS[0]
    for kind, mode in (("tracked", 0o600), ("untracked", 0o311)):
        repo = _repo(tmp_path, "named-" + kind)
        if kind == "tracked":
            _commit(repo, {"%s/%s" % (directory, name): line})
        (repo / directory).mkdir(exist_ok=True)
        (repo / directory / name).write_text(line + "changed\n")
        with _mode(repo / directory, mode):
            refused = _refused(leak, repo, tokens, "REF_L_")
            status, _seconds, text = runner.run_leg(leg, runner.Context(repo=str(repo), reference=reference,
                                                                        base="base"))
        assert status == runner.FAIL and "cannot run" in text, text
        for token in LEAK_RUNS:
            assert token not in str(refused) and token not in text, (kind, token, str(refused), text)
    # (v2) the other ways git reports a path deleted: each is a deletion, and what stands there now is read as an
    # untracked path is (git lists it, or would not add it)
    finding = "run = 'REF_L_%s.nxs.h5'\n" % LEAK_RUNS[0]
    # (v3) the file taken out of the index and still on disk, before any commit: git reports it deleted against
    # HEAD (shown first); not ignored, it is read as untracked (the finding); ignored, nothing is read or refused
    for ignored in (False, True):
        repo = _repo(tmp_path, "uncached-ignored" if ignored else "uncached")
        _commit(repo, {"d/f.txt": line})
        _git(repo, "rm", "-q", "--cached", "d/f.txt")
        if ignored:
            (repo / ".gitignore").write_text("d/\n")
        (repo / "d" / "f.txt").write_text(finding)
        _reported_deleted(repo, "d/f.txt")
        expected = [] if ignored else [("d/f.txt:1", "run (raw file name)")]
        assert [(f.place, f.kind) for f in leak.scan(str(repo), "base", tokens)] == expected, ignored
    # the same, committed: git then reports nothing deleted (another state, kept)
    repo = _repo(tmp_path, "uncached-committed")
    _commit(repo, {"d/f.txt": line})
    _git(repo, "rm", "-q", "--cached", "d/f.txt")
    _git(repo, "commit", "-q", "-m", "made up: untracked")
    (repo / "d" / "f.txt").write_text(finding)
    assert [(f.place, f.kind) for f in leak.scan(str(repo), "base", tokens)] == [("d/f.txt:1", "run (raw file name)")]
    repo = _repo(tmp_path, "file-to-directory")
    _commit(repo, {"d/f.txt": line})
    os.remove(repo / "d" / "f.txt")
    (repo / "d" / "f.txt").mkdir()
    (repo / "d" / "f.txt" / "inner").write_text(line)
    _reported_deleted(repo, "d/f.txt")
    assert leak.scan(str(repo), "base", tokens) == []
    repo = _repo(tmp_path, "directory-to-file")
    _commit(repo, {"d/f.txt": line})
    shutil.rmtree(repo / "d")
    (repo / "d").write_text(line)
    _reported_deleted(repo, "d/f.txt")
    assert leak.scan(str(repo), "base", tokens) == []
    repo = _repo(tmp_path, "directory-to-link")
    _commit(repo, {"d/f.txt": line})
    shutil.rmtree(repo / "d")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "f.txt").write_text(finding)
    os.symlink(str(elsewhere), str(repo / "d"))
    _reported_deleted(repo, "d/f.txt")
    assert leak.scan(str(repo), "base", tokens) == []
    for name, mode, says in (("untracked-own", None, "u/g.txt"), ("untracked-no-list", 0o311, "u"),
                             ("untracked-no-enter", 0o600, "u")):
        repo = _repo(tmp_path, name)
        (repo / "u").mkdir()
        (repo / "u" / "g.txt").write_text(line)
        target, how = (repo / "u" / "g.txt", 0) if mode is None else (repo / "u", mode)
        with _mode(target, how):
            _refused(leak, repo, tokens, says)
    repo = _repo(tmp_path, "deleted")
    _commit(repo, {"d/f.txt": line, "e/g.txt": line})
    os.remove(repo / "d" / "f.txt")
    shutil.rmtree(repo / "e")
    assert leak.scan(str(repo), "base", tokens) == []


def _leg_text(repo, tmp_path):
    from gate import runner

    place = tmp_path / ("leg-reference-%s" % os.path.basename(str(repo)))
    reference = str(place / "leak-reference") if (place / "leak-reference").is_dir() else _leak_reference(place)
    leg = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "reference-leak"][0]
    return runner.run_leg(leg, runner.Context(repo=str(repo), reference=reference, base="base"))


@pytest.mark.timeout(120)
def test_a_refusal_shows_no_token(tmp_path, isolated_git):
    """T44 (K21 v2, B1.1): every way of B1 that stops the leg, with a made-up run in the file's name and another in a
    directory's name: the leg's own text names the path and gives the reason with both left out -- a committed file
    whose content git cannot give, a tracked and an untracked file unreadable by their own mode, a tracked file in a
    directory that cannot be searched, an untracked file in a directory that cannot be listed (git's notice quotes the
    path). And git's text longer than the cut, with a run lying across the cut: no part of it shows."""
    from gate import runner

    _no_superuser()
    directory, name = "REF_L_%s_dir" % LEAK_RUNS[1], "REF_L_%s_notes.txt" % LEAK_RUNS[0]
    line = "made up\n"

    def clean(repo):
        status, _seconds, text = _leg_text(repo, tmp_path)
        assert status == runner.FAIL and "cannot run" in text, text
        for token in LEAK_RUNS:
            assert token not in text, (token, text)
        return text

    repo = _repo(tmp_path, "committed")
    _commit(repo, {"%s/%s" % (directory, name): line})
    blob = _git(repo, "rev-parse", "HEAD:%s/%s" % (directory, name)).strip()
    os.remove(repo / ".git" / "objects" / blob[:2] / blob[2:])
    clean(repo)
    for kind in ("tracked", "untracked"):
        repo = _repo(tmp_path, "own-" + kind)
        if kind == "tracked":
            _commit(repo, {"%s/%s" % (directory, name): line})
        (repo / directory).mkdir(exist_ok=True)
        (repo / directory / name).write_text(line + "changed\n")
        with _mode(repo / directory / name, 0):
            clean(repo)
    repo = _repo(tmp_path, "no-search")
    _commit(repo, {"%s/%s" % (directory, name): line})
    (repo / directory / name).write_text(line + "changed\n")
    with _mode(repo / directory, 0o600):
        clean(repo)
    repo = _repo(tmp_path, "no-list")
    (repo / directory).mkdir()
    (repo / directory / name).write_text(line)
    with _mode(repo / directory, 0o311):
        clean(repo)
    # (v3) git's text longer than the cut, the run across the cut of the reason as the leg builds it: the reason is
    # the leg's own prefix and git's line; the run's digits start three characters before the cut
    from gate import leak

    prefix = "git could not reach it: warning: could not open directory '"
    outer = "x" * 200
    filler = "y" * (leak.REFUSAL_CUT - 3 - len(prefix) - len(outer) - 1 - len("REF_L_"))
    long_directory = outer + "/" + filler + "REF_L_%s_d" % LEAK_RUNS[0]
    repo = _repo(tmp_path, "long")
    (repo / long_directory).mkdir(parents=True)
    (repo / long_directory / "g.txt").write_text(line)
    with _mode(repo / long_directory, 0o311):
        with pytest.MonkeyPatch.context() as patch:
            # first, with no token given to leave out: the leg's text ends inside the made-up run
            patch.setattr(leak.Tokens, "from_reference", classmethod(lambda cls, reference: cls()))
            _status, _seconds, bare = _leg_text(repo, tmp_path)
        assert bare.rstrip(")").endswith("REF_L_" + LEAK_RUNS[0][:3]), bare[-80:]
        text = clean(repo)
    assert LEAK_RUNS[0][:3] not in text, text


@pytest.mark.timeout(120)
def test_only_what_the_branch_adds_can_stop_the_leg(tmp_path, isolated_git):
    """T45 (K21 v2, B1.2): a notice git gives while the leg reads the base, or lists ignored paths, does not stop it.
    (a) The base tracks a file in a directory named for a made-up experiment; the branch ignores the directory above,
    untracks the file and commits a line with a made-up run; the directory then cannot be searched: the finding for
    the committed line. (b) An ignored directory holds a committed directory named for a made-up run, which then
    cannot be listed: the finding for its name, the run left out. In both, the leg's text holds no token."""
    from gate import leak, runner

    _no_superuser()
    tokens = _tokens(tmp_path)
    repo = tmp_path / "base-read"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "base")
    named = "build/IPTS-%s" % LEAK_EXPERIMENT
    (repo / "build" / ("IPTS-%s" % LEAK_EXPERIMENT)).mkdir(parents=True)
    (repo / named / "f").write_text("made up\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "the base")
    _git(repo, "checkout", "-q", "-b", "work")
    _git(repo, "rm", "-q", "--cached", "%s/f" % named)
    (repo / ".gitignore").write_text("build/\n")
    (repo / "notes.txt").write_text("see REF_L_%s.nxs.h5\n" % LEAK_RUNS[0])
    _git(repo, "add", ".gitignore", "notes.txt")
    _git(repo, "commit", "-q", "-m", "made up")
    with _mode(repo / named, 0o600):
        findings = leak.scan(str(repo), "base", tokens)
        status, _seconds, text = _leg_text(repo, tmp_path)
    assert [(f.place.split(" ", 2)[2], f.kind) for f in findings] == [("notes.txt:1", "run (raw file name)")], findings
    assert status == runner.FAIL and "cannot run" not in text and LEAK_RUNS[0] not in text, text
    assert LEAK_EXPERIMENT not in text, text
    repo = _repo(tmp_path, "ignored-listing")
    (repo / ".gitignore").write_text("build/\n")
    inner = "build/REF_L_%s_x" % LEAK_RUNS[1]
    (repo / inner).mkdir(parents=True)
    (repo / inner / "f").write_text("made up\n")
    _git(repo, "add", ".gitignore")
    _git(repo, "add", "-f", "%s/f" % inner)
    _git(repo, "commit", "-q", "-m", "made up")
    with _mode(repo / inner, 0o311):
        findings = leak.scan(str(repo), "base", tokens)
        status, _seconds, text = _leg_text(repo, tmp_path)
    assert [f.kind for f in findings] == ["run (raw file name)"], findings
    assert status == runner.FAIL and "cannot run" not in text and LEAK_RUNS[1] not in text, text


@pytest.mark.timeout(60)
@pytest.mark.parametrize("setting", [("LANGUAGE", "de"), ("LC_ALL", "fr_FR.UTF-8")], ids=["de", "fr"])
def test_the_verdict_does_not_depend_on_the_language(tmp_path, isolated_git, monkeypatch, setting):
    """T46 (K21 v2, B1.3): an untracked file in a directory that cannot be listed, with git speaking German and French:
    the leg cannot run, as in the default locale. The test first shows that git on this host answers differently under
    that setting; where it does not, the value is not run (skipped, never passed)."""
    from gate import leak

    _no_superuser()
    tokens = _tokens(tmp_path)
    repo = _repo(tmp_path, "language")
    (repo / "u").mkdir()
    (repo / "u" / "g.txt").write_text("made up\n")
    name, value = setting
    with _mode(repo / "u", 0o311):
        def said(extra):
            env = dict(os.environ, **ISOLATED_GIT)
            env.pop("LANGUAGE", None)
            env.pop("LC_ALL", None)
            env.update(extra)
            return subprocess.run(["git", "-C", str(repo), "ls-files", "--others", "--exclude-standard"],
                                  capture_output=True, text=True, env=env).stderr
        if said({name: value}) == said({}):
            pytest.skip("git on this host does not answer differently with %s=%s: not run" % (name, value))
        monkeypatch.setenv(name, value)
        _refused(leak, repo, tokens, "u")
        status, _seconds, text = _leg_text(repo, tmp_path)
    from gate import runner

    assert status == runner.FAIL and "cannot run" in text and "u/" in text, text

