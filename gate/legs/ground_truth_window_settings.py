"""Leg `ground-truth-window-settings` (K8, B9): for every reference row, the window's panel of the sequence's settings
shows the row's recipe, widget by widget, as the leg reads it; each setting changed through its widget gives through
the window what K2's reduction of the leg's own changed copy gives; put back, each position's curve through the window
is the reference's (gate/settings_truth.py), the row made by K7's leg's own harness (gate/table_truth.py,
`window_row`). Ordered after K7's leg and before the leak leg."""
from gate import settings_truth, table_truth, window_truth

NAME = "ground-truth-window-settings"
ORDER = 37


def _row(row):
    from quicknxs.liqref.adapter import reduce_recipe

    def walk(gui, number, given, positions, path_of, compare, scratch):
        return settings_truth.walk(gui, number, given, positions, path_of, reduce_recipe, compare, scratch)

    return table_truth.window_row(row, walk, "settings-row-%02d")


def run(ctx):
    return window_truth.run_leg(ctx, _row)
