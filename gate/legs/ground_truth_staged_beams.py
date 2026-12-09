"""Leg `ground-truth-staged-beams` (K5, B10): each reference row's direct beams, read as objects, told "verified" and
staged, give the reference's numbers through K2's adapter (gate/beam_truth.py). Ordered after K2's leg and before the
leak leg."""
from gate import beam_truth

NAME = "ground-truth-staged-beams"
ORDER = 28


def run(ctx):
    return beam_truth.run_leg(ctx)
