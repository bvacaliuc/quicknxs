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
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

from gate.runner import CannotRun, HostError, LegResult, host_error

PASSING = ("identical", "equal to nine digits")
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


def preconditions(ctx):
    """(reference, cache, mount) or CannotRun naming what is missing."""
    if not ctx.reference:
        raise CannotRun("QUICKNXS_LIQREF_REFERENCE is not set (the exported campaign reference)")
    if not os.path.isfile(os.path.join(ctx.reference, "reference", "manifest.tsv")):
        raise CannotRun("the reference directory has no reference/manifest.tsv: %s" % ctx.reference)
    if not ctx.cache:
        raise CannotRun("QUICKNXS_LIQREF_CACHE is not set (the expected numbers rebuilt from the reference)")
    if not os.path.isdir(os.path.join(ctx.cache, "direct-beam")):
        raise CannotRun("the cache has no verified direct-beam copies (direct-beam/): %s" % ctx.cache)
    mount = os.path.join(ctx.data_root, "REF_L")
    if not os.path.isdir(mount):
        raise CannotRun("the facility mount is not readable: %s" % mount)
    return ctx.reference, ctx.cache, mount


def manifest_rows(reference):
    """[(row number, recipe path)], numbered from 1 in the manifest's order."""
    with open(os.path.join(reference, "reference", "manifest.tsv"), encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return [(number, os.path.join(reference, "reference", row["recipe"])) for number, row in enumerate(rows, 1)]


def _sha1(path):
    digest = hashlib.sha1()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _redacted(text):
    """An error message with every number of four digits or more, and every experiment, left out."""
    return re.sub(r"\d{4,}", "<n>", re.sub(r"IPTS-\d+", "IPTS-<n>", str(text)))[:200]


def reduce_row(task):
    """Reduce one manifest row in this process; return (row, outcome, detail). Outcomes: those of ``compare_row``,
    "failed" (the reduction raised), "cannot" (the cache lacks a verified direct-beam copy), "host" (detail: the
    directory)."""
    number, recipe_path, cache, mount, scratch = task
    with open(recipe_path, encoding="utf-8") as handle:
        recipe = json.load(handle)
    beams = os.path.join(cache, "direct-beam", recipe["ipts"])
    for beam in recipe["direct_beam"]:
        copy = os.path.join(beams, beam["name"])
        if not os.path.isfile(copy) or _sha1(copy) != beam["sha1"]:
            return number, "cannot", "manifest row %d: a direct-beam copy in the cache is missing or not the " \
                                     "recorded one" % number
    out = os.path.join(scratch, "row-%02d" % number)
    os.makedirs(out)
    settings = os.path.join(out, "settings.json")
    with open(settings, "w", encoding="utf-8") as handle:
        json.dump(recipe["config"], handle)
    nexus = os.path.join(mount, recipe["ipts"], "nexus")
    override = {"_Spath_override": out, "_BINpath_override": out, "_DBpath_override": beams,
                "_NEXUSpathRB_override": nexus, "subname": "_reference", "plotON": False}
    try:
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
    except OSError as error:
        host = host_error(error, os.path.dirname(mount))
        if host is not None:
            return number, "host", str(host)
        return number, "failed", "manifest row %d: %s: %s" % (number, type(error).__name__, _redacted(error))
    except Exception as error:  # noqa: BLE001 -- a raise is an outcome to report
        return number, "failed", "manifest row %d: %s: %s" % (number, type(error).__name__, _redacted(error))
    sequence, expected = recipe["sequence"], recipe["expected"]
    files = [("combined", os.path.join(out, "REFL_%s_combined_reference.dat" % sequence), expected["combined"])]
    for part in expected["per_angle"]:
        name = "REFL_%s_%d_%d_reference.dat" % (sequence, part["position"], part["run"])
        files.append(("angle %d" % part["position"], os.path.join(out, name), part))
    outcome, message = compare_row(number, files)
    return number, outcome, message


# The conditions the reference's own `build` reduces under (its scripts/ground_truth_reference.py, `build`): the
# non-interactive plotting backend and one thread for each numerical library. Set, not defaulted: a seat's own
# values do not apply to the rows.
RUN_CONDITIONS = {"MPLBACKEND": "Agg", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}


@contextlib.contextmanager
def run_conditions():
    """Set RUN_CONDITIONS in this process's environment, which the workers inherit; restore it afterwards."""
    saved = {name: os.environ.get(name) for name in RUN_CONDITIONS}
    os.environ.update(RUN_CONDITIONS)
    try:
        yield
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def in_workers(function, jobs, tasks):
    """``function`` over ``tasks`` in freshly started worker processes, never in this one: a numerical library this
    process has already loaded would keep its own thread count."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(max_workers=max(1, jobs), mp_context=multiprocessing.get_context("spawn")) as pool:
        return list(pool.map(function, tasks, chunksize=1))


def worker_conditions(_task=None):
    """What a worker sees: its process id and the run conditions in its environment."""
    return {"pid": os.getpid(), "conditions": {name: os.environ.get(name) for name in RUN_CONDITIONS}}


def run_leg(ctx):
    reference, cache, mount = preconditions(ctx)
    problem = self_check(reference_hashes(reference))
    if problem:
        return LegResult(False, problem)
    rows = manifest_rows(reference)
    if not rows:
        raise CannotRun("the reference's manifest lists no row")
    scratch = tempfile.mkdtemp(prefix="quicknxs-gate-ground-truth-")
    real = os.path.realpath(scratch)
    for forbidden in (ctx.repo, ctx.data_root):
        if real == os.path.realpath(forbidden) or real.startswith(os.path.realpath(forbidden) + os.sep):
            shutil.rmtree(scratch, ignore_errors=True)
            raise CannotRun("the scratch directory would be under %s; set TMPDIR elsewhere" % forbidden)
    tasks = [(number, path, cache, mount, scratch) for number, path in rows]
    try:
        with run_conditions():
            outcomes = in_workers(reduce_row, ctx.jobs, tasks)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    hosts = [detail for _number, outcome, detail in outcomes if outcome == "host"]
    if hosts:
        raise HostError(hosts[0])
    tally = {}
    for _number, outcome, _detail in outcomes:
        tally[outcome] = tally.get(outcome, 0) + 1
    details = [detail for _number, outcome, detail in sorted(outcomes) if outcome not in PASSING]
    summary = "%d manifest rows: %s" % (len(outcomes), ", ".join("%d %s" % (count, name)
                                                                 for name, count in sorted(tally.items())))
    return LegResult(not details, summary, details)
