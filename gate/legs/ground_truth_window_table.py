"""Leg `ground-truth-window-table` (K7, B11): for every reference row, the window's reduction table shows the row's
recipe, cell by cell, as the leg reads it; an angle moved up and down there leaves the recipe the given one; and each
position's curve through the window is the reference's (gate/table_truth.py). Ordered after K9's leg and before the
leak leg. Steps 3 and 5 of B11 (the first factor doubled) wait on step 0's stop."""
from gate import table_truth, window_truth

NAME = "ground-truth-window-table"
ORDER = 36


def run(ctx):
    return window_truth.run_leg(ctx, table_truth.table_row)
