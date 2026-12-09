# Plan: `liqref-shared-installation` — one command installs into a directory, one starts the program from it

**Campaign:** `liqref` · **Leaf:** `liqref-shared-installation` (K13; refs `triage/liqref-shared-installation`, `feature/liqref-shared-installation`, `qa/liqref-shared-installation`) ·
**Status:** dispatched 2026-12-09, attempt 1 of 3.
**Base:** `feature/liqref-reduce-and-plot` at `01ab218` (K10's passing tip). No file is shared with the work item that opens a reduced file, which is cut from the same tip ·
**PR:** draft; stacked on K10's request; only the human merges ·
**Requirement:** R12 · **Review domains:** security (block), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four new files, and two existing ones in the places named.

1. `scripts/install_shared.py` (new): the install command (B1, B2).
2. `scripts/quicknxs-shared` (new, executable): the start command (B3).
3. `scripts/quicknxs`: the option `--version`, handled before the first import that writes under the home
   (B4). Nothing else of the script.
4. `.gitignore`: two lines, `/.cache/` and `/INSTALLED.json`, so that an installed tree with no change shows
   none.
5. `doc/shared-installation.md` (new): the two commands, for a reader of the repository (B6).
6. `tests/shared_installation_test.py` (new).

**In the campaign's ledger, written at delivery, not in the subject:** the instructions for the human (B7),
`plans/liqref-shared-installation-instructions.md`; step 0's and G1's results.

**Out.**

- Every place of the facility: the directory the human installs into, the instrument's start script, the
  deploy repository. None is named in the subject, and no seat writes under the facility's mounts or engages
  the deploy repository. The human installs.
- `pyproject.toml`, `pixi.lock`, `.pixi/config.toml`: not changed. The lock stays at its format; nothing
  here writes it.
- The program itself (`quicknxs/`), the gate, the other scripts, the other tests.
- The two pages for the user (a later work item's).

## 1. Request and symptom

R12: "**One command on an analysis node** starts the program for LIQREF from a shared place, and shows its
version." Done when "each scientist starts it at each review group". The charter's row: "One command that
installs into a directory it is given and one that starts the program for LIQREF and shows its version; the
edits the instrument's start script and deploy repository need, as instructions in the ledger"; done when "a
test installs into a scratch directory; the started program shows its version; the instructions are in the
ledger and name no place in the subject; the human installs; no seat writes under the facility mounts; gate
green; draft request".

**Today** the program runs from a developer's checkout: `pixi install`, then
`pixi run python scripts/quicknxs --instrument ref_l` (V1, V2). With the repository's own pixi setting, the
environment lands in the per-user cache of whoever installed it (V3), which other users cannot use and which
may not outlive a login on the hosts this is meant for (V7). The version is shown on the splash screen only
(V1), and it does not name the commit (V4).

**After K13:** `python3 scripts/install_shared.py DIRECTORY` makes, in a directory that was not there or was
empty, a tree that holds the program at the commit of the checkout it was run from and its locked
environment, usable by the installer's group and writable by the installer alone.
`DIRECTORY/scripts/quicknxs-shared --instrument ref_l` starts the program from it, with nothing of the
caller's Python settings deciding what runs, and with no solve, no network and no write into the tree.
`--version` shows the version, the commit and the day of the install.

## 2. Verified facts (read on 2026-12-09 at `01ab218`; "run" = run at the Analyst's seat)

- **V1 (read).** The program starts as `scripts/quicknxs --instrument ref_l [file]`: a Python script in the
  repository, with no entry point declared in `pyproject.toml`. Its splash screen shows
  `version.str_version`. It has no option that prints the version: an argument it does not know goes to the
  window as a file or a run to open. Its first lines import matplotlib, and then `quicknxs.gui_logging`,
  which imports the configuration, which creates `~/.quicknxs`. **(Run:)** importing matplotlib with an
  empty home and no `XDG` or `MPLCONFIGDIR` variable makes `.config/matplotlib` under it.
- **V2 (read).** `pyproject.toml`: the project is a pypi dependency of its own pixi environment,
  `{ path = ".", editable = true }`; the workspace is `linux-64`; pytest collects `*_test.py`, with a
  timeout of 90 s and warnings as errors; ruff selects E, F and W.
- **V3 (read; the layout seen in this seat's own installed environment).** `.pixi/config.toml` is tracked
  and says `detached-environments = true`: the environment is made at
  `$PIXI_CACHE_DIR/envs/<project>-<hash>/envs/default`, and `.pixi/envs` is a link to that `envs` directory.
- **V4 (read).** `quicknxs/version.py`: `str_version` is `quicknxs/_version.py`'s `__version__`, which
  `versioningit` writes when the project is installed, from the release tags reachable in the checkout
  (between tags: the next minor with `.dev<distance>`); without that file it is `1.0.0.dev0`. It names no
  commit. `quicknxs/__init__.py` imports no configuration: reading the version creates nothing under the
  home.
- **V5 (seen in this seat's installed environment, made from the same lock by another pixi).** It is 1.8 GB.
  Each of its 222 files in `conda-meta` has mode 600. It holds two activation scripts
  (`etc/conda/activate.d`), which set one variable each from `CONDA_PREFIX`. The project's own package is
  there as a `.pth` file and a finder that point at the checkout.
- **V6 (run).** With a directory on `PYTHONPATH` that holds a package named `quicknxs`, the environment's
  python (`-c "import quicknxs"`) imports that package and not the program's. With `-I` it imports the
  program's; a package of that name in the working directory is not imported either; the user's site
  directory is not on the path; and `scripts/quicknxs --help` runs under `-I`. The program's own script puts
  its tree first on the path, which guards its own package and no other: numpy, matplotlib and Qt's bindings
  are found after `PYTHONPATH` (Python's order of the path; the guarded direction is G1's to show).
- **V7 (read in the instrument's deploy repository, which the human allowed this seat to read; its places
  and file names stay in the ledger).** The facility's own practice for a shared pixi environment of the
  scientists' library: the cache is put inside the deployment (`PIXI_CACHE_DIR`), so that the environment is
  not in a per-user cache; a start is frozen, sources an activation script written at the install, and runs
  from the deployment. Its own checks say what went wrong before: the per-user cache directory may be
  emptied at a login, so the environment and matplotlib's directory must be outside it; the activation
  script that `pixi shell-hook` writes holds the installer's own `PATH`; pixi writes each `conda-meta` file
  with mode 600, so that nobody but the installer can use the deployment until the modes are changed; the
  deployment is checked by a member of the group who is not its owner; a start must work with the network
  blocked.
- **V8 (read).** `.gitignore` covers `.pixi/*` (but its tracked configuration) and `quicknxs/_version.py`.
  It covers neither `.cache` nor a record file.
- **V9 (read).** The system's Python at this seat is 3.9. Which one the hosts have is step 0's.
- **V10 (run).** The environment's python, with `-I`, compiles every file of `quicknxs/` at `01ab218`
  (`compileall`: exit status 0; 82 files).

## Step 0 — before building, on the host that runs the gate

This seat's pixi is not the pinned one, and it has no facility host. With a script of the campaign's ledger
(`scripts/developer-k13-step0.sh`), written to `plans/liqref-shared-installation-step0.md`:

- (a) the versions of the system's `python3`, of `git` and of `pixi` (the pinned one is expected);
- (b) in a scratch directory outside the repository and outside the mount: a clone of `01ab218`, and in it
  `PIXI_CACHE_DIR=<scratch>/clone/.cache pixi install --locked`: its exit, its wall time, the real path of
  `.pixi/envs/default` (is it inside the clone?), that `pixi.lock` is byte for byte what it was, and the
  size of the tree;
- (c) in that environment: how many files and directories of the tree are not usable by the group (the
  word's test is in section 3), and of what kinds.

**If (b) exits non-zero, or the environment is not inside the clone: stop, and say so in the logbook before
building.** B2 then rests on a wrong premise, and this text is amended. The scratch directory is removed.

## 3. Design — behaviours

Words used below, each with the test that decides it. **The checkout:** the top level of the git work tree
that holds the install command (`git rev-parse --show-toplevel` from the command's own directory). **Clean**
(of the checkout): `git status --porcelain --untracked-files=no` prints nothing. **Empty** (of a directory):
`os.listdir` gives nothing. **Inside** (of a path, in a directory): the path's real path is the directory's
real path or starts with it and a separator. **Usable by the group:** a file has `S_IRGRP`, and `S_IXGRP`
where it has `S_IXUSR`; a directory has `S_IRGRP` and `S_IXGRP`. **Not writable by others:** neither
`S_IWGRP` nor `S_IWOTH`. **The tree:**
every file and directory under the directory given, the directory included, symbolic links not followed.
**An installation:** a directory whose `INSTALLED.json` is a file and whose `.pixi/envs/default/bin/python`
can be executed.

### B1 — the install command refuses before it makes anything

`python3 scripts/install_shared.py DIRECTORY`. It runs under the system's Python, of version 3.9 or later,
with the standard library alone. Each refusal is one sentence on the standard error and exit status 2, and
nothing has been made or changed.

| # | Refused where |
|---|---|
| 1 | there is not exactly one argument |
| 2 | `git` or `pixi` is not found on the `PATH` |
| 3 | the checkout is not clean |
| 4 | DIRECTORY is a symbolic link; or is there and is not a directory; or is a directory that is not empty |
| 5 | DIRECTORY's parent is not a directory |
| 6 | DIRECTORY is inside the checkout |

### B2 — what the install command makes

In this order. Every program is called with its arguments as a list, with no shell. Where a step fails, the
command says which step, leaves the directory as it is **without the record**, and exits with status 1: the
directory is then not an installation (B3 refuses it), and the sentence says it can be removed.

1. **The tree at the checkout's commit.** `git clone --no-hardlinks` of the checkout into DIRECTORY, and the
   checkout's `HEAD` commit checked out there, detached. The clone's `origin` is given the URL of the
   checkout's own `origin`; where the checkout has none, the clone's remote is removed. No path of the
   installer's checkout stays in the clone's configuration.
2. **The environment, inside the tree.** `pixi install --locked`, run in DIRECTORY, with `PIXI_CACHE_DIR` set
   to `DIRECTORY/.cache` whatever the caller had. `pixi.lock` is byte for byte what it was, or the step
   fails.
3. **Its place is checked.** The real path of `DIRECTORY/.pixi/envs/default` is inside DIRECTORY, or the
   step fails.
4. **The package's bytecode.** The environment's python, with `-I`, compiles `DIRECTORY/quicknxs`
   (`compileall`), so that a start has nothing to write there.
5. **The modes.** Over the tree: every file and directory is made usable by the group, and write
   permission is taken from the group and from others; no other bit is changed. Then the tree is walked
   again and checked: usable by the group, not writable by others; anything else fails the step and is
   named.
6. **The version.** Read from the installed environment: its python, with `-I` and the tree put first on
   its path (as `scripts/quicknxs` puts it), prints `quicknxs.version.str_version`.
7. **The record, last.** `DIRECTORY/INSTALLED.json`, given the modes of step 5: `commit` (the full id), `version`,
   `installed` (the UTC time), `pixi` (what `pixi --version` printed), `lock_sha256`, `origin` (the URL, or
   null).

It ends by printing DIRECTORY's real path, the version, the commit, and the start command's line.

### B3 — the start command

`DIRECTORY/scripts/quicknxs-shared [--version] [arguments]`, a shell script.

- **Its tree** is the parent of the directory it is in, found with the shell's own `cd -P` and `pwd -P`.
- **It refuses** a tree that is not an installation: one sentence on the standard error, exit status 1.
- **`--version`** as its first argument: the environment's python, with `-I` and the tree put first on its
  path, prints
  `QuickNXS <version> (commit <the first twelve of the id>, installed <the day>)`, the version being the
  package's own. Where the record's version is not the package's, it prints instead that the tree is not as
  it was installed, with both versions, and exits with status 1.
- **Otherwise it starts the program:** it sets `CONDA_PREFIX` to the environment and puts the environment's
  `bin` first on the `PATH`; sources each file `*.sh` of the environment's `etc/conda/activate.d`, in the
  order of their names; sets `MPLCONFIGDIR` to `$HOME/.quicknxs/matplotlib` where the caller has not set
  it; and replaces itself (`exec`) with the environment's python, called by its absolute path, with `-I`,
  the tree's `scripts/quicknxs`, and the arguments as they were given.
- **What it does not do:** it calls no program by its name (the shell's built-ins, and the environment's
  python by its absolute path); it runs neither pixi nor git; it opens no network connection; it writes
  nothing into the tree.

### B4 — the program shows its version from the command line

`scripts/quicknxs --version` prints `QuickNXS <version>` and exits with status 0, before the first import
that writes under the home: with the home an empty directory, it is still empty afterwards. Every other
argument is handled as before.

### B5 — a start needs nothing but the tree

With a `PATH` on which `pixi` and `git` are stand-ins that leave a mark when called, and with the proxies'
variables set to an address nothing listens on: `quicknxs-shared --version` prints its line, and no mark is
left.

### B6 — the document

`doc/shared-installation.md`: what the two commands are; what the install makes and refuses; what a start
does and does not do; that a refresh is an install into a new directory, after which the script that starts
the program for the users is pointed to it; that the modes can be loosened by the installer, and what that
gives up (anyone of the group can then change what everyone runs). It names no place of the facility: its
examples are under `/path/to/`.

### B7 — the instructions for the human (in the ledger)

`plans/liqref-shared-installation-instructions.md`, written at delivery from what was built and run:

1. the two command lines for the place the human named (`requests/backlog-map-answers.md`), and the checkout
   they are run from;
2. the text of the instrument's start script: one `exec` of the installation's `quicknxs-shared` with
   `--instrument ref_l` and the arguments;
3. how the deployment is recorded in the deploy repository, as the facility's own deployments are;
4. the checks to run after the install, and what each prints when it holds: `--version`; the modes, read by
   a member of the group who is not the owner; a start with the network blocked;
5. the refresh for the next review groups: a new directory, the checks, then the start script's one line;
6. what was not done: no seat wrote under the facility's mounts or to the deploy repository.

### Security rows (the block's list)

| # | What could go wrong | The guard | Held by |
|---|---|---|---|
| S1 | an install over an existing tree mixes two versions, or destroys work | B1, row 4: only a directory that is not there, or is empty | T1 |
| S2 | DIRECTORY is a symbolic link, and the tree lands where the installer did not look | B1, row 4 | T1 |
| S3 | the install writes into its own checkout | B1, row 6 | T1 |
| S4 | the tree can be changed by anyone of the group, or by anyone: what every user runs is then theirs to change | B2, step 5: write permission taken from the group and from others, over the tree, and checked | T2; G1 |
| S5 | the tree cannot be read or run by the group, and only the installer can start it (V5, V7; an installer whose umask leaves nothing to the group) | B2, step 5: usable by the group, checked over the tree | T2; G1 |
| S6 | the caller's `PYTHONPATH`, user site or working directory decides which code runs (V6) | B3: the environment's python with `-I` | T3; G1 |
| S7 | a start solves, downloads or needs the installer's tools | B3, B5: neither pixi nor git, no network | T3; G1 |
| S8 | a start writes into the shared tree | B2, step 4, and B3: the bytecode is there; the tree is not writable by others anyway | T2; G1 |
| S9 | a path with a space or a shell character is read as a command | B2: arguments as lists, no shell; B3: every expansion quoted | T2, T3: the directory's name holds a space and a `$` |
| S10 | the installer's own paths stay in the shared tree (V7) | B2, step 1: the clone's `origin`; B3: no activation script is written at the install | T2 |
| S11 | the tree is changed after the install, and the version shown is no longer what runs | B3: `--version` holds the record's version to the package's | T3 |
| S12 | a failed install is started | B2: the record is written last; B3 refuses a tree without it | T2, T3 |

### The standing sentences these act with, and what holds for each

| The standing sentence | What holds |
|---|---|
| the campaign: no path of the facility's installation is in the public subject | holds: the directory is an argument; the instructions are in the ledger |
| the campaign: the lock file stays at its format, and a seat writes it only with the pinned pixi | holds: `--locked`; step 2 fails if the lock's bytes change |
| the campaign: the instrument's deploy repositories are not engaged | holds: B7 is instructions; nothing here reads or writes them |
| K1: the environment is the locked one | holds: the install makes no other |
| the repository's `.pixi/config.toml`: detached environments | holds, and is what puts the environment under `PIXI_CACHE_DIR` (V3). **The input on which it meets B2:** an installer whose own pixi configuration turns it off. The environment is then at `DIRECTORY/.pixi/envs/default` itself: inside DIRECTORY, so step 3 holds |
| the program: one instance for a user, by its state file under the home | not touched |

### Type domains (what each changed path acts on)

- the argument: none; one; two. DIRECTORY: not there; an empty directory; a directory that is not empty; a
  file; a symbolic link; inside the checkout; its parent not there; its name with a space and a `$`.
- the checkout: clean; with a change to a tracked file; with an untracked file (clean); with an `origin`;
  without one.
- a step of the install: exits zero; exits non-zero; the lock's bytes changed; the environment outside
  DIRECTORY.
- a file of the tree after the install: mode 600; mode 664; a directory of mode 2775; a symbolic link.
- the tree at a start: an installation; without the record; without the environment's python; the record's
  version another than the package's.
- the caller at a start: `PYTHONPATH` set to a directory with a package of the program's name; `MPLCONFIGDIR`
  set; not set.

### What this work item does not claim

- That the tree is safe from its owner, or from the hosts' administrators.
- `LD_LIBRARY_PATH` and `LD_PRELOAD`: left as the caller has them (a remote display's tools set them).
- That the group can refresh the installation: by B2 only the installer can write it. The document and the
  instructions say how to loosen that, and what it gives up.
- A start through a symbolic link to `quicknxs-shared`: the tree is found from the path the script was
  called by, and a tree found wrongly is refused as not an installation.
- The program's own files under the home (`~/.quicknxs`), and its rule of one instance for a user.
- A package of the environment that needs more at its activation than its `activate.d` scripts give.
- A real install in the repository's CI: it is 1.8 GB and minutes (V5). G1 runs it on the gate's host.
- "Each scientist starts it": the human installs, and the review groups show it.

## 4. Files to change

| File | What |
|---|---|
| `scripts/install_shared.py` (new) | B1, B2 |
| `scripts/quicknxs-shared` (new, executable) | B3, B5 |
| `scripts/quicknxs` | `--version` (B4) |
| `.gitignore` | `/.cache/` and `/INSTALLED.json` |
| `doc/shared-installation.md` (new) | B6 |
| `tests/shared_installation_test.py` (new) | T1 to T5 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | an install into a directory that is not there, from a clean checkout | common | an installation; the record; the line to start it | B2; T2; G1 |
| 2 | a start by a user who is not the installer | common | the program, with its own package and environment | B3; T3; G1 |
| 3 | `--version` | common | the version, the commit, the day | B3, B4; T3, T4 |
| 4 | a refresh | common | a new directory; the old one is not touched | B1; T1; B6 |
| 5 | the checkout has a change that is not committed | edge | refused: what would run would have no commit | B1; T1 |
| 6 | the install fails at the environment (no network, a full disk) | edge | the step is named; no record; the directory is not an installation | B2; T2 |
| 7 | the caller has `PYTHONPATH` or a user site with other packages | edge | not used | B3; T3 |
| 8 | the per-user cache is emptied while the program runs | edge | the environment and matplotlib's directory are not in it | B2, B3; G1 |
| 9 | the tree is changed after the install | pathological | `--version` says so | B3; T3 |
| 10 | DIRECTORY's name holds a space or a `$` | pathological | installed and started as any other | B2, B3; T2, T3 |
| 11 | the pinned pixi puts the environment elsewhere, or writes the lock | not known before step 0 | step 0 stops | step 0 |

## 6. Red-Green seed

The fast tests install **a made-up repository** with **a stand-in for pixi**: a scratch git repository that
holds the two commands as they are in the tree under test, a small `scripts/quicknxs` that prints its
arguments, `sys.flags`, `sys.path` and the variables B3 sets, a `quicknxs/version.py`, a `pixi.lock` and a
release tag; and, first on the `PATH`, a `pixi` that makes the layout of V3 under `PIXI_CACHE_DIR` (its python
a link to the test's own interpreter; files of mode 600 in `conda-meta`; an executable file of mode 700; a
directory of mode 2775; one `activate.d` script that sets a made-up variable from `CONDA_PREFIX`), writes a
`quicknxs/_version.py`, and records how it was called. A test that builds a state shows first that it built
it. No test needs the facility or the network.

| Test | Pins |
|---|---|
| T1 `test_the_install_refuses_before_it_makes_anything` | B1 |
| T2 `test_what_the_install_makes` | B2 |
| T3 `test_the_start` | B3, B5 |
| T4 `test_the_program_prints_its_version` | B4 |
| T5 `test_the_document_and_the_ignore_file` | B6, scope item 4 |

### Values (each belongs to the row named, and is taken by the test named)

| Row | Value | Test |
|---|---|---|
| B1 | each of rows 1 to 6 in turn (no argument, and two; a `PATH` without `pixi`, and one without `git`; a tracked file changed; DIRECTORY a symbolic link to an empty directory, a file, a directory holding one file; a parent that is not there; DIRECTORY inside the checkout): exit status 2, one line on the standard error, the stand-in for pixi not called, and DIRECTORY and its parent as they were (not made; the link, the file and the one file still what they were) | T1 |
| B1 | an untracked file in the checkout: not refused | T1 |
| B2 | DIRECTORY, not there before, its name holding a space and a `$`: exit status 0; its `HEAD` is the checkout's commit, detached; the stand-in was called once, with `install --locked`, in DIRECTORY, with `PIXI_CACHE_DIR` equal to `DIRECTORY/.cache` although the caller had set another | T2 |
| B2 | the checkout has an `origin`: the clone's `origin` URL is that URL. It has none: the clone has no remote. In both, the path of the checkout is nowhere in the clone's `.git/config` | T2 |
| B2 | over the tree: every file and directory is usable by the group, and nothing is writable by the group or by others; the files the stand-in made with mode 600, its executable of mode 700 (the group can now execute it) and its directory of mode 2775 (still setgid) among them, shown first that it made them so; the clone's own files too | T2 |
| B2 | `DIRECTORY/quicknxs/__pycache__` holds the package's compiled files | T2 |
| B2 | `INSTALLED.json`: usable by the group and not writable by others; `commit` is the checkout's full id; `version` is what the stand-in wrote into `_version.py`; `installed` parses as a UTC time; `pixi` is what the stand-in's `--version` prints; `lock_sha256` is the hash of the checkout's `pixi.lock`; `origin` is the URL, or null | T2 |
| B2 | the stand-in exiting with status 3: exit status 1; the standard error names the environment's step; no `INSTALLED.json`; DIRECTORY is still there | T2 |
| B2 | the stand-in appending a byte to `pixi.lock`: exit status 1; no record. The stand-in making the environment outside DIRECTORY (`.pixi/envs` a link to a directory beside it): exit status 1; no record | T2 |
| B2 | the last lines printed hold DIRECTORY's real path, the version, the commit and the start command's line | T2 |
| B3 | started by another working directory, with `--instrument ref_l` and an argument that holds a space: the small program printed exactly those arguments; `sys.flags.isolated`, `no_user_site` and `ignore_environment` are 1; `CONDA_PREFIX` is the environment; the first entry of its `PATH` is the environment's `bin`; the made-up variable of the `activate.d` script is set; `MPLCONFIGDIR` is `$HOME/.quicknxs/matplotlib` | T3 |
| B3 | the same with `PYTHONPATH` set to a made-up directory, started from another made-up directory: neither directory is in the `sys.path` the small program printed | T3 |
| B3 | the caller's `MPLCONFIGDIR` set to a made-up directory: it is what the program sees | T3 |
| B3 | `--version`: one line, `QuickNXS <version> (commit <twelve>, installed <day>)`, exit status 0 | T3 |
| B3 | `quicknxs/_version.py` of the tree rewritten with another version: `--version` exits with status 1, and its line holds both versions | T3 |
| B3 | `INSTALLED.json` taken away: exit status 1, one line on the standard error, the small program not run. The environment's python taken away: the same | T3 |
| B5 | a `PATH` on which `pixi` and `git` are stand-ins that write a mark, the three proxy variables set to `http://127.0.0.1:9`: `--version` prints its line and a start runs the small program; no mark is written | T3 |
| B3 | after the starts of this test, the tree holds no file it did not hold after the install (the two lists of paths are equal) | T3 |
| B4 | the real `scripts/quicknxs --version`, with the home an empty scratch directory and none of `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `MPLCONFIGDIR` set: one line, `QuickNXS <str_version of the tree under test>`, exit status 0; the home is still empty | T4 |
| B6 | the document names both commands, and every absolute path in it starts with `/path/to/` | T5 |
| scope 4 | `git check-ignore` holds for `.cache/x` and `INSTALLED.json` at the top level, and does not hold for `doc/.cache/x` | T5 |

### On the gate's host

**G1,** by the Developer, and again by the Integrator at the gate: the real install, with the pinned pixi,
from a clean clone of the tip into a scratch directory outside the repository and outside the mount. Written
to the Developer's notes with the verdict: the install's exit and wall time; the tree's size; that the
tree's walk finds everything usable by the group and nothing writable by others; `quicknxs-shared --version`,
its line, with the proxies' variables set to an address nothing listens on; with the same variables and no
display (`QT_QPA_PLATFORM=offscreen`), the environment's python, started as B3 starts it, imports
`quicknxs.main_gui`, and the time it took; the same import with `PYTHONPATH` set to a scratch directory that
holds a package named `numpy` that raises when imported: it succeeds; the list of the tree's paths before and
after those starts, equal.
The scratch directory is removed.

## 7. Mutate-once gate

| # | Clause | Test | The wrong build | The assertion that goes red |
|---|---|---|---|---|
| M1a | B1 | T1 | a directory that is not empty accepted | exit status 2, and the one file is what it was |
| M1b | B1 | T1 | a symbolic link followed | exit status 2 for the link to an empty directory |
| M1c | B1 | T1 | the checks made after the clone | DIRECTORY was not made where the checkout is not clean |
| M1d | B1 | T1 | untracked files counted as changes | the checkout with an untracked file installs |
| M2a | B2 | T2 | the caller's `PIXI_CACHE_DIR` kept | the stand-in saw `DIRECTORY/.cache` |
| M2b | B2 | T2 | `pixi install` without `--locked` | the stand-in's recorded arguments |
| M2c | B2 | T2 | the modes changed for the environment alone, not the tree | the walk of the tree: the clone's files too |
| M2d | B2 | T2 | read permission given and write permission left | nothing writable by the group: the directory of mode 2775 |
| M2e | B2 | T2 | the record written before the environment's step | no `INSTALLED.json` where the stand-in exits with status 3 |
| M2f | B2 | T2 | the directory given to a shell | the directory whose name holds a space and a `$` is the one installed into |
| M2g | B2 | T2 | the clone's `origin` left as the checkout's path | the path of the checkout is not in `.git/config` |
| M2h | B2 | T2 | the lock's bytes not held | exit status 1 where the stand-in appends a byte |
| M2i | B2 | T2 | the environment's place not checked | exit status 1 where it is beside DIRECTORY |
| M3a | B3 | T3 | the python called without `-I` | `sys.flags.isolated` is 1, and the `PYTHONPATH` directory is not in `sys.path` |
| M3b | B3 | T3 | the arguments joined into one word | the argument that holds a space arrives as one argument, beside the others |
| M3c | B3 | T3 | `MPLCONFIGDIR` set over the caller's | the caller's directory is what the program sees |
| M3d | B3 | T3 | a tree without the record started | exit status 1, and the small program was not run |
| M3e | B3 | T3 | `--version` printed from the record alone | exit status 1 where `_version.py` was rewritten |
| M3f | B3 | T3 | the activation scripts not sourced | the made-up variable is set |
| M3g | B3, B5 | T3 | the start runs `pixi run` | no mark is written by the stand-in |
| M4 | B4 | T4 | `--version` handled after matplotlib's import, or after the configuration's | the home is still empty |

## 8. Acceptance criteria

1. Step 0's result is in the ledger before the first commit of the build.
2. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero, each
   leg with its wall time. G1 is written with the verdict.
3. `git diff --stat 01ab218..HEAD` names the four new files and the two changed ones, and no other.
4. `git diff 01ab218..HEAD -- .gitignore` shows two added lines; `-- scripts/quicknxs` shows the option and
   no other change of behaviour.
5. The suite passes with warnings as errors; ruff is clean on the new and changed Python files;
   `scripts/install_shared.py` compiles under Python 3.9 where the host has one (`py_compile`), and uses
   the standard library alone; `bash -n` accepts `scripts/quicknxs-shared`, and `shellcheck`, where the host
   has it, reports nothing.
6. Each row of section 7 has its observed result in a commit body; the mutation ledger lists where each
   value of section 6 is taken.
7. Each sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies, the document and the
   pull request is checked by the command that would falsify it, or marked as inferred.
8. The instructions of B7 are in the ledger. The subject's diff and the pull request's text name no place of
   the facility.
9. The pull request says: the decisions D-1 to D-8; the security rows; the list of "does not claim"; step
   0's and G1's results; that the human installs.

## 9. Decisions

- **D-1 — what is installed is the commit of the checkout the command is run from.** The human chooses what
  the users run by checking it out. A checkout that is not clean is refused: what runs has a commit.
- **D-2 — never over an existing tree.** A refresh is a new directory, and the one line of the script that
  starts the program is changed when the new tree has been checked. The users are never between two trees.
- **D-3 — the environment is inside the tree,** as the facility's own shared deployments have it (V7): not
  in anyone's per-user cache.
- **D-4 — the installer alone can write the tree.** The facility's own practice leaves its cache writable
  by the group; here the default is the stricter one, because what the tree holds is what every user runs.
  Loosening it is one command of the installer's, and the document says what it gives up.
- **D-5 — a start is the environment's python, isolated, and nothing else.** No pixi, no git, no network,
  no solve: a start cannot fail for a reason of the installer's tools, and the caller's Python settings
  cannot decide what runs (V6).
- **D-6 — no activation script is written at the install.** The one `pixi shell-hook` writes holds the
  installer's own `PATH` (V7) and depends on the pixi that wrote it. The start does what an activation does
  from the environment's own files.
- **D-7 — the record is written last, and `--version` holds it to the package.** A failed install cannot be
  started, and a tree changed afterwards says so.
- **D-8 — the install is in Python, the start in shell.** The install has paths to handle and steps to
  check, before any environment exists; the start is one `exec`, and must cost nothing.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| the install refuses before it makes anything | B1 | T1 | M1a to M1d |
| what the install makes | B2 | T2 | M2a to M2i |
| the start command | B3 | T3 | M3a to M3f |
| the program shows its version from the command line | B4 | T4 | M4 |
| a start needs nothing but the tree | B5 | T3 | M3g |
| the document | B6 | T5 | — |
| the instructions for the human | B7 | acceptance 8 | — |
| the real install, on the gate's host | section 6 | G1 | — |

## Revision history

- **Draft notes — 2026-12-09 (A-124):** in the ledger, under their own name
  (`plans/liqref-shared-installation-notes.md`): the row, the facts, the design; they hold the facility's
  places, and are not in the subject.
- **Sealed and dispatched — 2026-12-09 (A-125), attempt 1 of 3:** written against `01ab218`. What the seal
  settled: what is installed and where it is refused (D-1, D-2); the environment inside the tree (D-3); the
  modes (D-4); the isolated start with no tool of the installer's (D-5, D-6); the record (D-7); the fast
  tests on a made-up repository with a stand-in for pixi, and the real install as G1; step 0 before
  building.
