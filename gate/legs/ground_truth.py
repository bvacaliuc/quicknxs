"""Leg `ground-truth`: the environment reproduces the campaign reference at nine digits (gate/truth.py)."""
from gate import truth

NAME = "ground-truth"
ORDER = 20


def run(ctx):
    return truth.run_leg(ctx)
