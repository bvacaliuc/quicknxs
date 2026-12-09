"""The ground truth from the stored files (K4, B11): each reference row's stored file, opened by QuickNXS's reader
(``quicknxs/liqref/reduced_file.py``) with nothing but the row's raw directory and the cache's verified direct-beam
copies, gives the row's recipe and, reduced through K2's adapter, the reference's numbers.

For every row of the manifest: the stored file the row's recipe names as its source (``source_header``, a path under
the facility's mount), its direct-beam copies in the seat's cache first held to the recipe's hashes (a copy missing or
not the recorded one: the row cannot run, as K1's and K2's legs say), is read under the gate's mount for the
instrument (the part of the path after ``/REF_L/``,
joined to the row's mount). The opened recipe is held to the row's recipe: its runs; the lists it completed, against
the completions the recipe records (``repairs``, "<setting> <before>-><after>"), none where it records none; and its
settings, against the recipe's but for the seven the adapter sets and for REFERENCE_OWN, which the reference's own
tool wrote into its recipes. A row whose opened file differs in any of the three
fails as "differs from the recipe", naming the manifest row and which of the three, and no value. Otherwise the opened
recipe is reduced through the adapter and each curve is written and compared as K2's leg does (``program_truth``,
``truth.compare_row``). K1's rows machinery runs the rows, decides a host's fault, and tells what a row raised with
every number of four digits or more and every experiment left out.
"""
import contextlib
import io
import json
import os
import re

from gate import program_truth, rows, truth
from gate.runner import LegResult

_COMPLETED = re.compile(r"had (\d+) entries for (\d+) runs")
# The settings a reference recipe holds by the reference's own choice, not as its stored file wrote them: its `select`
# writes `subname="_reference"` into every recipe (the reference's scripts/ground_truth_reference.py, `select`, beside
# RBnum, experiment_id, Sname and plotON). `subname` names output files only, and the adapter saves none. Observed on
# the 45 rows: the stored files hold another subname, and no other setting differs.
REFERENCE_OWN = ("subname",)


def stored_file(source, mount):
    """The stored file's path under the gate's mount, or None if the source names no file under an instrument's
    directory."""
    marker = "/%s/" % os.path.basename(mount.rstrip("/"))
    if marker not in source:
        return None
    return os.path.join(mount, source.split(marker, 1)[1])


def completions(opened):
    """The completions the reader made, as the reference records them: "<setting> <before>-><after>"."""
    found = []
    for note in opened.notes:
        if note.kind == "a list completed":
            match = _COMPLETED.search(note.sentence)
            found.append("%s %s->%s" % (note.about, match.group(1), match.group(2)))
    return sorted(found)


def reduce_row(row):
    """Open, hold to the recipe, reduce and compare one manifest row; return (outcome, detail)."""
    from quicknxs.liqref.adapter import OWNED, reduce_recipe
    from quicknxs.liqref.reduced_file import open_reduced_file

    with open(row.recipe, encoding="utf-8") as handle:
        reference = json.load(handle)
    label = "manifest row %d" % row.number
    beams = os.path.join(row.cache, "direct-beam", reference["ipts"])
    for beam in reference["direct_beam"]:
        copy = os.path.join(beams, beam["name"])
        if not os.path.isfile(copy) or truth._sha1(copy) != beam["sha1"]:
            return "cannot", "%s: a direct-beam copy in the cache is missing or not the recorded one" % label
    path = stored_file(reference.get("source_header") or "", row.mount)
    if path is None:
        return "cannot", "%s: the recipe names no stored file under the instrument's directory" % label
    opened = open_reduced_file(path, os.path.join(row.mount, reference["ipts"], "nexus"), beams)
    differs = []
    if opened.recipe.runs != [int(run) for run in reference["runs"]]:
        differs.append("runs")
    if completions(opened) != sorted(reference.get("repairs") or []):
        differs.append("completions")
    left = set(OWNED) | set(REFERENCE_OWN)
    if {key: value for key, value in opened.recipe.settings.items() if key not in left} != \
            {key: value for key, value in reference["config"].items() if key not in left}:
        differs.append("settings")
    if differs:
        return "differs from the recipe", "%s: the opened file differs from the recipe in its %s" % (
            label, ", ".join(differs))
    out = os.path.join(row.scratch, "file-row-%02d" % row.number)
    os.makedirs(out)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        result = reduce_recipe(opened.recipe)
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
