"""The ground-truth leg (B3): the environment reproduces the campaign reference.

For every row of the reference's manifest, the row's recipe is reduced through the library's ``reduce_from_file``
in this environment, into a scratch directory outside the repository and outside the mount, with every path setting
explicit and the direct-beam files taken from the copies the seat's cache verified (never the mount's copy). The data
block of the combined file and of each angle's file is compared with the recipe's hashes by the reference's rule:
comment and blank lines left out; at full precision, the line as written; at nine digits, each value written as
``%.9e`` (nine decimals of the mantissa); each hash the first 16 hex digits of a SHA-1. Identical, or equal to nine
digits, passes. Anything else fails and names the manifest row and the file, never an experiment, a sequence or a
run.

This leg calls the library directly and stays as it is: the program's own LIQREF path gets a leg of its own, so that
a difference shows whether the environment or the program made it. The comparison is the gate's own; before it is
used, it is held to the reference's script on a made-up file (``self_check``).
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import tempfile
from pathlib import Path

from gate import rows
from gate.runner import CannotRun, LegResult

SELF_CHECK_ROWS = ("# made up\n", "1.234567891234e-02  5.678912345678e-01  1.0e-03\n", "\n",
                   "-2.5e+00\t3.141592653589793\t0\n")


def data_hashes(path):
    """(full-precision hash, nine-digit hash, rows) of the data block of a reduced file."""
    full, nine, rows = hashlib.sha1(), hashlib.sha1(), 0
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            full.update(line.encode())
            nine.update((" ".join("%.9e" % float(value) for value in line.split()) + "\n").encode())
            rows += 1
    return full.hexdigest()[:16], nine.hexdigest()[:16], rows


def compare_row(number, files):
    """``files`` is a list of (label, path, expected) with ``expected`` holding ``data_sha1`` and
    ``data_sha1_9digits``. Returns (outcome, message): ("identical", None), ("equal to nine digits", None) or
    ("mismatch", what differs)."""
    worst, differing = "identical", []
    for label, path, expected in files:
        if not os.path.isfile(path):
            differing.append("%s file: not written" % label)
            continue
        full, nine, _rows = data_hashes(path)
        if full == expected["data_sha1"]:
            continue
        if nine == expected["data_sha1_9digits"]:
            worst = "equal to nine digits"
            continue
        differing.append("%s file: differs beyond nine digits" % label)
    if differing:
        return "mismatch", "manifest row %d: %s" % (number, "; ".join(differing))
    return worst, None


def self_check(reference_hashes):
    """None if ``reference_hashes`` (the reference script's function) agrees with ``data_hashes`` on a made-up file;
    else what disagrees."""
    with tempfile.TemporaryDirectory(prefix="quicknxs-gate-self-check-") as directory:
        path = os.path.join(directory, "made-up.dat")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("".join(SELF_CHECK_ROWS))
        ours, theirs = data_hashes(path), tuple(reference_hashes(path))
    if ours != theirs:
        return "self-check: the gate's hash %r disagrees with the reference script's %r on a made-up file" % (
            ours, theirs)
    return None


def reference_hashes(reference):
    """The reference script's ``data_hashes``, loaded from the exported reference."""
    script = os.path.join(reference, "scripts", "ground_truth_reference.py")
    if not os.path.isfile(script):
        raise CannotRun("the reference has no scripts/ground_truth_reference.py to hold the comparison to")
    spec = importlib.util.spec_from_file_location("gate_reference_script", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.data_hashes


def _sha1(path):
    digest = hashlib.sha1()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def reduce_row(row):
    """Reduce one manifest row (a ``rows.Row``) with the library in this process and compare its files; return
    (outcome, detail). What the library raises is not caught here: the machinery classifies it (gate/rows.py)."""
    with open(row.recipe, encoding="utf-8") as handle:
        recipe = json.load(handle)
    beams = os.path.join(row.cache, "direct-beam", recipe["ipts"])
    for beam in recipe["direct_beam"]:
        copy = os.path.join(beams, beam["name"])
        if not os.path.isfile(copy) or _sha1(copy) != beam["sha1"]:
            return "cannot", "manifest row %d: a direct-beam copy in the cache is missing or not the recorded one" % (
                row.number)
    out = os.path.join(row.scratch, "row-%02d" % row.number)
    os.makedirs(out)
    settings = os.path.join(out, "settings.json")
    with open(settings, "w", encoding="utf-8") as handle:
        json.dump(recipe["config"], handle)
    nexus = os.path.join(row.mount, recipe["ipts"], "nexus")
    override = {"_Spath_override": out, "_BINpath_override": out, "_DBpath_override": beams,
                "_NEXUSpathRB_override": nexus, "subname": "_reference", "plotON": False}
    import matplotlib.pyplot as plt

    import quicknxs.liqref_engine  # noqa: F401 -- makes QuickNXS's copy of the library `lr_reduction`
    from lr_reduction.new_reduction_from_file import reduce_from_file

    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            reduce_from_file(run_array=recipe["runs"], setting_file=settings, experiment_id=recipe["ipts"],
                             datapath=Path(nexus), override_params=override, plot=False, save_json=False,
                             check_for_prior=False, save_pdf_summary=False)
    finally:
        plt.close("all")
    sequence, expected = recipe["sequence"], recipe["expected"]
    files = [("combined", os.path.join(out, "REFL_%s_combined_reference.dat" % sequence), expected["combined"])]
    for part in expected["per_angle"]:
        name = "REFL_%s_%d_%d_reference.dat" % (sequence, part["position"], part["run"])
        files.append(("angle %d" % part["position"], os.path.join(out, name), part))
    return compare_row(row.number, files)


def run_leg(ctx):
    reference, _cache, _mount = rows.preconditions(ctx)
    problem = self_check(reference_hashes(reference))
    if problem:
        return LegResult(False, problem)
    return rows.leg(ctx, reduce_row)
