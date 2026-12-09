# A shared installation of QuickNXS

Two commands: one installs QuickNXS into a directory, one starts it from there. They are for an installer who
makes the program available to the users of a group on shared hosts, from a directory those users can read.

## Install

```sh
cd /path/to/a/checkout            # a clean checkout of the commit to install
python3 scripts/install_shared.py /path/to/quicknxs-1
python3 scripts/install_shared.py --accept-open-ancestors /path/to/quicknxs-1   # see "The directories above it"
```

The command runs under the system's Python 3.9 or later, with the standard library alone, and needs `git` and
`pixi` on the `PATH`.

**It refuses, and makes nothing** (the checkout's index included), where: it is not given exactly one directory,
after the option where the option is given; `git` or `pixi` is not found; the checkout has a change to a tracked
file (what would be installed would have no commit; an untracked file is no change); the directory's name holds a
control character; the directory is a symbolic link, or is there and is not a directory, or is a directory that is
not empty, or is a directory that is not the installer's; its parent is not a directory; the directory is inside the
checkout; a directory above it is open to others and `--accept-open-ancestors` is not given. A refusal is one
sentence and exit status 2.

## The directories above it

A directory above the installation (its parent, and each directory above that up to the root) is **open to others**
where its owner is neither the installer nor the user 0, or where it has no sticky bit and its group or others can
write it. Whoever can write such a directory can rename the installation away and put another tree in its place,
after the install or during it: the tree's own modes do not prevent it. So the install refuses, and names each such
directory with who can change it ("its owner", "its group", "others").

`--accept-open-ancestors` is the installer saying that those who can write those directories are trusted with what
every user runs. The install then goes on, prints them, and the record lists them (`open_ancestors`, each directory
with why). A directory owned by the user 0 or by the installer, and not otherwise open, is taken as theirs: the
administrators, and the installer, can always replace what is under it.

The test reads the mode bits. For a POSIX access list, the group's bits are the list's mask, so the test is an upper
bound of who can write through it; an access list of another kind is not read: look with the filesystem's own tool.

**What it makes,** in this order:

0. the directory itself, where it is not there (an empty one of the installer's is taken); the install looks at it
   again after step 1, after step 2 and before step 7, and fails where it was replaced;
1. a clone of the checkout at its commit, detached, with no reflog: no file of it holds the path of the installer's
   checkout. The clone's `origin` is the checkout's own `origin` URL, or the clone has no remote where the checkout has
   none; an `http` or `https` URL is taken without its user information (a user and a password or a token are not
   copied into the installation, where the group could read them);
2. the locked environment, inside the directory: `pixi install --locked` with the cache at `<directory>/.cache`,
   whatever the installer's own setting; the lock file must stay byte for byte what it was;
3. a check that the environment is inside the directory and that its python can be executed;
4. the compiled files of the package and of the environment's site-packages, and fontconfig's cache of the
   environment (`fc-cache`), so that a start has nothing to write. How many files did not compile, and a failure of
   `fc-cache`, are said; neither fails the install;
5. the modes: every file and directory is made readable (and, where its owner can execute it, executable) by the
   installer's group, and write permission is taken from the group and from others; then the whole tree is checked.
   A directory of the tree that cannot be listed fails the step;
6. the version, read from the installed environment;
7. last, the record `INSTALLED.json`, in the directory, written whole or not at all (under another name, then put in
   its place): the commit, the version, the time of the install, the pixi that made it, the lock file's hash, the
   `origin` URL, and the open directories above it that were accepted (an empty list where there were none).

Where a step fails, the command names it and exits with status 1, and the directory is left **without the record**:
it is not an installation (the start refuses it), and it can be removed. The install takes the room of the whole
environment (gigabytes) and, for an environment pixi has not fetched before on that host, minutes.

## Start

```sh
/path/to/quicknxs-1/scripts/quicknxs-shared --instrument ref_l
/path/to/quicknxs-1/scripts/quicknxs-shared --version
```

`--version` prints `QuickNXS <version> (commit <the first twelve of the id>, installed <the day>)`; where the tree's
package no longer has the version recorded at the install, it says so and exits with status 1.

**What a start does:** it refuses a directory that is not an installation (no environment's python, or a record
that is not a whole record: a JSON object with exactly the record's keys); it sets `CONDA_PREFIX` to the environment
and puts the environment's `bin` first on the `PATH`; it runs the environment's own activation scripts; it sets
`MPLCONFIGDIR` to `$HOME/.quicknxs/matplotlib` where the caller has not set it; and it replaces itself with the
environment's Python, isolated (`-I`: the caller's `PYTHONPATH`, user site and working directory are not used), with
the installation's `scripts/quicknxs` and the arguments as given.

**What a start does not do:** the start command runs neither `pixi` nor `git`, solves nothing, and opens no network
connection (what the program it starts does is the program's). For a user who cannot write the installation, a start
writes nothing into it; the installer's own start may (fontconfig's cache, on a host whose fonts are other than the
installing host's). `LD_LIBRARY_PATH` and `LD_PRELOAD` are left as the caller has them.

## Refresh

An install never goes over a tree. To give the users another commit: install into a new directory, check it
(`--version`; a start by a member of the group who is not the installer), and then point the script that starts the
program for the users to the new directory's `quicknxs-shared`. The old directory can be removed when nobody runs
from it.

## Who can change it

By default only the installer can write the installation, because what it holds is what every user runs. The
installer can let the group refresh it (for example `chmod -R g+w /path/to/quicknxs-1`); that gives up the guarantee
that what runs is what was installed: anyone of the group can then change what everyone runs.
