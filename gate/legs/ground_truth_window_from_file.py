"""Leg `ground-truth-window-from-file` (K11, B10): each reference row's stored file, opened by the window's own "Load
Extraction" with a model given the row's raw directory and the cache's direct-beam copies, gives the reference's
numbers through the window, each row reduced once (gate/window_truth.py, `window_row_from_file`). Ordered after K20's
leg and before the leak leg. It does not ask the library for its own directories: the Developer's G1 does."""
from gate import window_truth

NAME = "ground-truth-window-from-file"
ORDER = 33


def run(ctx):
    return window_truth.run_leg(ctx, window_truth.window_row_from_file)
