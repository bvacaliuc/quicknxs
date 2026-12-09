"""The direct beam, read from a spectrum file (K5): an object that knows where it came from, and each way it fails.

Importing this module imports neither Qt, nor ``quicknxs.config``, nor Mantid, nor the library, nor pyplot, and creates
no file (tests/liqref_direct_beam_test.py, T1).

B2. ``read_direct_beam(path)`` reads the file's bytes once; the content parsed is the content hashed. The header lines
(``#`` lines before the first other line) are read as the library's ``nr_tools.load_db_file`` reads them: ``key =
value`` entries as texts, a line without ``=`` passed over; the rows are read by ``numpy.loadtxt`` and must be three
columns. ``db_pixel``, ``db_pixel_err``, ``tthd``, ``tthd_err`` become numbers (None where absent; a value that is
not a number is refused, the key named); ``db_runs`` and the attenuator's line stay as written.

B3. The origin: the file's name, absolute path, SHA-1 of its content, size, time of modification and source runs. Two
files of one name are two origins.

B4, B5, B6. A ``Record`` is what a reduction says about its direct beam: a name, and where known a path, a hash, the
source runs and a time. ``tell(record, directory, use_changed=False)`` looks for a record with a path at that path,
else for its name in the one directory given (no directory is listed: T4 counts the calls), and answers one of the
closed ``CASES``; a file lacking ``db_pixel`` or ``tthd`` stops, as the reduction reads both of every direct beam
(the library's nr_reduction_calc.py, where each angle's direct beam is loaded). Only
"verified" and "not verified" go on by themselves; "changed" goes on only as "used though changed", when the caller
says so.

B7. ``compare_pixel(beam, computed, computed_error, choice=None)``, with the difference ``d`` taken without its sign:
when the file carries an error, they disagree when ``d`` is more than FACTOR times the larger of the two errors; when
it carries none, when ``d`` is more than FACTOR times the computed error and at least FLOOR pixels. Two numbers closer
than TOLERANCE are the same number. FACTOR, FLOOR and TOLERANCE are proposed, not confirmed (RULE_STATUS). A pixel or
an error that is not finite, or an error below zero, is refused. Where nobody answers, the file's value is used and the
choice is recorded. A file whose direct pixel or detector angle is not finite lacks it (case (5)).

B8. ``stage(beams, directory)`` writes each object's content, as it was read, under its name into the directory given,
and nowhere else; one name with two contents is refused, and so is a file already there.

B9. ``tell_sequence(runs, names, directory, records)`` answers each run's case and the runs that stop, each name read
once. Nothing is reduced here. Every refusal is K2's ``LiqrefError``; a system error carries its cause.
"""
import dataclasses
import hashlib
import io
import math
import os

from quicknxs.liqref import files
from quicknxs.liqref.adapter import LiqrefError

FACTOR = 3
FLOOR = 1.0
TOLERANCE = 1e-9  # pixels: two numbers closer than this are the same number (B7, v2)
RULE_STATUS = ("FACTOR, FLOOR and TOLERANCE are proposed, not confirmed by the scientists (the reference's 02, "
               "section 5; 03, S15)")
FILE_BOUND = 64 << 20  # bytes: a direct-beam file larger than this is refused (K25, B7)
NUMBERS = ("db_pixel", "db_pixel_err", "tthd", "tthd_err")
CASES = ("verified", "not verified", "changed", "gone", "lacks the direct pixel or the detector angle",
         "used though changed")
GO_ON = ("verified", "not verified", "used though changed")


@dataclasses.dataclass(frozen=True)
class Origin:
    name: str
    path: str
    sha1: str
    size: int
    mtime: float
    db_runs: object


@dataclasses.dataclass(frozen=True, eq=False)
class DirectBeam:
    wavelength: object
    intensity: object
    error: object
    header: dict
    db_pixel: object
    db_pixel_err: object
    tthd: object
    tthd_err: object
    db_runs: object
    attenuator: object
    origin: Origin
    content: bytes


@dataclasses.dataclass(frozen=True)
class Record:
    name: str
    path: str = None
    sha1: str = None
    db_runs: str = None
    mtime: float = None


@dataclasses.dataclass(frozen=True, eq=False)
class Answer:
    case: str
    goes_on: bool
    said: str
    beam: object
    details: dict = None


@dataclasses.dataclass(frozen=True)
class PixelAnswer:
    disagree: bool
    used: float
    chosen_by: str
    not_taken: float
    file: tuple
    computed: tuple


