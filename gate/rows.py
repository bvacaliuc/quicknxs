"""The rows machinery (B3, B10): what every leg that reduces the reference's manifest rows shares.

``leg(ctx, reduce)`` checks the preconditions, makes a scratch directory outside the repository and the mount,
reduces every row with ``reduce`` in worker processes started for the leg (never in the gate's own process; a
worker reduces more than one row), under the reference build's run conditions, with a bound on each row, and tallies
the outcomes. ``reduce`` is a module-level function (the workers are spawned, so it is found by its module's name)
that takes a ``Row`` and returns ``(outcome, detail)``; ``detail`` is None or a text that names no experiment, run or
sequence. The ground-truth leg passes the library's reduction (gate/truth.py); a later leg passes another.

Host faults (B10). An error a row raises is read with everything it was raised from, its causes and its contexts
(``describe``). It is the host's if any error of that chain carries one of ``HOST_ERRNOS``, with or without a file
name on it; the row's if the chain carries another number; and if no error of the chain carries a number (a system
error or any other type), the directory the row was reading is probed (with a bound) when the error comes back, and
any state but an answer makes it the host's. At a row's bound the wait for it ends, its worker is told to stop, and
the same probe, made then, decides: a host error, or a failed row that says it did not end. A worker held in a read
that the system does not interrupt cannot be stopped by the gate (inferred, not shown: such a process does not act on
a signal, the kill included, until the read returns). A host error names the mount and the manifest rows, never a
directory of an experiment. A mount that is absent is a leg that cannot run; a mount that errors when read, or does
not answer, is a host error.
"""
import collections
import contextlib
import csv
import errno
import json
import multiprocessing
import multiprocessing.connection
import os
import re
import shutil
import tempfile
import threading
import time

from gate.runner import HOST_ERRNOS, CannotRun, HostError, LegResult

Row = collections.namedtuple("Row", "number recipe cache mount scratch")
PASSING = ("identical", "equal to nine digits")
# The bound on one row: far above the slowest row measured on an analysis node with four workers (the measurement
# and its command are in the campaign's ledger); a row still running after ten minutes is taken to be stuck.
ROW_BOUND = 600.0
PROBE_BOUND = 30.0  # seconds a probe of a directory may take before it counts as "does not answer"
# A row's bound runs from the moment its worker takes it up; a worker started cold can take seconds to do so (about
# 5 s was seen once under pytest on an analysis node; the ledger has the run), which this allowance covers before a
# row that was never taken up counts as stuck.
START_ALLOWANCE = 120.0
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


def redacted(text):
    """A text with every number of four digits or more, and every experiment, left out."""
    return re.sub(r"\d{4,}", "<n>", re.sub(r"IPTS[-_ ]?\d+", "IPTS-<n>", str(text), flags=re.IGNORECASE))[:300]


# ------------------------------------------------------------------------------------------------ the mount
def probe(path, bound=PROBE_BOUND):
    """The state of a directory, read in a thread that is abandoned after ``bound`` seconds: "answers", "absent",
    "error" (it raised another error) or "silent" (it did not answer in time)."""
    state = []

    def look():
        try:
            os.stat(path)
            with os.scandir(path) as entries:
                next(entries, None)
            state.append("answers")
        except FileNotFoundError:
            state.append("absent")
        except OSError:
            state.append("error")

    thread = threading.Thread(target=look, daemon=True)
    thread.start()
    thread.join(bound)
    return state[0] if state else "silent"


def preconditions(ctx):
    """(reference, cache, mount), or CannotRun naming what is missing, or HostError if the mount errors when read."""
    if not ctx.reference:
        raise CannotRun("QUICKNXS_LIQREF_REFERENCE is not set (the exported campaign reference)")
    if not os.path.isfile(os.path.join(ctx.reference, "reference", "manifest.tsv")):
        raise CannotRun("the reference directory has no reference/manifest.tsv: %s" % ctx.reference)
    if not ctx.cache:
        raise CannotRun("QUICKNXS_LIQREF_CACHE is not set (the expected numbers rebuilt from the reference)")
    if not os.path.isdir(os.path.join(ctx.cache, "direct-beam")):
        raise CannotRun("the cache has no verified direct-beam copies (direct-beam/): %s" % ctx.cache)
    mount = os.path.join(ctx.data_root, "REF_L")
    state = probe(mount)
    if state == "absent":
        raise CannotRun("the facility mount is absent: %s" % mount)
    if state != "answers":
        raise HostError("the facility mount %s %s when read, before any row" % (
            mount, "raised an error" if state == "error" else "did not answer"))
    return ctx.reference, ctx.cache, mount


