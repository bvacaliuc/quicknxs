"""Pins of the campaign gate and of the environment it guards (the work order liqref-engine-environment).

None of these reads the facility mount or the campaign's reference: the repository's CI has neither. What needs
them is a leg of the gate (`pixi run gate`).
"""
import os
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
