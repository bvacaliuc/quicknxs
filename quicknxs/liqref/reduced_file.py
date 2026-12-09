"""A reduced file of the new workflow, opened as a recipe (K4): what its header lacks is made good in the open.

``open_reduced_file(path, raw_directory, direct_beam_directory, experiment=None)`` takes the path of a combined file,
``REFL_<sequence>_combined<suffix>.dat``, and returns an ``Opened``: K2's ``Recipe``, the sequence, the suffix and the
notes. Importing this module imports neither Qt, nor ``quicknxs.config``, nor Mantid, nor the library, nor pyplot,
and creates no file in the user's home or the working directory (tests/liqref_reduced_file_test.py, T2; the
interpreter's own bytecode cache is not counted). The function reads the file it is given and lists that
file's directory; it opens no direct-beam file and lists no other directory (T7, T10, which count those calls); that
it opens no other file and writes nothing is read in the code, not run.

B2. A file of the new workflow: its name is ``REFL_<digits>_combined<suffix>.dat``; among its header lines (those
before the first line that does not start with ``#``) one starts with ``# Config:``, and what follows ``# Config: ``
is a JSON object. The first such line is taken, as the library's own loader takes it. Anything else is refused with
a sentence that says what is wrong; a header line longer than LINE_BOUND bytes is refused, and so is a file with no
data after its header, and an empty one. After the header the reader reads the first line, of at most LINE_BOUND
bytes and one; if that line is blank, it reads at most LINE_BOUND bytes more, for anything that is not blank.

B3. The runs come from the per-angle files beside it (``REFL_<sequence>_<position>_<run><suffix>.dat``, the opened
file's own sequence and suffix, compared whole: the suffix is text, not a pattern): positions 1 to n, each once, in
the order of their positions; a missing position or one two files claim is refused. With no such file, the header's
``RBnum`` is taken if it is a list as long as its direct-beam names, and refused otherwise. Both there and different:
the per-angle files' runs, and a note.

B4. The settings are the header's object but for the seven the adapter sets on every call (``adapter.OWNED``), which
are left out and named in a note. The experiment is the caller's if given, else the header's ``experiment_id``;
with neither the file is refused. The header's directories are not used (a note names them where they hold one);
the two directories are the caller's. Whether a setting is one the library has is the adapter's to say.

B5. ``tof_min``, ``tof_max``, ``ThetaShift``, ``ScaleFactor``, ``useBS``: a list with at least one entry and fewer
entries than there are runs is completed with its last entry, and a note says so. No other setting is changed.

B6. Each different direct-beam name of the header's ``DBname`` (a list; a name that is a path is refused) is looked
for in the caller's direct-beam directory with ``os.path.isfile``, once, and a note says whether it is there; the file
is not opened, and a name not found is a note, not a refusal.

B7, B8. A note says that the file does not name the release that wrote it, with its time of modification. Notes are
``Note(kind, about, sentence)`` of the closed list ``KINDS``.

B9. The refusals of B9's closed list are K2's ``LiqrefError``; an error of the system while the file is read or its
directory listed is raised as that type with the system's error as its cause. A path that is neither text, nor bytes,
nor a path object raises the interpreter's ``TypeError``. What stands at the path when the reader looks at it -- a
named pipe, a socket, a device -- is refused without being opened; what is put there after the look is opened
without blocking and is not read: a named pipe or a device is refused, a directory is refused by the system's own
error. The one descriptor the reader opens is closed whether it reads the file or refuses it.

B10. The header's object is parsed as JSON and by nothing else; no path the header holds is opened or listed.

QuickNXS's line (K6, B7). A file QuickNXS saved (``quicknxs/liqref/export.py``) carries one line more, the header's
last: ``# QuickNXS: `` and a JSON object of ``format`` (1), ``runs`` (every run of the sequence, null where a position
has none), ``direct_beams`` (one object for each run, its position, name and K5's record), ``quicknxs`` and
``library``. It is read in the one pass over the header. Where it is taken, the recipe's runs are the line's (B3 does
not apply: the per-angle files beside it are listed once and compared, and a difference is a note, not a refusal);
``Opened.records`` holds K5's ``Record`` for each direct beam and ``Opened.written_by`` a ``Writer``; the notes say the
runs are the line's and name both versions in place of "the writer not stated". A line of that start that is not the
header's last is a comment like another. A line that is not of that shape is not taken: a note says why, and the file
opens as one without it. These notes are of a second closed list, ``KINDS_SAVED``, beside ``KINDS``. The records are
given back as data: nothing they name is opened or listed. A file without the line opens as before.
"""
import collections
import dataclasses
import datetime
import json
import math
import os
import re

