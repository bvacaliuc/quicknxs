"""A reduction saved as the files the library itself wrote, with one line more that lets it be repeated (K6).

``save(result, directory, records=(), suffix=None, overwrite=False)`` writes, for a ``Result`` reduced with
``keep_files`` (K2's adapter), one file for each angle, ``REFL_<sequence>_<position>_<run><suffix>.dat``, and the
combined file, ``REFL_<sequence>_combined<suffix>.dat``, into the directory given, through one call of ``put_files``
(B2). Each file's data block is the library's, byte for byte (B3); its header is the library's fourteen lines, line for
line, but for five settings in its ``Config`` line: the four path overrides are null, so that a reader takes the
library's own places and never the adapter's scratch, and ``subname`` is the suffix written (B4); after them comes one
line of QuickNXS's own, ``# QuickNXS: `` and a JSON object of the sequence's runs, each angle's direct beam (its name
and K5's record), QuickNXS's version and the library's (B5). The eight-column variants are not written.

``put_files(directory, named, overwrite=False)`` is the one function of the module that writes (B6): the names are
looked at before anything is written; each content is written whole to a file of a made-up name in the directory
given (created exclusively, with the mode Python's ``open`` gives, forced to the disk); once every content is written,
each is put under its name, by a link (nothing is written over) or, with ``overwrite``, by a replacement of a regular
file; a placing the system reports as failed is looked at, and the file counts as put where the name holds the very
file written; the made-up names are removed at the end. Nothing is written anywhere but the directory given, and no
directory is made. Every refusal is K2's ``LiqrefError``; an error of the system is its cause (B9).

K2's error is the only ``Exception`` that leaves ``save`` and ``put_files`` (B9, the boundary): an exception of another
type raised inside either one, by a check, by the building of a file's content or of a sentence, or by a call of the
system, is raised as K2's error with it as its cause. Where it came before the writing, nothing is written; where it
came in the writing or the placing, what was put stays and is named, each made-up name is removed, and a made-up file
the system refuses to remove is named. An interrupt and an exit of the interpreter pass through.

What this module does not claim:

- That a saved file, reduced again, gives the same numbers to nine digits is shown on the 45 reference rows and is not
  claimed beyond them: with automatic scaling on, the library can find a second factor that is not 1 on data it has
  already scaled (the review saw it on made-up curves).
- A filesystem that makes no hard links refuses a save that writes over nothing; with ``overwrite`` the save works
  there. Inferred, not shown.
- The directory's own entry is not forced to the disk.
- Two saves at once into one directory, under the same names: without ``overwrite`` the link refuses the second file
  by file; with it the last replacement stands, file by file. Inferred, not shown.
- QuickNXS's line says what the writer said. It is no proof: a file made by hand can say anything.
- The settings that name the library's other files under its binary folder are not checked here; they are K2's as
  it stands.
"""
import functools
import json
import os
import re
import secrets
import stat

from quicknxs.liqref.adapter import LiqrefError
from quicknxs.liqref.reduced_file import is_time

MADE_UP = ".quicknxs-saving-"  # the start of a made-up name, in the directory given (B6)
STARTS = ("# NR_runs = ", "# Run Title: ", "# DB = ", "# Method = ", "# Normalize = ", "# Autoscale = ",
          "# Scaling factors = ", "# Lambda Range = ", "# Angles: ", "# ---", "# Config: ", "# ---", "# columns = ",
          "# ---")  # the library's fourteen header lines, in order (B4, V2)
CONFIG = "# Config: "
QUICKNXS = "# QuickNXS: "
OVERRIDES = ("_Spath_override", "_BINpath_override", "_NEXUSpathRB_override", "_DBpath_override")
_SEQUENCE = re.compile(r"REFL_[0-9]+\Z")


def _crossing(function, error):
    """K2's error for an exception of another type that reached the boundary of ``function`` (B9); no text is made from
    what the exception carries but its type's name."""
    return LiqrefError("%s failed: %s, an error of another type than K2's" % (function, type(error).__name__))


def _one_error_type(function):
    """B9's boundary: K2's error is the only Exception that leaves ``function``."""
    @functools.wraps(function)
    def bounded(*args, **named):
        try:
            return function(*args, **named)
        except LiqrefError:
            raise
        except Exception as error:  # noqa: BLE001 -- the boundary: another type is raised as K2's, its cause kept
            raise _crossing(function.__name__, error) from error
    return bounded


def _plain(name):
    return isinstance(name, str) and name not in ("", ".", "..") and "/" not in name and os.sep not in name and \
        "\x00" not in name


