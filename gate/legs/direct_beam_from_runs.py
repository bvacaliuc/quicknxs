"""Leg `direct-beam-from-runs` (K14, B10): the direct beam QuickNXS makes from the reference's cadmium series, and from
its first run alone, equals what the library's maker writes from the same runs (gate/made_truth.py). Ordered after the
other legs that reduce and before the leak leg."""
from gate import made_truth

NAME = "direct-beam-from-runs"
ORDER = 31


def run(ctx):
    return made_truth.run_leg(ctx)
