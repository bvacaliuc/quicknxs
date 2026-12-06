"""`pixi run gate`: print the facts the verdict rests on, run every leg found in ``gate/legs/``, and exit 0 only if
every leg passed.

A leg is a file ``gate/legs/<name>.py`` that defines ``NAME``, ``ORDER`` and ``run(ctx)``; the gate runs the legs it
finds in the order they declare, so a later work item adds a leg by adding a file and changes no other. A leg
returns a ``LegResult``; it raises ``CannotRun`` when what it needs is missing (a failure that says why, never a pass
or a skip) and ``HostError`` when the facility mount fails under it (no verdict on the subject).

Exit status: 0 every leg passed; 1 a leg failed, a leg file did not load, a fact the verdict needs could not be
read, or the run changed the working tree; 2 no verdict, a host error; 3 no verdict, the expected numbers were built
under another release of the library than the facility's environment has.

The environment variables (no path of the facility's installation is written in this repository):
``QUICKNXS_LIQREF_FACILITY_PYTHON`` the interpreter of the facility's new-workflow environment;
``QUICKNXS_LIQREF_REFERENCE`` the campaign reference as exported; ``QUICKNXS_LIQREF_CACHE`` the expected numbers
rebuilt from it; ``QUICKNXS_LIQREF_BASE`` the branch a work item is compared with (else found, see ``find_base``);
``QUICKNXS_GATE_JOBS`` how many reductions run at once (default 4).
"""
import errno
import importlib.util
import json
import os
import platform
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEGS = os.path.join(REPO, "gate", "legs")
UPSTREAM = "https://github.com/neutrons/LiquidsReflectometer.git"
DATA_ROOT = "/SNS"
BASE_BRANCH = "feature/liqref"
PASS, FAIL, HOST = "PASS", "FAIL", "HOST ERROR"
EXIT_PASS, EXIT_FAIL, EXIT_HOST, EXIT_RELEASE = 0, 1, 2, 3
# The input or output errors a failing network mount gives; any other error is a fact about the subject.
HOST_ERRNOS = {errno.EIO, errno.ESTALE, errno.ETIMEDOUT, errno.ENOTCONN, errno.EHOSTDOWN, errno.EHOSTUNREACH,
               errno.ECONNABORTED, errno.ECONNRESET, errno.EREMOTEIO}
# Which OpenBLAS a process loaded, read from the file it mapped (conda's libopenblas carries its version in the file
# name). One source, defined here and sent to the facility's interpreter: the ground truth at nine digits turned on it.
_OPENBLAS_SOURCE = r'''
def openblas_version():
    """The OpenBLAS this process has loaded, or "unknown"."""
    import os
    import re
    try:
        with open("/proc/self/maps") as handle:
            paths = {line.split()[-1] for line in handle if "openblas" in line and "/" in line}
    except OSError:
        return "unknown"
    for path in sorted(paths):
        match = re.search(r"openblas\w*-r(\d+(?:\.\d+)+)", os.path.basename(os.path.realpath(path)))
        if match:
            return match.group(1)
    return "unknown"
'''
_namespace = {}
exec(_OPENBLAS_SOURCE, _namespace)
openblas_version = _namespace["openblas_version"]
FACILITY_PROBE = ("import sys, numpy, lr_reduction\n"
                  "print(lr_reduction.__version__); print(sys.version.split()[0]); print(numpy.__version__)\n"
                  + _OPENBLAS_SOURCE + "print(openblas_version())\n")


class CannotRun(Exception):
    """A leg cannot run: what it needs is missing. The leg fails and says why."""


class HostError(Exception):
    """The facility mount failed under a leg: no verdict on the subject. The argument names the directory."""


class LegResult(object):
    def __init__(self, passed, summary, details=()):
        self.passed, self.summary, self.details = bool(passed), summary, list(details)


class Context(object):
    """What a leg may read. Every path is explicit."""

    def __init__(self, repo=REPO, reference=None, cache=None, data_root=DATA_ROOT, facility_python=None,
                 upstream_url=UPSTREAM, base=None, jobs=4):
        self.repo, self.reference, self.cache, self.data_root = repo, reference, cache, data_root
        self.facility_python, self.upstream_url, self.base, self.jobs = facility_python, upstream_url, base, jobs

    @classmethod
    def from_environment(cls):
        env = os.environ
        return cls(reference=env.get("QUICKNXS_LIQREF_REFERENCE") or None,
                   cache=env.get("QUICKNXS_LIQREF_CACHE") or None,
                   facility_python=env.get("QUICKNXS_LIQREF_FACILITY_PYTHON") or None,
                   base=env.get("QUICKNXS_LIQREF_BASE") or None,
                   jobs=int(env.get("QUICKNXS_GATE_JOBS") or 4))


def host_error(error, mount_root):
    """The ``HostError`` an ``OSError`` stands for, or None: an input or output error on a path under the mount."""
    path = getattr(error, "filename", None)
    if not isinstance(error, OSError) or error.errno not in HOST_ERRNOS or not path:
        return None
    root = os.path.abspath(mount_root)
    path = os.path.abspath(str(path))
    if path != root and not path.startswith(root + os.sep):
        return None
    return HostError(os.path.dirname(path))


