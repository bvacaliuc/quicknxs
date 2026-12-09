# Escalation: `liqref-export` (K6) at the cap: three attempts

**Campaign:** `liqref` · **Leaf:** `liqref-export` (K6) · written by the Analyst, 2026-12-09 · the work order:
`plans/liqref-export-plan.md` (v3) · the last review: `todo.md` at `abc6726` on the feature branch.

The plan allows three attempts. The third was rejected at the review gate on two items. What happens next is
the maintainer's to decide; nothing more of K6 is dispatched until then.

## Where it stands

| Attempt | Built at | The gate | The review gate |
|---|---|---|---|
| v1 | `02662ec` | PASS; step 0 held; the new leg on the 45 rows: 30 identical, 15 equal to nine digits | rejected: four small items. One in the code (a direct beam's time that is a whole number too large for a float raises the interpreter's error out of the reader and out of the save); three wrong builds of the plan's own table that stay green in a plain form |
| v2 | `86074a4` | PASS | rejected: two items of one line each. The sentence for a refused time raises for a whole number of more than 4300 digits; one more step of the writer leaves a wrong build green |
| v3 | `ad09291` | PASS: suite 432 passed; the four ground-truth legs 45 identical each; the saved leg 30 identical, 15 equal to nine digits; the leak leg 0 findings | rejected: **two items, both of the rule v3 added** (below) |

At `ad09291` the review found, as at the two attempts before: each saved file is the library's byte for byte
but for five settings and one line; nothing is written outside the directory given, under an audit of each
write, link, rename and removal; the reader of the line lets nothing out; a time is given back bit for bit; each
of the leg's three comparisons compares. v2's two items are mended. 27 wrong builds of v3 are red, each named
value among them.

## The two items that are open (`todo.md` at `abc6726`)

v3 added one rule at the boundary of `save` and `put_files`: the package's own error is the only exception
that leaves them, and where another exception came in the writing or the placing, what was put is named and a
made-up file that stays is named.

1. **The naming holds for an error of the system and not for another exception.** With three files to put and
   a `MemoryError` at the second link, the error that leaves is the package's own, as promised, and its
   sentence does not say that the first file is under its name. With an exception that is not the system's at
   the removal of a made-up name, a save that put each file is reported as failed, and the leftovers are not
   named. Of the system's own calls a `MemoryError` alone reaches this in practice; the rest needs a hook.
2. **The boundary reads the name of the exception's type; a type whose name cannot be read makes the boundary
   itself raise.** Contrived: no code raises such an exception. It is the boundary's own promise.

The fix the review names: a few lines in `put_files` (name what was put and what was not for an exception of
whatever type; take an exception of whatever type from a removal as a refusal) and one in the boundary (read
the type's name with a word to fall back on), with three values in the tests.

## How the two items came to be in K6

The second review asked for two changes of one line each. The third text, the last before the cap, did not
stop at them: it saw that the first review's item and the second review's two were of one kind, an exception
that is not the package's own leaving the save, and added a general rule to close the kind. A general rule
promises something for each case it covers, and the third review tried the cases the text had not listed.
Without the general rule's second sentence the third attempt had no blocking item.

## What does not depend on the decision

The saving itself, as the three reviews found it. The leg `ground-truth-saved` and its numbers. The work
items that build on K6 use `save`, `put_files`, the adapter's kept files and the reader's line as they are at
`ad09291`.
