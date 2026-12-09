"""The one place where the LIQREF package opens a file to read it (quicknxs/liqref/files.py; K25, B1 to B5): the pins
that need no facility. Every number and every name here is made up.
"""
import errno
import os
import socket
import stat
import subprocess
import sys
import threading

import pytest

DEVICE = "/dev/null"


@pytest.fixture
def files():
    from quicknxs.liqref import files

    return files


def _refused(call, says=""):
    from quicknxs.liqref.adapter import LiqrefError

    with pytest.raises(LiqrefError) as raised:
        call()
    assert says in str(raised.value), (says, str(raised.value))
    return raised.value


def _read_all(files, path, what="the made-up file"):
    with files.open_regular(path, what) as (handle, status):
        return handle.read(), status


def _socket_at(path):
    """A socket bound at ``path``, by a short relative name from inside its directory (a long temporary path would
    be longer than a socket's address may be)."""
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    here = os.getcwd()
    os.chdir(os.path.dirname(path))
    try:
        server.bind(os.path.basename(path))
    finally:
        os.chdir(here)
    return server


def _left_in(holder):
    """What a pipe still holds, read without waiting: b"" when it holds nothing (the assertion then fails)."""
    try:
        return os.read(holder, 65536)
    except BlockingIOError:
        return b""


def _is(args, target):
    return bool(args) and isinstance(args[0], (str, bytes, os.PathLike)) and os.fspath(args[0]) == target


def _descriptors():
    return len(os.listdir("/proc/self/fd"))


def _swap_at_the_look(patch, path, put):
    """A function in the place of `os.stat`: for ``path`` it takes the real answer, then ``put()`` puts something else
    at the path, and it returns that answer. Returns the paths it swapped for."""
    real, called = os.stat, []

    def looked(target, *args, **kwargs):
        answer = real(target, *args, **kwargs)
        if not called and os.fspath(target) == path:
            called.append(os.fspath(target))
            put()
        return answer

    patch.setattr(os, "stat", looked)
    return called


def _in_a_thread(call, bound, free):
    box = {}

    def run():
        try:
            box["value"] = call()
        except BaseException as error:  # noqa: BLE001 -- what the call raised is the test's to read
            box["error"] = error

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    thread.join(bound)
    if thread.is_alive():
        free()
        thread.join(bound)
        pytest.fail("the call did not return within %s s: it waited on what stands at the path" % bound)
    return box


def _free_a_pipe(path):
    try:
        os.close(os.open(path, os.O_WRONLY | os.O_NONBLOCK))
    except OSError:
        pass


# ------------------------------------------------------------------------------------------------ T1
CLEAN_IMPORT = r"""
import os, sys
home = os.environ["HOME"]
before = sorted(os.listdir(home)), sorted(os.listdir("."))
import quicknxs.liqref.files
after = sorted(os.listdir(home)), sorted(os.listdir("."))
banned = sorted(m for m in sys.modules if m.split(".")[0] in ("PyQt5", "PyQt6", "PySide2", "PySide6", "mantid",
                                                             "lr_reduction")
                or m in ("quicknxs.config", "matplotlib.pyplot") or m.startswith("quicknxs.config."))
print("files", before == after)
print("banned", banned)
"""


@pytest.mark.timeout(120)
def test_import_is_clean(tmp_path):
    """T1 (B1): importing the module, in a child whose home and working directory are a scratch directory, loads no
    Qt, quicknxs.config, Mantid, library or pyplot, and creates no file."""
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-c", CLEAN_IMPORT], cwd=str(home), env=env, capture_output=True,
                          text=True, timeout=100)
    assert done.returncode == 0, done.stderr[-2000:]
    lines = dict(line.split(" ", 1) for line in done.stdout.splitlines() if " " in line)
    assert lines["files"] == "True" and lines["banned"] == "[]", lines


