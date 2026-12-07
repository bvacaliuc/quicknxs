"""Leg `ground-truth-from-file` (K4, B11): each reference row's stored file, opened as a recipe by QuickNXS's reader,
gives the recipe and the reference's numbers (gate/file_truth.py). Ordered after K2's leg and before the leak leg."""
from gate import file_truth

NAME = "ground-truth-from-file"
ORDER = 27


def run(ctx):
    return file_truth.run_leg(ctx)