@dataclasses.dataclass(frozen=True)
class SequenceAnswer:
    cases: list
    stopped: list


def _bytes_of(path):
    """(the file's bytes, its status), read once through the package's one place that opens a file (K25,
    ``files.read_regular``), to FILE_BOUND bytes. Raises LiqrefError, the system's error as its cause."""
    return files.read_regular(path, FILE_BOUND, "the direct-beam file")


def _parse(path, content, status):
    """The DirectBeam of ``content`` read from ``path`` (B2, B3). Raises LiqrefError, the decoder's or the parser's
    error as its cause."""
    import warnings

    import numpy

    name = os.path.basename(path)
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as error:
        raise LiqrefError("the direct-beam file %s is not UTF-8 text" % name) from error
    text = text.replace("\r\n", "\n")
    if any(character in text for character in "\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029"):
        raise LiqrefError("the direct-beam file %s holds line ends other than a line feed (with or without a carriage "
                          "return before it)" % name)
    lines = [line + "\n" for line in text.split("\n")]
    header, index = {}, 0
    while index < len(lines) and lines[index].strip().startswith("#"):
        entry = lines[index].strip().lstrip("#").strip()
        if entry and "=" in entry:
            key, value = entry.split("=", 1)
            header[key.strip()] = value.strip()
        index += 1
    rows = "".join(lines[index:])
    if not rows.strip():
        raise LiqrefError("the direct-beam file %s holds no rows" % name)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            table = numpy.loadtxt(io.StringIO(rows), ndmin=2)
    except (ValueError, UserWarning) as error:
        raise LiqrefError("the direct-beam file %s holds rows that are not three numbers each" % name) from error
    if table.shape[1] != 3:
        raise LiqrefError("the direct-beam file %s does not hold three columns (it holds %d)" % (name, table.shape[1]))
    numbers = {}
    for key in NUMBERS:
        if key in header:
            try:
                numbers[key] = float(header[key])
            except ValueError as error:
                raise LiqrefError("the direct-beam file's %s is not a number" % key) from error
        else:
            numbers[key] = None
    origin = Origin(name, path, hashlib.sha1(content).hexdigest(), len(content), status.st_mtime,
                    header.get("db_runs"))
    return DirectBeam(table[:, 0], table[:, 1], table[:, 2], header, numbers["db_pixel"], numbers["db_pixel_err"],
                      numbers["tthd"], numbers["tthd_err"], header.get("db_runs"), header.get("Cd attenuator"),
                      origin, content)


def read_direct_beam(path):
    """The DirectBeam of the spectrum file at ``path`` (B2, B3), its bytes read once. Raises LiqrefError."""
    path = os.path.abspath(os.fspath(path))
    content, status = _bytes_of(path)
    return _parse(path, content, status)


def _plain_name(name):
    """Refuse a record's name that is not a file's name: a directory in it, relative or absolute, or a NUL."""
    if not isinstance(name, str) or not name or name in (".", "..") or "/" in name or os.sep in name or \
            "\x00" in name or os.path.isabs(name):
        raise LiqrefError("a direct-beam record's name is not a file's name: %r" % (name,))


def tell(record, directory, use_changed=False):
    """The case of ``record`` (B5, B6): an Answer. A record with a path is looked for at that path; with only a name,
    in the one directory given. When the record holds a hash, the bytes are hashed before anything of them is parsed.
    Raises LiqrefError."""
    _plain_name(record.name)
    path = os.path.abspath(record.path if record.path else os.path.join(directory, record.name))
    try:
        os.lstat(path)
        there = True
    except FileNotFoundError:
        there = False
    except (OSError, ValueError) as error:
        raise LiqrefError("the direct-beam file %s could not be looked at (%s)" % (record.name, type(error).__name__)) \
            from error
    if not there:
        if record.db_runs:
            said = "%s is gone; it could be made again from its source runs %s" % (record.name, record.db_runs)
        else:
            said = "%s is gone, and the record holds no source runs to make it again" % record.name
        return Answer("gone", False, said, None, {"name": record.name, "db_runs": record.db_runs})
    content, status = _bytes_of(path)
    digest = hashlib.sha1(content).hexdigest()
    changed = record.sha1 is not None and digest != record.sha1
    if changed:
        details = {"name": record.name, "path": path, "file_sha1": digest, "recorded_sha1": record.sha1,
                   "file_mtime": status.st_mtime, "recorded_mtime": record.mtime}
        said = "%s at %s has changed: its hash is %s, the recorded one %s; the file's time is %s%s" % (
            record.name, path, digest, record.sha1, status.st_mtime,
            "" if record.mtime is None else ", the recorded time %s" % record.mtime)
        if not use_changed:
            return Answer("changed", False, said, None, details)
    # a changed copy the caller says to use is read like any file first: case (5) holds on every path (B5, v3)
    beam = _parse(path, content, status)
    lacking = [key for key in ("db_pixel", "tthd") if getattr(beam, key) is None or
               not math.isfinite(getattr(beam, key))]
    if lacking:
        return Answer("lacks the direct pixel or the detector angle", False,
                      "%s lacks %s: the reduction reads the direct pixel and the detector angle of every direct "
                      "beam, whatever its method" % (record.name, " and ".join(lacking)), beam,
                      {"name": record.name, "lacking": lacking})
    if changed:
        return Answer("used though changed", True, said + "; used all the same, as the caller answered", beam,
                      details)
    if record.sha1 is None:
        return Answer("not verified", True, "direct beam not verified: %s carries no recorded hash" % record.name,
                      beam, {"name": record.name})
    return Answer("verified", True, "", beam, {"name": record.name, "sha1": digest})


