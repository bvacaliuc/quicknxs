"""Leg `magref` (K3): what QuickNXS exports for MAGREF is held to the seat's baseline.

The leg records what this tree exports for the cases of ``gate.magref_baseline`` (the MAGREF sets of the campaign
reference's list of test runs, and the sample files under ``tests/``) in a child process, through K1's documented
command (``record_command``), with a bound (``RECORD_BOUND``), into a scratch directory outside the repository and
outside the mount. It compares that record with the baseline by K1's ``compare``, which leaves out the version and
the date header lines and nothing else (K1's test_baseline_comparison), and removes the scratch directory. No
difference: it passes and says how many cases and files it compared.

The baseline (B2) is the record in ``magref-baseline/`` under the seat's cache (``QUICKNXS_LIQREF_CACHE``). The leg
takes it only if its ``record.json`` says that it was made from the tree of ``quicknxs/`` named by ``BASELINE_TREE``,
that this tree was not modified, and that it was made under the packages this tree's ``pixi.lock`` holds (K24): the
lock's hash without the project's own entry (``magref_baseline.lock_packages_sha256``), so that a change of the
project's own metadata leaves the baseline valid. A record made before K24 has only the whole lock's hash: if that is
this tree's lock's, its packages are this tree's; otherwise the lock of the commit the record names is read from the
repository, held to that hash, and its packages hash taken; a record without a commit, a commit that is not in the
repository or holds no ``pixi.lock``, and a commit whose lock is not the record's, each stop the leg. Otherwise the
leg cannot run; it says which check failed and gives the two commands that make the baseline.

Differences (B3) are listed file by file, each with its case and its file's name: a file in one record only, or how
many of a file's lines differ or have no counterpart. Every number of four digits or more is left out of that list
and of the recorder's error line when the leg repeats it, so no run is named there; of a record and of its hashes the
leg returns that list and no more. A case that raised in the baseline and raises the same way now is no difference
(its OUTCOME.txt is equal) and is not looked at for the host's fault.

Host faults (B4) are told apart before anything is called a difference. When the recorder's child does not end
within its bound, it is ended: terminate, then kill, each sent to its process group (the child's end is shown by
tests/gate_magref_test.py; that of a process it started is inferred). A child held in a read that the system does not
interrupt cannot be ended by the gate (inferred, not shown, as in gate/rows.py). Then, for a child that was ended
(the case it was on: the first case directory of the record without its OUTCOME.txt, else the mount), and for every
case that this record has as raised and the baseline has as exported: if what was raised carries one of the host's
numbers (``runner.HOST_ERRNOS``, read in the two shapes it takes in the recorder's ``raised <type>: <text>`` -- Python's
``[Errno <n>]``, and ``errno = <n>`` of the HDF5 library under h5py, whose format strings in this environment's
libhdf5 hold it), or K1's probe of a directory that case reads (its data's, its direct beam's) errors or does not
answer, it is a host error, with no verdict on the subject; if such a directory is absent the leg cannot run;
otherwise it is a failure, or a difference like any other. A host error names the mount and the cases, and no
experiment's directory: each of the leg's three host errors is built from the mount, case names, exception types, the
bound and numbers of the system, and tests/gate_magref_test.py reads each for the mount and for no experiment.

How the baseline moves (B6). Only a work item that changes the environment, or one that had to change MAGREF so that
LIQREF works, records a new baseline. It records it at its own tip (the two commands), shows the comparison of the old
baseline with the new one in the campaign's ledger (for the second kind, in the todo the backlog asks for), and
changes ``BASELINE_TREE`` in the same commit. No other work item moves it.
"""
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile

from gate import magref_baseline, rows
from gate.runner import HOST_ERRNOS, CannotRun, HostError, LegResult

NAME = "magref"
ORDER = 30
BASELINE = "magref-baseline"
# The tree of quicknxs/ the baseline is recorded from: K20's (liqref-window-seam), which moved it by B6's rule for one
# case of the five, the repository's LIQREF sample (the campaign's todo-magref-baseline-liqref-sample.md); its four
# MAGREF cases did not change. It moves only as the module's description says (B6).
BASELINE_TREE = "ae2f773aa9a0182f2f454f7c55d2376b644af26b"
# The bound on the recorder's child, in seconds: one record of every case took 23 s on an analysis node, and the leg
# 18 s (the runs are in the campaign's ledger); a record still running after half an hour is taken to be stuck.
RECORD_BOUND = 1800.0
STOP_WAIT = 5.0
MAKE = ("pixi install --locked",
        'pixi run python -m gate.magref_baseline record --out "$QUICKNXS_LIQREF_CACHE/magref-baseline"')