from quicknxs.liqref import files
from quicknxs.liqref.adapter import OWNED, LiqrefError, Recipe

LINE_BOUND = 1 << 20  # bytes: a header line longer than this is refused
FILE_BOUND = 64 << 20  # bytes: a file larger than this is refused (K25, B6)
CONFIG = "# Config: "
_NAME = re.compile(r"REFL_([0-9]+)_combined(.*)\.dat\Z", re.DOTALL)  # [0-9]: no other script's digits
COMPLETED = ("tof_min", "tof_max", "ThetaShift", "ScaleFactor", "useBS")
DIRECTORIES = ("_NEXUSpathRB_override", "_DBpath_override", "_Spath_override", "_BINpath_override")
KINDS = ("runs from the per-angle files", "runs from the header", "runs that differ from the header",
         "a list completed", "settings left to the adapter", "the header's directories not used",
         "a direct-beam file found", "a direct-beam file missing", "the writer not stated")
# the kinds only a file with QuickNXS's line can give (K6, B7): a second closed list beside KINDS
KINDS_SAVED = ("runs from QuickNXS's line", "per-angle files that differ from QuickNXS's line", "the writer stated",
               "QuickNXS's line not taken")
QUICKNXS = "# QuickNXS: "
_LINE_KEYS = ("format", "runs", "direct_beams", "quicknxs", "library")
_BEAM_KEYS = ("position", "name", "path", "sha1", "db_runs", "mtime")


@dataclasses.dataclass(frozen=True)
class Note:
    kind: str
    about: str
    sentence: str


@dataclasses.dataclass(frozen=True)
class Writer:
    quicknxs: str
    library_version: str
    library_commit: str


@dataclasses.dataclass(frozen=True)
class Opened:
    recipe: Recipe
    sequence: str
    suffix: str
    notes: tuple
    records: tuple = ()
    written_by: object = None


def _header(path):
    """(the first `# Config:` object, the file's time of modification). The file is opened through the package's one
    place that opens (``files.open_regular``, K25): what stands at the path at the look, a named pipe, a socket or a
    device, is refused without being opened; what is put there after the look is opened without blocking and not read;
    a directory is refused by the system's own error; the descriptor is closed when this returns and when it raises. A
    file whose size is over FILE_BOUND is refused before a line is read, and one that gives more than FILE_BOUND bytes
    while its header is read is refused. After the header the reader reads its first line, of at most LINE_BOUND bytes
    and one, and if that line is blank at most LINE_BOUND bytes more, for anything that is not blank."""
    config_line, data, empty, too_long, last = None, False, True, False, None
    with files.open_regular(path, "the file") as (handle, status):
        modified = status.st_mtime
        if status.st_size > FILE_BOUND:
            raise LiqrefError("the file is larger than %d bytes (%d): it is not read" % (FILE_BOUND, status.st_size))
        given = 0
        while True:
            raw = handle.readline(LINE_BOUND + 1)
            given += len(raw)
            if given > FILE_BOUND:
                raise LiqrefError("the file gave more than %d bytes while its header was read: it is not taken"
                                  % FILE_BOUND)
            if not raw:
                break
            empty = False
            if not raw.startswith(b"#"):
                data = bool(raw.strip()) or bool(handle.read(LINE_BOUND).strip())
                break
            if len(raw) > LINE_BOUND:
                too_long = True
                break
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as error:
                raise LiqrefError("a line of the file's header is not UTF-8 text") from error
            if config_line is None and text.startswith(CONFIG.rstrip()):
                config_line = text
            last = text  # the header's last line, at the end of the loop (K6, B7)
    if empty:
        raise LiqrefError("the file is empty")
    if too_long:
        raise LiqrefError("a line of the file's header is longer than %d bytes" % LINE_BOUND)
    if config_line is None:
        raise LiqrefError("not a file of the new workflow: its header has no line that starts with '# Config:'")
    try:
        config = json.loads(config_line[len(CONFIG):])
    except ValueError:
        raise LiqrefError("the header's '# Config:' line does not hold JSON") from None
    except RecursionError:
        raise LiqrefError("the header's '# Config:' line does not hold a JSON object the reader can take: it is "
                          "nested deeper than the parser goes") from None
    if not isinstance(config, dict):
        raise LiqrefError("the header's '# Config:' line holds JSON that is not a JSON object")
    if not data:
        raise LiqrefError("the file holds no data after its header (nothing but blank lines in the %d bytes after it)"
                          % LINE_BOUND)
    return config, modified, (last.rstrip("\r\n") if last is not None and last.startswith(QUICKNXS) else None)


