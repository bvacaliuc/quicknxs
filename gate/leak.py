"""The reference-leak rule (B9): what a branch adds over the campaign's base names nothing of the reference.

The tokens come from the exported reference at run time (``Tokens.from_reference`` says which columns and fields);
none is written in this repository. What is read: what every commit since the merge base with the base branch adds (a
merge commit for what it adds beyond its parents), what the working tree adds beyond HEAD (tracked, and untracked
files that are not ignored, whole), the name of every path added (a renamed path is added under its new name), the
commits' messages and the branch's name. Every added line is read as text: UTF-8, and a file holding a NUL byte (what
git takes for binary) byte for byte as Latin-1; a token written in another encoding or inside compressed content is
not seen. Names are listed NUL-separated with rename detection off, and contents are read from git's objects with the
added lines computed here (no diff text is asked of git), so what is read does not depend on the seat's git
configuration or attributes in six respects: the prefixes a diff prints, the quoting of names, a textconv driver, an
external diff driver, an attribute that marks a path as binary or as having no diff, and rename detection. No other
respect is claimed. Added content that cannot be read -- a committed file, a tracked file changed in the working
tree, an untracked file -- makes the leg unable to run, and the path is named. An untracked symbolic link is read as
git would add it, as the path it points to, not through it. An untracked path that git cannot add (a FIFO, a socket,
a device) is named and not opened. Each commit's message is read whole, from the commit object. Tokens are matched in
context, not as bare strings:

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
import difflib
import glob
import json
import os
import re
import stat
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
        """The tokens of an exported reference directory. Read, and nothing else:

        - every table ``reference/*.tsv``, by its columns' names, so that a table added later is read too: a column
          named ``ipts`` or for an experiment (``*experiment*``) gives experiments; one named for runs (``*run*``),
          for a sequence (``sequence``) or for files (``*file*``) gives every number of four digits or more in its
          cells; ``direct_beam`` gives direct-beam file names; one named for hashes (``*sha1*``) gives hashes; every
          cell gives the experiments written ``IPTS-<n>`` in it;
        - every recipe ``reference/recipes/*/*.json``: every ``IPTS-<n>`` in it (its paths included) and in its
          directory's name; the numbers of its file name, ``sequence``, ``runs``, ``config.RBnum`` and
          ``config.Sname``; ``config.DBname``; for each direct-beam file, ``name``, ``sha1``, ``db_runs`` and the
          numbers of its ``name`` and of its ``path``; the expected ``run`` and hashes of every file.

        Other fields are not read; the numbers of settings (the limits of the time of flight) are not runs."""
        experiments, runs, beams, hashes = set(), set(), set(), set()

        def experiment(text):
            experiments.update(match.group(1) for match in _EXPERIMENT.finditer(str(text or "")))

        def numbers(field):
            """The whole numbers a field records, in any of these shapes: a number, a list of numbers or of strings,
            one string of numbers (the exported recipes write direct-beam runs as "[<run> <run> ...]"), a cell of
            several (by commas, spaces or "position:run" pairs), a file's name or a path with numbers in it."""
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
                        elif "run" in name or name == "sequence" or "file" in name:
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
    """Added content the scan cannot read, so its lines cannot be attributed: the leg cannot run. ``path`` names it."""

    def __init__(self, path, why):
        Exception.__init__(self, "%s: %s" % (path, why))
        self.path, self.why = path, why


# Every git call fixes how paths are printed; names are listed NUL-separated (-z) with rename detection off, and no
# diff of contents is asked of git (contents come from its objects, see _file_added).
GIT_FIXED = ("-c", "core.quotePath=false", "-c", "diff.noprefix=false", "-c", "diff.mnemonicPrefix=false",
             "-c", "diff.relative=false", "-c", "color.ui=never")


GIT = "git"
GIT_TIMEOUT = 300.0
# What git says on its standard error when it could not reach a path: its listing is then not the whole of what is
# there (K21, B1). Observed with git 2.52: "warning: could not open directory 'd/': Permission denied" and "warning:
# unable to access 'u/.gitignore': Permission denied".
GIT_NOTICE = re.compile(r"could not open directory|unable to access|permission denied", re.IGNORECASE)
_QUOTED = re.compile(r"'([^']*)'")


def _git(repo, *args, check=True, raw=False):
    """git's standard output. Raises Unattributable if git cannot be started, does not end within GIT_TIMEOUT, ends
    with an error (when ``check``), or says on its standard error that it could not reach a path (GIT_NOTICE)."""
    failed = None
    try:
        result = subprocess.run((GIT, "-C", repo) + GIT_FIXED + args, capture_output=True, timeout=GIT_TIMEOUT)
    except subprocess.TimeoutExpired:
        failed = Unattributable("git " + args[0], "git did not end within %.0f s" % GIT_TIMEOUT)
    except OSError as error:
        failed = Unattributable("git " + args[0], "git could not be started (%s)" % type(error).__name__)
    if failed is not None:
        raise failed
    said = result.stderr.decode("utf-8", errors="replace").strip()
    if check and result.returncode != 0:
        raise Unattributable("git " + args[0], "git ended with status %d: %s" % (result.returncode, said[-300:]))
    for line in said.splitlines():
        if GIT_NOTICE.search(line):
            quoted = _QUOTED.search(line)
            raise Unattributable(quoted.group(1) if quoted else "git " + args[0], "git could not reach it: %s" %
                                 line.strip()[:300])
    return result.stdout if raw else result.stdout.decode("utf-8", errors="surrogateescape")


