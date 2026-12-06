"""The reference-leak rule (B9): what a branch adds over the campaign's base names nothing of the reference.

The tokens come from the exported reference at run time (its manifest, its recipes and its list of test runs); none
is written in this repository. What is read: the diff of the working tree against the merge base with the base
branch (added lines of tracked files; untracked files that are not ignored, whole), the messages of the commits since
the merge base, and the branch's name. Tokens are matched in context, not as bare strings:

- an experiment of the reference, written ``IPTS-<n>`` (or ``IPTS_<n>``, ``IPTS <n>``, any case);
- a run of the reference (a number of four digits or more) where it stands as a run: in a raw file name
  (``REF_L_<n>``, ``REF_M_<n>``, ``REFL_<n>``), in a list of runs (beside another number of five or six digits),
  or as a run setting (after ``run``, ``runs``, ``run_number``, ``run_array``, ``db_runs`` and the like) -- never
  as any number of five or six digits;
- a direct-beam file name of the reference, except names whose only digits are their angle (``A1_DB.txt``);
- a hash of the reference at the length it is recorded (a run of hex digits of exactly that length).

A token the base already holds in the same context does not fail (the maintainer's own names stay). A finding is
reported by its place (file and line, the commit, or the branch name) and its class; never by its value.
"""
import csv
import glob
import json
import os
import re
import subprocess

EXPERIMENT = "experiment"
RAW_FILE, RUN_LIST, RUN_SETTING = "run (raw file name)", "run (list of runs)", "run (run setting)"
BEAM = "direct-beam file name"

_EXPERIMENT = re.compile(r"IPTS[-_ ]?0*(\d+)(?!\d)", re.IGNORECASE)
_RAW_FILE = re.compile(r"(?<![A-Za-z0-9])REF_?[LM]_0*(\d+)(?!\d)", re.IGNORECASE)
_NUMBER = re.compile(r"(?<![\w.])0*(\d{5,6})(?![\w.])")
_LIST_LEFT = re.compile(r"(?<![\w.])\d{5,6}['\"]?\s*[,;+:-]\s*['\"]?$")
_LIST_RIGHT = re.compile(r"^['\"]?\s*[,;+:-]\s*['\"]?\d{5,6}(?![\w.])")
_SETTING_LEFT = re.compile(
    r"(?:\b(?:runs?|run_?numbers?|run_?nums?|run_?array|rb_?nums?|db_?runs?|direct_beam_runs|scans?)\b|--runs?)"
    r"['\"]?\s*[=:]?\s*[\[({'\"]?\s*(?:\d+['\"]?\s*[,;+]\s*['\"]?)*$", re.IGNORECASE)
_HEX = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{12,}(?![0-9a-fA-F])")


MIN_RUN_DIGITS = 4  # a run number shorter than this names no run (QuickNXS names an export by run 0)


class Tokens(object):
    def __init__(self, experiments=(), runs=(), beams=(), hashes=()):
        self.experiments = {str(int(value)) for value in experiments}
        self.runs = {str(int(value)) for value in runs if len(str(int(value))) >= MIN_RUN_DIGITS}
        self.beams = {name for name in beams if not angle_only(name)}
        self.hashes = {value.lower() for value in hashes}

    @classmethod
    def from_reference(cls, reference):
        """The tokens of an exported reference directory."""
        experiments, runs, beams, hashes = set(), set(), set(), set()

        def experiment(text):
            experiments.update(match.group(1) for match in _EXPERIMENT.finditer(text or ""))

        def numbers(text):
            runs.update(re.findall(r"\d+", "" if text is None else str(text)))

        base = os.path.join(reference, "reference")
        with open(os.path.join(base, "manifest.tsv"), encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                experiment(row.get("ipts"))
                numbers(row.get("runs"))
                numbers(row.get("sequence"))
                beams.update(name for name in (row.get("direct_beam") or "").split(",") if name)
                for field in ("direct_beam_sha1", "data_sha1", "data_sha1_9digits"):
                    hashes.update(value for value in (row.get(field) or "").split(",") if value)
        for path in glob.glob(os.path.join(base, "recipes", "*", "*.json")):
            with open(path, encoding="utf-8") as handle:
                recipe = json.load(handle)
            experiment(recipe.get("ipts"))
            numbers(recipe.get("sequence"))
            for run in recipe.get("runs", []):
                numbers(run)
            for beam in recipe.get("direct_beam", []):
                beams.add(beam.get("name", ""))
                hashes.add(beam.get("sha1", ""))
                for run in beam.get("db_runs") or []:
                    numbers(run)
            expected = recipe.get("expected", {})
            for part in [expected.get("combined", {})] + list(expected.get("per_angle", [])):
                numbers(part.get("run"))
                hashes.update(part.get(field, "") for field in ("data_sha1", "data_sha1_9digits"))
        with open(os.path.join(base, "test-runs.tsv"), encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                experiment(row.get("experiment"))
                experiment(row.get("direct_beam_experiment"))
                numbers(row.get("runs"))
                numbers(row.get("direct_beam_runs"))
        return cls(experiments, runs, {beam for beam in beams if beam}, {value for value in hashes if value})


def angle_only(name):
    """A direct-beam file name whose only digits are those of its angle token (``A<n>``)."""
    stem = os.path.splitext(name)[0]
    return not re.search(r"\d", re.sub(r"A\d+", "", stem))


# ------------------------------------------------------------------------------------------------ the matchers
def _experiments(line, tokens):
    return {match.group(1) for match in _EXPERIMENT.finditer(line) if match.group(1) in tokens.experiments}


def _raw_files(line, tokens):
    return {match.group(1) for match in _RAW_FILE.finditer(line) if match.group(1) in tokens.runs}


def _run_lists(line, tokens):
    found = set()
    for match in _NUMBER.finditer(line):
        if match.group(1) in tokens.runs and (_LIST_LEFT.search(line[:match.start()]) or
                                               _LIST_RIGHT.search(line[match.end():])):
            found.add(match.group(1))
    return found


def _run_settings(line, tokens):
    return {match.group(1) for match in _NUMBER.finditer(line)
            if match.group(1) in tokens.runs and _SETTING_LEFT.search(line[max(0, match.start() - 80):match.start()])}


def _beams(line, tokens):
    lowered = line.lower()
    return {name for name in tokens.beams
            if re.search(r"(?<![\w.-])%s(?![\w])" % re.escape(name.lower()), lowered)}


def _hashes(line, tokens):
    return {match.group(0).lower() for match in _HEX.finditer(line) if match.group(0).lower() in tokens.hashes}


MATCHERS = {EXPERIMENT: _experiments, RAW_FILE: _raw_files, RUN_LIST: _run_lists, RUN_SETTING: _run_settings,
            BEAM: _beams, "hash": _hashes}


def find(line, tokens):
    """[(class, token)] in one line of text."""
    found = []
    for kind, matcher in MATCHERS.items():
        for token in sorted(matcher(line, tokens)):
            found.append(("hash (%d hex digits)" % len(token) if kind == "hash" else kind, token))
    return found


# ------------------------------------------------------------------------------------------------ the scan
class Finding(object):
    def __init__(self, place, kind, token):
        self.place, self.kind, self._token = place, kind, token

    def __repr__(self):
        return "Finding(%r, %r)" % (self.place, self.kind)

    def __eq__(self, other):
        return isinstance(other, Finding) and (self.place, self.kind) == (other.place, other.kind)


def _git(repo, *args, check=True):
    result = subprocess.run(("git", "-C", repo) + args, capture_output=True, timeout=300)
    if check and result.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), result.stderr.decode(errors="replace").strip()))
    return result.stdout.decode("utf-8", errors="replace")


