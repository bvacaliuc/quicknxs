# Escalation: `liqref-direct-beam-file` (K5) at the cap: three attempts

**Campaign:** `liqref` · **Leaf:** `liqref-direct-beam-file` (K5) · written by the Analyst, 2026-12-07 ·
the work order: `plans/liqref-direct-beam-file-plan.md` (v3) · the last review: `todo.md` at `d46e78b` on the
feature branch.

The plan allows three attempts. The third was rejected at the review gate on three narrow items. What happens
next is the maintainer's to decide; nothing more of K5 is dispatched until then.

## Where it stands

| Attempt | Built at | The gate | The review gate |
|---|---|---|---|
| v1 | `e05560e` | PASS; the new leg 45 identical | rejected: four behaviours of the module (the hash compared after the file is parsed; five inputs that leave as other errors than the one type; a record's name looked for outside its directory; the rule's two bounds wrong for values written to two decimals), eight values no test takes |
| v2 | `aca5f26` | PASS | rejected: three items (a changed copy, used on the caller's word, went on without its direct pixel; the file's own pixel not checked for being finite; a file's name in the leg's text), four values whose wrong build passes |
| v3 | `b2203bf` | PASS: suite 374 passed; `ground-truth`, `ground-truth-program` and `ground-truth-staged-beams` 45 identical each; `reference-leak` 0 findings | rejected: **three items** (below); the module holds |

At `b2203bf` the review found the module exact. The rule for two pixels is right on each of the three grids
tried, over a million pairs. A file whose pixel or angle is not a finite number is treated as lacking it on
all four paths. Each direct-beam file is read bit for bit as the library reads it, and the staged bytes are
the bytes read. The case of a missing pixel or angle holds in all 36 combinations of a record and the caller's
word. Of the Integrator's 137 mutations 136 are red, and the one left changes nothing. The diff is the four
declared files; the lock is K2's.

## The three items that are open (`todo.md` at `d46e78b`)

1. **The gate's leg turns a host's fault into a verdict against the work.** v3 made the leg catch the error of
   a row whose direct beam cannot be read, so that no file's name reaches the leg's text. The catch takes
   every such error, also one that carries an error number of the host (an input/output error, a stale
   handle, a lost connection). K1's rows machinery, which decides whose fault an error is, never sees it: the
   gate ends with a verdict against the work, where v2 ended with a host error and no verdict. Shown by the
   design review on a made-up row; confirmed in the code by the Integrator. It is in the gate's leg, not in
   the module the program uses.
2. **One wrong build of a test stays green: the two times swapped.** T5 checks that each time appears in the
   text of an answer, not which label it follows. Fifteen wrong builds of that row are red; this one is not.
   Open since v1's review.
3. **Two cases of T5 are not built** that acceptance 10 asks for: a missing pixel in a copy whose recorded
   hash matches the file, and "gone" with the caller's word to use a changed copy.

Beside them, not blocking: a link to a device given as the copy is read without limit (the module looks at no
file's kind before it reads; this plan left that out by name for a named pipe, and it is wider than the name
it was given); files with line ends that the library reads and v3 refuses; three more test values.

## Best understanding of why three attempts were not enough

1. **Each amendment's new clause was written by itself, and twice the build that met it broke a clause that
   stood beside it.** v2 asked that the hash be compared first, and did not say what that does to the look
   for a missing direct pixel behind it: v2's build let a changed copy through without one. v3 asked that the
   leg print nothing of an error's text, and wrote "the leg's failure says that a direct beam could not be
   read" for a row whose direct beam raises. The row of the failure-mode matrix that gives a host's fault to
   the machinery stood unchanged in the same plan. The build met the new sentence and broke the old one. The
   values the plan listed for the leg were two errors of the system that are not the host's; an error that
   is the host's was not among them.
2. **A sentence where a table belonged.** Acceptance 10 asks for T5's cases "for a record with a hash and for
   one without, with and without the caller's word". That is a grid, and the plan did not write it out. Two
   of its cells were not built.
3. **A test that looks for a value and not for where it stands.** The plan named the wrong build ("the file's
   time shown as the recorded one") and left the form of the assertion open. The form that was built finds
   each value somewhere in the text.

The module was not the difficulty at the third attempt: it changed by 35 lines and it holds. What is open is
in the leg and in one test.

## What I would have tried next

Nothing of the module. Two files:

- **The leg's row reduction (`gate/beam_truth.py`):** when the chain of a row's error carries one of the
  machinery's host error numbers, the error goes on to the machinery, under a message that names no file;
  any other error of a row is the failed row it is today. Both halves in one row of the plan, with a value
  on each side: an error the host's list holds (an input/output error put into the read of a made-up row's
  copy: the leg's result is a host error) and the two v3 has (a failed row, and no name).
- **T5 (`tests/liqref_direct_beam_test.py`):** the grid written out as a table in the plan and run cell by
  cell: each case; with a recorded hash that matches, one that differs, and none; with the caller's word and
  without; each cell with its answer. The two cells the review names are in it. Each label is asserted with
  its value, in both answers: the two times, and the two hashes in the same way.

Everything else of K5 holds at `b2203bf` and would not be redone. The limits this plan left out stay left
out; their list is kept in the ledger.