def _deleted(repo, path):
    """Look at a path git reports as deleted from the working tree (K21, B1, B2): the system says that it is not there,
    or it is a directory now (whose content git lists as untracked): a deletion. The system refuses to say, or a file
    is still there: Unattributable."""
    try:
        mode = os.lstat(os.path.join(repo, path)).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return
    except OSError as error:
        raise Unattributable(path, "git reports it deleted, and the system refuses to say whether it is there (%s)" %
                             type(error).__name__)
    if not stat.S_ISDIR(mode):
        raise Unattributable(path, "git reports it deleted, and it is there")


def _changed(repo, old, new=None):
    """[(status, path)] of what changed from ``old`` to ``new`` (the working tree when None). Deletions are left out;
    for the working tree each one is looked at first (``_deleted``)."""
    out = _git(repo, "diff", "--name-status", "-z", "--no-renames", "--no-ext-diff", old, *([new] if new else []),
               "--")
    fields = out.split("\0")
    changed = []
    for index in range(0, len(fields) - 1, 2):
        status, path = fields[index], fields[index + 1]
        if status.startswith("D"):
            if new is None:
                _deleted(repo, path)
        elif status:
            changed.append((status[0], path))
    return changed


def _read_blob(repo, revision, path):
    """The bytes of ``path`` at ``revision``, read from git's objects (no textconv, no filter), or None if absent."""
    result = subprocess.run(("git", "-C", repo) + GIT_FIXED + ("cat-file", "blob", "%s:%s" % (revision, path)),
                            capture_output=True, timeout=300)
    return result.stdout if result.returncode == 0 else None


def _lines(data):
    """The lines of a file's bytes as text: UTF-8, or Latin-1 byte for byte where the file holds a NUL byte."""
    if not data:
        return []
    return (data.decode("latin-1") if b"\0" in data else data.decode("utf-8", "replace")).splitlines()


def _new_lines(before, after):
    """[(line number, text)] of the lines of ``after`` that are not matched in ``before``."""
    matcher = difflib.SequenceMatcher(None, before, after, autojunk=False)
    return [(index + 1, after[index]) for tag, _a, _b, start, end in matcher.get_opcodes()
            if tag in ("insert", "replace") for index in range(start, end)]


def _kind(mode):
    return ("a FIFO" if stat.S_ISFIFO(mode) else "a socket" if stat.S_ISSOCK(mode) else
            "a directory" if stat.S_ISDIR(mode) else "a device")


def _working_content(repo, path, what):
    """The content git would add for ``path`` of the working tree: a symbolic link's target (not read through it), a
    regular file's bytes. Anything else -- a FIFO, a socket, a directory, a device -- is not opened (its kind is read
    with ``os.lstat``; K21, B2). Raises Unattributable if the content cannot be read or the path is not a file."""
    full = os.path.join(repo, path)
    try:
        mode = os.lstat(full).st_mode
        if stat.S_ISLNK(mode):
            return os.fsencode(os.readlink(full))
        if stat.S_ISREG(mode):
            # O_NONBLOCK: a path that became a FIFO after the lstat does not hold the scan (inferred, not run)
            descriptor = os.open(full, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
            with os.fdopen(descriptor, "rb") as handle:
                if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                    raise Unattributable(path, "%s is no longer a file: not read" % what)
                return handle.read()
    except OSError as error:
        raise Unattributable(path, "%s could not be read (%s)" % (what, type(error).__name__))
    raise Unattributable(path, "%s is %s, not a file: not opened" % (what, _kind(mode)))


def _file_added(repo, old, new, path):
    """[(line number, text)] that ``new`` (the working tree when None) adds to ``path`` over ``old``, both read from
    git's objects (the new one from the working tree as git would add it, for the working tree). Unreadable content
    raises Unattributable, naming the path."""
    if new:
        data = _read_blob(repo, new, path)
        if data is None:
            raise Unattributable(path, "its content at commit %s could not be read" % new[:12])
    else:
        data = _working_content(repo, path, "a tracked file changed in the working tree")
    return _new_lines(_lines(_read_blob(repo, old, path)), _lines(data))


def _unaddable(repo):
    """The untracked, not ignored paths of the working tree that git cannot add (a FIFO, a socket, a device). They are
    found by their mode (``os.lstat``) and never opened."""
    listed = _git(repo, "ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z").split("\0")
    ignored = {name.rstrip("/") for name in listed if name}
    found = []
    for directory, subdirectories, names in os.walk(repo):
        relative = os.path.relpath(directory, repo)
        relative = "" if relative == "." else relative
        subdirectories[:] = [name for name in subdirectories if os.path.join(relative, name) not in ignored and
                             not (relative == "" and name == ".git")]
        for name in names:
            path = os.path.join(relative, name)
            try:
                mode = os.lstat(os.path.join(directory, name)).st_mode
            except OSError:
                continue
            if path not in ignored and (stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode) or stat.S_ISCHR(mode) or
                                        stat.S_ISBLK(mode)):
                found.append(path)
    return sorted(found)


