# todo — `liqref-direct-beam-from-runs` (K14) v2 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-direct-beam-from-runs`), not a plan revision. Gated commit: `3ab5de9`
(`qa/liqref-direct-beam-from-runs`), **attempt 2 of 3: the next attempt is the last before the cap.** The work order:
the plan at `triage/liqref-direct-beam-from-runs-v2`. Every blocking item cites the clause it fails; everything else
is advisory. Every token below is made up; nothing of the reference.

**Three things block, each small:** the clean-up of the made-up name in `save_direct_beam` lets the system's error
out as it is (the code), and two of v2's own values leave their named wrong build green in a plain form (the tests).
Both of v1's items are mended, and shown mended.

## What v2 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 716 s;
  suite 397 passed (391.0 s); ground-truth, -program and -staged-beams 45 identical each; **direct-beam-from-runs 2
  makings, 2 identical** (2.6 s); reference-leak 0 findings (206.8 s); the tree unchanged. Token check 0. CI on
  `3ab5de9`: `lint` and `test` success; CI's `ruff check quicknxs/` clean.
- **v1's two items, mended:**
  - D-9, the cadmium copy: an error of the system at its open, write or close (stood in: EROFS, ENOSPC, EIO; real:
    EACCES with the scratch directory made read-only, EFBIG under a limit on a file's size with the signal ignored)
    is K2's error with the cause kept, and the scratch directory is removed.
  - B9/D-5, the save: a real limit on a file's size below the content's size gives K2's error (EFBIG its cause); no
    file of the name, nothing else in the directory; the second try without the limit writes the whole file, equal
    byte for byte. At `948a92d` the same run left a cut-off file under the name and refused the second try.
- **The save's other ways:** the beam's own name and a given one each checked by K5's rule (5 bad names refused,
  nothing written); a file, a directory, a link that points at nothing or a link to a file, there before or appearing
  inside the link, each refused with the other party's bytes kept; errors at the open, the write, the close and the
  link (EPERM, EXDEV, EIO, ENOSPC, EMLINK) each K2's error, nothing left, a second try whole; the saved file's mode is
  the mode `open` gives under umasks 022, 077 and 002; the process killed before the link leaves the made-up file, the
  name absent, and a retry succeeds (the plan's "inferred, not shown" — now shown).
- **The numbers:** nothing on the way from the runs to the made bytes changed; with a stand-in maker the saved bytes
  are the made bytes, identical between `948a92d` and `3ab5de9`, and read back by K5's reader with the same direct
  pixel, angle and source runs. Scope: the three files of acceptance 11; `outcome_of`'s sentence (acceptance 12) says
  what `run` did.
- Mutations: the Integrator's 16 on v2's lines and values: 13 red (v1's copy and v1's save rebuilt exactly; the error
  handled at the open only; the made-up name not removed; a rename onto the name; a refused link then written
  straight; the file given to its owner alone; the beam's own name not checked; the last angle against the first;
  the runs sorted in the text; `flip_atten` not passed on; the lock let go around the settings call; the cadmium file
  read again with Python's `open`). Three informational survivors, none a value of the plan: the look before the
  link dropped (the link refuses anyway), the made-up file opened without `x`, and `created` set before its open.
- Test review: every other named value red — T8 (v1's copy rebuilt exactly; handling at the open only; the close
  not handled; the cause dropped; its child test alone, with the real limit and `EFBIG`), T10 (v1's save through
  `stage`, `os.rename`, `os.replace`, a refused link then written straight, mode 0600, the beam's own name
  unchecked, the made-up file left on failure and on success, a short write unchecked), T3 (both), T4's
  `flip_atten`; the child-process tests 10 of 10, bounds 100–120 s against at most 1.2 s, nothing left behind,
  nothing written outside the test's directory; v1's 13 tests unchanged (0 lines removed).

## Blocking (against a clause of the plan)

### 1. D-9 ("one error type, K2's, with the library's or the system's error as its cause") — the clean-up of the made-up name lets the system's error out as it is

`save_direct_beam`'s `finally` removes the made-up name under `contextlib.suppress(FileNotFoundError)`; any other error
of the system from that `os.unlink` leaves the function as itself. Two consequences, each shown (an input/output error
put into the unlink of the made-up name only; a made-up beam `DB_7.txt`):

```
the link made, the unlink failing:     builtins.OSError errno 5 | context: None
   left: ['.quicknxs-saving-<hex>', 'DB_7.txt']
the link refused, the unlink failing:  builtins.OSError errno 5 | context: LiqrefError
   left: ['.quicknxs-saving-<hex>']
```

- **A save that has finished is reported as an error of another type:** the whole file is under the name, the caller
  gets the system's error (not K2's), the made-up file stays, and a second try is refused ("already in the
  directory").
- **K2's error is replaced:** where the link was refused, the caller gets the unlink's error, and K2's error survives
  only as its context.

The design review showed the first with a real error of the system: a directory made read-only just after the link
(the timing staged from inside a stand-in `os.link`): `PermissionError 13 | left: ['.quicknxs-saving-<hex>',
'DB_7.txt']`. On a mount where `unlink` can fail (a network filesystem's input/output error or stale handle), it needs
no staging.

**Fix.** Catch `OSError` in the clean-up. If K2's error is already being raised, keep it (the clean-up's error can be
noted in its text or dropped). After a link that was made, the save has succeeded: return the path. Or, if a leftover
must be said, raise K2's error that names the made-up file that stays, and say which in the description. Guard: a
value of T10 for each of the two cases above (the unlink of the made-up name failing after a made link, and after a
refused link).

### 2. "Values added in v2", B4 / T4 — "the lock let go between the reading and the making" stays green when the lock is let go after the settings call

The value: "after the last run's logs are read and before the maker is called, K2's lock is held". T4 looks at the
lock from inside the stand-in for the settings call only, so only a gap that spans that call goes red. The plain
wrong build — two holds, one for the reading and one for the making — stays green:

```
the lock let go and taken again right after the logs (before the angle check):  16 passed
the lock let go around the angle check, taken again before the cadmium step:      16 passed
the lock let go and taken again right before create_db:                            16 passed
```

(The test review's; a gap spanning the settings call goes red, as the Integrator's own build did.) A reduction can
then run between a making's reading and its making, which B4's one hold forbids.

**Fix (tests only).** For one making, put a recording stand-in in the place of `adapter._LOCK`, and assert one
acquire and one release that enclose every reading of a run's logs, every call of the settings and the maker's
construction and call (record each in order). No threads; deterministic.

### 3. "Values added in v2", B5 / T5 — "the cadmium file read a second time for its hash" stays green when the second read is not through Python's `open`

The value: "the cadmium file is opened once: the opens of its path are counted". T5 counts by replacing
`builtins.open`; `io.open` and `pathlib` keep the original:

```
a second read for the hash through pathlib.Path(path).read_bytes():  16 passed
a second read through io.open:                                         16 passed
a second read through Python's open:                                   red (assert 2 == 1)
```

The recorded hash can then be of other bytes than the ones copied for the maker.

**Fix (tests only).** Count the opens of the path with `sys.addaudithook` on the `open` event (it sees `io`, `os`
and `pathlib`), during one making; the hook stays installed, so gate it on a flag the test sets and clears.

## Also asked (not a block; on the same lines)

- **A link that was made, reported as refused.** Where the directory is on NFS, `link(2)` can report an error (EEXIST
  on a request sent again) although the link was made (link(2), NOTES). Simulated (the link made, then EEXIST, EIO or
  ETIMEDOUT reported): the save says "a file named … is already in the directory", the whole file is under the name,
  and a second try is refused. Before reporting an error of the link, compare the name's `(st_dev, st_ino)` with the
  made-up file's: if they are one file, the save has succeeded. (Inferred for real NFS; not shown there.)
- **Wording:** the docstring says the made-up name is "removed whichever way the save ends"; the module's description
  (B9) rightly says a process ended during a save can leave it. Make the docstring say the same.

## Advisory (no change asked)

- Tests: T10's mode check cannot tell 0600 apart under a umask of 077 (set the umask inside the test); T8's
  child inherits `HOME` and `XDG_CACHE_HOME` (point both at the test's directory); the made-up file placed in the
  system's temporary directory passes the tests, which use one filesystem (on another, every save would be refused
  with EXDEV — inferred).

- No `fsync` before the link: after a crash of the host (not of the process), some filesystems can leave a short file
  under the name. Not a clause of the plan.
