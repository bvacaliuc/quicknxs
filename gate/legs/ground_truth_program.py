"""Leg `ground-truth-program` (K2, B9): QuickNXS's own LIQREF path reproduces the campaign reference, row by row
(gate/program_truth.py). It runs after K1's library-direct leg, which is not changed: if both fail, it is the
environment or the node; if only this one fails, it is the program."""
from gate import program_truth

NAME = "ground-truth-program"
ORDER = 25


def run(ctx):
    return program_truth.run_leg(ctx)