def _finite(value, what, signed=True):
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
            or (not signed and value < 0):
        raise LiqrefError("the %s is not a finite number%s: %r" % (what, "" if signed else " at least zero", value))
    return float(value)


def compare_pixel(beam, computed, computed_error, choice=None):
    """A computed direct pixel against the file's (B7): a PixelAnswer, or None when nothing is handed in. With the
    difference ``d`` taken without its sign: with a file error, they disagree when ``d`` is more than FACTOR times the
    larger of the two errors; without one, when ``d`` is more than FACTOR times the computed error and at least FLOOR.
    Numbers closer than TOLERANCE are the same number. Raises LiqrefError."""
    if computed is None:
        return None
    if beam.db_pixel is None:
        raise LiqrefError("the file holds no direct pixel to compare a computed one with")
    _finite(beam.db_pixel, "file's direct pixel")
    computed = _finite(computed, "computed direct pixel")
    computed_error = _finite(0.0 if computed_error is None else computed_error, "computed pixel's error", False)
    file_error = None if beam.db_pixel_err is None else _finite(beam.db_pixel_err, "file's pixel error", False)
    difference = abs(computed - beam.db_pixel)
    if file_error is not None:
        disagree = difference > FACTOR * max(file_error, computed_error) + TOLERANCE
    else:
        disagree = difference > FACTOR * computed_error + TOLERANCE and difference >= FLOOR - TOLERANCE
    if choice == "the computed one":
        used, not_taken, chosen_by = computed, beam.db_pixel, choice
    else:
        used, not_taken, chosen_by = beam.db_pixel, computed, choice or "nobody answered"
    return PixelAnswer(disagree, used, chosen_by, not_taken, (beam.db_pixel, beam.db_pixel_err),
                       (computed, computed_error))


def stage(beams, directory):
    """Write each object's content, as read, under its name into ``directory``, which must exist (B8). Raises
    LiqrefError."""
    chosen = {}
    for beam in beams:
        held = chosen.setdefault(beam.origin.name, beam)
        if held.origin.sha1 != beam.origin.sha1:
            raise LiqrefError("two contents of one name, %s: the library takes a direct beam by its name" %
                              beam.origin.name)
    if not os.path.isdir(directory):
        raise LiqrefError("the staging directory does not exist: %s (no directory is made)" % directory)
    for name in chosen:
        if os.path.lexists(os.path.join(directory, name)):
            raise LiqrefError("a file named %s is already in the staging directory: nothing is overwritten" % name)
    try:
        for name, beam in chosen.items():
            with open(os.path.join(directory, name), "xb") as handle:
                handle.write(beam.content)
    except OSError as error:
        raise LiqrefError("the direct beams could not be staged (%s)" % type(error).__name__) from error
    return sorted(chosen)


def tell_sequence(runs, names, directory, records):
    """Each run's case and the runs that stop (B9); each name told once."""
    if len(runs) != len(names):
        raise LiqrefError("runs and names of different lengths (%d runs, %d names)" % (len(runs), len(names)))
    told, cases, stopped = {}, [], []
    for run, name in zip(runs, names):
        if name not in told:
            told[name] = tell(records.get(name) or Record(name), directory)
        cases.append((run, told[name].case))
        if not told[name].goes_on:
            stopped.append(run)
    return SequenceAnswer(cases, stopped)
