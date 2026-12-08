# `quicknxs/liqref_engine/lr_reduction/` — a copy of the scientists' library, not QuickNXS's code

The files in `lr_reduction/` are copied byte for byte from the library `lr_reduction`
(<https://github.com/neutrons/LiquidsReflectometer>), branch `exp`, commit
`bb0b41eb85448683e4f7e55d339c008de8f4c81f`: the package's `__init__.py`, the nine modules of its new workflow,
its `settings.json`, and its licence (`lr_reduction/LICENSE`, the GNU General Public License, version 3), which
covers them. They are the library authors' work and are distributed under that licence.

They are not edited here. `quicknxs/liqref_engine/__init__.py` records each file's upstream path and git blob id
(`FILES`) and makes the copy importable as `lr_reduction`; `tests/gate_test.py::test_copied_files_equal_their_source`
holds every file to its id; the gate holds the ids to upstream at that commit. The copy is excluded from QuickNXS's
lint for the same reason. Why the library is copied rather than installed: `doc/liqref-engine-environment.md`.
