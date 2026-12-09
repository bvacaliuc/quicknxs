"""Leg `ground-truth-window` (K20, B8): QuickNXS's own window, answering each LIQREF run of a manifest row from its
model through the seam, shows the campaign reference's curve for that run and reduces the row's sequence once
(gate/window_truth.py). Ordered after the `magref` leg and before the leak leg."""
from gate import window_truth

NAME = "ground-truth-window"
ORDER = 32


def run(ctx):
    return window_truth.run_leg(ctx)
