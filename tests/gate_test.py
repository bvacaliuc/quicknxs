"""Pins of the campaign gate and of the environment it guards (the work order liqref-engine-environment).

None of these reads the facility mount or the campaign's reference: the repository's CI has neither. What needs
them is a leg of the gate (`pixi run gate`).
"""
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
    """T1 (B1(b)): the new workflow's modules import in this environment and the library reports a version."""
    report = environment.in_child(environment.LIBRARY_MODULES, versions=[environment.LIBRARY])
    assert report["error"] is None, report["error"]
    version = report["versions"][environment.LIBRARY]
    assert isinstance(version, str) and version, version


def test_library_import_loads_no_mantid():
    """T2 (B11): importing the new workflow's modules loads no Mantid module."""
    report = environment.in_child(environment.LIBRARY_MODULES)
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
def _git(directory, *args):
    command = ("git", "-C", str(directory), "-c", "user.name=gate test", "-c", "user.email=gate@example.invalid",
               "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false") + args
    return subprocess.run(command, capture_output=True, text=True, timeout=30, check=True).stdout


def test_listing_needs_no_display():
    """T3 (B4): with no Qt platform, display or Wayland display set, the test listing exits 0 and lists tests."""
    env = {name: value for name, value in os.environ.items()
           if name not in ("QT_QPA_PLATFORM", "DISPLAY", "WAYLAND_DISPLAY")}
    result = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
                            cwd=REPO, env=env, capture_output=True, text=True, timeout=80)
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


def _facility(tmp_path, release="3.1.0", python="3.11.0", numpy="1.26.4"):
    """A made-up facility interpreter: prints the release, its Python and its numpy, whatever it is asked."""
    script = tmp_path / "facility-python"
    script.write_text("#!/bin/sh\necho %s\necho %s\necho %s\n" % (release, python, numpy))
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
    """T8 (B2): the four facts and both environments' interpreter and numpy, in order; a wall time on each leg's
    line; an unreadable upstream tip is printed as such and the legs still run."""
    import platform

    import numpy

    url, tip = _upstream(tmp_path)
    legs = _legs(tmp_path / "legs", ("first", 10, "pass"), ("second", 20, "fail"))
    status, text = _run_gate(_context(tmp_path, upstream=url, release="3.1.0", python="3.11.7", numpy="1.26.9"),
                             legs)
    lines = text.splitlines()
    labels = [line.split(":")[0].strip() for line in lines[:7]]
    assert labels == ["facts", "facility release", "expected numbers built under", "library commit in pixi.lock",
                      "upstream exp", "this environment", "facility environment"], text
    assert lines[1].endswith("3.1.0") and lines[2].endswith("3.1.0")
    assert lines[3].endswith("a" * 40) and lines[4].endswith(tip)
    assert lines[5].endswith("python %s, numpy %s" % (platform.python_version(), numpy.__version__))
    assert lines[6].endswith("python 3.11.7, numpy 1.26.9")
    for name in ("first", "second"):
        assert re.search(r"\(\d+\.\d s\)", _leg_line(text, name)), text
    other = tmp_path / "other"
    status, text = _run_gate(_context(other, upstream=str(tmp_path / "no-such-upstream")),
                             _legs(other / "legs", ("first", 10, "pass")))
    assert "upstream exp: unreadable" in text
    assert _leg_line(text, "first").startswith("leg first: PASS") and status == 0, text


def test_host_error_is_not_a_verdict(tmp_path):
    """T14 (B10): an input or output error on the mount is reported as a host error with the directory, and the
    gate exits non-zero without a verdict on the subject."""
    import errno

    from gate import runner

    legs = _legs(tmp_path / "legs", ("first", 10, "pass"), ("second", 20, "host"))
    status, text = _run_gate(_context(tmp_path), legs)
    assert status != 0
    line = _leg_line(text, "second")
    assert line.startswith("leg second: HOST ERROR") and "/made/up/mount/directory" in line and "FAIL" not in line
    assert "no verdict" in text.splitlines()[-1]
    error = OSError(errno.EIO, "Input/output error", "/made/up/mount/run.nxs.h5")
    assert isinstance(runner.host_error(error, "/made/up/mount"), runner.HostError)
    assert runner.host_error(FileNotFoundError(errno.ENOENT, "missing", "/made/up/mount/run.nxs.h5"),
                             "/made/up/mount") is None
    assert runner.host_error(OSError(errno.EIO, "Input/output error", "/elsewhere/file"), "/made/up/mount") is None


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