# ------------------------------------------------------------------------------------------------ discovery
class LoadFailure(object):
    """A leg file that does not load: the gate fails on it rather than leaving it out."""

    def __init__(self, path, error):
        self.NAME, self.ORDER, self.error = os.path.basename(path), -1, error


def discover(legs_dir=LEGS):
    """Every leg in ``legs_dir`` (files ``*.py`` not starting with ``_``), in the order the legs declare."""
    legs = []
    for name in sorted(os.listdir(legs_dir)):
        if not name.endswith(".py") or name.startswith("_"):
            continue
        path = os.path.join(legs_dir, name)
        try:
            spec = importlib.util.spec_from_file_location("gate_leg_" + name[:-3], path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if not (isinstance(module.NAME, str) and isinstance(module.ORDER, int) and callable(module.run)):
                raise TypeError("NAME must be a str, ORDER an int, run callable")
            legs.append(module)
        except Exception as error:  # noqa: BLE001 -- a leg that does not load is a failure of the gate
            legs.append(LoadFailure(path, error))
    return sorted(legs, key=lambda leg: (leg.ORDER, leg.NAME))


# ------------------------------------------------------------------------------------------------ the facts
def _facility(ctx):
    """(release, python, numpy, openblas) of the facility's environment, or the reason they cannot be read."""
    if not ctx.facility_python:
        return None, "QUICKNXS_LIQREF_FACILITY_PYTHON is not set"
    try:
        result = subprocess.run([ctx.facility_python, "-I", "-c", FACILITY_PROBE], capture_output=True, text=True,
                                timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, "%s: %s" % (type(error).__name__, error)
    lines = result.stdout.split()
    if result.returncode != 0 or len(lines) < 4:
        return None, "the interpreter exited %d: %s" % (result.returncode, result.stderr.strip()[-200:])
    return tuple(lines[:4]), None


def _built_under(ctx):
    if not ctx.cache:
        return None, "QUICKNXS_LIQREF_CACHE is not set"
    try:
        with open(os.path.join(ctx.cache, "BUILD.json"), encoding="utf-8") as handle:
            library = json.load(handle).get("library")
    except (OSError, ValueError) as error:
        return None, "no build record in the cache (%s)" % type(error).__name__
    return (library, None) if library else (None, "the build record names no release")


COPY_MODULE = os.path.join("quicknxs", "liqref_engine", "__init__.py")


def copy_constants(repo):
    """COMMIT, UPSTREAM and FILES of the library's copy in ``repo``, read from its source (not imported), or None."""
    import ast

    path = os.path.join(repo, COPY_MODULE)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read(), path)
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in ("COMMIT", "UPSTREAM", "FILES"):
            found[node.targets[0].id] = ast.literal_eval(node.value)
    return found


def _library_commit(ctx):
    """(source, commit, problem): the copy's constant where the tree holds the copy, else the lock's git source."""
    copy = copy_constants(ctx.repo)
    if copy is not None:
        commit = copy.get("COMMIT")
        return COPY_MODULE.rsplit(os.sep, 1)[0], commit, None if commit else "the copy names no COMMIT"
    try:
        with open(os.path.join(ctx.repo, "pixi.lock"), encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        return "pixi.lock", None, "no pixi.lock (%s)" % type(error).__name__
    found = re.findall(r"LiquidsReflectometer\.git\?rev=[0-9a-f]+#([0-9a-f]{40})", text)
    return "pixi.lock", found[0] if found else None, None if found else "pixi.lock names no commit of the library"


def copy_against_upstream(url, commit, files):
    """(value, problem): the copy's recorded blob ids against upstream's tree at ``commit``. The commit is fetched
    by id without its blobs into a scratch repository. Upstream that cannot be read is said, and is no problem; a
    recorded id that upstream does not have at that path is."""
    import tempfile

    with tempfile.TemporaryDirectory(prefix="quicknxs-gate-upstream-") as scratch:
        def git(*args):
            return subprocess.run(("git", "-C", scratch) + args, capture_output=True, text=True, timeout=120)
        try:
            if git("init", "-q", "--bare").returncode != 0:
                return "unreadable: git init failed", None
            fetched = git("fetch", "-q", "--depth", "1", "--filter=blob:none", url, commit)
            if fetched.returncode != 0:
                return "unreadable: %s" % (fetched.stderr.strip().splitlines() or ["git fetch failed"])[-1][:200], None
            listed = git("ls-tree", "-r", commit)
        except (OSError, subprocess.TimeoutExpired) as error:
            return "unreadable: %s" % type(error).__name__, None
    upstream = {}
    for line in listed.stdout.splitlines():
        meta, _tab, path = line.partition("\t")
        upstream[path] = meta.split()[-1]
    differing = sorted(name for name, (path, blob) in files.items() if upstream.get(path) != blob)
    if differing:
        return None, "the copy differs from upstream at %s in: %s" % (commit[:12], ", ".join(differing))
    return "%d files equal at %s" % (len(files), commit[:12]), None


def _copy_check(ctx):
    copy = copy_constants(ctx.repo)
    if copy is None:
        return "no copy in this tree (the library comes from pixi.lock)", None
    return copy_against_upstream(copy.get("UPSTREAM") or ctx.upstream_url, copy.get("COMMIT", ""),
                                 copy.get("FILES", {}))


def _upstream_tip(ctx):
    try:
        result = subprocess.run(["git", "ls-remote", ctx.upstream_url, "refs/heads/exp"], capture_output=True,
                                text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, "%s" % type(error).__name__
    tip = result.stdout.split()[0] if result.returncode == 0 and result.stdout.split() else None
    return (tip, None) if tip else (None, "git ls-remote exited %d" % result.returncode)


def facts(ctx):
    """The facts, in the order they are printed: a list of (label, value, problem). A problem fails the gate unless
    the fact is the upstream tip, which only informs. An unreadable upstream leaves the copy's check unproven and
    says so, which is no problem; a copy that differs from upstream is."""
    import numpy

    facility, why_facility = _facility(ctx)
    built, why_built = _built_under(ctx)
    source, commit, why_commit = _library_commit(ctx)
    tip, why_tip = _upstream_tip(ctx)
    copy, why_copy = _copy_check(ctx)
    return [
        ("facility release", facility[0] if facility else None, why_facility),
        ("expected numbers built under", built, why_built),
        ("library commit (%s)" % source, commit, why_commit),
        ("upstream exp", tip, why_tip),
        ("copy against upstream", copy, why_copy),
        ("this environment", "python %s, numpy %s, openblas %s" % (platform.python_version(), numpy.__version__,
                                                                    openblas_version()), None),
        ("facility environment", "python %s, numpy %s, openblas %s" % facility[1:] if facility else None,
         why_facility),
    ]


# ------------------------------------------------------------------------------------------------ running
def _status(repo):
    result = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--untracked-files=all"],
                            capture_output=True, text=True, timeout=120)
    return result.stdout if result.returncode == 0 else "git status failed: " + result.stderr


def run_leg(leg, ctx):
    """(status, seconds, text) of one leg."""
    started = time.time()
    if isinstance(leg, LoadFailure):
        return FAIL, 0.0, "does not load (%s: %s)" % (type(leg.error).__name__, str(leg.error)[:200])
    try:
        result = leg.run(ctx)
        if not isinstance(result, LegResult):
            raise TypeError("the leg returned %r, not a LegResult" % type(result).__name__)
        status, text = (PASS if result.passed else FAIL), result.summary
        details = result.details
    except CannotRun as reason:
        status, text, details = FAIL, "cannot run: %s" % reason, []
    except HostError as where:
        status, text, details = HOST, "the facility mount failed under it, in %s" % where, []
    except Exception as error:  # noqa: BLE001 -- a leg that raises has failed, and says how
        status, text, details = FAIL, "raised %s: %s" % (type(error).__name__, str(error)[:300]), []
    if details:
        text = text + "\n" + "\n".join("    " + line for line in details)
    return status, time.time() - started, text


def run(ctx, legs_dir=LEGS, out=sys.stdout):
    """Run the gate; return its exit status."""
    def say(line):
        out.write(line + "\n")
        out.flush()

    say("facts:")
    known = facts(ctx)
    problems = []
    for label, value, problem in known:
        say("  %s: %s" % (label, value if value is not None else
                          ("DIFFERS: " if label == "copy against upstream" else "unreadable: ") + problem))
        if value is None and label != "upstream exp":
            problems.append(label)
    release, built = known[0][1], known[1][1]
    if release and built and release != built:
        say("gate: NO VERDICT: the expected numbers were built under release %s and the facility's environment has "
            "%s; rebuild them (the campaign reference's build and verify) before the gate can judge" %
            (built, release))
        return EXIT_RELEASE
    before = _status(ctx.repo)
    results = []
    for leg in discover(legs_dir):
        status, seconds, text = run_leg(leg, ctx)
        results.append(status)
        say("leg %s: %s (%.1f s): %s" % (leg.NAME, status, seconds, text))
    after = _status(ctx.repo)
    if HOST in results:
        say("gate: no verdict: a host error (see the leg's line); record the event and run the gate once more")
        return EXIT_HOST
    failed = sum(status != PASS for status in results)
    if before != after:
        changed = sorted(set(after.splitlines()) ^ set(before.splitlines()))
        say("the gate changed the working tree: %s" % "; ".join(changed)[:500])
        problems.append("the working tree")
    if not results:
        problems.append("no leg found")
    if failed or problems:
        say("gate: FAIL (%d of %d legs failed%s)" % (failed, len(results),
                                                     "; not right: " + ", ".join(problems) if problems else ""))
        return EXIT_FAIL
    say("gate: PASS (%d legs)" % len(results))
    return EXIT_PASS


def main(argv=None):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("MPLBACKEND", "Agg")
    return run(Context.from_environment())


if __name__ == "__main__":
    sys.exit(main())
