#!/usr/bin/env python3
"""Install QuickNXS into a directory, for the users of a group to start it from there.

    python3 scripts/install_shared.py [--accept-open-ancestors] DIRECTORY

Run from a clean checkout (no change to a tracked file): what is installed is that checkout's commit. DIRECTORY is
not there, or is an empty directory of the installer's; it is not a symbolic link, its name holds no control
character, and it is not inside the checkout. A directory above it that is open to others (its owner is neither the
installer nor the user 0, or it has no sticky bit and its group or others can write it) is refused: whoever can write
it can put another tree in the installation's place. `--accept-open-ancestors` takes it, and the record names it.

The command makes DIRECTORY (or takes the empty one) and then, in order: a clone of the checkout at its commit,
detached, with no reflog, and the checkout's `origin` URL (an http or https URL without its user information) or no
remote; the locked environment, inside DIRECTORY (`pixi install --locked`, the cache `DIRECTORY/.cache`), the lock byte
for byte what it was; the bytecode of the package and of the environment's site-packages, and fontconfig's cache (how
many files did not compile, and a failure of fc-cache, are said); the modes (every file and directory usable by the
group, nothing writable by the group or by others), checked over the tree; and last the record, `INSTALLED.json`,
written whole or not at all. DIRECTORY is looked at again after the clone, after the environment and before the
record: where it was replaced, the install fails. A refusal is one sentence and exit status 2, with nothing made (the
checkout's index included). A step that fails is named, the directory is left without the record (it is not an
installation, and can be removed), and the exit status is 1. Start the program with
`DIRECTORY/scripts/quicknxs-shared --instrument ref_l`; see doc/shared-installation.md.

It runs under the system's Python 3.9 or later, with the standard library alone, and calls each program with its
arguments as a list, with no shell.
"""
import datetime
import glob
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import urllib.parse

USABLE_FILE, USABLE_DIRECTORY, WRITABLE = stat.S_IRGRP, stat.S_IRGRP | stat.S_IXGRP, stat.S_IWGRP | stat.S_IWOTH
ACCEPT = "--accept-open-ancestors"
RECORD, PARTIAL = "INSTALLED.json", "INSTALLED.json.writing"
# step 4: each file of the trees given compiled as compileall compiles it; the number that did not compile
COMPILE = ("import compileall, os, sys\n"
           "failed = 0\n"
           "for top in sys.argv[1:]:\n"
           "    for root, dirs, files in os.walk(top):\n"
           "        dirs.sort()\n"
           "        for name in sorted(files):\n"
           "            if name.endswith('.py') and not compileall.compile_file(os.path.join(root, name), quiet=2):\n"
           "                failed += 1\n"
           "print(failed)\n")


class Refused(Exception):
    """A refusal before anything is made (exit status 2)."""


class Failed(Exception):
    """A step that failed (exit status 1)."""


def _looking():
    """The environment for git where the install only looks at the checkout: git then writes nothing there."""
    return dict(os.environ, GIT_OPTIONAL_LOCKS="0")


def _run(command, cwd=None, env=None, step=None):
    """Run ``command`` (a list, no shell); its standard output, or Failed naming ``step``."""
    done = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)
    if done.returncode != 0:
        raise Failed("%s: %s exited with status %d: %s" % (step, os.path.basename(command[0]), done.returncode,
                                                         (done.stderr.strip().splitlines() or [""])[-1]))
    return done.stdout


def _inside(path, directory):
    real, top = os.path.realpath(path), os.path.realpath(directory)
    return real == top or real.startswith(top + os.sep)


def _usable(mode):
    if stat.S_ISDIR(mode):
        return mode & USABLE_DIRECTORY == USABLE_DIRECTORY
    return bool(mode & stat.S_IRGRP) and (not mode & stat.S_IXUSR or bool(mode & stat.S_IXGRP))