# A number of the system in what a case raised, in the two shapes the recorder writes: Python's error of the system
# ("[Errno 5] Input/output error: '<path>'") and h5py's ("... errno = 5, error message = ...").
NUMBER = re.compile(r"\[Errno (\d+)\]|\berrno = (\d+)\b")
DIFFERENCE = re.compile(r"^(?P<path>.+?): (?:only in (?P<where>.+)|line \d+ of (?P<side>[AB]) "
                        r"(?P<what>differs from|has no counterpart in) .+)$")


def record_command(ctx, out):
    """The command that records this tree into ``out``: K1's, run by this tree's interpreter."""
    return [sys.executable, "-m", "gate.magref_baseline", "record", "--out", out, "--reference", ctx.reference,
            "--data-root", ctx.data_root, "--inputs", ctx.repo]


# ------------------------------------------------------------------------------------------------ the baseline
def _cannot(ctx, why):
    head = subprocess.run(["git", "-C", ctx.repo, "rev-parse", "HEAD:quicknxs"], capture_output=True, text=True,
                          timeout=60)
    tree = head.stdout.strip() if head.returncode == 0 else None
    here = "this commit's is" if tree == BASELINE_TREE else "this commit's is not (it is %s)" % tree[:12] if tree \
        else "this commit's could not be read"
    return CannotRun("%s. The baseline is made at a clean checkout of a commit whose quicknxs/ tree is %s (%s), an "
                     "old %s/ moved aside first, by `%s`, then `%s`" % (why, BASELINE_TREE[:12], here, BASELINE,
                                                                       MAKE[0], MAKE[1]))


def baseline(ctx):
    """The baseline's directory, if it is the named one (B2); else CannotRun saying which check failed."""
    path = os.path.join(ctx.cache, BASELINE)
    if not os.path.isdir(path):
        raise _cannot(ctx, "there is no baseline: the cache has no %s/" % BASELINE)
    try:
        with open(os.path.join(path, magref_baseline.RECORD), encoding="utf-8") as handle:
            meta = json.load(handle)
    except FileNotFoundError:
        raise _cannot(ctx, "the baseline has no record.json")
    except (OSError, ValueError) as error:
        raise _cannot(ctx, "the baseline's record.json cannot be read (%s)" % type(error).__name__)
    if meta.get("quicknxs_tree") != BASELINE_TREE:
        raise _cannot(ctx, "the baseline was made from another tree of quicknxs/ than %s" % BASELINE_TREE[:12])
    if meta.get("quicknxs_tree_modified") is not False:
        raise _cannot(ctx, "the baseline was made from a modified tree of quicknxs/")
    lock = os.path.join(ctx.repo, "pixi.lock")
    if not os.path.isfile(lock):
        raise _cannot(ctx, "this tree has no pixi.lock to hold the baseline's lock to")
    with open(lock, "rb") as handle:
        here = handle.read()
    try:
        packages = magref_baseline.lock_packages_sha256(here)
    except ValueError as error:
        raise _cannot(ctx, "this tree's pixi.lock cannot be read for its packages: %s" % error)
    recorded = meta.get("lock_packages_sha256")
    if recorded is None:
        recorded = _packages_recorded_before(ctx, meta, hashlib.sha256(here).hexdigest(), packages)
    if recorded != packages:
        raise _cannot(ctx, "the baseline was made under other packages than this tree's pixi.lock holds")
    return path


def _packages_recorded_before(ctx, meta, whole, packages):
    """The packages hash of a record made before K24 (B4), which has only ``lock_sha256``. A record whose lock is this
    tree's, byte for byte, has this tree's packages; another is read through the lock of the commit it names, which
    must be the lock the record names."""
    if meta.get("lock_sha256") == whole:
        return packages
    commit = meta.get("commit")
    if not isinstance(commit, str) or not commit:
        raise _cannot(ctx, "the baseline's record names no commit to read the lock it was made under from")
    there = subprocess.run(["git", "-C", ctx.repo, "cat-file", "-e", commit + "^{commit}"], capture_output=True,
                           timeout=60)
    if there.returncode != 0:
        raise _cannot(ctx, "the baseline's record names a commit that is not in this repository (%s)" % commit[:12])
    shown = subprocess.run(["git", "-C", ctx.repo, "show", commit + ":pixi.lock"], capture_output=True, timeout=60)
    if shown.returncode != 0:
        raise _cannot(ctx, "the baseline's commit holds no pixi.lock (%s)" % commit[:12])
    if hashlib.sha256(shown.stdout).hexdigest() != meta.get("lock_sha256"):
        raise _cannot(ctx, "the baseline's record and its commit do not agree: the commit's pixi.lock is not the "
                           "lock the record names")
    try:
        return magref_baseline.lock_packages_sha256(shown.stdout)
    except ValueError as error:
        raise _cannot(ctx, "the baseline's commit holds a pixi.lock that cannot be read for its packages: %s" % error)


