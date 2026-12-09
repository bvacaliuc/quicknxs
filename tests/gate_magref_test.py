"""The gate's MAGREF leg (gate/legs/magref.py; K3, B1 to B6): the pins that need no facility.

The repository's CI has no facility data and no baseline. The leg's one step that needs them, recording this tree,
is replaced here by patching the command the leg runs (``record_command``) with a made-up child that copies a
made-up record, fails, or does not end; the leg gets no argument that exists only for tests. The bounded child
process, the baseline's checks, K1's comparison (gate/magref_baseline.py) and the host's checks are the leg's own.
Every number here is made up and was checked against the exported reference before use.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import pytest

from gate import rows, runner

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPERIMENT, BEAM_EXPERIMENT = "97551", "97552"
RUNS = ("86431", "86432")
BEAM_RUN = "86430"
SAMPLE_RUN = "86433"
NUMBERS = (EXPERIMENT, BEAM_EXPERIMENT, BEAM_RUN, SAMPLE_RUN) + RUNS
SPECULAR = "REF_M_%s+%s_Specular_Off_Off.dat" % RUNS
OFFSPEC = "REF_M_%s+%s_OffSpec_Off_Off.dat" % RUNS
SAMPLE = "REF_M_%s_Specular_++.dat" % SAMPLE_RUN
# The made-up record: case -> {file name: data lines}. Every exported file carries the two header lines that the
# comparison leaves out (the version and the date) and one that it keeps.
RECORD = {
    "magref-specular": {SPECULAR: ["0.01 1.0 0.1", "0.02 0.5 0.05"], OFFSPEC: ["0.1 0.2 3.0", "0.1 0.3 2.0"]},
    "magref-declared-correct": {SPECULAR: ["0.01 0.9 0.1", "0.02 0.4 0.04"]},
    "sample-test1_histo": {SAMPLE: ["0.03 0.7 0.07"]},
}
# The shapes of what a case that raised leaves in its OUTCOME.txt ("raised <type>: <text>", gate/magref_baseline.py):
# Python's own error of the system, which begins with its number in brackets and holds the path; h5py's, which holds
# "errno = <n>" inside its text and no bracket; the recorder's own missing file, which holds the path and no number.
PATH = "/made/up/REF_M/IPTS-%s/nexus/REF_M_%s.nxs.h5" % (EXPERIMENT, RUNS[0])
RAISED_PYTHON = "raised OSError: [Errno 5] Input/output error: '%s'" % PATH
RAISED_H5PY = ("raised OSError: Unable to synchronously open file (file read failed: time = made up, filename = '%s', "
               "file descriptor = 3, addr = 0, size = 8, errno = 5, error message = 'Input/output error', buf = 0x0, "
               "total read size = 8, bytes this sub-read = 8, bytes actually read = 0, offset = 0)" % PATH)
RAISED_MISSING = "raised FileNotFoundError: %s" % PATH
RAISED_OTHER_NUMBER = "raised PermissionError: [Errno 13] Permission denied: '%s'" % PATH
# The made-up recorder: copy a made-up record, end with an error, end without a record, or never end (having begun
# the first case). It writes its process id where the test can read it.
CHILD = """
import os, shutil, sys, time
mode, source, out, pid, error = sys.argv[1:6]
with open(pid, "w") as handle:
    handle.write(str(os.getpid()))
if mode == "copy":
    shutil.copytree(source, out)
elif mode == "fail":
    sys.stderr.write("Traceback (most recent call last):\\n" + error + "\\n")
    sys.exit(1)
elif mode == "none":
    os.makedirs(out)
elif mode == "hang":
    os.makedirs(os.path.join(out, "magref-specular"))
    time.sleep(3600)
"""


def _sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _write_record(root, record, outcomes=None, header="1.3.0", date="2026-12-06 12:00:00"):
    """A made-up record in ``root``: one directory per case, its files and its OUTCOME.txt, and a record.json.
    ``outcomes`` gives a case's raised line in place of its files."""
    outcomes = outcomes or {}
    for case, files in record.items():
        directory = os.path.join(root, case)
        os.makedirs(directory)
        if case in outcomes:
            text = outcomes[case] + "\n"
        else:
            text = "exported %d files\n%s\n" % (len(files), "\n".join(sorted(files)))
            for name, lines in files.items():
                with open(os.path.join(directory, name), "w", encoding="utf-8") as handle:
                    handle.write("# Datafile created by QuickNXS %s\n# Date: %s\n# Type: made up\n" % (header, date))
                    handle.write("\n".join(lines) + "\n")
        with open(os.path.join(directory, "OUTCOME.txt"), "w", encoding="utf-8") as handle:
            handle.write(text)
    with open(os.path.join(root, "record.json"), "w", encoding="utf-8") as handle:
        json.dump({"made up": True}, handle)


