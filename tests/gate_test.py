"""Pins of the campaign gate and of the environment it guards (the work order liqref-engine-environment).

None of these reads the facility mount or the campaign's reference: the repository's CI has neither. What needs
them is a leg of the gate (`pixi run gate`).
"""
import os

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
