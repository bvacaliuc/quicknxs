"""Leg `ground-truth-window-bands` (K9, B11): for every reference row, the window shows each position's bands from the
row's recipe; the last position's peak moved by one pixel with the window's own mouse handler changes the recipe in
that position's two numbers alone, and the reduction then is not the reference's; moved back, every position gives
the reference's numbers through the window, each row reduced twice (gate/bands_truth.py). Ordered after K11's leg and
before the leak leg."""
from gate import bands_truth, window_truth

NAME = "ground-truth-window-bands"
ORDER = 35


def run(ctx):
    return window_truth.run_leg(ctx, bands_truth.bands_row)