class MadeUp(object):
    """A made-up repository, reference, mount and cache with a baseline that the leg takes, and a source record that
    the made-up recorder copies (equal to the baseline until a test changes it)."""

    def __init__(self, root, leg, monkeypatch):
        self.root, self.leg = root, leg
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.repo = os.path.join(root, "repo")
        os.makedirs(self.repo)
        with open(os.path.join(self.repo, "pixi.lock"), "w", encoding="utf-8") as handle:
            handle.write("version: 6\n# made up\n")
        who = ("-c", "user.name=made up", "-c", "user.email=made-up@example.invalid")
        for args in (("init", "-q"), ("add", "pixi.lock"), who + ("commit", "-q", "-m", "a")):
            subprocess.run(["git", "-C", self.repo] + list(args), check=True, capture_output=True, env=env)
        self.reference = os.path.join(root, "reference")
        os.makedirs(os.path.join(self.reference, "reference"))
        with open(os.path.join(self.reference, "reference", "test-runs.tsv"), "w", encoding="utf-8") as handle:
            handle.write("purpose\tinstrument\texperiment\truns\tdirect_beam_experiment\tdirect_beam_runs\t"
                         "what_a_test_does_with_it\n")
            handle.write("magref-specular\tREF_M\tIPTS-%s\t%s,%s\tIPTS-%s\t%s\tmade up\n"
                         % (EXPERIMENT, RUNS[0], RUNS[1], BEAM_EXPERIMENT, BEAM_RUN))
            handle.write("magref-declared-correct\tREF_M\tIPTS-%s\t%s,%s\t\t\tmade up\n" % ((EXPERIMENT,) + RUNS))
        self.data_root = os.path.join(root, "data")
        self.mount = os.path.join(self.data_root, "REF_M")
        self.reads = os.path.join(self.mount, "IPTS-%s" % EXPERIMENT, "nexus")
        self.beam_reads = os.path.join(self.mount, "IPTS-%s" % BEAM_EXPERIMENT, "nexus")
        for directory in (self.reads, self.beam_reads):
            os.makedirs(directory)
        self.cache = os.path.join(root, "cache")
        self.baseline = os.path.join(self.cache, "magref-baseline")
        os.makedirs(self.cache)
        _write_record(self.baseline, RECORD)
        self.meta = {"quicknxs_tree": leg.BASELINE_TREE, "quicknxs_tree_modified": False,
                     "lock_sha256": _sha256(os.path.join(self.repo, "pixi.lock")), "cases": {}}
        self.write_meta()
        self.source = os.path.join(root, "source")
        _write_record(self.source, RECORD)
        self.pid = os.path.join(root, "pid")
        self.mode, self.states, self.calls = "copy", {}, []
        monkeypatch.setattr(leg, "record_command", self.command)
        monkeypatch.setattr(rows, "probe", self.probe)
        self.ctx = runner.Context(repo=self.repo, reference=self.reference, cache=self.cache,
                                  data_root=self.data_root)

    def write_meta(self, **changes):
        meta = dict(self.meta, **changes)
        with open(os.path.join(self.baseline, "record.json"), "w", encoding="utf-8") as handle:
            json.dump(meta, handle)

    def command(self, ctx, out):
        self.calls.append(out)
        return [sys.executable, "-c", CHILD, self.mode, self.source, out, self.pid, RAISED_PYTHON]

    def probe(self, path, bound=None):
        return self.states.get(path, "answers")

    def source_again(self, record=RECORD, **options):
        shutil.rmtree(self.source)
        _write_record(self.source, record, **options)

    def baseline_again(self, record=RECORD, **options):
        shutil.rmtree(self.baseline)
        _write_record(self.baseline, record, **options)
        self.write_meta()

    def run(self):
        status, _seconds, text = runner.run_leg(self.leg, self.ctx)
        return status, text


@pytest.fixture
def leg():
    found = [leg for leg in runner.discover(os.path.join(REPO, "gate", "legs")) if leg.NAME == "magref"]
    assert found, "the gate has no leg magref"
    assert not isinstance(found[0], runner.LoadFailure), found[0].error
    return found[0]


