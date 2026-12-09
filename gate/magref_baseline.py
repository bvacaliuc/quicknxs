"""The MAGREF baseline: what QuickNXS exports for fixed MAGREF inputs, recorded outside the repository.

    python -m gate.magref_baseline record --out <directory outside the repository>
    python -m gate.magref_baseline compare <record A> <record B>

``record`` reduces and exports, without a display, every case of ``cases()``: the MAGREF sets of the
campaign reference's list of test runs (read at run time from ``$QUICKNXS_LIQREF_REFERENCE``) and the
sample files under ``tests/``. Each case is reduced with QuickNXS's default extraction options (the
reflected-beam position from the geometry, the default widths; each run's number set as the window
sets it), normalised by the set's direct-beam
run where the list names one, by the file itself for a sample file, and not at all otherwise. Its
specular and off-specular data are exported as QuickNXS's per-state and combined ASCII files into
``<out>/<case>/``, with ``OUTCOME.txt`` beside them: the files exported, or the exception raised.
``<out>/record.json`` names the commit, the tree of ``quicknxs/``, the lock file's hash, the
environment, the host and the date. QuickNXS writes each input's absolute path into the headers it exports; the
record writes the clone's directory there as ``<clone>`` and drops the trailing spaces of those files' comment lines
(the header pads its "File" column to the longest path), so that a record does not depend on where the clone is (two
records of one tree from clones in different directories compare equal).

``compare`` lists every difference between two records, by file and line: a file present in one record
only, a line that differs, a line one file has and the other has not. The two header lines that carry
the program's version and the date are left out, and so is the record's own ``record.json`` (its host, date and
paths); nothing else. It exits 0 only when there is no difference.

No output of a record, and no hash of one, belongs in the repository.
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import platform
import re
import socket
import subprocess
import sys
import traceback

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGREF_SETS = ("magref-specular", "magref-declared-correct")
SAMPLE_FILES = ("test1_histo.nxs", "test1_event.nxs", "test_refl_histo.nxs")
DATA_ROOT = "/SNS"
EXPORT_NAME = "{instrument}_{numbers}_{item}_{state}.{type}"
OUTCOME = "OUTCOME.txt"
RECORD = "record.json"
# The two header lines QuickNXS writes that carry the program's version and the time (quicknxs/qio.py,
# HeaderCreator._get_general_header); written into every file as comments.
LEFT_OUT = (re.compile(r"^# Datafile created by QuickNXS "), re.compile(r"^# Date: "))


class Case(object):
    def __init__(self, name, data_files, norm_file=None, self_normalised=False):
        self.name, self.data_files, self.norm_file, self.self_normalised = name, data_files, norm_file, self_normalised


def reference_runs(reference):
    """The rows of the reference's list of test runs, keyed by purpose."""
    path = os.path.join(reference, "reference", "test-runs.tsv")
    with open(path, encoding="utf-8") as handle:
        return {row["purpose"]: row for row in csv.DictReader(handle, delimiter="\t")}


def run_file(data_root, instrument, experiment, run):
    return os.path.join(data_root, instrument, experiment, "nexus", "%s_%s.nxs.h5" % (instrument, run))


def cases(reference, data_root=DATA_ROOT, repo=REPO):
    """The MAGREF sets of the reference, then the sample files of the repository."""
    rows = reference_runs(reference)
    found = []
    for purpose in MAGREF_SETS:
        if purpose not in rows:
            raise KeyError("the reference's list of test runs has no set %r" % purpose)
        row = rows[purpose]
        data = [run_file(data_root, row["instrument"], row["experiment"], run.strip())
                for run in row["runs"].split(",") if run.strip()]
        beams = [run.strip() for run in (row.get("direct_beam_runs") or "").split(",") if run.strip()]
        norm = run_file(data_root, row["instrument"], row["direct_beam_experiment"] or row["experiment"], beams[0]) \
            if beams else None
        found.append(Case(purpose, data, norm))
    for name in SAMPLE_FILES:
        found.append(Case("sample-" + name.split(".")[0], [os.path.join(repo, "tests", name)], self_normalised=True))
    return found