# ------------------------------------------------------------------------------------------------ T2
@pytest.mark.timeout(60)
def test_what_stands_at_the_path_at_the_look(tmp_path, files, monkeypatch):
    """T2 (B2): a regular file is read through the handle, its status holding its size and time; a named pipe, a
    socket, a device, and a link to each, standing at the path at the look: refused, and `os.open` not called (the
    calls are counted, and the count is shown to see an open)."""
    path = tmp_path / "made-up.dat"
    path.write_bytes(b"made up\n1 2 3\n")
    os.utime(str(path), (1700000000.0, 946684800.0))
    content, status = _read_all(files, str(path))
    assert content == b"made up\n1 2 3\n" and status.st_size == 14 and status.st_mtime == 946684800.0, status
    opens = []
    real_open = os.open

    def counted(target, *args, **kwargs):
        opens.append(os.fspath(target))
        return real_open(target, *args, **kwargs)

    monkeypatch.setattr(os, "open", counted)
    os.close(os.open(str(path), os.O_RDONLY))
    assert opens == [str(path)]
    del opens[:]
    pipe = str(tmp_path / "a-pipe")
    os.mkfifo(pipe)
    server = _socket_at(str(tmp_path / "a-socket"))
    try:
        standing = [pipe, str(tmp_path / "a-socket"), DEVICE]
        for target, name in zip(list(standing), ("pipe", "socket", "device")):
            link = str(tmp_path / ("link-to-" + name))
            os.symlink(target, link)
            standing.append(link)
        for target in standing:
            _refused(lambda target=target: _read_all(files, target), "the made-up file is not a regular file: it "
                                                                     "is not opened")
        assert opens == [], opens
    finally:
        server.close()


# ------------------------------------------------------------------------------------------------ T3
@pytest.mark.timeout(120)
def test_what_is_put_at_the_path_after_the_look(tmp_path, files, monkeypatch):
    """T3 (B2): after the look, a named pipe without a writer (refused within the bound), a named pipe whose writer put
    bytes in it (refused, the bytes still there), a link to a device (refused), a directory (the system's error is the
    cause), a socket (the system's refusal of the open is the cause), nothing (FileNotFoundError); a path with a NUL,
    one with a lone surrogate (the interpreter's error is the cause); `3` and `None` (TypeError)."""
    from quicknxs.liqref.adapter import LiqrefError

    after = "the made-up file is not a regular file: it was put at the path after the look"

    def regular(name):
        path = str(tmp_path / name)
        with open(path, "wb") as handle:
            handle.write(b"made up\n")
        return path

    def swapped(path, put, free=lambda: None):
        with monkeypatch.context() as patch:
            called = _swap_at_the_look(patch, path, put)
            box = _in_a_thread(lambda: _read_all(files, path), 10, free)
        assert called == [path], called
        return box

    path = regular("pipe-without-writer")
    pipe = str(tmp_path / "pipe-1")
    os.mkfifo(pipe)
    box = swapped(path, lambda: os.replace(pipe, path), lambda: _free_a_pipe(path))
    assert stat.S_ISFIFO(os.lstat(path).st_mode)
    assert isinstance(box.get("error"), LiqrefError) and after in str(box["error"]), box
    path = regular("pipe-with-writer")
    pipe = str(tmp_path / "pipe-2")
    os.mkfifo(pipe)
    holder = os.open(pipe, os.O_RDWR | os.O_NONBLOCK)
    try:
        written = b"# Config: {}\n1 2 3\n"
        assert os.write(holder, written) == len(written)
        box = swapped(path, lambda: os.replace(pipe, path))
        assert stat.S_ISFIFO(os.lstat(path).st_mode)
        assert isinstance(box.get("error"), LiqrefError) and after in str(box["error"]), box
        assert _left_in(holder) == written  # nothing was read from the pipe
    finally:
        os.close(holder)
    path = regular("link-to-device")
    box = swapped(path, lambda: (os.unlink(path), os.symlink(DEVICE, path)))
    assert os.path.islink(path) and isinstance(box.get("error"), LiqrefError) and after in str(box["error"]), box
    path = regular("directory")
    box = swapped(path, lambda: (os.unlink(path), os.mkdir(path)))
    assert os.path.isdir(path) and isinstance(box.get("error"), LiqrefError), box
    assert isinstance(box["error"].__cause__, IsADirectoryError), box["error"].__cause__
    path = regular("socket")
    held = []
    box = swapped(path, lambda: (os.unlink(path), held.append(_socket_at(path))))
    try:
        assert stat.S_ISSOCK(os.lstat(path).st_mode) and isinstance(box.get("error"), LiqrefError), box
        assert isinstance(box["error"].__cause__, OSError) and box["error"].__cause__.errno == errno.ENXIO, box
    finally:
        for server in held:
            server.close()
    path = regular("nothing")
    box = swapped(path, lambda: os.unlink(path))
    assert not os.path.lexists(path) and isinstance(box.get("error"), LiqrefError), box
    assert isinstance(box["error"].__cause__, FileNotFoundError), box["error"].__cause__
    for weird in (str(tmp_path / "a\x00b"), str(tmp_path / "a\ud800b")):
        error = _refused(lambda weird=weird: _read_all(files, weird), "could not be read")
        assert isinstance(error.__cause__, ValueError), error.__cause__
    for wrong in (3, None):
        with pytest.raises(TypeError):
            _read_all(files, wrong)


