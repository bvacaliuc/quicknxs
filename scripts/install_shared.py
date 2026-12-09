#!/usr/bin/env python3
"""Install QuickNXS into a directory, for the users of a group to start it from there.

    python3 scripts/install_shared.py DIRECTORY

Run from a clean checkout (no change to a tracked file): what is installed is that checkout's commit. DIRECTORY is
not there, or is an empty directory; it is not a symbolic link and not inside the checkout. The command makes, in
order: a clone of the checkout at its commit, detached, with the checkout's `origin` URL or no remote; the locked
environment, inside DIRECTORY (`pixi install --locked`, the cache `DIRECTORY/.cache`), the lock byte for byte what it
was; the bytecode of the package and of the environment's site-packages, and fontconfig's cache; the modes (every
file and directory usable by the group, nothing writable by the group or by others), checked over the tree; and last
the record, `INSTALLED.json`. A refusal is one sentence and exit
status 2, with nothing made. A step that fails is named, the directory is left without the record (it is not an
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

USABLE_FILE, USABLE_DIRECTORY, WRITABLE = stat.S_IRGRP, stat.S_IRGRP | stat.S_IXGRP, stat.S_IWGRP | stat.S_IWOTH


class Refused(Exception):
    """A refusal before anything is made (exit status 2)."""


class Failed(Exception):
    """A step that failed (exit status 1)."""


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


def _tree(top):
    """Every file and directory under ``top``, ``top`` included, symbolic links not followed (and not given)."""
    yield top
    for root, dirs, files in os.walk(top):
        for name in dirs + files:
            path = os.path.join(root, name)
            if not os.path.islink(path):
                yield path


def refusals(arguments, git, pixi):
    """B1: the checkout and DIRECTORY, or Refused; nothing is made."""
    if len(arguments) != 1:
        raise Refused("one argument is needed, the directory to install into (given: %d)" % len(arguments))
    if git is None or pixi is None:
        raise Refused("%s is not found on the PATH" % ("git" if git is None else "pixi"))
    here = os.path.dirname(os.path.abspath(__file__))
    checkout = subprocess.run([git, "rev-parse", "--show-toplevel"], cwd=here, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True)
    if checkout.returncode != 0:
        raise Refused("the install command is not in a git checkout")
    checkout = checkout.stdout.strip()
    changes = subprocess.run([git, "status", "--porcelain", "--untracked-files=no"], cwd=checkout,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if changes.returncode != 0 or changes.stdout.strip():
        raise Refused("the checkout is not clean: what would be installed would have no commit")
    directory = os.path.abspath(arguments[0])
    if os.path.islink(directory):
        raise Refused("%s is a symbolic link" % directory)
    if os.path.exists(directory) and not os.path.isdir(directory):
        raise Refused("%s is there and is not a directory" % directory)
    if os.path.isdir(directory) and os.listdir(directory):
        raise Refused("%s is a directory that is not empty: an install never goes over a tree" % directory)
    if not os.path.isdir(os.path.dirname(directory)):
        raise Refused("the parent of %s is not a directory" % directory)
    if _inside(directory, checkout) or _inside(os.path.dirname(directory), checkout):
        raise Refused("%s is inside the checkout" % directory)
    return checkout, directory


def install(checkout, directory, git, pixi):
    """B2's seven steps; the record last. Failed names the step."""
    commit = _run([git, "rev-parse", "HEAD"], cwd=checkout, step="the tree").strip()
    lock = os.path.join(checkout, "pixi.lock")
    with open(lock, "rb") as handle:
        lock_sha256 = hashlib.sha256(handle.read()).hexdigest()
    origin = subprocess.run([git, "remote", "get-url", "origin"], cwd=checkout, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, universal_newlines=True)
    origin = origin.stdout.strip() if origin.returncode == 0 and origin.stdout.strip() else None
    # 1. the tree at the checkout's commit, detached; no path of the checkout left in its configuration
    _run([git, "clone", "-q", "--no-hardlinks", "--no-checkout", checkout, directory], step="the tree")
    _run([git, "checkout", "-q", "--detach", commit], cwd=directory, step="the tree")
    if origin is None:
        _run([git, "remote", "remove", "origin"], cwd=directory, step="the tree")
    else:
        _run([git, "remote", "set-url", "origin", origin], cwd=directory, step="the tree")
    # 2. the environment, inside the tree, from the lock as it is
    env = dict(os.environ, PIXI_CACHE_DIR=os.path.join(directory, ".cache"))
    _run([pixi, "install", "--locked"], cwd=directory, env=env, step="the environment")
    with open(os.path.join(directory, "pixi.lock"), "rb") as handle:
        if hashlib.sha256(handle.read()).hexdigest() != lock_sha256:
            raise Failed("the environment: pixi.lock was changed by the install")
    # 3. its place
    environment = os.path.join(directory, ".pixi", "envs", "default")
    if not _inside(environment, directory):
        raise Failed("the environment's place: %s is not inside %s" % (os.path.realpath(environment), directory))
    python = os.path.join(environment, "bin", "python")
    # 4. the bytecode, so that a start has nothing to write into the tree: the package's, which must compile; and the
    # environment's site-packages', where packages installed without it are (a file there that does not compile
    # cannot be imported either, and is left)
    _run([python, "-I", "-m", "compileall", "-q", os.path.join(directory, "quicknxs")], step="the bytecode")
    for site in sorted(glob.glob(os.path.join(environment, "lib", "python*", "site-packages"))):
        subprocess.run([python, "-I", "-m", "compileall", "-q", site], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
    # and fontconfig's cache, which the environment's fonts.conf keeps inside the environment: built here with the
    # environment's own fc-cache, so that a start (which loads fonts) finds it and writes nothing
    fc_cache = os.path.join(environment, "bin", "fc-cache")
    if os.access(fc_cache, os.X_OK):
        subprocess.run([fc_cache], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 5. the modes, then checked
    for path in _tree(directory):
        mode = os.lstat(path).st_mode
        wanted = mode | (USABLE_DIRECTORY if stat.S_ISDIR(mode) else USABLE_FILE)
        if not stat.S_ISDIR(mode) and mode & stat.S_IXUSR:
            wanted |= stat.S_IXGRP
        wanted &= ~WRITABLE
        if wanted != mode:
            os.chmod(path, stat.S_IMODE(wanted))
    wrong = [path for path in _tree(directory) if not _usable(os.lstat(path).st_mode) or
             os.lstat(path).st_mode & WRITABLE]
    if wrong:
        raise Failed("the modes: %d paths are not usable by the group or are writable by others, %s first" % (
            len(wrong), wrong[0]))
    # 6. the version, from the installed environment
    version = _run([python, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import quicknxs.version as v; "
                    "print(v.str_version)", directory], step="the version").strip()
    # 7. the record, last
    record = {"commit": commit, "version": version,
              "installed": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "pixi": _run([pixi, "--version"], step="the record").strip(), "lock_sha256": lock_sha256,
              "origin": origin}
    path = os.path.join(directory, "INSTALLED.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
        handle.write("\n")
    os.chmod(path, 0o644)
    return record


def main(arguments):
    git, pixi = shutil.which("git"), shutil.which("pixi")
    try:
        checkout, directory = refusals(arguments, git, pixi)
    except Refused as refused:
        print("install_shared: refused: %s" % refused, file=sys.stderr)
        return 2
    try:
        record = install(checkout, directory, git, pixi)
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