def _kind(mode):
    if stat.S_ISREG(mode):
        return "a regular file"
    if stat.S_ISDIR(mode):
        return "a directory"
    if stat.S_ISLNK(mode):
        return "a link"
    if stat.S_ISFIFO(mode):
        return "a named pipe"
    return "something that is not a regular file"


def _look(directory, names, overwrite):
    """Refuse, before anything is written, a name at which something stands that may not be written over."""
    for name in names:
        try:
            status = os.lstat(os.path.join(directory, name))
        except FileNotFoundError:
            continue
        except OSError as error:
            raise LiqrefError("%s could not be looked at in the directory (%s): nothing is written" % (
                name, type(error).__name__)) from error
        if overwrite and stat.S_ISREG(status.st_mode):
            continue
        raise LiqrefError("%s is already in the directory (%s): nothing is written" % (name, _kind(status.st_mode)))


def _write(directory, name, content, made):
    """Write ``content`` whole to a new file of a made-up name in ``directory``; return its (device, inode)."""
    made_up = os.path.join(directory, MADE_UP + secrets.token_hex(8))
    try:
        with open(made_up, "xb") as handle:
            made.append(made_up)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
            status = os.fstat(handle.fileno())
    except OSError as error:
        raise LiqrefError("%s could not be written (%s): no file of the save is put under its name" % (
            name, type(error).__name__)) from error
    return made_up, (status.st_dev, status.st_ino)


@_one_error_type
def put_files(directory, named, overwrite=False):
    """Put each ``(name, content)`` of ``named`` whole into ``directory`` (B6); return the paths, in the order given.
    Raises LiqrefError, an error of the system as its cause."""
    named = list(named)
    names = [name for name, _content in named]
    for name in names:
        if not _plain(name):
            raise LiqrefError("a name of the save is not a file's name: %r" % (name,))
    if len(set(names)) != len(names):
        raise LiqrefError("a name of the save is given twice")
    directory = os.fspath(directory)
    if not os.path.isdir(directory):
        raise LiqrefError("the directory does not exist: %s (no directory is made)" % directory)
    _look(directory, names, overwrite)
    made, written, placed, failing = [], [], [], None
    try:
        for name, content in named:
            written.append(_write(directory, name, content, made))
        place = os.replace if overwrite else os.link
        for index, (name, (made_up, identity)) in enumerate(zip(names, written)):
            target = os.path.join(directory, name)
            try:
                place(made_up, target)
            except OSError as error:
                try:
                    there = os.lstat(target)
                except OSError:
                    there = None
                if there is not None and (there.st_dev, there.st_ino) == identity:
                    placed.append(target)  # the system reported an error for a placing it made
                    continue
                if isinstance(error, FileExistsError):
                    said = "a file named %s appeared in the directory: nothing is written over" % name
                else:
                    said = "%s could not be put under its name (%s)" % (name, type(error).__name__)
                raise LiqrefError("%s; put: %s; not put: %s" % (
                    said, ", ".join(os.path.basename(path) for path in placed) or "none",
                    ", ".join(names[index:]))) from error
            placed.append(target)
    except LiqrefError as error:
        failing = error
        raise
    except Exception as error:  # noqa: BLE001 -- B9's boundary, here so that the clean-up below names a leftover
        failing = _crossing("put_files", error)
        raise failing from error
    finally:
        left, refusal = [], None
        for made_up in made:
            try:
                os.unlink(made_up)
            except FileNotFoundError:
                pass  # a replacement took it
            except OSError as error:
                left.append(os.path.basename(made_up))
                refusal = refusal or error
        if left:
            if failing is not None:
                raise LiqrefError("%s; the made-up file %s stays (it could not be removed: %s)" % (
                    failing, ", ".join(left), type(refusal).__name__)) from failing.__cause__
            if len(placed) == len(named):
                raise LiqrefError("the files are saved under their names (%s); the made-up file %s stays (it could "
                                  "not be removed: %s)" % (", ".join(names), ", ".join(left), type(refusal).__name__)) \
                    from refusal
    return placed