def _added(repo, merge_base):
    """[(path, line number, text)] of what the working tree adds over ``merge_base``."""
    added = []
    binary = set()
    for line in _git(repo, "diff", "--numstat", "--no-renames", merge_base, "--").splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] == "-" and parts[1] == "-":
            binary.add(parts[2])
    path, number = None, 0
    for line in _git(repo, "diff", "--no-color", "--no-ext-diff", "--no-renames", "-U0", merge_base, "--").splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            number = int(re.match(r"@@ -\S+ \+(\d+)", line).group(1))
        elif line.startswith("+") and path is not None:
            added.append((path, number, line[1:]))
            number += 1
    untracked = [name for name in _git(repo, "ls-files", "--others", "--exclude-standard", "-z").split("\0") if name]
    for name in sorted(binary) + untracked:
        try:
            with open(os.path.join(repo, name), "rb") as handle:
                data = handle.read()
        except OSError:
            continue
        text = data.decode("latin-1") if name in binary or b"\0" in data else data.decode("utf-8", "replace")
        for index, line in enumerate(text.splitlines(), 1):
            added.append((name, index, line))
    return added


def _base_holds(repo, merge_base, kind, token, cache):
    """Whether the base tree holds ``token`` in the context of ``kind``."""
    key = (kind, token)
    if key not in cache:
        cache[key] = False
        names = _git(repo, "grep", "-I", "-i", "-F", "-l", "-e", token, merge_base, "--", check=False).splitlines()
        for name in names:
            path = name.split(":", 1)[1] if ":" in name else name
            text = _git(repo, "show", "%s:%s" % (merge_base, path), check=False)
            if any(found == key for line in text.splitlines() for found in find(line, _only(kind, token))):
                cache[key] = True
                break
    return cache[key]


def _only(kind, token):
    """Tokens holding ``token`` alone, in the set its class reads."""
    if kind == EXPERIMENT:
        return Tokens(experiments=[token])
    if kind in (RAW_FILE, RUN_LIST, RUN_SETTING):
        return Tokens(runs=[token])
    if kind == BEAM:
        return Tokens(beams=[token])
    return Tokens(hashes=[token])


def scan(repo, base, tokens):
    """Every finding of what the current branch of ``repo`` adds over ``base`` (a ref)."""
    merge_base = _git(repo, "merge-base", "HEAD", base).strip()
    places = []
    for path, number, text in _added(repo, merge_base):
        places.append(("%s:%d" % (path, number), text))
    for block in _git(repo, "log", "--format=%H%x00%B%x01", "%s..HEAD" % merge_base).split("\x01"):
        if "\x00" not in block:
            continue
        commit, message = block.strip("\n").split("\x00", 1)
        for index, line in enumerate(message.splitlines(), 1):
            places.append(("commit %s message line %d" % (commit[:12], index), line))
    places.append(("the branch name", _git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()))
    findings, cache = [], {}
    for place, text in places:
        for kind, token in find(text, tokens):
            if not _base_holds(repo, merge_base, kind, token, cache):
                findings.append(Finding(place, kind, token))
    return findings


def report(findings):
    """The findings as lines of text: place and class only."""
    return "\n".join("%s: %s" % (finding.place, finding.kind) for finding in findings)
