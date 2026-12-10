"""Leg `ground-truth-window-failures` (K12, B8): for every reference row, three of R9's four failure cases made through
the window's model: a run the library cannot reduce is left out and named, the other angles reduce to the leg's own
call; a background of one band beside the peak leaves its angle out before the library; a setting the library does not
know is dropped and said, and every curve is the reference's (gate/failures_truth.py). Each row is made by K7's leg's
own harness (gate/table_truth.py, `window_row`). Ordered after K8's leg and before the leak leg."""
from gate import failures_truth, window_truth

NAME = "ground-truth-window-failures"
ORDER = 38


def run(ctx):
    return window_truth.run_leg(ctx, failures_truth.failures_row)