# ------------------------------------------------------------------------------------------------ the mount
def _said(state):
    return {"error": "raised an error when read", "silent": "did not answer"}.get(state, state)


def _state(paths):
    """K1's probe of each directory: the worst answer ("error" or "silent", then "absent", then "answers")."""
    states = [rows.probe(path) for path in paths]
    for state in states:
        if state not in ("answers", "absent"):
            return state
    return "absent" if "absent" in states else "answers"


def _reads(case, mount):
    """The directories a case reads (its data and its direct beam), or the mount if it is not known."""
    if case is None:
        return [mount]
    return sorted({os.path.dirname(path) for path in case.data_files + ([case.norm_file] if case.norm_file else [])})


def _first_line(record, name):
    try:
        with open(os.path.join(record, name, magref_baseline.OUTCOME), encoding="utf-8", errors="replace") as handle:
            return handle.readline().strip()
    except OSError:
        return ""


# ------------------------------------------------------------------------------------------------ the record
def _scratch(ctx):
    scratch = tempfile.mkdtemp(prefix="quicknxs-gate-magref-")
    real = os.path.realpath(scratch)
    for forbidden in (ctx.repo, ctx.data_root):
        if real == os.path.realpath(forbidden) or real.startswith(os.path.realpath(forbidden) + os.sep):
            shutil.rmtree(scratch, ignore_errors=True)
            raise CannotRun("the scratch directory would be under %s; set TMPDIR elsewhere" % forbidden)
    return scratch


def _stop(child):
    """End the child's process group: terminate, then kill. Whether it ended."""
    for sent in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(child.pid, sent)
        except ProcessLookupError:
            pass
        try:
            child.wait(STOP_WAIT)
            return True
        except subprocess.TimeoutExpired:
            continue
    return False


def _record(ctx, out, logs):
    """Run the recorder's child: ("ended", exit code) or ("timeout", whether it was ended)."""
    with open(os.path.join(logs, "recorder.out"), "w") as stdout, open(os.path.join(logs, "recorder.err"), "w") as \
            stderr:
        child = subprocess.Popen(record_command(ctx, out), cwd=ctx.repo, stdin=subprocess.DEVNULL, stdout=stdout,
                                 stderr=stderr, start_new_session=True)
        try:
            return "ended", child.wait(timeout=RECORD_BOUND)
        except subprocess.TimeoutExpired:
            return "timeout", _stop(child)


def _last_error_line(logs):
    try:
        with open(os.path.join(logs, "recorder.err"), encoding="utf-8", errors="replace") as handle:
            lines = [line.strip() for line in handle if line.strip()]
    except OSError:
        return "no error output"
    return rows.redacted(lines[-1]) if lines else "no error output"


def _in_progress(out, cases):
    """The case the recorder was on: the first whose directory it made and has no OUTCOME.txt yet; else None."""
    for case in cases:
        directory = os.path.join(out, case.name)
        if not os.path.isdir(directory):
            return None
        if not os.path.isfile(os.path.join(directory, magref_baseline.OUTCOME)):
            return case
    return None


# ------------------------------------------------------------------------------------------------ the verdict
def _host(case_name, raised, state, mount):
    """(kind, reason) of a case this record has as raised and the baseline as exported: "host", "absent" or
    "difference"."""
    numbers = [int(first or second) for first, second in NUMBER.findall(raised)]
    kind = raised.split(":", 1)[0].replace("raised ", "").strip()
    host = [number for number in numbers if number in HOST_ERRNOS]
    if host:
        return "host", "%s raised %s (errno %s)" % (case_name, kind, ", ".join(str(number) for number in host))
    if state not in ("answers", "absent"):
        return "host", "%s raised %s, and a directory it reads %s" % (case_name, kind, _said(state))
    if state == "absent":
        return "absent", "a directory the case %s reads is absent from the mount %s" % (case_name, mount)
    return "difference", "%s: raised %s in this tree, exported in the baseline" % (case_name, kind)


