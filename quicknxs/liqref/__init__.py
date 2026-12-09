"""QuickNXS's LIQREF path without a window: each module here does one thing with the scientists' library and holds no
state of its own. ``adapter`` reduces a recipe to arrays (K2). A later work item without a window adds a module of its
own beside it. ``model`` (K20) defines the window's ``Model``, an object that holds one sequence and what its reduction
gave; the module itself holds none, and the reference to the window's one model is on the window's side, in
``quicknxs/results.py``.
"""