# ------------------------------------------------------------------------------------------------ T4
class _Asked:
    """A handle that records how many bytes were asked of it and how many it gave."""

    def __init__(self, handle, asked):
        self.handle, self.asked = handle, asked

    def read(self, size=-1):
        content = self.handle.read(size)
        self.asked.append((size, len(content)))
        return content

    def __getattr__(self, name):
        return getattr(self.handle, name)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return self.handle.__exit__(*exc)


LARGE = r"""
import os, resource, sys
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
from quicknxs.liqref import files
from quicknxs.liqref.adapter import LiqrefError
try:
    files.read_regular(sys.argv[1], int(sys.argv[2]), "the made-up file")
    print("read")
except LiqrefError as error:
    print("refused", error)
"""


@pytest.mark.timeout(180)
def test_the_whole_content_to_a_bound(tmp_path, files, monkeypatch):
    """T4 (B3): an empty file; a file of exactly the bound (returned); of one byte more (refused, no read made); a file
    of the bound at the look at its descriptor and longer when read (refused; no more than the bound and one byte asked
    for); a file of ten times the bound, read in a child whose memory is limited below the file's size (refused)."""
    import builtins

    asked = []
    real_open = builtins.open

    def counting(file, *args, **named):
        handle = real_open(file, *args, **named)
        return _Asked(handle, asked) if isinstance(file, int) else handle

    monkeypatch.setattr(builtins, "open", counting)
    empty = tmp_path / "empty.dat"
    empty.write_bytes(b"")
    content, status = files.read_regular(str(empty), 10, "the made-up file")
    assert (content, status.st_size) == (b"", 0)
    exact = tmp_path / "exact.dat"
    exact.write_bytes(b"0123456789")
    assert files.read_regular(str(exact), 10, "the made-up file")[0] == b"0123456789"
    del asked[:]
    over = tmp_path / "over.dat"
    over.write_bytes(b"0123456789A")
    _refused(lambda: files.read_regular(str(over), 10, "the made-up file"), "larger than 10 bytes")
    assert asked == [], asked
    grows = tmp_path / "grows.dat"
    grows.write_bytes(b"0123456789")
    real_fstat = os.fstat

    def looked(descriptor, *args, **kwargs):
        answer = real_fstat(descriptor, *args, **kwargs)
        with real_open(str(grows), "ab") as handle:
            handle.write(b"ABCDEFGHIJ")
        return answer

    with monkeypatch.context() as patch:
        patch.setattr(os, "fstat", looked)
        _refused(lambda: files.read_regular(str(grows), 10, "the made-up file"), "more than 10 bytes")
    assert os.path.getsize(str(grows)) == 20  # the file did grow after its descriptor was looked at
    assert asked and sum(size for size, _given in asked) <= 11 and sum(given for _s, given in asked) <= 11, asked
    monkeypatch.setattr(builtins, "open", real_open)
    large = tmp_path / "large.dat"
    with real_open(str(large), "wb") as handle:
        handle.truncate(10 * (200 << 20))  # sparse: 2000 MiB, ten times the bound, above the child's 1 GiB
    done = subprocess.run([sys.executable, "-c", LARGE, str(large), str(200 << 20)], capture_output=True, text=True,
                          timeout=150)
    assert done.returncode == 0 and done.stdout.startswith("refused"), (done.stdout, done.stderr[-1000:])