def _wanted(mode):
    """Step 5's mode: readable (and, where its owner can execute it, executable) by the group; writable by neither the
    group nor others; no other bit changed."""
    wanted = mode | (USABLE_DIRECTORY if stat.S_ISDIR(mode) else USABLE_FILE)
    if not stat.S_ISDIR(mode) and mode & stat.S_IXUSR:
        wanted |= stat.S_IXGRP
    return wanted & ~WRITABLE


def _tree(top):
    """Every file and directory under ``top``, ``top`` included, symbolic links not followed (and not given); a
    directory that cannot be listed fails the step, named."""
    def unlistable(error):
        raise Failed("the modes: %s cannot be listed" % error.filename)

    yield top
    for root, dirs, files in os.walk(top, onerror=unlistable):
        for name in dirs + files:
            path = os.path.join(root, name)
            if not os.path.islink(path):
                yield path


def open_to(status, installer):
    """Who, beside the installer and the user 0, can change what is in a directory of this status: "its owner" (it
    belongs to another), "its group", "others" (it has no sticky bit, and they can write it). Empty: not open."""
    why = []
    if status.st_uid not in (installer, 0):
        why.append("its owner")
    if not status.st_mode & stat.S_ISVTX:
        if status.st_mode & stat.S_IWGRP:
            why.append("its group")
        if status.st_mode & stat.S_IWOTH:
            why.append("others")
    return why


def open_ancestors(directory, installer):
    """Each directory above ``directory`` (the real path of its parent, and each directory above it up to the root)
    that is open to others, with why."""
    found, path = [], os.path.realpath(os.path.dirname(os.path.abspath(directory)))
    while True:
        why = open_to(os.stat(path), installer)
        if why:
            found.append({"directory": path, "why": why})
        above = os.path.dirname(path)
        if above == path:
            return found
        path = above


def _without_user(url):
    """An http or https URL without its user information (a user, or a user and a password); another as it is."""
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return url
    if parts.scheme.lower() in ("http", "https") and "@" in parts.netloc:
        return urllib.parse.urlunsplit(parts._replace(netloc=parts.netloc.rpartition("@")[2]))
    return url


