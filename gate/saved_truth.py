"""The ground truth through a saved file (K6, B8): each manifest row reduced through K2's adapter with its files kept,
saved by ``quicknxs/liqref/export.py``, and the saved files held to the row's hashes three ways.

For every row, inside K1's rows machinery: the row's direct-beam copies are held to the recipe's hashes, as K4's leg
holds them; the recipe (``program_truth.recipe_of``) is reduced with ``keep_files``; ``export.save`` writes the files
into a directory of the row's scratch, whose listing is then the names returned and no other. Then:

- **saved:** the saved combined file and each saved angle's file are held to the row's hashes by K1's comparison;
- **opened again:** the saved combined file is opened by K4's reader with the row's raw directory and the cache's
  direct-beam copies; its runs are the row's and its writer is stated; what was opened is reduced through the
  adapter, and each curve is written and held to the row's hashes as K4's leg does;
- **through the library:** the saved combined file is the settings file of the library's ``reduce_from_file``, with
  the row's runs and experiment, the four switches off as K1's leg has them, and ``overrides(out, beams, nexus)``: the
  four path settings (the save and binary folders a directory of the row's scratch that is not the one saved into),
  ``subname`` and ``plotON``, as K1's leg gives them. The files it writes are held to the row's hashes.

The directory saved into still holds the names of the save and no other. A row's outcome is the first of the three
comparisons that does not pass, its detail naming it after the manifest row; else the weaker of the passing outcomes.
A failure names no experiment, sequence or run.
"""
import contextlib
import io
import json
import os
from pathlib import Path

from gate import program_truth, rows, truth
from gate.runner import LegResult

WHICH = ("saved", "opened again", "through the library")


def overrides(out, beams, nexus):
    """The library's overrides for ``reduce_from_file`` (as K1's leg gives them): the save and binary folders ``out``,
    the direct-beam and raw directories, the subname of the files it writes, and no plotting."""
    return {"_Spath_override": out, "_BINpath_override": out, "_DBpath_override": beams,
            "_NEXUSpathRB_override": nexus, "subname": "_reference", "plotON": False}


def told(number, which, compared):
    """(outcome, detail) of one comparison, its detail naming the manifest row and which comparison."""
    outcome, detail = compared
    if outcome in rows.PASSING:
        return outcome, None
    said = (detail or outcome).split(": ", 1)[-1] if detail and detail.startswith("manifest row") else (detail or
                                                                                                         outcome)
    return outcome, "manifest row %d, %s: %s" % (number, which, said)


def _curves(out, label, result, expected):
    """K2's leg's way: each curve of ``result`` written as the library writes a data block, with its expected hashes."""
    os.makedirs(out)
    combined = os.path.join(out, "combined.dat")
    program_truth.write_block(combined, result.combined)
    files = [("combined", combined, expected["combined"])]
    angles = {angle.position: angle for angle in result.angles}
    for part in expected["per_angle"]:
        path = os.path.join(out, "angle-%d.dat" % part["position"])
        angle = angles.get(part["position"])
        if angle is not None and angle.run == part["run"]:
            program_truth.write_block(path, angle)
        files.append(("angle %d" % part["position"], path, part))
    return files


def reduce_row(row):
    """Save one manifest row and hold the saved files to its hashes three ways; return (outcome, detail). What the
    adapter, the export or the library raises is not caught here: the machinery classifies it."""
    import matplotlib.pyplot as plt

    import quicknxs.liqref_engine  # noqa: F401 -- QuickNXS's copy of the library, as `lr_reduction`
    from lr_reduction.new_reduction_from_file import reduce_from_file
    from quicknxs.liqref import export, reduced_file
    from quicknxs.liqref.adapter import reduce_recipe

    with open(row.recipe, encoding="utf-8") as handle:
        reference = json.load(handle)
    beams = os.path.join(row.cache, "direct-beam", reference["ipts"])
    for beam in reference["direct_beam"]:
        copy = os.path.join(beams, beam["name"])
        if not os.path.isfile(copy) or truth._sha1(copy) != beam["sha1"]:
            return "cannot", "manifest row %d: a direct-beam copy in the cache is missing or not the recorded one" % (
                row.number)
    nexus = os.path.join(row.mount, reference["ipts"], "nexus")
    expected = reference["expected"]
    saved_into = os.path.join(row.scratch, "saved-row-%02d" % row.number)
    os.makedirs(saved_into)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        result = reduce_recipe(program_truth.recipe_of(reference, row.mount, beams), keep_files=True)
        paths = export.save(result, saved_into)
    names = sorted(os.path.basename(path) for path in paths)
    if sorted(os.listdir(saved_into)) != names:
        return "mismatch", "manifest row %d, saved: the directory saved into holds other names than the save's" % (
            row.number)
    files = [("combined", paths[-1], expected["combined"])]
    by_position = {angle.position: path for angle, path in zip(result.angles, paths[:-1])}
    for part in expected["per_angle"]:
        files.append(("angle %d" % part["position"], by_position.get(part["position"], os.path.join(
            saved_into, "absent-%d" % part["position"])), part))
    outcomes = [told(row.number, WHICH[0], truth.compare_row(row.number, files))]
    opened = reduced_file.open_reduced_file(paths[-1], nexus, beams)
    if opened.recipe.runs != list(reference["runs"]) or opened.written_by is None:
        outcomes.append(("mismatch", "manifest row %d, %s: the opened file's runs are not the row's, or its writer "
                         "is not stated" % (row.number, WHICH[1])))
    else:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            again = reduce_recipe(opened.recipe)
        compared = truth.compare_row(row.number, _curves(os.path.join(row.scratch, "opened-row-%02d" % row.number),
                                                         WHICH[1], again, expected))
        outcomes.append(told(row.number, WHICH[1], compared))
    out = os.path.join(row.scratch, "library-row-%02d" % row.number)
    os.makedirs(out)
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            reduce_from_file(run_array=reference["runs"], setting_file=paths[-1], experiment_id=reference["ipts"],
                             datapath=Path(nexus), override_params=overrides(out, beams, nexus), plot=False,
                             save_json=False, check_for_prior=False, save_pdf_summary=False)
    finally:
        plt.close("all")
    sequence = reference["sequence"]
    files = [("combined", os.path.join(out, "REFL_%s_combined_reference.dat" % sequence), expected["combined"])]
    for part in expected["per_angle"]:
        files.append(("angle %d" % part["position"], os.path.join(
            out, "REFL_%s_%d_%d_reference.dat" % (sequence, part["position"], part["run"])), part))
    outcomes.append(told(row.number, WHICH[2], truth.compare_row(row.number, files)))
    if sorted(os.listdir(saved_into)) != names:
        return "mismatch", "manifest row %d, saved: the directory saved into changed after the save" % row.number
    for outcome, detail in outcomes:
        if outcome not in rows.PASSING:
            return outcome, detail
    return ("equal to nine digits" if any(outcome == "equal to nine digits" for outcome, _d in outcomes) else
            "identical"), None


def run_leg(ctx):
    reference, _cache, _mount = rows.preconditions(ctx)
    problem = truth.self_check(truth.reference_hashes(reference))
    if problem:
        return LegResult(False, problem)
    return rows.leg(ctx, reduce_row)