@pytest.fixture
def made_up(tmp_path, leg, monkeypatch):
    return MadeUp(str(tmp_path), leg, monkeypatch)


def _no_number(text):
    for number in NUMBERS:
        assert number not in text, (number, text)


def _files(record):
    return sum(len(files) + 1 for files in record.values())


@pytest.mark.timeout(60)
def test_equal_records_pass(made_up):
    """T1 (B1, B3): a made-up baseline and an equal record: the leg passes and names how many cases and files it
    compared. A case that raised in the baseline and raises the same way now: no difference."""
    status, text = made_up.run()
    assert status == runner.PASS, text
    assert "3 cases" in text and "%d files" % _files(RECORD) in text, text
    # B3: a case that raised in the baseline and raises the same way now is no difference, and is not looked at for
    # the host's fault (B4 looks at a case raised now and exported in the baseline): a directory it reads that errors
    # changes nothing
    made_up.baseline_again(outcomes={"magref-declared-correct": RAISED_MISSING})
    made_up.source_again(outcomes={"magref-declared-correct": RAISED_MISSING})
    made_up.states = {made_up.reads: "error"}
    status, text = made_up.run()
    assert status == runner.PASS, text


@pytest.mark.timeout(60)
def test_a_changed_line_fails_without_naming_a_run(made_up):
    """T2 (B3): one data line of one file changed: the leg fails; the detail names the case and the kind of file, and
    no made-up run or experiment number (five digits, in the file's name and in the path a case raised with) appears
    in what the leg returns. A case that raises now and did not in the baseline fails as well, and so does one that
    raised in the baseline and does not now."""
    changed = json.loads(json.dumps(RECORD))
    changed["magref-specular"][OFFSPEC][1] = "0.1 0.3 2.5"
    made_up.source_again(changed)
    status, text = made_up.run()
    assert status == runner.FAIL, text
    assert "magref-specular" in text and "OffSpec_Off_Off.dat" in text and "magref-declared-correct" not in text, text
    _no_number(text)
    made_up.source_again(outcomes={"magref-declared-correct": RAISED_MISSING})
    status, text = made_up.run()
    assert status == runner.FAIL and "cannot run" not in text, text
    assert "magref-declared-correct" in text and "FileNotFoundError" in text, text
    _no_number(text)
    # the other way: raised in the baseline, exported now
    made_up.baseline_again(outcomes={"magref-declared-correct": RAISED_MISSING})
    made_up.source_again()
    status, text = made_up.run()
    assert status == runner.FAIL and "magref-declared-correct" in text and "only in this tree" in text, text
    _no_number(text)


@pytest.mark.timeout(60)
def test_version_and_date_lines_are_left_out(made_up):
    """T3 (B1, V2): records that differ only in the version and the date lines pass."""
    made_up.source_again(header="9.9.9.dev1", date="2031-01-01 00:00:00")
    status, text = made_up.run()
    assert status == runner.PASS, text


@pytest.mark.timeout(60)
def test_a_file_in_one_record_only_fails(made_up):
    """T4 (B3): one file more in this tree's record, then one file less: the leg fails and names it."""
    extra = json.loads(json.dumps(RECORD))
    extra["magref-declared-correct"]["REF_M_%s+%s_OffSpec_all.dat" % RUNS] = ["0.1 0.2 1.0"]
    made_up.source_again(extra)
    status, text = made_up.run()
    assert status == runner.FAIL and "OffSpec_all.dat" in text and "only in this tree" in text, text
    _no_number(text)
    fewer = json.loads(json.dumps(RECORD))
    del fewer["magref-specular"][OFFSPEC]
    made_up.source_again(fewer)
    status, text = made_up.run()
    assert status == runner.FAIL and "OffSpec_Off_Off.dat" in text and "only in the baseline" in text, text
    _no_number(text)