# ------------------------------------------------------------------------------------------------ T5
@pytest.mark.timeout(60)
def test_a_hosts_error_keeps_its_number(tmp_path, files, monkeypatch):
    """T5 (B4): an input/output error put into the look, the open, the look at the descriptor and the read, for
    open_regular and for read_regular: K1's `rows.describe` of what is raised holds its number; a stale handle at the
    read; a file that is not there; a file that may not be read."""
    import builtins

    from gate import rows

    path = tmp_path / "made-up.dat"
    path.write_bytes(b"made up\n")
    target = str(path)

    def numbers_of(call):
        """The numbers K1's machinery finds in what is raised, and only those it finds through causes: the system's
        error must be the cause (B4), not only the context `raise ... from None` would leave."""
        error = _refused(call)
        found = [link["errno"] for link in rows.describe(error)["chain"]]
        causes, current = [], error
        while current is not None:
            if isinstance(current, OSError):
                causes.append(current.errno)
            current = current.__cause__
        return [number for number in found if number in causes]

    def failing(real, number=errno.EIO, when=lambda args: True):
        def call(*args, **kwargs):
            if when(args):
                raise OSError(number, "made up")
            return real(*args, **kwargs)
        return call

    class _Failing:
        def __init__(self, handle, number):
            self.handle, self.number = handle, number

        def read(self, *args):
            raise OSError(self.number, "made up")

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return self.handle.__exit__(*exc)

    real_open = builtins.open
    for number in (errno.EIO, errno.ESTALE):
        for where in ("stat", "open", "fstat", "read"):
            if number == errno.ESTALE and where != "read":
                continue
            with monkeypatch.context() as patch:
                if where == "stat":
                    patch.setattr(os, "stat", failing(os.stat, when=lambda args: _is(args, target)))
                elif where == "open":
                    patch.setattr(os, "open", failing(os.open, when=lambda args: _is(args, target)))
                elif where == "fstat":
                    patch.setattr(os, "fstat", failing(os.fstat))
                else:
                    patch.setattr(builtins, "open", lambda file, *a, **k: _Failing(real_open(file, *a, **k), number)
                                  if isinstance(file, int) else real_open(file, *a, **k))
                for call in (lambda: _read_all(files, target), lambda: files.read_regular(target, 100, "the file")):
                    assert number in numbers_of(call), (number, where)
    assert errno.ENOENT in numbers_of(lambda: files.read_regular(str(tmp_path / "absent.dat"), 100, "the file"))
    if os.geteuid() != 0:
        locked = tmp_path / "locked.dat"
        locked.write_bytes(b"made up\n")
        os.chmod(str(locked), 0)
        try:
            assert errno.EACCES in numbers_of(lambda: files.read_regular(str(locked), 100, "the file"))
        finally:
            os.chmod(str(locked), 0o600)


