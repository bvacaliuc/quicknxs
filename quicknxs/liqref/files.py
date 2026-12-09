"""The one place where the LIQREF package opens a file to read it (K25).

``open_regular(path, what)``, used in a ``with``, gives ``(handle, status)``: the file open for reading in binary and
its status. It is K4's fourth attempt's way, lifted out of that reader (B2):

- the look: ``os.stat`` on the path; a named pipe, a socket or a device that stands there is refused and not opened;
- the open: ``os.open`` for reading, without blocking and without taking a terminal, so that it returns at once
  whatever stands at the path by then;
- the look at what was opened: ``os.fstat`` on the descriptor; a named pipe or a device is refused, and nothing is
  read from it or written to it; a directory is refused by the system's own error when it is read; a regular file is
  given through Python's ``open`` on the descriptor, which keeps the descriptor, and the descriptor is first set back
  to blocking, so that its reads are ordinary reads (v2);
- the end: the descriptor is closed when the ``with`` ends, after the block, after an error in the block, and after
  each refusal; an error of the system at the close is K2's error too (v2).

``what`` is the words the sentences use for the file ("the file", "the direct-beam file"). Each refusal is K2's
``LiqrefError``; an error of the system or of the interpreter for the path, at the look, the open, the look at the
descriptor or a read in the block, is its cause, so that a host's error keeps its number (B4). A path that is neither
text, nor bytes, nor a path object raises the interpreter's ``TypeError``.

``read_regular(path, bound, what)`` is the whole content to a bound, through ``open_regular`` (B3): a file whose size
is over ``bound`` is refused and nothing of it is read; otherwise the content is asked of the handle in pieces of at
most PIECE bytes, none once more than ``bound`` is held, and a file that gives more than ``bound`` is refused (v2: what
a read costs in memory follows the file's size, not the bound). It returns ``(content, status)``.

What this module does not claim (B5): it does not stop a link from being followed (what a link points to is what is
looked at); a file may change after it is read. A regular file that another process holds under a write lease is
refused at once, with the system's error as the cause, where a plain open would wait for the lease to be given up (the
review of v1 saw it). A socket put at the path after the look is never opened (the system refuses the open); a
regular file put there is read. An error of the system raised inside the caller's block is told as "could not be
read": both readers read inside it. Importing it imports neither Qt, nor ``quicknxs.config``, nor Mantid,
nor the library, nor pyplot, and creates no file (tests/liqref_files_test.py, T1).
"""
import contextlib
import os
import stat

from quicknxs.liqref.adapter import LiqrefError

PIECE = 1 << 20  # bytes: the most a whole read asks of the handle at once (B3, v2)


def _not_regular_at_the_look(mode):
    return stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode) or stat.S_ISCHR(mode) or stat.S_ISBLK(mode)


@contextlib.contextmanager
def open_regular(path, what):
    """``(handle, status)`` of the regular file at ``path``, in a ``with`` (B2). Raises LiqrefError."""
    path = os.fspath(path)
    try:
        mode = os.stat(path).st_mode
    except (OSError, ValueError) as error:
        raise LiqrefError("%s could not be read (%s)" % (what, type(error).__name__)) from error
    if _not_regular_at_the_look(mode):
        raise LiqrefError("%s is not a regular file: it is not opened" % what)
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOCTTY)
    except (OSError, ValueError) as error:
        raise LiqrefError("%s could not be read (%s)" % (what, type(error).__name__)) from error
    failed = True
    try:
        # what stands at the path may have changed since the look: look again, at what was opened
        status = os.fstat(descriptor)
        if stat.S_ISFIFO(status.st_mode) or stat.S_ISCHR(status.st_mode) or stat.S_ISBLK(status.st_mode):
            raise LiqrefError("%s is not a regular file: it was put at the path after the look, opened without "
                              "blocking and not read" % what)
        # a regular file (or a directory, which the wrapping refuses) is read with ordinary, blocking reads (v2)
        os.set_blocking(descriptor, True)
        # closefd=False: the descriptor is this function's to close, also when wrapping it raises for a directory
        with open(descriptor, "rb", closefd=False) as handle:
            yield handle, status
        failed = False
    except OSError as error:
        raise LiqrefError("%s could not be read (%s)" % (what, type(error).__name__)) from error
    finally:
        try:
            os.close(descriptor)
        except OSError as error:
            if not failed:  # an error at the close is K2's error too (v2); after another error that one stands
                raise LiqrefError("%s could not be read (%s)" % (what, type(error).__name__)) from error


def read_regular(path, bound, what):
    """``(content, status)``: the whole content of the regular file at ``path``, to ``bound`` bytes (B3). Raises
    LiqrefError."""
    with open_regular(path, what) as (handle, status):
        if status.st_size > bound:
            raise LiqrefError("%s is larger than %d bytes (%d): it is not read" % (what, bound, status.st_size))
        chunks, given = [], 0
        while given <= bound:  # in pieces of at most PIECE bytes, none asked once more than the bound is held (v2)
            chunk = handle.read(min(PIECE, bound + 1 - given))
            if not chunk:
                break
            chunks.append(chunk)
            given += len(chunk)
        if given > bound:
            raise LiqrefError("%s gave more than %d bytes when it was read: it is not taken" % (what, bound))
    return b"".join(chunks), status
