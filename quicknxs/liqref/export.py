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

What this module does not claim:

- A filesystem that makes no hard links refuses a save that writes over nothing; with ``overwrite`` the save works
  there. Inferred, not shown.
- The directory's own entry is not forced to the disk.
- Two saves at once into one directory, under the same names: without ``overwrite`` the link refuses the second file
  by file; with it the last replacement stands, file by file. Inferred, not shown.
- QuickNXS's line says what the writer said. It is no proof: a file made by hand can say anything.
- The settings that name the library's other files under its binary folder are not checked here; they are K2's as
  it stands.
"""
import os
import secrets
import stat

from quicknxs.liqref.adapter import LiqrefError

MADE_UP = ".quicknxs-saving-"  # the start of a made-up name, in the directory given (B6)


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