# ------------------------------------------------------------------------------------------------ T6
@pytest.mark.skipif(not os.path.isdir("/proc/self/fd"), reason="no /proc/self/fd to count descriptors with: not run")
@pytest.mark.timeout(60)
def test_no_descriptor_is_left_open(tmp_path, files, monkeypatch):
    """T6 (B2): the number of open descriptors is the same before and after: a block that ends, a block that raises,
    and each refusal (at the look; a pipe, a device, a directory, a socket and nothing put there after it; a NUL in
    the path). The count is shown to see a descriptor."""
    from quicknxs.liqref.adapter import LiqrefError

    path = tmp_path / "made-up.dat"
    path.write_bytes(b"made up\n")
    target = str(path)
    before = _descriptors()
    with open(target, "rb"):
        assert _descriptors() == before + 1
    assert _descriptors() == before
    _read_all(files, target)
    assert _descriptors() == before, "a block that ends"
    with pytest.raises(KeyError):
        with files.open_regular(target, "the made-up file"):
            raise KeyError("made up")
    assert _descriptors() == before, "a block that raises"
    pipe = str(tmp_path / "a-pipe")
    os.mkfifo(pipe)
    _refused(lambda: _read_all(files, pipe))
    assert _descriptors() == before, "a refusal at the look"
    servers = []
    puts = {"a pipe": lambda p: (os.unlink(p), os.mkfifo(p)),
            "a device": lambda p: (os.unlink(p), os.symlink(DEVICE, p)),
            "a directory": lambda p: (os.unlink(p), os.mkdir(p)),
            "a socket": lambda p: (os.unlink(p), servers.append(_socket_at(p))), "nothing": lambda p: os.unlink(p)}
    try:
        for what, put in puts.items():
            one = str(tmp_path / ("after-" + what.replace(" ", "-")))
            with open(one, "wb") as handle:
                handle.write(b"made up\n")
            with monkeypatch.context() as patch:
                _swap_at_the_look(patch, one, lambda one=one, put=put: put(one))
                with pytest.raises(LiqrefError):
                    _read_all(files, one)
            while servers:  # the test's own socket is not a descriptor the module left
                servers.pop().close()
            assert _descriptors() == before, what + " put there after the look"
    finally:
        for server in servers:
            server.close()
    _refused(lambda: _read_all(files, str(tmp_path / "a\x00b")))
    assert _descriptors() == before, "a NUL in the path"



# ------------------------------------------------------------------------------------------------ v2
@pytest.mark.timeout(60)
def test_v2_a_block_device_at_the_look(tmp_path, files, monkeypatch):
    """T2 (v2; B2): a status that says "block device", given for the path by a function in the place of `os.stat`:
    refused at the look, and `os.open` not called."""
    path = tmp_path / "made-up.dat"
    path.write_bytes(b"made up\n")
    target, real_stat, opens, real_open = str(path), os.stat, [], os.open

    def looked(where, *args, **named):
        answer = real_stat(where, *args, **named)
        if _is((where,), target):
            return os.stat_result((stat.S_IFBLK | 0o600,) + tuple(answer)[1:10])
        return answer

    monkeypatch.setattr(os, "stat", looked)
    monkeypatch.setattr(os, "open", lambda where, *a, **k: (opens.append(where), real_open(where, *a, **k))[1])
    _refused(lambda: _read_all(files, target), "the made-up file is not a regular file: it is not opened")
    assert opens == [], opens


@pytest.mark.timeout(60)
def test_v2_the_descriptor_is_blocking_for_the_read(tmp_path, files, monkeypatch):
    """T3 (v2; B2): once the descriptor is seen to be a regular file it is blocking for the read; for a pipe put at
    the path after the look it is never set so."""
    from quicknxs.liqref.adapter import LiqrefError

    path = tmp_path / "made-up.dat"
    path.write_bytes(b"made up\n")
    with files.open_regular(str(path), "the made-up file") as (handle, _status):
        assert os.get_blocking(handle.fileno()) is True
    set_to, real_set = [], os.set_blocking
    monkeypatch.setattr(os, "set_blocking", lambda fd, blocking: (set_to.append(blocking), real_set(fd, blocking))[1])
    other = str(tmp_path / "pipe-after")
    with open(other, "wb") as handle:
        handle.write(b"made up\n")
    pipe = str(tmp_path / "a-pipe")
    os.mkfifo(pipe)
    with monkeypatch.context() as patch:
        _swap_at_the_look(patch, other, lambda: os.replace(pipe, other))
        box = _in_a_thread(lambda: _read_all(files, other), 10, lambda: _free_a_pipe(other))
    assert isinstance(box.get("error"), LiqrefError) and True not in set_to, (box, set_to)