def refusals(arguments, git, pixi):
    """B1: the checkout and DIRECTORY, or Refused; nothing is made. The checkout, DIRECTORY, and the open directories
    above it that the option accepts."""
    accept = arguments[:1] == [ACCEPT]
    if accept:
        arguments = arguments[1:]
    if len(arguments) != 1:
        raise Refused("one argument is needed, the directory to install into, after %s where it is given (given: %d)"
                      % (ACCEPT, len(arguments)))
    if git is None or pixi is None:
        raise Refused("%s is not found on the PATH" % ("git" if git is None else "pixi"))
    here = os.path.dirname(os.path.abspath(__file__))
    checkout = subprocess.run([git, "rev-parse", "--show-toplevel"], cwd=here, env=_looking(), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True)
    if checkout.returncode != 0:
        raise Refused("the install command is not in a git checkout")
    checkout = checkout.stdout.strip()
    changes = subprocess.run([git, "status", "--porcelain", "--untracked-files=no"], cwd=checkout, env=_looking(),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if changes.returncode != 0 or changes.stdout.strip():
        raise Refused("the checkout is not clean: what would be installed would have no commit")
    directory = os.path.abspath(arguments[0])
    if any(ord(character) < 0x20 or ord(character) == 0x7f for character in os.path.basename(directory)):
        raise Refused("the name of %r holds a control character" % directory)
    installer = os.geteuid()
    if os.path.islink(directory):
        raise Refused("%s is a symbolic link" % directory)
    if os.path.exists(directory) and not os.path.isdir(directory):
        raise Refused("%s is there and is not a directory" % directory)
    if os.path.isdir(directory) and os.listdir(directory):
        raise Refused("%s is a directory that is not empty: an install never goes over a tree" % directory)
    if os.path.isdir(directory) and os.lstat(directory).st_uid != installer:
        raise Refused("%s is not the installer's: an install fills a directory it makes, or an empty one of the "
                      "installer's" % directory)
    if not os.path.isdir(os.path.dirname(directory)):
        raise Refused("the parent of %s is not a directory" % directory)
    if _inside(directory, checkout) or _inside(os.path.dirname(directory), checkout):
        raise Refused("%s is inside the checkout" % directory)
    try:
        above = open_ancestors(directory, installer)
    except OSError as error:
        raise Refused("a directory above %s cannot be looked at: %s" % (directory, error))
    if above and not accept:
        raise Refused("a directory above %s is open to others, and whoever can write it can put another tree in the "
                      "installation's place: %s; give %s to install there all the same" % (
                          directory, "; ".join("%s (%s)" % (item["directory"], ", ".join(item["why"]))
                                               for item in above), ACCEPT))
    return checkout, directory, above


def _take(directory):
    """DIRECTORY made by the install, or the empty one of the installer's taken (its write for the group and others
    taken away now, as step 5 would); its device and inode numbers."""
    try:
        os.mkdir(directory, 0o700)
    except FileExistsError:
        pass
    status = os.lstat(directory)
    if not stat.S_ISDIR(status.st_mode) or status.st_uid != os.geteuid() or os.listdir(directory):
        raise Failed("the directory: %s changed after it was looked at" % directory)
    if status.st_mode & WRITABLE:
        os.chmod(directory, stat.S_IMODE(status.st_mode) & ~WRITABLE)
    return status.st_dev, status.st_ino


def _same(directory, numbers):
    """DIRECTORY looked at again: a directory, not a link, with the numbers it had; or Failed."""
    try:
        status = os.lstat(directory)
    except OSError:
        status = None
    if status is None or not stat.S_ISDIR(status.st_mode) or (status.st_dev, status.st_ino) != numbers:
        raise Failed("the directory: %s was replaced while it was installed into" % directory)


def _write_record(directory, numbers, record):
    """Step 7: the record written under another name in the directory installed into, given step 5's modes, and put
    under INSTALLED.json; a writing that fails leaves neither."""
    data = json.dumps(record, indent=1) + "\n"
    folder = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        status = os.fstat(folder)
        if (status.st_dev, status.st_ino) != numbers:
            raise Failed("the directory: %s was replaced while it was installed into" % directory)

        def opener(name, flags):
            return os.open(name, flags | os.O_NOFOLLOW, 0o666, dir_fd=folder)

        try:
            with open(PARTIAL, "x", encoding="utf-8", opener=opener) as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
                os.fchmod(handle.fileno(), stat.S_IMODE(_wanted(os.fstat(handle.fileno()).st_mode)))
            os.replace(PARTIAL, RECORD, src_dir_fd=folder, dst_dir_fd=folder)
        except BaseException:
            try:
                os.unlink(PARTIAL, dir_fd=folder)
            except FileNotFoundError:
                pass
            raise
        try:
            os.fsync(folder)
        except OSError:
            pass  # a filesystem that does not sync a directory: the record is whole in any case
    finally:
        os.close(folder)


def install(checkout, directory, git, pixi, above=()):
    """B2's seven steps; the record last. Failed names the step."""
    commit = _run([git, "rev-parse", "HEAD"], cwd=checkout, env=_looking(), step="the tree").strip()
    lock = os.path.join(checkout, "pixi.lock")
    with open(lock, "rb") as handle:
        lock_sha256 = hashlib.sha256(handle.read()).hexdigest()
    origin = subprocess.run([git, "remote", "get-url", "origin"], cwd=checkout, env=_looking(),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    origin = _without_user(origin.stdout.strip()) if origin.returncode == 0 and origin.stdout.strip() else None
    # DIRECTORY, made or taken; looked at again after step 1, after step 2 and before step 7
    numbers = _take(directory)
    # 1. the tree at the checkout's commit, detached, with no reflog: no file of it holds the checkout's path
    _run([git, "clone", "-c", "core.logAllRefUpdates=false", "-q", "--no-hardlinks", "--no-checkout", checkout,
          directory], env=_looking(), step="the tree")
    _run([git, "checkout", "-q", "--detach", commit], cwd=directory, step="the tree")
    if origin is None:
        _run([git, "remote", "remove", "origin"], cwd=directory, step="the tree")
    else:
        _run([git, "remote", "set-url", "origin", origin], cwd=directory, step="the tree")
    _same(directory, numbers)
    # 2. the environment, inside the tree, from the lock as it is
    env = dict(os.environ, PIXI_CACHE_DIR=os.path.join(directory, ".cache"))
    _run([pixi, "install", "--locked"], cwd=directory, env=env, step="the environment")
    _same(directory, numbers)
    with open(os.path.join(directory, "pixi.lock"), "rb") as handle:
        if hashlib.sha256(handle.read()).hexdigest() != lock_sha256:
            raise Failed("the environment: pixi.lock was changed by the install")
    # 3. its place, and its python
    environment = os.path.join(directory, ".pixi", "envs", "default")
    if not _inside(environment, directory):
        raise Failed("the environment's place: %s is not inside %s" % (os.path.realpath(environment), directory))
    python = os.path.join(environment, "bin", "python")
    if not (os.path.isfile(python) and os.access(python, os.X_OK)):
        raise Failed("the environment's place: %s holds no python that can be executed" % environment)
    # 4. the bytecode, so that a start has nothing to write into the tree: the package's, and that of the environment's
    # site-packages, where packages installed without it are; and fontconfig's cache, which the environment's
    # fonts.conf keeps inside the environment, built with the environment's own fc-cache. Neither fails the install:
    # what did not compile cannot be imported either, and both are said
    sites = sorted(glob.glob(os.path.join(environment, "lib", "python*", "site-packages")))
    failed = int(_run([python, "-I", "-c", COMPILE, os.path.join(directory, "quicknxs")] + sites,
                      step="the bytecode").strip())
    print("the bytecode: %d %s not compile" % (failed, "file did" if failed == 1 else "files did"))
    fc_cache = os.path.join(environment, "bin", "fc-cache")
    if os.path.isfile(fc_cache) and os.access(fc_cache, os.X_OK):
        status = subprocess.run([fc_cache], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        if status != 0:
            print("fontconfig's cache: fc-cache exited with status %d (a start by the installer may write the cache "
                  "into the tree)" % status)
    # 5. the modes, then checked
    for path in _tree(directory):
        mode = os.lstat(path).st_mode
        if _wanted(mode) != mode:
            os.chmod(path, stat.S_IMODE(_wanted(mode)))
    wrong = [path for path in _tree(directory) if not _usable(os.lstat(path).st_mode) or
             os.lstat(path).st_mode & WRITABLE]
    if wrong:
        raise Failed("the modes: %d paths are not usable by the group or are writable by others, %s first" % (
            len(wrong), wrong[0]))
    # 6. the version, from the installed environment
    version = _run([python, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import quicknxs.version as v; "
                    "print(v.str_version)", directory], step="the version").strip()
    # 7. the record, last, whole or not at all
    record = {"commit": commit, "version": version,
              "installed": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "pixi": _run([pixi, "--version"], step="the record").strip(), "lock_sha256": lock_sha256,
              "origin": origin, "open_ancestors": list(above)}
    _same(directory, numbers)
    _write_record(directory, numbers, record)
    return record


def main(arguments):
    git, pixi = shutil.which("git"), shutil.which("pixi")
    try:
        checkout, directory, above = refusals(arguments, git, pixi)
    except Refused as refused:
        print("install_shared: refused: %s" % refused, file=sys.stderr)
        return 2
    for item in above:
        print("open to others, accepted by %s: %s (%s)" % (ACCEPT, item["directory"], ", ".join(item["why"])))
    try:
        record = install(checkout, directory, git, pixi, above)
    except (Failed, OSError) as failed:
        print("install_shared: the install failed at %s; %s is not an installation and can be removed" % (
            failed, directory), file=sys.stderr)
        return 1
    real = os.path.realpath(directory)
    print("installed into %s" % real)
    print("version %s" % record["version"])
    print("commit %s" % record["commit"])
    print("start: %s --instrument ref_l" % os.path.join(real, "scripts", "quicknxs-shared"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