def _listed(differences, base, record):
    """B3's list: one line a file, its case and its name, with every number of four digits or more left out."""
    files, order = {}, []
    for line in differences:
        match = DIFFERENCE.match(line)
        if not match:
            key, what = line, None
        else:
            key = match.group("path")
            where = match.group("where")
            what = ("only in the baseline" if where == base else "only in this tree" if where == record
                    else "only in one record") if where is not None else \
                "differs" if match.group("what") == "differs from" else \
                "baseline-only line" if match.group("side") == "A" else "tree-only line"
        if key not in files:
            files[key] = {}
            order.append(key)
        files[key][what] = files[key].get(what, 0) + 1
    listed = []
    for key in order:
        case, _slash, name = key.partition("/")
        said = []
        for what, count in files[key].items():
            if what is None:
                said.append("unread difference")
            elif what.startswith("only in"):
                said.append(what)
            elif what == "differs":
                said.append("%d line%s differ%s" % (count, "s" if count > 1 else "", "" if count > 1 else "s"))
            elif what == "baseline-only line":
                said.append("%d line%s of the baseline without a counterpart" % (count, "s" if count > 1 else ""))
            else:
                said.append("%d line%s of this tree without a counterpart" % (count, "s" if count > 1 else ""))
        listed.append(rows.redacted("%s, %s: %s" % (case, name or "(the case)", "; ".join(said))))
    return listed


def _count(record):
    cases = [name for name in os.listdir(record) if os.path.isdir(os.path.join(record, name))]
    files = sum(len(names) for directory, _subdirs, names in os.walk(record)) - 1  # record.json left out
    return len(cases), files


def run(ctx):
    if not ctx.reference:
        raise CannotRun("QUICKNXS_LIQREF_REFERENCE is not set (the exported campaign reference)")
    if not ctx.cache:
        raise CannotRun("QUICKNXS_LIQREF_CACHE is not set (the seat's cache, which holds the baseline)")
    base = baseline(ctx)
    mount = os.path.join(ctx.data_root, "REF_M")
    state = rows.probe(mount)
    if state == "absent":
        raise CannotRun("the MAGREF mount is absent: %s" % mount)
    if state != "answers":
        raise HostError("the facility mount %s %s, before the record" % (mount, _said(state)))
    try:
        cases = magref_baseline.cases(ctx.reference, ctx.data_root, ctx.repo)
    except (OSError, KeyError, ValueError) as error:
        raise CannotRun("the reference's list of test runs cannot be read for its MAGREF sets (%s: %s)"
                        % (type(error).__name__, rows.redacted(error)))
    scratch = _scratch(ctx)
    try:
        record = os.path.join(scratch, "record")
        ended, value = _record(ctx, record, scratch)
        if ended == "timeout":
            case = _in_progress(record, cases)
            state = _state(_reads(case, mount))
            ended_text = "" if value else ", and could not be ended"
            on = "the case %s" % case.name if case else "no case"
            if state == "answers":
                return LegResult(False, "the recorder did not end within %.0f s and was ended%s (it was on %s)"
                                 % (RECORD_BOUND, ended_text, on))
            if state == "absent":
                raise CannotRun("the recorder did not end within %.0f s%s, and a directory %s reads is absent "
                                "from the mount %s" % (RECORD_BOUND, ended_text, on, mount))
            raise HostError("the facility mount %s: the recorder did not end within %.0f s%s, and a directory %s "
                            "reads %s" % (mount, RECORD_BOUND, ended_text, on, _said(state)))
        if value != 0:
            raise CannotRun("the recorder exited with status %d (%s)" % (value, _last_error_line(scratch)))
        if not os.path.isfile(os.path.join(record, magref_baseline.RECORD)):
            raise CannotRun("the recorder ended without error and wrote no record.json")
        hosts, absent, raised = [], [], []
        for case in cases:
            now, before = _first_line(record, case.name), _first_line(base, case.name)
            if now.startswith("raised") and before.startswith("exported"):
                kind, reason = _host(case.name, now, _state(_reads(case, mount)), mount)
                {"host": hosts, "absent": absent, "difference": raised}[kind].append(reason)
        if hosts:
            raise HostError("the facility mount %s failed under the record: %s" % (mount, "; ".join(hosts)))
        if absent:
            raise CannotRun("; ".join(absent))
        differences = magref_baseline.compare(base, record)
        cases_compared, files_compared = _count(record)
        if not differences and not raised:
            return LegResult(True, "%d cases, %d files compared with the baseline: no difference (the version and "
                                   "date header lines left out)" % (cases_compared, files_compared))
        listed = raised + _listed(differences, base, record)
        return LegResult(False, "%d difference%s from the baseline (%d cases, %d files compared)" % (
            len(differences), "" if len(differences) == 1 else "s", cases_compared, files_compared), listed)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