def reduce_case(case, out):
    """Reduce and export one case into ``out``; return the names of the files exported."""
    from quicknxs.qio import Exporter
    from quicknxs.qreduce import NXSData, Reflectivity

    for path in case.data_files + ([case.norm_file] if case.norm_file else []):
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
    norm = None
    if case.norm_file:
        beam = NXSData(case.norm_file)
        norm = Reflectivity(beam[0], number=str(beam.number))
    refls, channels = [], None
    for path in case.data_files:
        data = NXSData(path)
        if channels is None:
            channels = list(data.keys())
        if case.self_normalised:
            norm = Reflectivity(data[0], number=str(data.number))
        # `number` as the window sets it (main_gui.py, the Reflectivity options): the exporter keys each run's data
        # by it, so runs left at the default '0' would all be read as one.
        refls.append(Reflectivity(data[0], normalization=norm, number=str(data.number)))
    exporter = Exporter(channels, refls)
    exporter.extract_reflectivity()
    exporter.extract_offspecular()
    exporter.export_data(out, naming=EXPORT_NAME, multi_ascii=True, combined_ascii=True)
    return sorted(os.path.basename(path) for path in exporter.exported_files_data)


CLONE = "<clone>"


def _without_clone(directory, inputs):
    """Write every exported file of ``directory`` again with the inputs' directory replaced by CLONE: QuickNXS writes
    the absolute path of each input into its headers, and a record must not depend on where the clone is."""
    prefix = os.path.abspath(inputs).rstrip(os.sep) + os.sep
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        with open(path, encoding="utf-8", errors="surrogateescape") as handle:
            text = handle.read()
        if prefix in text:
            # The header pads the "File" column to the longest path, so a header line's trailing spaces depend on the
            # clone's path too: they are dropped from the comment lines of such a file; data lines are not touched.
            lines = text.replace(prefix, CLONE + os.sep).split("\n")
            lines = [line.rstrip(" ") if line.startswith("#") else line for line in lines]
            with open(path, "w", encoding="utf-8", errors="surrogateescape") as handle:
                handle.write("\n".join(lines))


def _git(*args):
    result = subprocess.run(("git", "-C", REPO) + args, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else "unavailable: " + result.stderr.strip()


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


LOCK_FORMAT = b"version: 6"  # the one format of pixi.lock the gate reads (the maintainer's decision of 2026-12-07)
OWN_ENTRY = b"- pypi: ./"  # the first line of the project's own entry among the lock's packages


def lock_packages_sha256(content):
    """The SHA-256 of a pixi.lock's bytes without the project's own entry (K24, B1): without the lines from the
    top-level line ``- pypi: ./`` up to, and not with, the next line that begins ``- `` in the first column, or up to
    the end. A lock without such an entry is hashed whole. Raises ValueError for a lock whose first line is not
    ``version: 6`` (the format named) and for one with more than one such entry."""
    lines = content.splitlines(keepends=True)
    first = lines[0].rstrip(b"\r\n") if lines else b""
    if first != LOCK_FORMAT:
        raise ValueError("the lock is not of format 6: its first line is %r" % first.decode("utf-8", "replace"))
    starts = [index for index, line in enumerate(lines) if line.rstrip(b"\r\n") == OWN_ENTRY]
    if len(starts) > 1:
        raise ValueError("the lock holds %d entries of the project's own (%s), not one" % (
            len(starts), OWN_ENTRY.decode()))
    if starts:
        start = starts[0]
        end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith(b"- ")), len(lines))
        lines = lines[:start] + lines[end:]
    return hashlib.sha256(b"".join(lines)).hexdigest()


def _packages_of(lock):
    try:
        with open(lock, "rb") as handle:
            return lock_packages_sha256(handle.read())
    except ValueError as error:
        return "refused: %s" % error