def _whole(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _saved_line(text):
    """(the line's object, None) if QuickNXS's line is taken (K6, B7), else (None, why it is not)."""
    from quicknxs.liqref import direct_beam

    try:
        line = json.loads(text[len(QUICKNXS):])
    except RecursionError:
        return None, "it is nested deeper than the parser goes"
    except ValueError:
        return None, "it does not hold JSON"
    if not isinstance(line, dict) or set(line) != set(_LINE_KEYS):
        return None, "it is not a JSON object of the keys %s" % ", ".join(_LINE_KEYS)
    if line["format"] != 1 or not isinstance(line["format"], int) or isinstance(line["format"], bool):
        return None, "its format is one this reader does not know: %r" % (line["format"],)
    runs, beams, library = line["runs"], line["direct_beams"], line["library"]
    if not isinstance(runs, list) or any(run is not None and not _whole(run) for run in runs) or \
            not any(run is not None for run in runs):
        return None, "its runs are a value of another kind"
    positions = [position for position, run in enumerate(runs, 1) if run is not None]
    if not isinstance(beams, list) or len(beams) != len(positions) or \
            any(not isinstance(beam, dict) or set(beam) != set(_BEAM_KEYS) for beam in beams) or \
            [beam["position"] for beam in beams] != positions:
        return None, "its direct beams are a value of another kind"
    for beam in beams:
        try:
            direct_beam._plain_name(beam["name"])
        except LiqrefError:
            return None, "a direct beam's name is not a file's name"
        if any(beam[key] is not None and not isinstance(beam[key], str) for key in ("path", "sha1", "db_runs")):
            return None, "a direct beam's path, hash or source runs are a value of another kind"
        if not is_time(beam["mtime"]):
            return None, "a direct beam's time is a value of another kind"
    if not isinstance(line["quicknxs"], str) or not isinstance(library, dict) or \
            set(library) != {"version", "commit"} or not all(isinstance(value, str) for value in library.values()):
        return None, "its versions are a value of another kind"
    return line, None



def is_time(value):
    """A direct beam's ``mtime``, in QuickNXS's line and in a record that is saved (K6, B5 and B7, one rule): None, or
    a number that is not a truth value and that ``float`` turns into a finite float. Where ``float`` raises for it
    (``OverflowError`` for a whole number too large for a float; ``ValueError`` or ``TypeError`` from a subclass's own
    conversion), it is not that, nor are NaN and the two infinities."""
    if value is None:
        return True
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, ValueError, TypeError):
        return False

