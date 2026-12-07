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

B7. ``compare_pixel(beam, computed, computed_error, choice=None)``: they disagree when they differ by more than FACTOR
times the larger of the two errors, and, when the file carries no error, by at least FLOOR pixels. Both numbers are
proposed, not confirmed (RULE_STATUS). Where nobody answers, the file's value is used and the choice is recorded.

B8. ``stage(beams, directory)`` writes each object's content, as it was read, under its name into the directory given,
and nowhere else; one name with two contents is refused, and so is a file already there.

B9. ``tell_sequence(runs, names, directory, records)`` answers each run's case and the runs that stop, each name read
once. Nothing is reduced here. Every refusal is K2's ``LiqrefError``; a system error carries its cause.
"""
import dataclasses
import hashlib
import io
import os

from quicknxs.liqref.adapter import LiqrefError

FACTOR = 3
FLOOR = 1.0
RULE_STATUS = "proposed, not confirmed by the scientists (the reference's 02, section 5; 03, S15)"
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


def read_direct_beam(path):
    """The DirectBeam of the spectrum file at ``path`` (B2, B3). Raises LiqrefError."""
    import numpy

    path = os.path.abspath(os.fspath(path))
    try:
        with open(path, "rb") as handle:
            content = handle.read()
            status = os.fstat(handle.fileno())
    except OSError as error:
        raise LiqrefError("the direct-beam file could not be read (%s)" % type(error).__name__) from error
    lines = content.decode("utf-8").splitlines(keepends=True)
    header, index = {}, 0
    while index < len(lines) and lines[index].strip().startswith("#"):
        text = lines[index].strip().lstrip("#").strip()
        if text and "=" in text:
            key, value = text.split("=", 1)
            header[key.strip()] = value.strip()
        index += 1
    rows = "".join(lines[index:])
    if not rows.strip():
        raise LiqrefError("the direct-beam file %s holds no rows" % os.path.basename(path))
    table = numpy.loadtxt(io.StringIO(rows), ndmin=2)
    if table.shape[1] != 3:
        raise LiqrefError("the direct-beam file %s does not hold three columns (it holds %d)" % (
            os.path.basename(path), table.shape[1]))
    numbers = {}
    for key in NUMBERS:
        if key in header:
            try:
                numbers[key] = float(header[key])
            except ValueError:
                raise LiqrefError("the direct-beam file's %s is not a number" % key) from None
        else:
            numbers[key] = None
    origin = Origin(os.path.basename(path), path, hashlib.sha1(content).hexdigest(), len(content), status.st_mtime,
                    header.get("db_runs"))
    return DirectBeam(table[:, 0], table[:, 1], table[:, 2], header, numbers["db_pixel"], numbers["db_pixel_err"],
                      numbers["tthd"], numbers["tthd_err"], header.get("db_runs"), header.get("Cd attenuator"),
                      origin, content)


def tell(record, directory, use_changed=False):
    """The case of ``record`` (B5, B6): an Answer. Raises LiqrefError for a file that cannot be read."""
    path = record.path or os.path.join(directory, record.name)
    try:
        os.lstat(path)
        there = True
    except FileNotFoundError:
        there = False
    except OSError as error:
        raise LiqrefError("the direct-beam file %s could not be looked at (%s)" % (record.name, type(error).__name__)) \
            from error
    if not there:
        if record.db_runs:
            said = "%s is gone; it could be made again from its source runs %s" % (record.name, record.db_runs)
        else:
            said = "%s is gone, and the record holds no source runs to make it again" % record.name
        return Answer("gone", False, said, None)
    beam = read_direct_beam(path)
    lacking = [key for key in ("db_pixel", "tthd") if getattr(beam, key) is None]
    if lacking:
        return Answer("lacks the direct pixel or the detector angle", False,
                      "%s lacks %s: the reduction reads the direct pixel and the detector angle of every direct "
                      "beam, whatever its method" % (record.name, " and ".join(lacking)), beam)
    if record.sha1 is None:
        return Answer("not verified", True, "direct beam not verified: %s carries no recorded hash" % record.name,
                      beam)
    if beam.origin.sha1 != record.sha1:
        said = "%s at %s has changed: its hash is %s, the recorded one %s; the file's time is %s%s" % (
            record.name, beam.origin.path, beam.origin.sha1, record.sha1, beam.origin.mtime,
            "" if record.mtime is None else ", the recorded time %s" % record.mtime)
        if use_changed:
            return Answer("used though changed", True, said + "; used all the same, as the caller answered", beam)
        return Answer("changed", False, said, beam)
    return Answer("verified", True, "", beam)


def compare_pixel(beam, computed, computed_error, choice=None):
    """A computed direct pixel against the file's (B7): a PixelAnswer, or None when nothing is handed in."""
    if computed is None:
        return None
    larger = max(beam.db_pixel_err or 0.0, computed_error or 0.0)
    difference = abs(computed - beam.db_pixel)
    disagree = difference > FACTOR * larger
    if beam.db_pixel_err is None:
        disagree = disagree and difference >= FLOOR
    if choice == "the computed one":
        used, not_taken, chosen_by = computed, beam.db_pixel, choice
    else:
        used, not_taken, chosen_by = beam.db_pixel, computed, choice or "nobody answered"
    return PixelAnswer(disagree, used, chosen_by, not_taken, (beam.db_pixel, beam.db_pixel_err),
                       (computed, computed_error))


def stage(beams, directory):
    """Write each object's content, as read, under its name into ``directory`` (B8). Raises LiqrefError."""
    chosen = {}
    for beam in beams:
        held = chosen.setdefault(beam.origin.name, beam)
        if held.origin.sha1 != beam.origin.sha1:
            raise LiqrefError("two contents of one name, %s: the library takes a direct beam by its name" %
                              beam.origin.name)
    os.makedirs(directory, exist_ok=True)
    for name in chosen:
        if os.path.lexists(os.path.join(directory, name)):
            raise LiqrefError("a file named %s is already in the staging directory: nothing is overwritten" % name)
    for name, beam in chosen.items():
        with open(os.path.join(directory, name), "xb") as handle:
            handle.write(beam.content)
    return sorted(chosen)


def tell_sequence(runs, names, directory, records):
    """Each run's case and the runs that stop (B9); each name told once."""
    told, cases, stopped = {}, [], []
    for run, name in zip(runs, names):
        if name not in told:
            told[name] = tell(records.get(name) or Record(name), directory)
        cases.append((run, told[name].case))
        if not told[name].goes_on:
            stopped.append(run)
    return SequenceAnswer(cases, stopped)
