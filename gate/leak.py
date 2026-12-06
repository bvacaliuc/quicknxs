"""The reference-leak rule (B9): what a branch adds over the campaign's base names nothing of the reference.

The tokens come from the exported reference at run time (its recipes and every table of it, read by their columns'
names); none is written in this repository. What is read: what every commit since the merge base with the base branch
adds (a merge commit for what it adds itself, not what a parent brought), what the working tree adds beyond HEAD
(tracked, and untracked files that are not ignored, whole), the name of every path added, the commits' messages and
the branch's name. Every file is read whatever it is called and however the seat's git is configured. Tokens are
matched in context, not as bare strings:

- an experiment of the reference, written ``IPTS-<n>`` (or ``IPTS_<n>``, ``IPTS <n>``, any case);
- a run of the reference (a number of four digits or more) where it stands as a run: in a raw file name
  (``REF_L_<n>``, ``REF_M_<n>``, ``REFL_<n>``), in a list of runs (beside another number of five or six digits),
  or as a run setting (after ``run``, ``runs``, ``run_number``, ``run_array``, ``db_runs`` and the like) -- never
  as any number of five or six digits;
- a direct-beam file name of the reference, except names whose only digits are their angle (``A1_DB.txt``);
- a hash of the reference at the length it is recorded (a run of hex digits of exactly that length).

A token the base already holds in the same context does not fail (the maintainer's own names stay). A finding is
reported by its place (the commit, the file and line or the path, or the branch name) and its class; never by its
value: a path that holds a token is printed with the token left out. A token in a commit already pushed is not
answered by a later commit: the leg stays red (the plan's failure-mode row 19).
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
        """The tokens of an exported reference directory: every experiment, run, direct-beam file name and hash that
        any of its tables or any of its recipes records, whatever the shape of the field. The tables are every
        ``reference/*.tsv``, read by their columns' names, so that a table added later is read too: a column named
        for an experiment (``ipts``, ``*experiment*``), for runs (``*run*``, ``sequence``), for direct-beam files
        (``direct_beam``) or for hashes (``*sha1*``); an experiment written ``IPTS-<n>`` is read from every cell."""
        experiments, runs, beams, hashes = set(), set(), set(), set()

        def experiment(text):
            experiments.update(match.group(1) for match in _EXPERIMENT.finditer(str(text or "")))

        def numbers(field):
            """Every whole number a field records, whatever its shape: a number, a list of numbers or of strings, one
            string of numbers (the exported recipes write direct-beam runs as "[<run> <run> ...]"), a cell of
            several."""
            if field is not None:
                runs.update(re.findall(r"\d+", json.dumps(field) if not isinstance(field, str) else field))

        def parts(cell, separators=r"[,\s]+"):
            return [part.strip() for part in re.split(separators, cell or "") if part.strip()]

        base = os.path.join(reference, "reference")
        for path in sorted(glob.glob(os.path.join(base, "*.tsv"))):
            with open(path, encoding="utf-8") as handle:
                for row in csv.DictReader(handle, delimiter="\t"):
                    for column, cell in row.items():
                        name, cell = (column or "").lower(), cell if isinstance(cell, str) else ""
                        experiment(cell)
                        if name == "ipts" or "experiment" in name:
                            experiments.update(re.findall(r"\d{3,}", cell))
                        elif "sha1" in name:
                            hashes.update(part.lower() for part in parts(cell))
                        elif "run" in name or name == "sequence":
                            numbers(cell)
                        elif "direct_beam" in name:
                            beams.update(parts(cell, r","))
        for path in glob.glob(os.path.join(base, "recipes", "*", "*.json")):
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            recipe = json.loads(text)
            config = recipe.get("config") or {}
            experiment(text)                                  # every IPTS-<n> in the recipe, its paths included
            experiment(os.path.basename(os.path.dirname(path)))
            numbers(os.path.basename(path))
            for field in (recipe.get("sequence"), recipe.get("runs"), config.get("RBnum"), config.get("Sname")):
                numbers(field)
            names = config.get("DBname")
            beams.update(names if isinstance(names, list) else [names] if isinstance(names, str) else [])
            for beam in recipe.get("direct_beam", []):
                beams.add(beam.get("name", ""))
                hashes.add((beam.get("sha1") or "").lower())
                numbers(beam.get("db_runs"))
                numbers(beam.get("name"))
                numbers(_EXPERIMENT.sub("", str(beam.get("path") or "")))
            expected = recipe.get("expected", {})
            for part in [expected.get("combined", {})] + list(expected.get("per_angle", [])):
                numbers(part.get("run"))
                hashes.update((part.get(field) or "").lower() for field in ("data_sha1", "data_sha1_9digits"))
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


class Unattributable(Exception):
    """A line of a diff that the scan cannot attribute to a path: the leg cannot run."""


# Every git call fixes how paths are printed, whatever the seat's configuration; paths themselves are listed
# NUL-separated (-z), never parsed from a diff header.
GIT_FIXED = ("-c", "core.quotePath=false", "-c", "diff.noprefix=false", "-c", "diff.mnemonicPrefix=false",
             "-c", "diff.relative=false", "-c", "color.ui=never", "-c", "diff.external=")


def _git(repo, *args, check=True, raw=False):
    result = subprocess.run(("git", "-C", repo) + GIT_FIXED + args, capture_output=True, timeout=300)
    if check and result.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args[:3]), result.stderr.decode(errors="replace").strip()))
    return result.stdout if raw else result.stdout.decode("utf-8", errors="surrogateescape")


def _changed(repo, old, new=None):
    """[(status, path)] of what changed from ``old`` to ``new`` (the working tree when None), deletions left out."""
    out = _git(repo, "diff", "--name-status", "-z", "--no-renames", old, *([new] if new else []), "--")
    fields = out.split("\0")
    changed = []
    for index in range(0, len(fields) - 1, 2):
        status, path = fields[index], fields[index + 1]
        if status and not status.startswith("D"):
            changed.append((status[0], path))
    return changed


def added_lines(diff):
    """(binary, [(line number, text)]) of the added lines of a one-file diff. A line that adds text outside a hunk
    cannot be attributed and raises Unattributable."""
    lines, number, in_hunk, binary = [], 0, False, False
    for line in diff.split("\n"):
        if line.startswith("@@"):
            match = re.match(r"@@ -\S+ \+(\d+)", line)
            if not match:
                raise Unattributable("a hunk header the scan cannot read")
            number, in_hunk = int(match.group(1)), True
        elif not in_hunk:
            if line.startswith(("Binary files ", "GIT binary patch")):
                binary = True
            elif line.startswith("+") and not line.startswith("+++ "):
                raise Unattributable("an added line outside a hunk")
        elif line.startswith("+"):
            lines.append((number, line[1:]))
            number += 1
    return binary, lines


def _blob(repo, revision, path):
    return _git(repo, "cat-file", "blob", "%s:%s" % (revision, path), check=False, raw=True)


def _text_lines(data, binary):
    text = data.decode("latin-1") if binary or b"\0" in data else data.decode("utf-8", "replace")
    return list(enumerate(text.splitlines(), 1))


def _file_added(repo, old, new, path):
    """[(line number, text)] that ``new`` (the working tree when None) adds to ``path`` over ``old``."""
    diff = _git(repo, "diff", "--no-color", "--no-ext-diff", "--no-renames", "-U0", old, *([new] if new else []),
                "--", ":(literal)" + path)
    binary, lines = added_lines(diff)
    if not binary:
        return lines
    if new:
        return _text_lines(_blob(repo, new, path), True)
    with open(os.path.join(repo, path), "rb") as handle:
        return _text_lines(handle.read(), True)


def _commit_places(repo, commit, parents):
    """(place, text) of what one commit adds itself: its lines over its first parent and the names of the paths it
    adds; for a merge, a line or a path another parent already holds is that parent's, not the merge's."""
    label, first, others = "commit %s" % commit[:12], parents[0], parents[1:]
    places = []
    for status, path in _changed(repo, first, commit):
        held = [set(_blob(repo, other, path).decode("utf-8", "replace").splitlines()) for other in others]
        if status == "A" and not any(_blob(repo, other, path) for other in others):
            places.append((label, "path", path, None, path))
        for number, text in _file_added(repo, first, commit, path):
            if not any(text in lines for lines in held):
                places.append((label, "line", path, number, text))
    return places


def _added(repo, merge_base):
    """(place prefix, kind, path, line number, text) of everything the branch adds over the merge base: every
    commit since it, then the working tree beyond HEAD, tracked or not."""
    places = []
    for line in _git(repo, "rev-list", "--reverse", "--topo-order", "--parents", "%s..HEAD" % merge_base).split("\n"):
        if line.strip():
            commit, *parents = line.split()
            places.extend(_commit_places(repo, commit, parents))
    for status, path in _changed(repo, "HEAD"):
        if status == "A":
            places.append(("working tree", "path", path, None, path))
        for number, text in _file_added(repo, "HEAD", None, path):
            places.append(("working tree", "line", path, number, text))
    for path in [name for name in _git(repo, "ls-files", "--others", "--exclude-standard", "-z").split("\0") if name]:
        places.append(("working tree", "path", path, None, path))
        try:
            with open(os.path.join(repo, path), "rb") as handle:
                data = handle.read()
        except OSError:
            continue
        for number, text in _text_lines(data, False):
            places.append(("working tree", "line", path, number, text))
    return places


def safe(text, tokens):
    """``text`` with every token of the reference in it left out, whatever its context."""
    values = sorted(tokens.runs | tokens.experiments | tokens.beams | tokens.hashes, key=len, reverse=True)
    for value in values:
        text = re.sub(re.escape(value), "\u2026", text, flags=re.IGNORECASE)
    return text


def _base_holds(repo, merge_base, kind, token, cache):
    """Whether the base tree holds ``token`` in the context of ``kind``."""
    key = (kind, token)
    if key not in cache:
        cache[key] = any(found == key for path in _git(repo, "ls-tree", "-r", "--name-only", "-z", merge_base).split(
            "\0") if token.lower() in path.lower() for found in find(path, _only(kind, token)))
        if cache[key]:
            return True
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
    """Every finding of what the current branch of ``repo`` adds over ``base`` (a ref). Raises Unattributable."""
    merge_base = _git(repo, "merge-base", "HEAD", base).strip()
    places = []
    for prefix, kind, path, number, text in _added(repo, merge_base):
        shown = safe(path, tokens)
        places.append(("%s path %s" % (prefix, shown) if kind == "path" else
                       "%s %s:%d" % (prefix, shown, number) if prefix != "working tree" else "%s:%d" % (shown, number),
                       text))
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
    """The findings as lines of text: place and class only (a place shows no token: scan leaves them out)."""
    return "\n".join("%s: %s" % (finding.place, finding.kind) for finding in findings)