def _compared(directory, sequence, suffix, runs, notes):
    """The per-angle files beside the file, listed once and held to the line's runs: a note where they differ."""
    try:
        names = os.listdir(directory or ".")
    except OSError as error:
        raise LiqrefError("the file's directory could not be listed (%s)" % type(error).__name__) from error
    per_angle = re.compile(r"REFL_%s_([0-9]+)_([0-9]+)%s\.dat\Z" % (re.escape(sequence), re.escape(suffix)),
                           re.DOTALL)
    found = collections.defaultdict(list)
    for name in names:
        match = per_angle.match(name)
        if match:
            found[int(match.group(1))].append(int(match.group(2)))
    expected = {position: [run] for position, run in enumerate(runs, 1) if run is not None}
    if dict(found) != expected:
        notes.append(Note("per-angle files that differ from QuickNXS's line", "runs",
                          "the per-angle files beside it do not give QuickNXS's line's runs at its positions; the "
                          "line's runs stand"))


def _runs(directory, sequence, suffix, config, notes):
    try:
        names = os.listdir(directory or ".")
    except OSError as error:
        raise LiqrefError("the file's directory could not be listed (%s)" % type(error).__name__) from error
    per_angle = re.compile(r"REFL_%s_([0-9]+)_([0-9]+)%s\.dat\Z" % (re.escape(sequence), re.escape(suffix)),
                           re.DOTALL)
    found = collections.defaultdict(list)
    for name in names:
        match = per_angle.match(name)
        if match:
            found[int(match.group(1))].append(int(match.group(2)))
    header = config.get("RBnum")
    if found:
        # Looked for within 1 to the number of files found only, so that a file with a very large position costs
        # nothing more to refuse (B9, v3): a position beyond that number is "larger than the files found".
        files = sum(len(runs) for runs in found.values())
        beyond = sorted(position for position in found if position > files)
        missing = [position for position in range(1, files + 1) if position not in found]
        doubled = sorted(position for position, runs in found.items() if len(runs) > 1)
        outside = sorted(position for position in found if position < 1)
        if beyond or missing or doubled or outside:
            raise LiqrefError("the per-angle files beside it do not form the positions 1 to n, each once (%s)" %
                              "; ".join(part for part in (
                                  "missing: position %s" % _at_most_ten(missing) if missing else "",
                                  "claimed twice: position %s" % _at_most_ten(doubled) if doubled else "",
                                  "out of range: position %s" % _at_most_ten(outside) if outside else "",
                                  "%d per-angle file%s at a position larger than the number of per-angle files found "
                                  "(%d)" % (len(beyond), "" if len(beyond) == 1 else "s", files) if beyond else "")
                                  if part))
        last = files
        runs = [found[position][0] for position in range(1, last + 1)]
        notes.append(Note("runs from the per-angle files", "runs",
                          "the runs are taken from the %d per-angle files beside it, in the order of their positions"
                          % len(runs)))
        if isinstance(header, list) and header != runs:
            notes.append(Note("runs that differ from the header", "RBnum",
                              "the header's RBnum differs from the per-angle files' runs; the files' runs are taken"))
        return runs
    if not isinstance(header, list):
        raise LiqrefError("no per-angle file is beside it, and its header's RBnum is %s" % (
            "absent" if header is None else "not a list"))
    beams = config.get("DBname")
    if isinstance(beams, list) and len(header) < len(beams):
        raise LiqrefError("no per-angle file is beside it, and its header's RBnum (%d runs) is shorter than its list "
                          "of direct-beam names (%d)" % (len(header), len(beams)))
    notes.append(Note("runs from the header", "RBnum",
                      "no per-angle file is beside it: the runs are the header's RBnum"))
    return list(header)


def _at_most_ten(positions):
    """The first ten positions, and how many more."""
    shown = ", ".join(map(str, positions[:10]))
    return shown if len(positions) <= 10 else "%s and %d more" % (shown, len(positions) - 10)


def _beams(config, directory, notes):
    beams = config.get("DBname")
    if not isinstance(beams, list):
        raise LiqrefError("the header's DBname is %s" % ("absent" if beams is None else "not a list"))
    seen = []
    for name in beams:
        if not isinstance(name, str) or not name or os.path.basename(name) != name or "/" in name or \
                name in (".", ".."):
            raise LiqrefError("a direct-beam name of the header is not a file's name: %r" % (name,))
        if name not in seen:
            seen.append(name)
    for name in seen:
        if os.path.isfile(os.path.join(directory, name)):
            notes.append(Note("a direct-beam file found", name, "a file named %s is in the direct-beam directory"
                              % name))
        else:
            notes.append(Note("a direct-beam file missing", name, "no file named %s is in the direct-beam directory"
                              % name))