# ------------------------------------------------------------------------------------------------ save (B2 to B5)
def _whole(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _checked(result, suffix):
    """(the settings' Sname, the suffix to write) of a result B2 takes; K2's error for what it refuses."""
    files, angles, settings = tuple(result.files), tuple(result.angles), result.settings
    if not files:
        raise LiqrefError("the result has no files kept: it was reduced without keep_files")
    if [(kept.position, kept.run) for kept in files] != [(a.position, a.run) for a in angles] + [(None, None)]:
        raise LiqrefError("the result's files are not one for each angle, in their order and with their positions "
                          "and runs, and then the combined one")
    sname = settings.get("Sname")
    if not isinstance(sname, str) or not _SEQUENCE.match(sname):
        raise LiqrefError("the settings' Sname is not REFL_<digits>: %r (K4's reader opens no other name)" % (sname,))
    for angle in angles:
        if not _whole(angle.run):
            raise LiqrefError("an angle's run is not a whole number: %r" % (angle.run,))
    runs = settings.get("RBnum")
    by_position = {angle.position: angle.run for angle in angles}
    if not isinstance(runs, list) or any(run is not None and not _whole(run) for run in runs) or \
            {position: run for position, run in enumerate(runs, 1) if run is not None} != by_position:
        raise LiqrefError("the settings' RBnum is not the angles' runs at their positions")
    suffix = settings.get("subname") if suffix is None else suffix
    if not isinstance(suffix, str) or (suffix and not suffix.startswith("_")) or "/" in suffix or \
            os.sep in suffix or "\x00" in suffix:
        raise LiqrefError("the suffix is not empty text or text that starts with _ and holds no separator: %r" %
                          (suffix,))
    return sname, suffix


def _beams(result, records):
    """B5's `direct_beams`: one object for each angle; K2's error for records or names it refuses."""
    from quicknxs.liqref import direct_beam

    angles, names = tuple(result.angles), result.settings.get("DBname")
    records = tuple(records)
    if records and len(records) != len(angles):
        raise LiqrefError("%d records for %d angles: one for each angle, or none" % (len(records), len(angles)))
    if not isinstance(names, list) or any(angle.position > len(names) for angle in angles):
        raise LiqrefError("the settings' DBname is not a list that names a direct beam for each angle")
    beams = []
    for index, angle in enumerate(angles):
        name = names[angle.position - 1]
        direct_beam._plain_name(name)
        record = records[index] if records else None
        if record is not None:
            if record.name != name:
                raise LiqrefError("the record of the angle at position %d names %r, not %r, the settings' name" % (
                    angle.position, record.name, name))
            for field in ("path", "sha1", "db_runs"):
                if getattr(record, field) is not None and not isinstance(getattr(record, field), str):
                    raise LiqrefError("a record's %s is neither text nor None" % field)
            if not is_time(record.mtime):
                mtime = record.mtime
                raise LiqrefError("a record's mtime is neither a finite number nor None: a %s%s" % (
                    type(mtime).__name__, " of %d bits" % mtime.bit_length() if isinstance(mtime, int) else ""))
        beams.append({"position": angle.position, "name": name,
                      "path": record.path if record else None, "sha1": record.sha1 if record else None,
                      "db_runs": record.db_runs if record else None, "mtime": record.mtime if record else None})
    return beams


def _again(content, name, suffix, line):
    """A kept file's bytes with line 11 written again (B4) and QuickNXS's line after the header (B5)."""
    lines = content.split(b"\n")
    count = 0
    while count < len(lines) and lines[count].startswith(b"#"):
        count += 1
    if count != len(STARTS) or any(not lines[n].startswith(start.encode("ascii")) for n, start in enumerate(STARTS)):
        wrong = next((n + 1 for n, start in enumerate(STARTS)
                      if n >= count or not lines[n].startswith(start.encode("ascii"))), count)
        raise LiqrefError("%s: its header is not the library's fourteen lines (line %d)" % (name, wrong))
    try:
        settings = json.loads(lines[10][len(CONFIG):].decode("utf-8"))
    except ValueError as error:
        raise LiqrefError("%s: line 11 of its header does not hold JSON" % name) from error
    if not isinstance(settings, dict) or any(key not in settings for key in OVERRIDES + ("subname",)):
        raise LiqrefError("%s: line 11 of its header is not a JSON object with the four overrides and subname" % name)
    for key in OVERRIDES:
        settings[key] = None
    settings["subname"] = suffix
    lines[10] = (CONFIG + json.dumps(settings)).encode("utf-8")
    return b"\n".join(lines[:count] + [line.encode("utf-8")] + lines[count:])


@_one_error_type
def save(result, directory, records=(), suffix=None, overwrite=False):
    """Write ``result``'s kept files into ``directory`` (B2 to B5), through ``put_files``; return their paths, the
    angles' files in their order and then the combined file. Raises LiqrefError."""
    import quicknxs.version

    sname, suffix = _checked(result, suffix)
    beams = _beams(result, records)
    line = QUICKNXS + json.dumps({"format": 1, "runs": result.settings["RBnum"], "direct_beams": beams,
                                  "quicknxs": quicknxs.version.str_version,
                                  "library": {"version": result.version, "commit": result.commit}})
    named = []
    for kept in result.files:
        name = ("%s_combined%s.dat" % (sname, suffix) if kept.position is None else
                "%s_%d_%s%s.dat" % (sname, kept.position, kept.run, suffix))
        named.append((name, _again(kept.content, name, suffix, line)))
    return put_files(directory, named, overwrite)
