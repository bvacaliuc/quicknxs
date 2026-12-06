"""The program's ground truth (K2, B9): QuickNXS's own LIQREF path, ``quicknxs/liqref/adapter.py``, reproduces the
campaign reference, row by row.

For every row of the reference's manifest the recipe is made from the row's reference recipe: its runs, its settings
(the plotting switch and the four path settings left out, ``LEFT_TO_THE_ADAPTER``: the adapter sets them; the runs and
the experiment the settings hold are passed, and the adapter refuses them if they disagree with the recipe's), its
experiment, the raw runs from the facility's directory of that experiment, and the direct beams from the copies the
seat's cache verified. It is reduced through ``reduce_recipe``. Each returned set of arrays is written as the library
writes a data block (Q, R, dR, dQ, tab-separated, numpy's default format: the plan's V3) and K1's comparison
(``gate/truth.py``, ``compare_row``) holds the combined curve and every angle to the recipe's hashes, so a row reads
identical where the arrays are the library's to the last bit and equal to nine digits where they are not.

The leg uses K1's rows machinery as it is (``gate/rows.py``): its preconditions, the reference's self-check, the
scratch directory, the spawned workers under the reference build's run conditions, the bound on a row and the
decision on a host fault. A failure names the manifest row and the curve (K1's comparison), or the row and what the
reduction left (this module); what a row raised is told by the machinery, which leaves out every number of four digits
or more and every experiment.

A row also fails, naming the row, if its reduction left a figure open, left a file in the row's directory (before the
files for the comparison are written), in the direct-beam directory or in the working directory, or let anything
reach the standard output. What the library writes to the standard error (numpy's warnings) is taken and not shown,
as K1's leg does; it is no failure.
"""
import contextlib
import io
import json
import os

from gate import rows, truth
from gate.runner import LegResult

LEFT_TO_THE_ADAPTER = ("plotON", "_Spath_override", "_BINpath_override", "_NEXUSpathRB_override", "_DBpath_override")


def write_block(path, curve):
    """The curve's Q, R, dR, dQ as the library writes a data block: four columns, tab-separated, numpy's default
    format."""
    import numpy

    numpy.savetxt(path, numpy.column_stack((curve.Q, curve.R, curve.dR, curve.dQ)), delimiter="\t")


def recipe_of(reference, mount, beams):
    """The adapter's recipe for one reference recipe (a dict read from the reference)."""
    from quicknxs.liqref.adapter import Recipe

    settings = {name: value for name, value in reference["config"].items() if name not in LEFT_TO_THE_ADAPTER}
    return Recipe(runs=list(reference["runs"]), settings=settings, experiment=reference["ipts"],
                  raw_directory=os.path.join(mount, reference["ipts"], "nexus"), direct_beam_directory=beams)


def reduce_row(row):
    """Reduce one manifest row (a ``rows.Row``) through the adapter and compare its curves; return (outcome, detail).
    What the adapter raises is not caught here: the machinery classifies it, its causes included."""
    with open(row.recipe, encoding="utf-8") as handle:
        reference = json.load(handle)
    beams = os.path.join(row.cache, "direct-beam", reference["ipts"])
    for beam in reference["direct_beam"]:
        copy = os.path.join(beams, beam["name"])
        if not os.path.isfile(copy) or truth._sha1(copy) != beam["sha1"]:
            return "cannot", "manifest row %d: a direct-beam copy in the cache is missing or not the recorded one" % (
                row.number)
    out = os.path.join(row.scratch, "program-row-%02d" % row.number)
    os.makedirs(out)
    import matplotlib.pyplot as plt

    from quicknxs.liqref.adapter import reduce_recipe

    figures, beams_before, here_before = plt.get_fignums(), sorted(os.listdir(beams)), sorted(os.listdir("."))
    printed, warned = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(printed), contextlib.redirect_stderr(warned):
        result = reduce_recipe(recipe_of(reference, row.mount, beams))
    problems = []
    if plt.get_fignums() != figures:
        problems.append("left a figure open")
    if printed.getvalue():
        problems.append("let the library print on the standard output")
    if os.listdir(out):
        problems.append("left a file in the row's directory")
    if sorted(os.listdir(beams)) != beams_before:
        problems.append("left a file in the direct-beam directory")
    if sorted(os.listdir(".")) != here_before:
        problems.append("left a file in the working directory")
    if problems:
        return "not contained", "manifest row %d: the program's reduction %s" % (row.number, "; ".join(problems))
    expected = reference["expected"]
    combined = os.path.join(out, "combined.dat")
    write_block(combined, result.combined)
    files = [("combined", combined, expected["combined"])]
    angles = {angle.position: angle for angle in result.angles}
    for part in expected["per_angle"]:
        path = os.path.join(out, "angle-%d.dat" % part["position"])
        angle = angles.get(part["position"])
        if angle is not None and angle.run == part["run"]:
            write_block(path, angle)
        files.append(("angle %d" % part["position"], path, part))
    return truth.compare_row(row.number, files)


def run_leg(ctx):
    reference, _cache, _mount = rows.preconditions(ctx)
    problem = truth.self_check(truth.reference_hashes(reference))
    if problem:
        return LegResult(False, problem)
    return rows.leg(ctx, reduce_row)