@pytest.mark.timeout(60)
def test_the_baseline_must_be_the_named_one(made_up):
    """T5 (B2, B4): no magref-baseline/; no record.json; another tree; a modified tree; another lock hash. Each time
    the leg cannot run, names which, and gives the two commands that make the baseline; the recording step is not
    called. No reference and no cache: the leg cannot run either."""
    commands = ("pixi install --locked", "pixi run python -m gate.magref_baseline record --out "
                "\"$QUICKNXS_LIQREF_CACHE/magref-baseline\"")

    def cannot(says):
        status, text = made_up.run()
        assert status == runner.FAIL and "cannot run" in text and says in text, (says, text)
        for command in commands:
            assert command in text, (command, text)
        assert made_up.calls == [], made_up.calls

    made_up.write_meta(quicknxs_tree="0" * 40)
    cannot("made from another tree of quicknxs/")
    made_up.write_meta(quicknxs_tree_modified=True)
    cannot("made from a modified tree")
    made_up.write_meta(lock_sha256="1" * 64, commit=_head(made_up.repo))
    cannot("the baseline's record and its commit do not agree")
    os.remove(os.path.join(made_up.baseline, "record.json"))
    cannot("no record.json")
    shutil.rmtree(made_up.baseline)
    cannot("no baseline")
    for field, says in (("cache", "QUICKNXS_LIQREF_CACHE"), ("reference", "QUICKNXS_LIQREF_REFERENCE")):
        setattr(made_up.ctx, field, None)
        status, text = made_up.run()
        assert status == runner.FAIL and "cannot run" in text and says in text, text
        assert made_up.calls == [], made_up.calls


@pytest.mark.timeout(60)
def test_a_failed_recorder_is_a_failure(made_up):
    """T6 (B4): the recording step ends with an error: the leg fails and says so, with the last line the recorder
    wrote as its error and no number of a run in it; it does not compare (and does not pass on) an empty record. A
    recording step that ends without error and leaves no record fails too."""
    made_up.mode = "fail"
    status, text = made_up.run()
    assert status == runner.FAIL and "the recorder exited with status 1" in text, text
    assert "Input/output error" in text and "only in the baseline" not in text, text
    _no_number(text)
    made_up.mode = "none"
    status, text = made_up.run()
    assert status == runner.FAIL and "no record.json" in text, text


@pytest.mark.timeout(120)
def test_host_error_is_not_a_verdict(made_up, leg, monkeypatch):
    """T7 (B4): a case raised with one of the host's numbers (as Python writes it, and as h5py does), whatever the
    probe says; a case raised as a missing file while the probe of the directory it reads errors, and while it does
    not answer; the recording step not ending within a short bound while the probe errors: each is a host error that
    names the mount and no experiment. The same cases with a probe that answers: a difference, and a failure that says
    the recorder did not end (its child gone). A probe that says absent: the leg cannot run. A case raised with
    another number is the probe's to decide, as B4 makes no exception for it. The directories a case reads are its
    data's and its direct beam's, and the worst answer of them decides (an error or no answer, then absent). The mount
    itself absent: cannot run; erring: a host error."""
    def outcome(raised, state, expected, says):
        made_up.states = {made_up.reads: state, made_up.beam_reads: state}
        if raised is not None:
            made_up.source_again(outcomes={"magref-specular": raised})
        status, text = made_up.run()
        assert status == expected and says in text, (raised, state, text)
        if status == runner.HOST:
            assert made_up.mount in text and "IPTS" not in text, text
        _no_number(text)

    for raised in (RAISED_PYTHON, RAISED_H5PY):
        for state in ("answers", "absent"):
            outcome(raised, state, runner.HOST, "magref-specular")
    for state in ("error", "silent"):
        outcome(RAISED_MISSING, state, runner.HOST, "magref-specular")
    outcome(RAISED_MISSING, "answers", runner.FAIL, "magref-specular")
    outcome(RAISED_MISSING, "absent", runner.FAIL, "cannot run")
    outcome(RAISED_OTHER_NUMBER, "error", runner.HOST, "magref-specular")
    outcome(RAISED_OTHER_NUMBER, "answers", runner.FAIL, "PermissionError")
    # a case reads its direct beam's directory too; the worst answer of its directories decides
    mixed = {made_up.reads: "absent", made_up.beam_reads: "silent"}
    for states, expected in (({made_up.beam_reads: "error"}, runner.HOST), (mixed, runner.HOST),
                             ({made_up.beam_reads: "absent"}, runner.FAIL)):
        made_up.states = states
        status, text = made_up.run()
        assert status == expected, (states, text)
    made_up.source_again()
    monkeypatch.setattr(leg, "RECORD_BOUND", 2.0)
    made_up.mode = "hang"
    outcome(None, "error", runner.HOST, "did not end")
    outcome(None, "answers", runner.FAIL, "the recorder did not end within 2 s")
    with open(made_up.pid) as handle:
        pid = int(handle.read())
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)
    outcome(None, "absent", runner.FAIL, "cannot run")
    made_up.mode = "copy"
    made_up.states = {made_up.mount: "absent"}
    status, text = made_up.run()
    assert status == runner.FAIL and "cannot run" in text and made_up.mount in text, text
    made_up.states = {made_up.mount: "error"}
    status, text = made_up.run()
    assert status == runner.HOST and made_up.mount in text and "IPTS" not in text, text


