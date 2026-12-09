# A shared installation of QuickNXS

Two commands: one installs QuickNXS into a directory, one starts it from there. They are for an installer who
makes the program available to the users of a group on shared hosts, from a directory those users can read.

## Install

```sh
cd /path/to/a/checkout            # a clean checkout of the commit to install
python3 scripts/install_shared.py /path/to/quicknxs-1
```

The command runs under the system's Python 3.9 or later, with the standard library alone, and needs `git` and
`pixi` on the `PATH`.

**It refuses, and makes nothing,** where: it is not given exactly one directory; `git` or `pixi` is not found; the
checkout has a change to a tracked file (what would be installed would have no commit; an untracked file is no
change); the directory is a symbolic link, or is there and is not a directory, or is a directory that is not empty;
its parent is not a directory; the directory is inside the checkout. A refusal is one sentence and exit status 2.

**What it makes,** in this order:

1. a clone of the checkout at its commit, detached; the clone's `origin` is the checkout's own `origin` URL, or the
   clone has no remote where the checkout has none (no path of the installer's checkout is left in it);
2. the locked environment, inside the directory: `pixi install --locked` with the cache at `<directory>/.cache`,
   whatever the installer's own setting; the lock file must stay byte for byte what it was;
3. a check that the environment is inside the directory;
4. the compiled files of the package and of the environment's site-packages, and fontconfig's cache of the
   environment (`fc-cache`), so that a start has nothing to write;
5. the modes: every file and directory is made readable (and, where its owner can execute it, executable) by the
   installer's group, and write permission is taken from the group and from others; then the whole tree is checked;
6. the version, read from the installed environment;
7. last, the record `INSTALLED.json`, in the directory: the commit, the version, the time of the install, the pixi that
   made it, the lock file's hash and the `origin` URL.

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

**What a start does:** it refuses a directory that is not an installation; it sets `CONDA_PREFIX` to the environment
and puts the environment's `bin` first on the `PATH`; it runs the environment's own activation scripts; it sets
`MPLCONFIGDIR` to `$HOME/.quicknxs/matplotlib` where the caller has not set it; and it replaces itself with the
environment's Python, isolated (`-I`: the caller's `PYTHONPATH`, user site and working directory are not used), with
the installation's `scripts/quicknxs` and the arguments as given.

**What a start does not do:** it runs neither `pixi` nor `git`, solves nothing, opens no network connection, and
writes nothing into the installation. `LD_LIBRARY_PATH` and `LD_PRELOAD` are left as the caller has them.

## Refresh

An install never goes over a tree. To give the users another commit: install into a new directory, check it
(`--version`; a start by a member of the group who is not the installer), and then point the script that starts the
program for the users to the new directory's `quicknxs-shared`. The old directory can be removed when nobody runs
from it.

## Who can change it

By default only the installer can write the installation, because what it holds is what every user runs. The
installer can let the group refresh it (for example `chmod -R g+w /path/to/quicknxs-1`); that gives up the guarantee
that what runs is what was installed: anyone of the group can then change what everyone runs.
