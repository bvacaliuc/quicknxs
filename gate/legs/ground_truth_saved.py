"""Leg `ground-truth-saved` (K6, B8): each reference row, reduced with its files kept and saved by QuickNXS, gives the
reference's numbers three ways -- as saved, opened again by K4's reader and reduced, and through the library's
`reduce_from_file` (gate/saved_truth.py). Ordered after K5's leg and before the leak leg."""
from gate import saved_truth

NAME = "ground-truth-saved"
ORDER = 29


def run(ctx):
    return saved_truth.run_leg(ctx)