@pytest.mark.timeout(60)
def test_the_leg_is_found_in_its_place(made_up, tmp_path, monkeypatch):
    """T8 (B1, B5): the gate's discovery lists magref after ground-truth and before reference-leak; after a run the
    scratch directory is gone, and the repository's working tree and the baseline's directory list as before. A
    scratch directory that would be under the repository or under the mount: the leg cannot run."""
    import tempfile

    names = [leg.NAME for leg in runner.discover(os.path.join(REPO, "gate", "legs"))]
    assert names.index("ground-truth") < names.index("magref") < names.index("reference-leak"), names
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    def listing():
        status = subprocess.run(["git", "-C", made_up.repo, "status", "--porcelain", "--untracked-files=all"],
                                capture_output=True, text=True, check=True).stdout
        return status, sorted(os.path.relpath(os.path.join(directory, name), made_up.baseline)
                              for directory, _subdirs, files in os.walk(made_up.baseline) for name in files)

    before = listing()
    status, text = made_up.run()
    assert status == runner.PASS, text
    assert made_up.calls and not os.listdir(str(scratch)), os.listdir(str(scratch))
    assert listing() == before
    # a scratch directory that would be under the repository or the mount: the leg cannot run, and leaves none
    for under in (made_up.repo, made_up.data_root):
        monkeypatch.setattr(tempfile, "tempdir", under)
        status, text = made_up.run()
        assert status == runner.FAIL and "cannot run" in text and "scratch directory would be under" in text, text
    assert listing() == before and sorted(os.listdir(made_up.data_root)) == ["REF_M"]



# ------------------------------------------------------------------------------------------------ K24
LOCK = """version: 6
environments:
  default:
    packages:
      linux-64:
      - conda: https://made.up/made-up-a-1.0.conda
      - pypi: ./
packages:
- conda: https://made.up/made-up-a-1.0.conda
  sha256: 1111111111111111111111111111111111111111111111111111111111111111
  md5: 22222222222222222222222222222222
- pypi: ./
  name: made-up
  version: 1.0.0.dev1
  sha256: 3333333333333333333333333333333333333333333333333333333333333333
  requires_python: '>=3.10,<3.13'
  editable: true
- conda: https://made.up/made-up-b-2.0.conda
  sha256: 4444444444444444444444444444444444444444444444444444444444444444
"""
OWN = ("- pypi: ./\n  name: made-up\n  version: 1.0.0.dev1\n"
       "  sha256: 3333333333333333333333333333333333333333333333333333333333333333\n"
       "  requires_python: '>=3.10,<3.13'\n  editable: true\n")


def _git_env():
    return dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def _head(repo):
    return subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], check=True, capture_output=True, text=True,
                          env=_git_env()).stdout.strip()


def _commit_lock(repo, text):
    """Commit ``text`` as the repository's pixi.lock (None: the lock taken out); return the commit."""
    who = ("-c", "user.name=made up", "-c", "user.email=made-up@example.invalid")
    path = os.path.join(repo, "pixi.lock")
    if text is None:
        subprocess.run(["git", "-C", repo, "rm", "-q", "pixi.lock"], check=True, capture_output=True, env=_git_env())
    else:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        subprocess.run(["git", "-C", repo, "add", "pixi.lock"], check=True, capture_output=True, env=_git_env())
    subprocess.run(["git", "-C", repo] + list(who) + ["commit", "-q", "-m", "made up"], check=True,
                   capture_output=True, env=_git_env())
    return _head(repo)


def _packages(text):
    from gate import magref_baseline

    return magref_baseline.lock_packages_sha256(text.encode())


def _whole(text):
    return hashlib.sha256(text.encode()).hexdigest()


