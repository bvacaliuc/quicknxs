# todo — `liqref-recipe-from-reduced-file` (K4) v2 rejected at the review gate (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-recipe-from-reduced-file`), not a plan revision. Gated commit: `1e3743d`
(`qa/liqref-recipe-from-reduced-file`), **attempt 2 of 3: the next is the last before the cap.** The work order: the
plan at `triage/liqref-recipe-from-reduced-file-v2`. Every blocking item cites the clause it fails; everything else is
advisory. Every token below is made up; nothing of the reference.

**Two items are in the reader (both found by v2's design review in code v1 already had); two are rows of "Values
added in v2" whose build stays green.** Everything v1's review asked is done and red.

## What v2 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 697 s; suite 367 passed (343.6 s);
  ground-truth 45 identical (136.9 s, under the host's load); ground-truth-program 45 identical (21.5 s);
  **ground-truth-from-file 45 identical (18.7 s)**; reference-leak 0 findings (173.4 s); the tree unchanged. **G1**
  holds (45 identical in each). The leg's comparison is v1's but for the new copy check, so v1's G2 and G3 stand.
- **All eight of v1's items are red** (the test review: 78 mutants, each in a fresh copy), and of the rows of "Values
  added in v2" every build is red but the two below: the nested object; `\Z`; other-script digits in the name and in
  the run; the suffix's `.`, `+`, `(`; the runs sorted; position 0, counting from the minimum, the first gap; the
  header's directories in the recipe and each directory's note; opening a direct-beam file by `open`, `os.open`,
  `io.open`, `pathlib`, `numpy.loadtxt`, `numpy.fromfile`; the clock and `st_ctime`; a tenth or renamed kind; the
  completion's sentence; the save and binary folders listed; `1` and `1.0`, `true` and `1`; the copies not checked,
  checked by existence or by hash only, checked after opening (T13, which reaches nothing on the facility).
- The reader's other error paths hold (design review): invalid UTF-8, JSON `NaN`/`Infinity`, a 5000-digit integer,
  every non-string `experiment_id`, a directory as the file: `LiqrefError` or a right result. Importing it leaves home
  and the working directory empty. The leg's copy check uses K1's `truth._sha1` and its "cannot" names no file,
  value, run or experiment.
- The diff is the four declared files; it holds K2's `76c8af1`; the lock is K2's. Token check: 0 unknown. CI on
  `1e3743d`: `test` success, `codecov/project` and `codecov/patch` success (`lint`: the base's two lines, which K22
  mends). Mutations: the Integrator's 124 (K2's
  rows, v1's S-rows, and rows for what v2 adds): all red. `pixi run ruff check quicknxs/` (CI's lint): the base's two
  lines only.

## Blocking — the reader (each against a clause of the plan)

### 1. B3 (a gap refused, "the positions named") and B9 (every refusal is K2's `LiqrefError`) — a per-angle file with a large position exhausts memory before any refusal

`missing = [position for position in range(1, last + 1) if position not in found]` (`reduced_file.py:133`) builds an
entry for every missing position up to the largest one found. One empty file with a name of about 30 characters beside
the opened file is enough. Reproduced by the Integrator (made-up files, the process capped at 2 GB):

```
REFL_7_combined.dat with REFL_7_3_101.dat beside it          -> LiqrefError (98 chars) in 0.0 s
REFL_7_combined.dat with REFL_7_100000000_101.dat beside it  -> MemoryError (not LiqrefError) in 1.9 s
```

Uncapped, it grows until the host refuses memory; on a shared analysis node that is everyone's memory. The refusal's
sentence would in any case name every missing position.

**Fix.** Refuse without enumerating: a position larger than the number of per-angle files found cannot form 1 to n
with each once, so it is refused at once, naming that position (and at most a bounded number of the missing ones).
**The guard:** a value of T4 — a per-angle file of position `10**8` (and one of `10**30`): refused as `LiqrefError`,
promptly, under a memory limit the test sets for its child process.

### 2. B9 — a path holding a NUL byte or a lone surrogate escapes as another type

`_header` catches `OSError` only (`:96`). `open_reduced_file(".../REFL_7_combined\x00.dat", …)` raises `ValueError:
embedded null byte`; a name holding `\ud800` raises `UnicodeEncodeError`. Only a caller can pass such a path (no
listing yields one), but B9 says every refusal.

**Fix.** Catch `ValueError` (which `UnicodeEncodeError` is) with `OSError` there, as a refusal with its cause. **The
guard:** T9 with both paths.

## Blocking — rows of "Values added in v2" whose build stays green

### 3. B2/B3 "the digits of the name … a name whose sequence, **position** or run is written in the digits of another script is not such a name" (T3, T4)

No test takes the position. With `\d` for the position's group alone (`REFL_%s_(\d+)_([0-9]+)%s`), all 13 tests pass;
yet the outcomes differ: with a per-angle file at position `٤` beside three others, the mutant returns four runs
(`[86461, 86462, 86463, 86464]`), the right build three. **Fix:** put that file in T4's case of another script.

### 4. B4 "a header with each of the four directory settings naming another made-up directory: the recipe's two directories are the caller's" — the header's direct-beam directory used for B6's lookup is not seen (T5)

`_beams(config, config.get("_DBpath_override") or direct_beam_directory, notes)` passes all 13 tests. With the header
naming an empty directory and the caller's holding both files, the mutant notes "a direct-beam file missing" twice
where the right build notes "found" twice; the recipe's directories are the caller's either way, which is all T5
asserts. **Fix:** in T5's four-directories case, put the files in the caller's directory and assert both names are
"found".

## Corrections for the next commit's text (wording; not blocks)

- `08fa066`'s body says the name in another script's digits was refused "on arrival". At that commit the reader said
  `the file could not be read (FileNotFoundError)`, which names no name, and T3 stopped earlier at the nested case.
- `1e3743d`'s body says the code v1's mutations change "is unchanged but for the directories' note". Both name patterns
  and the new `except` changed too (`git diff 22cbf6c..1e3743d -- quicknxs/liqref/reduced_file.py`); v1's M3 was not
  re-run there and is inferred.

## Advisory (no change asked)

- Runs taken in the directory listing's order pass: the per-angle files are written in position order. Write them in
  another order.
- T8: `st_atime` for `st_mtime` passes, because `os.utime` sets both to one time; set them apart.
- `$` for `\Z` passes (a name ending in a newline).
- T13 has no positive case and uses one copy: "always cannot" and "the first copy only" pass (G1 catches the first).
- A path given as bytes raises `TypeError` (`os.fspath` lets bytes through, the text pattern refuses them); a
  modification time after the year 9999 makes `fromtimestamp` raise (not reachable on this filesystem).
- The copy check now lives in three legs' files; move it into `truth` when `truth.py` is in scope.
- Run six at once, T7's child and T11 each met the 60 s limit once (each passed alone); T7's own subprocess limit is
  100 s.
- Carried from v1: a FIFO named as the file blocks `open`; a blank first data line makes the scan for data unbounded.
