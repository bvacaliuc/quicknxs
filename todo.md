# todo — `liqref-leak-leg-unreadable-content` (K21) v1 rejected at the review gate (Integrator, 2026-12-07)

**What this is:** a rejection (`review/liqref-leak-leg-unreadable-content`), not a plan revision (D-20). Gated commit:
`2e323a6` (`qa/liqref-leak-leg-unreadable-content`), attempt 1 of 3. The work order: the plan at
`triage/liqref-leak-leg-unreadable-content` (the narrowed text, `038fda7`). Every blocking item cites the clause it
fails; everything else is advisory. Every token in the reproductions is made up; nothing of the reference.

## What v1 got right (verified, not to be redone)

- **The gate: PASS**, rebuilt independently, alone in its clone: exit 0, 529 s; suite 345 passed (351.6 s); ground truth
  45 identical (27.1 s); reference leak 0 findings, 709 run tokens (148.7 s); the tree unchanged. The leak leg shown to
  fail: a scratch commit adding a run of the reference in a list → FAIL, two findings named by commit, place and class,
  no token in the text. The leg's token check: 0 unknown. CI on `2e323a6`: `test` success (`lint` the base's two lines,
  which K22 mends). The branch holds K1's passing tip `c4b04b3`; its change is in three of the four declared files.
- K1's fourth rejection, item 1, gives the opposite result: a tracked file changed in a directory without search
  permission makes the leg unable to run and names the path; a real deletion passes. Items 2 and 3: the mutations go red.
- Every value of B1 and B2 is pinned: 77 mutations (K1's that apply, and N1 to N7 for M46 and M47), all red; the test
  review broke each value alone in copies, every one red. The superuser's case is said and counted as not run.

## Blocking (each against a clause of the plan)

### 1. B1 ("the refusal's text shows neither") and B3 — refusals raised outside `scan`'s redaction print a token, and refuse where K1 found

The new `GIT_NOTICE` check in `_git` raises `Unattributable` for every git call. Two of them run outside the `try` in
`scan` that leaves tokens out: `_unaddable`'s listing of ignored paths and `_base_holds`' `git grep` on the base tree.
Their refusal carries git's own text, path included, with every token in it. And in both cases git was not refused any
added content: K1's tip found what was there, and this branch refuses instead. `scan`'s description ("Raises
Unattributable, naming the path with every token left out") does not hold.

```
# scratch repo: the base tracks build/IPTS-12345/f; the branch ignores build/, untracks f, and commits notes.txt
# holding "see REF_L_98765.nxs.h5"; then chmod 600 build/IPTS-12345
at 2e323a6: Unattributable: build/IPTS-12345/.gitattributes: git could not reach it: warning: unable to access
            'build/IPTS-12345/.gitattributes': Permission denied
at c4b04b3: [Finding('commit e3d1d90ababf notes.txt:1', 'run (raw file name)')]
```

The security review shows the same through `_unaddable` with a run in a committed directory's name (an ignored `build/`,
a file forced into `build/REF_L_771234_x/`, `chmod 311` on that directory): `cannot run: … (build/REF_L_771234_x/: git
could not reach it: warning: could not open directory 'build/REF_L_771234_x/': Permission denied)`, where K1's tip gave
a finding with the token left out.

**Fix (behaviour).** Every refusal that leaves `scan` (or the leg) names its path and its reason with every token left
out, the text cut only after that. A notice of git's makes the leg unable to run only where it concerns what the branch
adds; a notice met while reading the base (`_base_holds`) or listing ignored paths is not "added content that cannot be
read". **The guard** varies where the notice arises (the untracked listing, the working tree's diff, the base's `git
grep`, the ignored listing) and where the token sits (a file's name, a directory's name, git's quoted text), and asserts
on the leg's own text (`run_leg`).

### 2. B1 ("where git itself says that it could not open a directory, the leg cannot run") — in another language the notice is not seen and the leg passes

`GIT_NOTICE` matches git's English text. This node has git's translations; under a seat's non-English locale git says
it in that language and the leg passes over content it could not list (section 5, row 3).

```
# scratch repo; untracked u/g.txt holding "REF_L_771234"; chmod 311 u
(default locale)    -> Unattributable: u/: git could not reach it: warning: could not open directory 'u/': ...
LANGUAGE=de         -> []
LC_ALL=fr_FR.UTF-8  -> []
```

**Fix (behaviour).** What the leg concludes from git does not depend on the seat's language: git is run with a fixed
locale (`LC_ALL=C`, `LANGUAGE` unset), or a directory that cannot be listed is found without git's text (the walk's
own refusal). **The guard** (T40) runs its "could not open a directory" value under a non-English locale too, where
that locale exists, and says so where it does not.

## Advisory (not required; for `todo-k1-gate-known-limits.md`)

- git's notice is cut to 300 characters before tokens are left out, so a token crossing the cut keeps a prefix (seen:
  four digits of a six-digit run; the path field itself clean).
- `_deleted`: after `git rm --cached` of a file still on disk, the leg refuses ("it is there") although the file is read
  as untracked: a false stop. Two branches are not pinned (a file that became a directory; `NotADirectoryError`).
- `GIT_NOTICE` catches more than "could not open a directory" ("unable to access", any "permission denied", e.g. a
  symlinked `.gitignore` loop or an unreadable git configuration directory, which names a home path); the document and
  descriptions do not say so. On a non-zero exit `_git` raises `RuntimeError`, not `Unattributable`.
- The document: "a path git reports as deleted is looked at" holds for the working tree only; one added line is much
  longer than its paragraph's.
