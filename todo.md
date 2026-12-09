# todo — `liqref-shared-installation` (K13) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-shared-installation`), not a plan revision. Gated commit: `ad1b58b`
(`qa/liqref-shared-installation`), attempt 1 of 3. The work order: the plan at `triage/liqref-shared-installation`.
Every blocking item cites the clause it fails; everything else is advisory. Every token below is made up; nothing of
the reference, and no place of the facility.

**Three things block, each a few lines, all in the install command:** a record cut short by a failed write still
starts (S12); the install takes a directory, or a parent, that another user can write (S4, S1, S2); the clone's reflog
keeps the installer's checkout path (S10). The start command, the modes, the isolation, the refusals and the real
install hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 853 s;
  suite 453 passed (386.3 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; `magref` no
  difference; ground-truth-window 45 identical; reference-leak 0 findings (297.0 s); the tree unchanged. Token check 0.
  CI on `ad1b58b`: `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **G1, by this seat on the gate's host** (a clean clone of `ad1b58b`, the real install with the pinned pixi, into a
  scratch directory outside the repository and the mount): install exit 0, 26 s (pixi 0.60.0, Python 3.9.25); the tree
  3.9 GB; the walk: 136979 files and directories, none not usable by the group or writable by others;
  `quicknxs-shared --version` with the proxies at an address nothing listens on: `QuickNXS 1.3.0.dev358 (commit
  ad1b58b60a59, installed 2026-12-09)`; the environment's python started as the start command starts it, no display:
  `quicknxs.main_gui` imported in 1.4 s, and in 0.8 s with `PYTHONPATH` holding a package `numpy` that raises; the
  tree's paths before and after the starts equal. (The scratch removed.)
- **Security rows that hold:** S1 and S3 (every refusal exits 2 and changes nothing: a directory not empty, a file, a
  parent not there, inside the checkout — directly, through a link, through `..` — a checkout not clean, no `pixi`, no
  `git`; a directory made not empty during the race is refused by `git`, its contents kept); S4 and S5 over the tree
  (umask 077 and 002: 177 paths, 0 wrong; setgid directories and a named pipe handled; links not followed); S6
  (`PYTHONPATH`, the working directory, the user site, `PYTHONHOME`, `PYTHONSTARTUP` ignored); S7 (under strace the
  start runs only `bash` and the environment's python, opens no socket); S8 (three starts change nothing); S9 (a space,
  `$`, a backtick, a leading `-`, a newline inside the name); S11. The installer calls programs with lists and no
  shell; the checkout's hooks did not run, a `filter=` attribute was not used, links pointing out were not followed.
- **Design:** the six files exactly; `--version` before matplotlib's import (an empty home stays empty); no place of
  the facility in the diff; the document's examples under `/path/to/`; `py_compile` under Python 3.9.25; the standard
  library alone; `bash -n` clean; B1–B7 held; the instructions in the ledger cover B7's six items.

## Blocking (against a clause of the plan)

### 1. S12 — "a failed install is started": a record cut short by a failed write is a record

S12's guard: "the record is written last; B3 refuses a tree without it". Where the writing of `INSTALLED.json` fails
part way (no space left on the device, put in part way through the write), the install exits 1 and says the tree is
not an installation — and a file `INSTALLED.json` of 40 bytes stays, and a start then exits 0 (the security review's
probe). B3's test of an installation is that the record is a file, so a record cut short passes it.

**Fix.** Write the record to a name of its own in the directory, then `os.replace` it onto `INSTALLED.json`; and let
the start take the record only where it is read as the JSON object with its six keys. A value of T2/T3: a write that
fails part way leaves no `INSTALLED.json`, and a start of a tree with a record cut short is refused.

### 2. S4, S1, S2 — the install takes a directory, or a parent, that another user can write

S4: "the tree can be changed by anyone of the group, or by anyone: what every user runs is then theirs to change";
S1, S2: an install into what is not empty or into a link. The install looks at the modes **of the tree it makes**, and
at nothing above it or around it:

- **a directory another user made** is taken: an empty directory of mode 0755 made beforehand was accepted (exit 0);
  its owner is not looked at;
- **a parent writable by others without the sticky bit** lets another user rename the installed tree away and put
  another in its place after the install (it follows from the permission rules; shown under one user only), or win
  the race between the look and the clone that turns DIRECTORY into a link (shown: the clone and the environment were
  written into the link's target, and the install then failed at the modes step).


**Fix.** Make DIRECTORY with `mkdir` (refusing where it is there, so that the install owns what it fills), or, where it
is there and empty, refuse it unless the installer owns it; and refuse where DIRECTORY's parent, or an ancestor, is
writable by anyone but the installer without the sticky bit (read through the access list where there is one). Values
of T1: a directory owned by another; a parent writable by the group; the same with the sticky bit (taken).

### 3. S10 — "the installer's own paths stay in the shared tree": the clone's reflog holds them

S10's guard is the clone's `origin` (B2, step 1). The clone's reflog keeps the path of the installer's checkout:
`grep -rlF <the checkout's path>` over the tree finds it in `.git/logs/HEAD`, `.git/logs/refs/heads/main` and
`.git/logs/refs/remotes/origin/HEAD`, which the group can read. The harm is a disclosure only.

**Fix.** After the clone and the checkout of the commit, expire the clone's reflog (`git reflog expire --expire=now
--all`), or make the clone with reflogs off for it. A value of T2: no file of the tree holds the checkout's path.

## Advisory (no change asked)

- An `origin` URL that holds a user and a token is copied into the clone's `.git/config` and into `INSTALLED.json`, both
  readable by the group (shown with a made-up token): say so in the document, or drop the credentials.
- Step 4's two additions (the environment's bytecode, fontconfig's cache) discard the status of `compileall` and
  `fc-cache`: a failure is not seen, though S8 rests on them; and they are an extension of B2's step 4 as written.
- The step-5 walk (`os.walk` without `onerror`) passes over a directory its owner cannot list (a directory of mode 300
  holding a file of mode 600: the file neither set nor checked).
- If `.pixi/envs/default` is not there, step 3 passes and step 4 fails with an error that does not name its step.
- The start's `cd` follows an exported `CDPATH` (it then refuses, safely); unsetting it first would be plainer.
- `INSTALLED.json` is mode 644 under any umask (the directory keeps others out).
- After a failure on a directory the install did not make, the message still says it "can be removed"; a path such as
  `a/b/../new` is resolved as text, not through its links; a name ending in a newline installs and then cannot be
  started; a refusal's `git status` rewrites the checkout's index (`GIT_OPTIONAL_LOCKS=0` avoids it).
- Wording: "writes nothing into the installation" needs the instructions' own caveat (a start on another host may write
  fontconfig's cache); "calls no program by its name" — the script's first line, `env bash`, finds bash on the
  caller's `PATH`; "opens no network connection" is of the script, not of the program (inferred).