@pytest.mark.timeout(120)
def test_v2_an_error_at_the_close(tmp_path, files, monkeypatch):
    """T5 (v2; B2, B4): an input/output error put into the closing of the descriptor: K2's error with it as the
    cause, through open_regular, read_regular, open_reduced_file and read_direct_beam."""
    from quicknxs.liqref import direct_beam, reduced_file
    from tests.liqref_direct_beam_test import write_beam
    from tests.liqref_reduced_file_test import write_sequence

    plain = tmp_path / "made-up.dat"
    plain.write_bytes(b"made up\n")
    sequence = write_sequence(tmp_path / "sequence")
    beam = write_beam(tmp_path / "beam" / "DB_made_up_1.txt")
    raw, beams = tmp_path / "raw", tmp_path / "beams"
    raw.mkdir()
    beams.mkdir()
    for target, call in ((str(plain), lambda: _read_all(files, str(plain))),
                         (str(plain), lambda: files.read_regular(str(plain), 100, "the file")),
                         (sequence, lambda: reduced_file.open_reduced_file(sequence, str(raw), str(beams))),
                         (beam, lambda: direct_beam.read_direct_beam(beam))):
        tracked, real_open, real_close = set(), os.open, os.close

        def opening(where, *args, target=target, **named):
            fd = real_open(where, *args, **named)
            if _is((where,), target):
                tracked.add(fd)
            return fd

        def closing(fd):
            real_close(fd)
            if fd in tracked:
                tracked.discard(fd)
                raise OSError(errno.EIO, "made up: input/output error at the close")

        with monkeypatch.context() as patch:
            patch.setattr(os, "open", opening)
            patch.setattr(os, "close", closing)
            error = _refused(call)
        assert isinstance(error.__cause__, OSError) and error.__cause__.errno == errno.EIO, (target, error.__cause__)


SMALL_MEMORY = r"""
import os, resource, sys
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
from quicknxs.liqref import files
content, status = files.read_regular(sys.argv[1], 2 << 30, "the made-up file")
print("read", content)
"""


@pytest.mark.timeout(120)
def test_v2_the_whole_content_in_pieces(tmp_path, files, monkeypatch):
    """T4 (v2; B3): a file of ten bytes read in a child whose memory is limited to less than the bound: its content,
    no error; the pieces asked for are none larger than 1 MiB, and for a file that grew past the bound none is asked
    for once more than the bound is held."""
    import builtins

    ten = tmp_path / "ten.dat"
    ten.write_bytes(b"0123456789")
    done = subprocess.run([sys.executable, "-c", SMALL_MEMORY, str(ten)], capture_output=True, text=True, timeout=100)
    assert done.returncode == 0 and done.stdout.strip() == "read b'0123456789'", (done.stdout, done.stderr[-1500:])
    asked, real_open = [], builtins.open

    def counting(file, *args, **named):
        handle = real_open(file, *args, **named)
        return _Asked(handle, asked) if isinstance(file, int) else handle

    monkeypatch.setattr(builtins, "open", counting)
    large = tmp_path / "large.dat"
    with real_open(str(large), "wb") as handle:
        handle.write(b"x" * (3 << 20))
    content, _status = files.read_regular(str(large), 4 << 20, "the made-up file")
    assert len(content) == 3 << 20 and asked and max(size for size, _given in asked) <= 1 << 20, asked[:5]
    del asked[:]
    grows = tmp_path / "grows.dat"
    grows.write_bytes(b"x" * (1 << 20))
    real_fstat = os.fstat

    def looked(descriptor, *args, **named):
        answer = real_fstat(descriptor, *args, **named)
        with real_open(str(grows), "ab") as more:
            more.write(b"y" * (2 << 20))
        return answer

    with monkeypatch.context() as patch:
        patch.setattr(os, "fstat", looked)
        _refused(lambda: files.read_regular(str(grows), 1 << 20, "the made-up file"), "more than")
    held = 0
    for size, given in asked:
        assert held <= 1 << 20 and size <= 1 << 20, asked  # nothing asked for once more than the bound is held
        held += given
    assert held > 1 << 20, asked