def provenance():
    import numpy
    import quicknxs

    lock = os.path.join(REPO, "pixi.lock")
    return {
        "commit": _git("rev-parse", "HEAD"),
        "quicknxs_tree": _git("rev-parse", "HEAD:quicknxs"),
        "quicknxs_tree_modified": _git("status", "--porcelain", "--", "quicknxs") != "",
        "quicknxs_imported_from": os.path.dirname(os.path.abspath(quicknxs.__file__)),
        "lock_sha256": _sha256(lock) if os.path.isfile(lock) else "no lock file",
        "lock_packages_sha256": _packages_of(lock) if os.path.isfile(lock) else "no lock file",
        "python": platform.python_version(),
        "numpy": numpy.__version__,
        "host": socket.gethostname(),
        "when_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def record(out, reference, data_root=DATA_ROOT, inputs=REPO):
    """Record every case into ``out``, which must not exist yet; the sample files are read from ``inputs``/tests.
    Returns the number of cases that raised."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.makedirs(out)
    raised, summary = 0, {}
    for case in cases(reference, data_root, inputs):
        directory = os.path.join(out, case.name)
        os.makedirs(directory)
        try:
            files = reduce_case(case, directory)
            outcome = "exported %d files\n%s\n" % (len(files), "\n".join(files))
        except Exception as error:  # noqa: BLE001 -- a raise is part of what is recorded
            raised += 1
            outcome = "raised %s: %s\n" % (type(error).__name__, error)
            traceback.print_exc()
        with open(os.path.join(directory, OUTCOME), "w", encoding="utf-8") as handle:
            handle.write(outcome)
        _without_clone(directory, inputs)
        summary[case.name] = outcome.splitlines()[0]
        print("%-28s %s" % (case.name, summary[case.name]))
    meta = provenance()
    meta["cases"] = summary
    with open(os.path.join(out, RECORD), "w", encoding="utf-8") as handle:
        json.dump(meta, handle, indent=1, sort_keys=True)
    return raised


def _files(root):
    found = []
    for directory, _subdirs, names in os.walk(root):
        for name in names:
            path = os.path.relpath(os.path.join(directory, name), root)
            if path != RECORD:
                found.append(path)
    return sorted(found)


def _kept(path):
    """The lines of a file that are compared, each with its line number (1-based)."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        return [(number, line.rstrip("\n")) for number, line in enumerate(handle, 1)
                if not any(pattern.match(line) for pattern in LEFT_OUT)]


def compare(a, b):
    """Every difference between records ``a`` and ``b``, as lines of text."""
    differences = []
    files_a, files_b = set(_files(a)), set(_files(b))
    for path in sorted(files_a - files_b):
        differences.append("%s: only in %s" % (path, a))
    for path in sorted(files_b - files_a):
        differences.append("%s: only in %s" % (path, b))
    for path in sorted(files_a & files_b):
        lines_a, lines_b = _kept(os.path.join(a, path)), _kept(os.path.join(b, path))
        for index in range(max(len(lines_a), len(lines_b))):
            one = lines_a[index] if index < len(lines_a) else None
            two = lines_b[index] if index < len(lines_b) else None
            if one is None:
                differences.append("%s: line %d of B has no counterpart in A" % (path, two[0]))
            elif two is None:
                differences.append("%s: line %d of A has no counterpart in B" % (path, one[0]))
            elif one[1] != two[1]:
                differences.append("%s: line %d of A differs from line %d of B" % (path, one[0], two[0]))
    return differences


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("record", help="record the baseline into a new directory")
    one.add_argument("--out", required=True)
    one.add_argument("--reference", default=os.environ.get("QUICKNXS_LIQREF_REFERENCE"))
    one.add_argument("--data-root", default=DATA_ROOT)
    one.add_argument("--inputs", default=REPO, help="the directory whose tests/ holds the sample files (this clone)")
    two = commands.add_parser("compare", help="list every difference between two records")
    two.add_argument("a")
    two.add_argument("b")
    args = parser.parse_args(argv)
    if args.command == "record":
        if not args.reference:
            parser.error("no reference: set QUICKNXS_LIQREF_REFERENCE or pass --reference")
        if os.path.realpath(args.out).startswith(os.path.realpath(REPO) + os.sep) and \
                not os.path.realpath(args.out).startswith(os.path.realpath(_git("rev-parse", "--absolute-git-dir"))):
            parser.error("the record goes outside the repository's working tree")
        raised = record(args.out, args.reference, args.data_root, args.inputs)
        print("record: %s (%d cases raised)" % (args.out, raised))
        return 0
    differences = compare(args.a, args.b)
    for line in differences:
        print(line)
    print("compare: %d differences (the version and date header lines left out)" % len(differences))
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