def open_reduced_file(path, raw_directory, direct_beam_directory, experiment=None):
    """Open the combined file at ``path`` as a recipe (see the module's description); return an Opened. Raises
    LiqrefError."""
    path = os.fspath(path)
    if not isinstance(path, str):
        raise LiqrefError("the file's path is not text")
    try:
        if "\x00" in path:
            raise ValueError("a NUL character")
        os.fsencode(path)
    except (ValueError, UnicodeError) as error:
        raise LiqrefError("the file's path is text the system cannot take (%s)" % type(error).__name__) from error
    directory, name = os.path.split(path)
    match = _NAME.match(name)
    if not match:
        raise LiqrefError("the file's name is not of the form REFL_<sequence>_combined<suffix>.dat: %s" % name)
    sequence, suffix = match.groups()
    config, modified, text = _header(path)
    notes, line = [], None
    if text is not None:
        line, why = _saved_line(text)
        if line is None:
            notes.append(Note("QuickNXS's line not taken", "QuickNXS", "QuickNXS's line is not taken: %s; the file "
                              "opens as one without it" % why))
    if line is not None:
        runs = list(line["runs"])
        notes.append(Note("runs from QuickNXS's line", "runs", "the runs are QuickNXS's line's, in the order of their "
                          "positions"))
        _compared(directory, sequence, suffix, runs, notes)
    else:
        runs = _runs(directory, sequence, suffix, config, notes)
    settings = {key: value for key, value in config.items() if key not in OWNED}
    present = [key for key in OWNED if key in config]
    if present:
        notes.append(Note("settings left to the adapter", ", ".join(present),
                          "the header's %s are left out: the adapter sets them on every call" % ", ".join(present)))
    for key in DIRECTORIES:
        if config.get(key):
            notes.append(Note("the header's directories not used", key,
                              "the header's %s is not used: the directories are the caller's" % key))
    experiment = experiment or config.get("experiment_id")
    if not experiment or not isinstance(experiment, str):
        raise LiqrefError("no experiment: the caller gives none and the header's experiment_id is empty")
    for key in COMPLETED:
        value = settings.get(key)
        if isinstance(value, list) and 1 <= len(value) < len(runs):
            settings[key] = value + [value[-1]] * (len(runs) - len(value))
            notes.append(Note("a list completed", key, "%s had %d entries for %d runs: completed to %d with its "
                              "last entry" % (key, len(value), len(runs), len(runs))))
    _beams(config, direct_beam_directory, notes)
    try:
        when = datetime.datetime.fromtimestamp(modified, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    except (OverflowError, OSError, ValueError):
        when = "at a time no date holds (%r seconds)" % modified
    records, written_by = (), None
    if line is None:
        notes.append(Note("the writer not stated", name, "the file does not say which release of the library wrote "
                          "it; it was last modified %s" % when))
    else:
        from quicknxs.liqref import direct_beam

        records = tuple(direct_beam.Record(beam["name"], path=beam["path"], sha1=beam["sha1"],
                                           db_runs=beam["db_runs"], mtime=beam["mtime"])
                        for beam in line["direct_beams"])
        written_by = Writer(line["quicknxs"], line["library"]["version"], line["library"]["commit"])
        notes.append(Note("the writer stated", name, "QuickNXS %s saved it, with the library %s (%s)" % (
            written_by.quicknxs, written_by.library_version, written_by.library_commit)))
    recipe = Recipe(runs=runs, settings=settings, experiment=experiment, raw_directory=os.fspath(raw_directory),
                    direct_beam_directory=os.fspath(direct_beam_directory))
    return Opened(recipe, sequence, suffix, tuple(notes), records, written_by)