def _message(repo, commit):
    """The whole of a commit's message, read from the commit object (whatever characters it holds)."""
    raw = _git(repo, "cat-file", "commit", commit, raw=True)
    return raw.partition(b"\n\n")[2].decode("utf-8", "replace")


def _commit_places(repo, commit, parents):
    """(place, text) of what one commit adds: its lines over its first parent and the names of the paths it adds; for
    a merge, what it adds beyond its parents (a line or a path another parent holds is left out)."""
    label, first, others = "commit %s" % commit[:12], parents[0], parents[1:]
    places = []
    for status, path in _changed(repo, first, commit):
        held = [set(_lines(_read_blob(repo, other, path))) for other in others]
        if status == "A" and not any(_read_blob(repo, other, path) is not None for other in others):
            places.append((label, "path", path, None, path))
        for number, text in _file_added(repo, first, commit, path):
            if not any(text in lines for lines in held):
                places.append((label, "line", path, number, text))
    return places


def _added(repo, merge_base):
    """(place prefix, kind, path, line number, text) of what the branch adds over the merge base, as the module's
    description lists it: each commit since it, then the working tree beyond HEAD, tracked or not."""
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
    passed = []
    for path in [name for name in _git(repo, "ls-files", "--others", "--exclude-standard", "-z").split("\0") if name]:
        if path.endswith("/"):
            # git lists a repository of its own as one entry and adds it as a pointer to a commit: its name is added,
            # its content is not (K21, B3)
            if not os.path.lexists(os.path.join(repo, path, ".git")):
                raise Unattributable(path, "git lists this directory as one entry, and it holds no repository")
            places.append(("working tree", "path", path.rstrip("/"), None, path.rstrip("/")))
            passed.append((path, "a repository of its own: git adds it as a pointer to a commit, not its content"))
            continue
        places.append(("working tree", "path", path, None, path))
        data = _working_content(repo, path, "an untracked file")
        for number, text in enumerate(_lines(data), 1):
            places.append(("working tree", "line", path, number, text))
    return places, passed


def safe(text, tokens):
    """``text`` with each token of the reference that occurs in it replaced, in a run's context or not."""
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


def scan(repo, base, tokens, unread=None):
    """The findings in what the current branch of ``repo`` adds over ``base`` (a ref). Raises Unattributable, naming the
    path and saying why with every token left out, raised anew so that no error behind it, which holds the path as it
    was, is chained to it (K21, B4). ``unread``, if a list, receives (path, why) for each untracked path that is named
    and passed: one git cannot add (not opened), a repository of its own (not read)."""
    try:
        findings, passed = _scan(repo, base, tokens)
    except Unattributable as error:
        refused = Unattributable(safe(error.path, tokens), safe(error.why, tokens))
    else:
        refused = None
    if refused is not None:
        raise refused
    if unread is not None:
        unread.extend((safe(path, tokens), safe(why, tokens)) for path, why in passed)
    return findings


def _scan(repo, base, tokens):
    merge_base = _git(repo, "merge-base", "HEAD", base).strip()
    places = []
    added, passed = _added(repo, merge_base)
    passed = passed + [(path, "git cannot add it: not opened") for path in _unaddable(repo)]
    for prefix, kind, path, number, text in added:
        shown = safe(path, tokens)
        places.append(("%s path %s" % (prefix, shown) if kind == "path" else
                       "%s %s:%d" % (prefix, shown, number) if prefix != "working tree" else "%s:%d" % (shown, number),
                       text))
    for commit in _git(repo, "rev-list", "%s..HEAD" % merge_base).split():
        for index, line in enumerate(_message(repo, commit).splitlines(), 1):
            places.append(("commit %s message line %d" % (commit[:12], index), line))
    places.append(("the branch name", _git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()))
    findings, cache = [], {}
    for place, text in places:
        for kind, token in find(text, tokens):
            if not _base_holds(repo, merge_base, kind, token, cache):
                findings.append(Finding(place, kind, token))
    return findings, passed


def report(findings):
    """The findings as lines of text: place and class only (a place shows no token: scan leaves them out)."""
    return "\n".join("%s: %s" % (finding.place, finding.kind) for finding in findings)
