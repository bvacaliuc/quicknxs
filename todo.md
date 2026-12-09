# todo — `liqref-readers-open-safely` (K25) v1 rejected at the review gate (Integrator, 2026-12-09)

**What this is:** a rejection (`review/liqref-readers-open-safely`), not a plan revision. Gated commit: `034c76f`
(`qa/liqref-readers-open-safely`), attempt 1 of 3. The work order: the plan at `triage/liqref-readers-open-safely`.
Every blocking item cites the clause it fails; everything else is advisory. Every token below is made up; nothing of
the reference.

**One thing blocks, in the tests, and it is the work item's own point:** nothing but acceptance 4's one-time `git grep`
keeps the two readers on the one place. A reader given its own exact copy of the opener passes every test. The
opener itself, and both readers' behaviour on it, hold.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone, under the facility's release 3.1.3: exit 0, 764 s;
  suite 411 passed (376.1 s); ground-truth, -program, -from-file and -staged-beams 45 identical each; reference-leak 0
  findings (231.7 s); the tree unchanged. Token check: 0 unknown. CI on `034c76f`: `lint` and `test` success.
- **Security review: PASS.** 12 kinds of thing at the path (a pipe, one with a writer, a link to one, `/dev/zero`,
  `/dev/null`, `/dev/tty`, `/dev/urandom`, a socket, a directory, a link to one, a dangling link, nothing) × at the look
  and after it × 6 ways in (`read_regular`, `open_regular`, `open_reduced_file`, `read_direct_beam`, `tell` by path and
  by name): 0 waits, 0 escapes, 0 descriptors leaked. A racer swapping a pipe and a file against all six ways in:
  about 6.2 million calls, 0 escapes, the longest 0.18 s, descriptors constant; no handle ever built on a pipe, device or
  socket. A 100 GiB sparse file refused before any read; a file of exactly the bound read, one byte more refused.
  Refusals print what was asked for, the bound, the size and the error's type — no path, no content. The scan of what
  the branch adds: 0 in every class.
- **Design review: PASS.** The scope exact (in each reader only the opening and the bounds changed); the opener is K4's
  fourth attempt's way lifted out, one context manager with the whole read built on it; 36 calls of both readers on
  valid files give byte-identical results to `79fbea2`'s, refusals too.
- **Test review:** every value named in B1–B4, B6 and B7 red (66 mutations, each in a fresh copy); D-5 holds (the three
  moved K5 tests assert byte for byte what they asserted; K4's test file adds 47 lines and removes none); the race and
  pipe tests passed 10 of 10 each, every limit at least 10× the time alone; the facility never reached.
- Mutations: the Integrator's 10 aimed at the opener and the readers on it (opened with blocking; what was opened
  not looked at; the descriptor left open; the look before the open dropped; the cause dropped; each bound dropped;
  each reader opening by name again; K4's bound before the read dropped): all red, each across the three test
  files the work item touches.

## Blocking (against a clause of the plan)

### 1. Section 7, M7 and M8 — "the reader opening by itself again" stays green when the reader opens by itself the safe way

M7 (B6, T7 or a test of K4's) and M8 (B7, T8 or a test of K5's) name the mutation "the reader opening by itself
again" / "`_bytes_of` opening by itself again", red. The test review built it in its plainest form: each reader given
its **own copy** of the opener (the look, the open without blocking, the look at the descriptor, the close), the bounds
kept, and called instead of `files.py`:

```
reduced_file.py with its own copy of open_regular, _header calling it:  K4's tests + T7 -> 22 passed, 1 deselected
direct_beam.py with its own read_regular/open_regular, _bytes_of on them: tests/liqref_direct_beam_test.py -> 24 passed
```

(Opening by name with Python's `open`, or `os.open` without the look, does go red — the Integrator's own battery and
the review agree; the commit's "→ 3 failed" for M7 and M8 holds for that form.) The consequence: what keeps the two
readers on the one place — the work item's purpose — is only acceptance 4's `git grep`, run once at review; a copy put
back inline later, or a third reader written with its own, would not get the next fix to `files.py`, and no test would
say so.

**Fix (tests only).** In each reader's test file, put a recording function in place of `files.open_regular` /
`files.read_regular` (both are looked up on the module when called) and assert that the reader calls it — `_header`
once with the path and "the file"; `_bytes_of` through each of K5's three ways in, with the path, "the direct-beam
file" and `FILE_BOUND`.

## Also asked (not blocks on their own; the module's own items while it is open)

- **The whole bound is asked for at once:** `read_regular` asks the handle for `bound + 1` bytes in one read, and the
  buffered reader allocates the whole request first: a 10-byte file reached a 67,113,642-byte peak, so every direct
  beam read costs 64 MiB for a moment, and under a tight memory limit a small file raises `MemoryError` rather than K2's
  error. Read in chunks (say 1 MiB at most), keeping the running count.
- **The close:** `finally: os.close(descriptor)` is outside the `except OSError`; with an input/output error put into
  the close, `_bytes_of` and `read_direct_beam` now raise a bare `OSError` where at `79fbea2` they raised K2's error with
  it as the cause (K4's v4 reader had the same gap). One outer `except OSError` around the close mends it.
- **Without blocking, on a regular file:** `O_NONBLOCK` has no effect on a regular file for most filesystems, so a read
  on a stalled mount still waits (B5's sentence says "would block" is given — inferred); where a filesystem does honour
  it, the buffered handle gives `None` or `b""`, which both loops take for the end of the file (a short read with no
  error). Either set the descriptor back to blocking once `fstat` says regular, or refuse when a read gives `None`; and
  say which in B5.

## Advisory (no change asked)

- **A regular file under another holder's write lease:** K5's `_bytes_of` used to wait for the lease to be broken (45 s
  here) and then read; it now refuses at once (`BlockingIOError` as the cause). K4's reader already did. Neither the plan
  nor `files.py` says so; name it in B5 and the request's limits.
- A device or a pipe put at the path after the look is opened (then refused unread); opening some devices has effects.
  Opening with `O_PATH`, looking, and reopening through `/proc/self/fd/N` never opens one.
- `open_regular` reports any `OSError` raised in the caller's block as "could not be read" — a trap for a third reader.
- Tests: the look's `S_ISBLK` dropped passes; the running count's `>` as `>=` passes; 64 MiB is not pinned; T7's first
  value does not assert its counters are non-empty; in T3 a drained pipe raises `BlockingIOError` instead of failing
  the assertion; T2, T3, T6 and T8 bind Unix sockets under `tmp_path`, which fails where that path is long (bind by a
  relative name after changing into the directory).
- Wording: "at most bound and one byte are asked for" holds of the handle, not of the system (one buffer fill, 4096
  bytes, on a file that grew); `_header`'s "what is put there after the look is opened … and not read" — a socket is
  never opened, and a regular file put there is read.
