"""What the environment must hold and must not: the LIQREF library and its modules, ``orsopy``, no Mantid.

The checks run in a fresh interpreter, so that what this process has already imported does not answer them.
"""
import json
import os
import re
import subprocess
import sys

LIBRARY = "lr_reduction"
# What makes the library importable under its own name: QuickNXS's copy of it (quicknxs/liqref_engine).
LIBRARY_ENTRY = ("quicknxs.liqref_engine",)
# The new workflow's modules: the ones QuickNXS's LIQREF path calls (the plan's V5).
LIBRARY_MODULES = tuple(LIBRARY + "." + name for name in (
    "new_reduction_from_file", "nr_reduction_calc", "nr_reduction_config", "nr_tools", "binary_processing",
    "direct_beam_maker", "save_reduced_data", "reduction_choices", "user_defined_function"))
FORBIDDEN = "mantid"
CHILD_TIMEOUT = 60  # seconds; below the suite's 90

_CHILD = r"""
import importlib, importlib.util, json, sys
sys.path[:0] = %(path)r
report = {"error": None, "versions": {}, "found": {}}
try:
    for name in %(modules)r:
        importlib.import_module(name)
except Exception as error:
    report["error"] = "%%s: %%s" %% (type(error).__name__, error)
for name in %(versions)r:
    module = sys.modules.get(name)
    report["versions"][name] = getattr(module, "__version__", None) if module else None
for name in %(find)r:
    report["found"][name] = importlib.util.find_spec(name) is not None
report["loaded"] = sorted(sys.modules)
print(json.dumps(report))
"""


def in_child(modules=(), versions=(), find=(), extra_path=(), python=None, timeout=CHILD_TIMEOUT):
    """Import ``modules`` in a fresh interpreter, then report the ``__version__`` of ``versions``, whether each name
    of ``find`` can be found, and every module loaded. ``extra_path`` is put first on the child's path."""
    code = _CHILD % {"path": list(extra_path), "modules": list(modules), "versions": list(versions),
                     "find": list(find)}
    env = dict(os.environ, MPLBACKEND="Agg")
    result = subprocess.run([python or sys.executable, "-c", code], capture_output=True, text=True, timeout=timeout,
                            env=env)
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError("the child interpreter failed (%d): %s" % (result.returncode, result.stderr[-2000:]))
    return json.loads(result.stdout.strip().splitlines()[-1])


def forbidden_loaded(loaded):
    """The modules of ``loaded`` that are Mantid's."""
    return [name for name in loaded if name == FORBIDDEN or name.startswith(FORBIDDEN + ".")]


def lock_package_names(text):
    """Every package name a pixi lock file names: its ``name:`` fields and the file names of its package URLs."""
    names = set(re.findall(r"^\s*name:\s*(\S+)\s*$", text, re.MULTILINE))
    for url in re.findall(r"^\s*-?\s*(?:conda|pypi):\s*(\S+)\s*$", text, re.MULTILINE):
        names.add(url.rstrip("/").rsplit("/", 1)[-1])
    return names


def forbidden_in_lock(text):
    """The package names of a lock file that are Mantid's (any package whose name starts with it)."""
    return sorted(name for name in lock_package_names(text) if name.lower().startswith(FORBIDDEN))


def lock_format(text):
    match = re.match(r"version:\s*(\d+)", text)
    return int(match.group(1)) if match else None


def self_package_editable(text):
    """Whether the lock's record of the repository's own package (``- pypi: ./``) says ``editable: true``."""
    match = re.search(r"^- pypi: \./\n((?:  .*\n)+)", text, re.MULTILINE)
    return bool(match) and re.search(r"^  editable: true$", match.group(1), re.MULTILINE) is not None