@pytest.mark.timeout(60)
def test_the_hash_of_the_locks_packages():
    """T1 (K24, B1): the project's own entry left out, and nothing else; a lock without it hashed whole; two of it,
    and another format, refused."""
    from gate import magref_baseline

    base = _packages(LOCK)
    assert base != _whole(LOCK)
    same = {"its sha256": LOCK.replace("sha256: 3333", "sha256: 5555"),
            "its version": LOCK.replace("version: 1.0.0.dev1", "version: 1.0.0.dev9"),
            "a line added inside it": LOCK.replace("  editable: true\n", "  editable: true\n  made_up: 1\n")}
    for what, text in same.items():
        assert text != LOCK and _packages(text) == base, what
    other = {"another entry's sha256": LOCK.replace("sha256: 4444", "sha256: 6666"),
             "another entry's first line": LOCK.replace("- conda: https://made.up/made-up-b-2.0.conda\n",
                                                        "- conda: https://made.up/made-up-b-2.1.conda\n"),
             "an entry added": LOCK + "- conda: https://made.up/made-up-c-3.0.conda\n  sha256: 7777\n",
             "the indented line under environments taken out": LOCK.replace("      - pypi: ./\n", "", 1)}
    for what, text in other.items():
        assert text != LOCK and _packages(text) != base, what
    last = LOCK.replace(OWN, "") + OWN
    assert _packages(last) == _packages(last.replace("sha256: 3333", "sha256: 5555")) != _whole(last)
    assert _packages(last) == base  # the entry left out to the end of the file, its last line too
    without = LOCK.replace(OWN, "")
    assert _packages(without) == _whole(without)
    with pytest.raises(ValueError):
        _packages(LOCK + OWN)
    with pytest.raises(ValueError) as raised:
        _packages(LOCK.replace("version: 6", "version: 7", 1))
    assert "7" in str(raised.value), str(raised.value)
    assert magref_baseline.lock_packages_sha256(LOCK.encode()) == base


@pytest.mark.timeout(120)
def test_the_record_and_the_leg_are_tied_by_the_packages(made_up, monkeypatch):
    """T2 (K24, B2, B3): a record made by the recorder in a made-up repository holds both hashes, each the one it
    names; the leg takes a record whose packages hash is this tree's, whatever its whole hash, and cannot run on
    another, with its sentence."""
    from gate import magref_baseline

    _commit_lock(made_up.repo, LOCK)
    monkeypatch.setattr(magref_baseline, "REPO", made_up.repo)
    made = magref_baseline.provenance()
    assert (made["lock_sha256"], made["lock_packages_sha256"]) == (_whole(LOCK), _packages(LOCK)), made
    made_up.write_meta(lock_sha256="2" * 64, lock_packages_sha256=_packages(LOCK))
    status, text = made_up.run()
    assert status == runner.PASS, text
    made_up.write_meta(lock_packages_sha256="8" * 64)
    del made_up.calls[:]  # the run above recorded; this one must not
    status, text = made_up.run()
    assert status == runner.FAIL and "the baseline was made under other packages than this tree's pixi.lock holds" \
        in text and made_up.calls == [], text


@pytest.mark.timeout(120)
def test_a_record_made_before_is_read_by_its_own_lock(made_up):
    """T3 (K24, B4): a record without the packages hash, read through the lock of the commit it names: the project's
    sha256 line the only difference (taken: K23's case); another entry differs (cannot run, B3's sentence); the
    record's lock_sha256 not its commit's (cannot run: they do not agree); a commit not in the repository; a commit
    without pixi.lock."""
    older = _commit_lock(made_up.repo, LOCK.replace("sha256: 3333", "sha256: 5555"))
    other = _commit_lock(made_up.repo, LOCK.replace("sha256: 4444", "sha256: 6666"))
    none = _commit_lock(made_up.repo, None)
    _commit_lock(made_up.repo, LOCK)  # this tree's lock
    assert _whole(LOCK) != _whole(LOCK.replace("sha256: 3333", "sha256: 5555"))
    cases = ((older, _whole(LOCK.replace("sha256: 3333", "sha256: 5555")), None),
             (other, _whole(LOCK.replace("sha256: 4444", "sha256: 6666")),
              "the baseline was made under other packages than this tree's pixi.lock holds"),
             (older, "9" * 64, "the baseline's record and its commit do not agree"),
             ("0123456789abcdef0123456789abcdef01234567", "9" * 64, "names a commit that is not in this repository"),
             (none, "9" * 64, "the baseline's commit holds no pixi.lock"),
             (None, "9" * 64, "the baseline's record names no commit"))
    for commit, whole, says in cases:
        made_up.meta = {key: value for key, value in made_up.meta.items() if key not in ("lock_packages_sha256",
                                                                                         "commit")}
        made_up.write_meta(lock_sha256=whole, **({} if commit is None else {"commit": commit}))
        del made_up.calls[:]
        status, text = made_up.run()
        if says is None:
            assert status == runner.PASS, (commit, text)
        else:
            assert status == runner.FAIL and "cannot run" in text and says in text and made_up.calls == [], \
                (says, text)
