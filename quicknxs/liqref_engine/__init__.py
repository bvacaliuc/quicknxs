"""The LIQREF engine: the scientists' library `lr_reduction`, copied, at one commit of its upstream branch `exp`.

The copy (``lr_reduction/`` beside this file) holds the library's ``__init__.py``, the new workflow's nine modules,
its ``settings.json`` and its licence, byte for byte as they are at ``COMMIT``; ``FILES`` records each file's path
upstream and its git blob id, and the test suite holds every file to its id without a network. The modules name each
other ``lr_reduction``, so importing this package makes the copy importable under that name. If an ``lr_reduction``
from another place is already loaded in the process, the import raises and names both places: two libraries in one
process would answer for each other unseen.

To follow a later commit of ``exp``: copy the files again at that commit, update ``COMMIT`` and ``FILES``, and let the
gate's ground-truth leg decide (doc/liqref-engine-environment.md). Never edit a copied file: a copy that is not byte
for byte its source cannot be held to it.
"""
import importlib.util
import os
import sys

UPSTREAM = "https://github.com/neutrons/LiquidsReflectometer.git"
COMMIT = "bb0b41eb85448683e4f7e55d339c008de8f4c81f"
NAME = "lr_reduction"
COPY = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAME)
# name in the copy: (path upstream at COMMIT, git blob id)
FILES = {
    "__init__.py": ("src/lr_reduction/__init__.py", "cc5c4537e8011252cde38009b671085f4feec2b6"),
    "binary_processing.py": ("src/lr_reduction/binary_processing.py", "8820b66e27b3a49a98e166f23bbc827e1cc9de85"),
    "direct_beam_maker.py": ("src/lr_reduction/direct_beam_maker.py", "d836dc011f134a1c8cddb6aa2769ad97189a0c9c"),
    "new_reduction_from_file.py": ("src/lr_reduction/new_reduction_from_file.py",
                                   "f4843aca26ffc1f30b2267425fa63f601b4204a8"),
    "nr_reduction_calc.py": ("src/lr_reduction/nr_reduction_calc.py", "7d10e87b2728c69bf7d94bd5448e667273917b01"),
    "nr_reduction_config.py": ("src/lr_reduction/nr_reduction_config.py", "15fbdc8f5d7ab90c7741506ed6a490479d4b2596"),
    "nr_tools.py": ("src/lr_reduction/nr_tools.py", "a3bc0e686ac08c00df476ff2705142da837fb071"),
    "reduction_choices.py": ("src/lr_reduction/reduction_choices.py", "ff3f20b4e7cd68473bf17986bd61106dffb2fc9d"),
    "save_reduced_data.py": ("src/lr_reduction/save_reduced_data.py", "89a4f842463593f4f57379420cae5d8a7704be53"),
    "settings.json": ("src/lr_reduction/settings.json", "29fa998a1de66d81848062a4281cdfbd0519ec63"),
    "user_defined_function.py": ("src/lr_reduction/user_defined_function.py",
                                 "7076a982e4ad835adb5c1d1b4c2255cd0a66cc26"),
    "LICENSE": ("LICENSE", "9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc"),
}


def _where(module):
    path = getattr(module, "__file__", None)
    return os.path.dirname(os.path.abspath(path)) if path else repr(module)


def _install():
    """The copy, loaded as ``lr_reduction`` (once per process)."""
    loaded = sys.modules.get(NAME)
    if loaded is not None:
        where = _where(loaded)
        if os.path.realpath(where) != os.path.realpath(COPY):
            raise ImportError("%s is already loaded from %s; QuickNXS's copy of it is %s, and the two cannot share "
                              "one process" % (NAME, where, COPY))
        return loaded
    spec = importlib.util.spec_from_file_location(NAME, os.path.join(COPY, "__init__.py"),
                                                  submodule_search_locations=[COPY])
    module = importlib.util.module_from_spec(spec)
    sys.modules[NAME] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[NAME]
        raise
    return module


lr_reduction = _install()
