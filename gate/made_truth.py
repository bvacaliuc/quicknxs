"""The direct beam made from runs, held to the library's maker (K14, B10): the task of the leg
`direct-beam-from-runs` and the telling of its result.

The set is the one of the reference's list of test runs with the purpose PURPOSE (K1's
``magref_baseline.reference_runs``); its raw directory is the experiment's under the mount, as K1's legs build it. The
task runs in one spawned worker, through K1's ``rows.map_bounded``, under the machinery's run conditions and bound, in
a scratch directory outside the repository and the mount, once for the set's runs and once for the first of them
alone: (1) the library's maker is called directly on the runs, with the raw directory, a directory of the scratch and
plotting off; (2) QuickNXS's ``make_direct_beam`` is called on the same runs; (3) ``save_direct_beam`` writes its result
into another directory of the scratch. The rows of numbers of the result's content, of the saved file and of the
library's file are compared with K1's ``truth.data_hashes`` (identical, or equal to nine digits, passes), and the
header's attenuator line, ``db_runs``, ``db_pixel``, ``db_pixel_err``, ``tthd`` and ``tthd_err`` must be the same text
in all three.

The task has no ``except`` of its own: what it raises goes back to the machinery and is told by ``rows.outcome_of``,
so that an error with a host's number in its chain is a host error and no verdict, and another error a failed set
(B11). The texts the task returns name the set by its purpose and say which comparison did not hold; they hold no
run, no experiment, no file's name and no number. A reference without the set, or a set without runs, is a leg that
cannot run.
"""
import collections
import contextlib
import io
import os
import shutil

from gate import magref_baseline, rows, truth
from gate.runner import CannotRun, HostError, LegResult

PURPOSE = "liqref-cadmium-series"
LIBRARY_FILE = "made-by-the-library.txt"  # the name the direct call of the maker writes under, in the scratch
HEADER_KEYS = ("Cd attenuator", "db_runs", "db_pixel", "db_pixel_err", "tthd", "tthd_err")
WHAT = ("the made direct beam", "the saved file")

Task = collections.namedtuple("Task", "label runs raw scratch")


def _header(path):
    """The header's entries of a spectrum file, as texts: what stands after ``<key> = `` on a line ``# <key> = ...``."""
    entries = {}
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.startswith("#"):
                break
            key, sign, value = line[1:].strip().partition(" = ")
            if sign and key not in entries:
                entries[key] = value.rstrip("\n")
    return entries


def compare(label, files):
    """(outcome, detail) for the made direct beam and the saved file held to the library's file (``files`` maps
    "the library's file" and the two of WHAT to paths)."""
    yardstick = truth.data_hashes(files["the library's file"])
    problems, nine = [], False
    for what in WHAT:
        full, nine_digits, count = truth.data_hashes(files[what])
        if (full, count) == (yardstick[0], yardstick[2]):
            continue
        if (nine_digits, count) == (yardstick[1], yardstick[2]):
            nine = True
            continue
        problems.append("the rows of numbers of %s are not those of the library's file to nine digits" % what)
    headers = {what: _header(path) for what, path in files.items()}
    for key in HEADER_KEYS:
        if len(set(header.get(key) for header in headers.values())) != 1:
            problems.append("the header's %s is not the same text in %s, %s and the library's file" % (
                "attenuator line" if key == "Cd attenuator" else key, WHAT[0], WHAT[1]))
    if problems:
        return "differs", "%s: %s" % (label, "; ".join(problems))
    return ("equal to nine digits" if nine else "identical"), None


def make_and_compare(task):
    """The leg's task (B10): make the direct beam three ways and compare. No ``except``: what it raises is the
    machinery's to tell."""
    from quicknxs.liqref import beam_maker

    library = beam_maker._library()
    by_library, saved_in = os.path.join(task.scratch, "library"), os.path.join(task.scratch, "saved")
    os.makedirs(saved_in)
    with contextlib.redirect_stdout(io.StringIO()):
        library.maker(NEXUSpath=task.raw, savepath=by_library).create_db(list(task.runs), LIBRARY_FILE, plot=False)
    made = beam_maker.make_direct_beam(list(task.runs), task.raw)
    saved = beam_maker.save_direct_beam(made, saved_in)
    content = os.path.join(task.scratch, "content.txt")
    with open(content, "xb") as handle:
        handle.write(made.beam.content)
    return compare(task.label, {"the library's file": os.path.join(by_library, LIBRARY_FILE),
                                "the made direct beam": content, "the saved file": saved})


def _the_set(ctx):
    """(mount, raw directory, runs), or CannotRun / HostError."""
    if not ctx.reference:
        raise CannotRun("QUICKNXS_LIQREF_REFERENCE is not set (the exported campaign reference)")
    try:
        sets = magref_baseline.reference_runs(ctx.reference)
    except OSError as error:
        raise CannotRun("the reference's list of test runs cannot be read (%s)" % type(error).__name__) from error
    row = sets.get(PURPOSE)
    if row is None:
        raise CannotRun("the reference's list of test runs has no set %s" % PURPOSE)
    runs = [int(run.strip()) for run in (row.get("runs") or "").split(",") if run.strip()]
    if not runs:
        raise CannotRun("the set %s of the reference's list of test runs has no runs" % PURPOSE)
    mount = os.path.join(ctx.data_root, row["instrument"])
    state = rows.probe(mount)
    if state == "absent":
        raise CannotRun("the facility mount is absent: %s" % mount)
    if state != "answers":
        raise HostError("the facility mount %s %s when read, before the set" % (
            mount, "raised an error" if state == "error" else "did not answer"))
    return mount, os.path.join(mount, row["experiment"], "nexus"), runs


def run_leg(ctx, task=None, probe_fn=None):
    """The leg: the set and its first run alone, made and compared in one worker; told by ``rows.outcome_of``."""
    mount, raw, runs = _the_set(ctx)
    probe_fn = probe_fn or rows.probe
    scratch = rows.scratch_directory(ctx)
    tasks = [Task("the set %s" % PURPOSE, tuple(runs), raw, os.path.join(scratch, "set")),
             Task("the set %s, its first run alone" % PURPOSE, tuple(runs[:1]), raw, os.path.join(scratch, "first"))]
    try:
        with rows.run_conditions():
            results = rows.map_bounded(task or make_and_compare, tasks, 1,
                                       getattr(ctx, "row_bound", None) or rows.ROW_BOUND,
                                       probe_task=lambda made: probe_fn(made.raw))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    told = [(made.label,) + rows.outcome_of(made.label, status, payload, state)
            for made, (status, payload, _pid, state) in zip(tasks, results)]
    hosts = [detail for _label, outcome, detail in told if outcome == "host"]
    if hosts:
        raise HostError("the facility mount %s failed under %s" % (mount, "; ".join(hosts)))
    tally = collections.Counter(outcome for _label, outcome, _detail in told)
    details = [detail or "%s: %s" % (label, outcome) for label, outcome, detail in told if outcome not in rows.PASSING]
    summary = "%d makings of the set %s: %s" % (len(told), PURPOSE, ", ".join(
        "%d %s" % (count, name) for name, count in sorted(tally.items())))
    return LegResult(not details, summary, details)