def manifest_rows(reference):
    """[(row number, recipe path)], numbered from 1 in the manifest's order."""
    with open(os.path.join(reference, "reference", "manifest.tsv"), encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    return [(number, os.path.join(reference, "reference", row["recipe"])) for number, row in enumerate(rows, 1)]


def directory_read(row):
    """The directory of the mount a row reads its runs from (its experiment's nexus directory)."""
    try:
        with open(row.recipe, encoding="utf-8") as handle:
            return os.path.join(row.mount, json.load(handle)["ipts"], "nexus")
    except (OSError, ValueError, KeyError):
        return row.mount


def describe(error):
    """What a row raised, as the parent reads it: its type and message, and its chain -- the error and everything it
    was raised from, its causes and its contexts -- each with its type, its number (an int or None) and whether a
    file name was on it."""
    chain, seen, waiting = [], set(), [error]
    while waiting:
        current = waiting.pop(0)
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        number = current.errno if isinstance(current, OSError) else None
        chain.append({"type": type(current).__name__, "errno": number if isinstance(number, int) else None,
                      "filename": bool(getattr(current, "filename", None))})
        waiting.extend([current.__cause__, current.__context__])
    return {"type": type(error).__name__, "message": str(error), "chain": chain}


def needs_probe(raised):
    """Whether no error of the chain carries a number: then only a probe can say whose error it is."""
    return all(link["errno"] is None for link in raised["chain"])


def classify(raised, state):
    """"host" or "failed": a host's number anywhere in the chain is the host's; another number is the row's; with no
    number, ``state`` (the probe of the directory the row was reading, made when the error came back) decides: any
    state but "answers" is the host's."""
    numbers = [link["errno"] for link in raised["chain"] if link["errno"] is not None]
    if any(number in HOST_ERRNOS for number in numbers):
        return "host"
    if numbers:
        return "failed"
    return "failed" if state == "answers" else "host"


# ------------------------------------------------------------------------------------------------ the workers
def _worker(conn, function):
    """A worker: for each ("task", task) it is sent, acknowledge it, then report its result or what it raised; stop on
    ("stop", None). A task may be anything picklable, None included."""
    while True:
        try:
            kind, task = conn.recv()
        except EOFError:
            return
        if kind != "task":
            return
        conn.send(("started", None))
        try:
            message = ("ok", function(task))
        except BaseException as error:  # noqa: BLE001 -- what a row raises is reported, not propagated
            message = ("raised", describe(error))
        conn.send(message)


def _stop(worker):
    process = worker["process"]
    if process.is_alive():
        process.terminate()
        process.join(5)
    if process.is_alive():
        process.kill()
        process.join(5)
    worker["conn"].close()


def _stuck(worker, bound):
    now = time.monotonic()
    if worker["started"] is not None:
        return now - worker["started"] > bound
    return now - worker["sent"] > bound + START_ALLOWANCE


def map_bounded(function, tasks, jobs, bound=ROW_BOUND, probe_task=None):
    """``function`` over ``tasks`` in spawned worker processes (at most ``jobs`` at once, each reducing task after
    task). Returns, in the order of ``tasks``, ``(status, payload, pid, state)``: ("ok", the result), ("raised", what
    was raised, see ``describe``), ("timeout", seconds), ("died", exit code). A task's bound runs from when its worker
    takes it up; a task never taken up is stuck after the bound and START_ALLOWANCE. At a task's bound the wait for it
    ends and its worker is told to stop (terminate, then kill) and is replaced. ``probe_task(task)``, if given, is
    called for a task that raised with no number in its chain, or that was ended at its bound, when that happens and
    before another task's result is taken; its answer is the ``state`` (None otherwise). A worker held in a read that
    the system does not interrupt cannot be stopped by the gate (inferred, not shown: see the module's description)."""
    context = multiprocessing.get_context("spawn")
    results = [None] * len(tasks)
    waiting = list(range(len(tasks)))[::-1]
    workers = []

    def start():
        here, there = context.Pipe()
        process = context.Process(target=_worker, args=(there, function), daemon=True)
        process.start()
        there.close()
        return {"process": process, "conn": here, "task": None, "sent": None, "started": None}

    try:
        workers = [start() for _ in range(max(1, min(jobs, len(tasks))))]
        while waiting or any(worker["task"] is not None for worker in workers):
            for worker in workers:
                if worker["task"] is None and waiting:
                    index = waiting.pop()
                    worker["conn"].send(("task", tasks[index]))
                    worker["task"], worker["sent"], worker["started"] = index, time.monotonic(), None
            busy = [worker["conn"] for worker in workers if worker["task"] is not None]
            ready = multiprocessing.connection.wait(busy, timeout=0.2) if busy else []
            for slot, worker in enumerate(workers):
                if worker["task"] is None:
                    continue
                if worker["conn"] in ready:
                    try:
                        status, payload = worker["conn"].recv()
                    except (EOFError, OSError):
                        worker["process"].join(5)
                        status, payload = "died", worker["process"].exitcode
                    if status == "started":
                        worker["started"] = time.monotonic()
                        continue
                    state = probe_task(tasks[worker["task"]]) if (probe_task and status == "raised" and
                                                                  needs_probe(payload)) else None
                    results[worker["task"]] = (status, payload, worker["process"].pid, state)
                    worker["task"] = None
                    if status == "died":
                        _stop(worker)
                        workers[slot] = start()
                elif _stuck(worker, bound):
                    since = worker["started"] if worker["started"] is not None else worker["sent"]
                    seconds, pid = round(time.monotonic() - since, 1), worker["process"].pid
                    _stop(worker)
                    results[worker["task"]] = ("timeout", seconds, pid, probe_task(tasks[worker["task"]])
                                               if probe_task else None)
                    workers[slot] = start()
    finally:
        for worker in workers:
            try:
                if worker["task"] is None and worker["process"].is_alive():
                    worker["conn"].send(("stop", None))
                    worker["process"].join(10)
            except (OSError, ValueError):
                pass
            _stop(worker)
    return results


def worker_conditions(_task=None):
    """What a worker sees: its process id and the run conditions in its environment."""
    return {"pid": os.getpid(), "conditions": {name: os.environ.get(name) for name in RUN_CONDITIONS}}


# ------------------------------------------------------------------------------------------------ the leg
def scratch_directory(ctx):
    scratch = tempfile.mkdtemp(prefix="quicknxs-gate-rows-")
    real = os.path.realpath(scratch)
    for forbidden in (ctx.repo, ctx.data_root):
        if real == os.path.realpath(forbidden) or real.startswith(os.path.realpath(forbidden) + os.sep):
            shutil.rmtree(scratch, ignore_errors=True)
            raise CannotRun("the scratch directory would be under %s; set TMPDIR elsewhere" % forbidden)
    return scratch


def run(ctx, reduce, probe_fn=probe, bound=None):
    """Every row's (number, outcome, detail), outcome "host" included. Raises CannotRun or HostError (preconditions)."""
    reference, cache, mount = preconditions(ctx)
    numbered = manifest_rows(reference)
    if not numbered:
        raise CannotRun("the reference's manifest lists no row")
    scratch = scratch_directory(ctx)
    rows = [Row(number, recipe, cache, mount, scratch) for number, recipe in numbered]
    try:
        with run_conditions():
            results = map_bounded(reduce, rows, ctx.jobs, bound or getattr(ctx, "row_bound", None) or ROW_BOUND,
                                  probe_task=lambda row: probe_fn(directory_read(row)))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    outcomes = []
    for row, (status, payload, _pid, state) in zip(rows, results):
        outcomes.append((row.number,) + outcome_of("manifest row %d" % row.number, status, payload, state))
    return mount, outcomes


def outcome_of(label, status, payload, state):
    """(outcome, detail) of one task, as ``map_bounded`` returned it (B11 of K14): a result as the task gave it, the
    text of a failing outcome with numbers of four digits or more and experiments left out (a passing outcome's text is
    returned as it is, as ``run`` returned it before); a raised error read with ``classify`` (the host's
    or a failure) and told by its type, the names of the numbers in its chain and, for a failure, its message, left out
    as above; a timeout, and a worker that died. ``label`` names the task (a manifest row, a set of runs)."""
    if status == "ok":
        outcome, detail = payload
        if outcome not in PASSING and detail is not None:
            detail = redacted(detail)
        return outcome, detail
    if status == "raised":
        kind = classify(payload, state)
        numbers = [link["errno"] for link in payload["chain"] if link["errno"] is not None]
        reason = "%s%s" % (payload["type"], " (%s)" % ", ".join(errno.errorcode.get(number, str(number))
                                                              for number in numbers) if numbers else "")
        if kind == "host" and not numbers:
            reason += ", and the directory it was reading %s" % _said(state)
        return kind, ("%s: %s: %s" % (label, reason, redacted(payload["message"])) if kind == "failed" else
                      "%s: %s" % (label, reason))
    if status == "timeout":
        if state == "answers":
            return "failed", "%s: did not end within %.0f s" % (label, payload)
        return "host", "%s: did not end within %.0f s, and the directory it was reading %s" % (label, payload,
                                                                                              _said(state))
    return "failed", "%s: its worker died (exit code %s)" % (label, payload)


def _said(state):
    return {"silent": "did not answer", "error": "raised an error", "absent": "is absent"}.get(state, str(state))


def result(mount, outcomes):
    """The LegResult of the outcomes, or HostError naming the mount and the rows if any outcome is the host's."""
    hosts = [(number, detail) for number, outcome, detail in sorted(outcomes) if outcome == "host"]
    if hosts:
        raise HostError("the facility mount %s failed under %s" % (mount, "; ".join(detail for _n, detail in hosts)))
    tally = collections.Counter(outcome for _number, outcome, _detail in outcomes)
    details = [detail or "manifest row %d: %s" % (number, outcome)
               for number, outcome, detail in sorted(outcomes) if outcome not in PASSING]
    summary = "%d manifest rows: %s" % (len(outcomes), ", ".join("%d %s" % (count, name)
                                                                 for name, count in sorted(tally.items())))
    return LegResult(not details, summary, details)


def leg(ctx, reduce, probe_fn=probe, bound=None):
    """The whole leg for ``reduce``: preconditions, scratch, workers, tally."""
    mount, outcomes = run(ctx, reduce, probe_fn, bound)
    return result(mount, outcomes)
