"""The ground truth from staged direct beams (K5, B10): each reference row's direct-beam copies, read as objects by
QuickNXS (``quicknxs/liqref/direct_beam.py``) and staged, give the reference's numbers through K2's adapter.

For every row of the manifest: each direct-beam file the row's recipe names is read from the copies the seat's cache
verified, with the recipe's hash as its record; its case must be "verified", and its direct pixel, detector angle and
source runs must be the texts the recipe records. The objects are staged into the row's scratch directory and the row
is reduced through the adapter with that directory as its direct-beam directory; each curve is written and compared as
K2's leg does (``program_truth.write_block``, ``truth.compare_row``). A failure names the manifest row and which of
these did not hold, and never an experiment, a run, a file's name or a value; what a row raised is told by K1's rows
machinery, which leaves out every number of four digits or more and every experiment.
"""
import contextlib
import io
import json
import os

from gate import program_truth, rows, truth
from gate.runner import LegResult


def reduce_row(row):
    """Read, tell, stage, reduce and compare one manifest row; return (outcome, detail)."""
    from quicknxs.liqref import direct_beam
    from quicknxs.liqref.adapter import OWNED, Recipe, reduce_recipe

    with open(row.recipe, encoding="utf-8") as handle:
        reference = json.load(handle)
    label = "manifest row %d" % row.number
    cache = os.path.join(row.cache, "direct-beam", reference["ipts"])
    beams, problems = [], []
    for entry in reference["direct_beam"]:
        try:
            answer = direct_beam.tell(direct_beam.Record(entry["name"], sha1=entry["sha1"]), cache)
        except direct_beam.LiqrefError as error:
            # the error's type only: its text may name a file (B10, v3)
            return "not as recorded", "%s: a direct beam could not be read (%s)" % (
                label, type(error.__cause__ or error).__name__)
        if answer.case != "verified":
            problems.append("a direct beam's case is not verified")
            continue
        read = answer.beam
        if (read.header.get("db_pixel"), read.header.get("tthd"), read.db_runs) != \
                (entry["db_pixel"], entry["tthd"], entry["db_runs"]):
            problems.append("a direct beam's pixel, angle or source runs are not the recipe's")
        beams.append(read)
    if problems:
        return "not as recorded", "%s: %s" % (label, "; ".join(sorted(set(problems))))
    staged = os.path.join(row.scratch, "beams-row-%02d" % row.number)
    os.makedirs(staged)  # the row's own staging directory: `stage` makes none (B8, v2)
    direct_beam.stage(beams, staged)
    settings = {key: value for key, value in reference["config"].items() if key not in OWNED}
    recipe = Recipe(runs=list(reference["runs"]), settings=settings, experiment=reference["ipts"],
                    raw_directory=os.path.join(row.mount, reference["ipts"], "nexus"), direct_beam_directory=staged)
    out = os.path.join(row.scratch, "beam-row-%02d" % row.number)
    os.makedirs(out)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        result = reduce_recipe(recipe)
    expected = reference["expected"]
    combined = os.path.join(out, "combined.dat")
    program_truth.write_block(combined, result.combined)
    files = [("combined", combined, expected["combined"])]
    angles = {angle.position: angle for angle in result.angles}
    for part in expected["per_angle"]:
        target = os.path.join(out, "angle-%d.dat" % part["position"])
        angle = angles.get(part["position"])
        if angle is not None and angle.run == part["run"]:
            program_truth.write_block(target, angle)
        files.append(("angle %d" % part["position"], target, part))
    return truth.compare_row(row.number, files)


def run_leg(ctx):
    reference, _cache, _mount = rows.preconditions(ctx)
    problem = truth.self_check(truth.reference_hashes(reference))
    if problem:
        return LegResult(False, problem)
    return rows.leg(ctx, reduce_row)
