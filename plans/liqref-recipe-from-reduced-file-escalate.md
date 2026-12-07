# Escalation: `liqref-recipe-from-reduced-file` (K4) at the cap: three attempts

**Campaign:** `liqref` · **Leaf:** `liqref-recipe-from-reduced-file` (K4) · written by the Analyst, 2026-12-07 ·
the work order: `plans/liqref-recipe-from-reduced-file-plan.md` (v3) · the last review: `todo.md` at `e313475`
on the feature branch.

The plan allows three attempts. The third was rejected at the review gate on one item. What happens next is
the maintainer's to decide; nothing more of K4 is dispatched until then.

## Where it stands

| Attempt | Built at | The gate | The review gate |
|---|---|---|---|
| v1 | `22cbf6c` | PASS; the new leg 45 identical | rejected: one item in the reader (a settings object nested past the parser's depth), seven values no test takes |
| v2 | `1e3743d` | PASS | rejected: two items in the reader (a very large position exhausts memory; a path the system cannot take), two rows of v2's table no test takes |
| v3 | `cf3aa11` | PASS: suite 371 passed and 1 skipped; `ground-truth`, `ground-truth-program` and `ground-truth-from-file` 45 identical each; `reference-leak` 0 findings | rejected: **one item** (below) |

At `cf3aa11` the review found every row of "Values added in v3" red but the one the plan lets count as not run,
v2's four items red, and v1's and v2's sampled red: 135 mutations of the Integrator's, 134 red. The reader
refuses, with the one error type and its cause, everything on the plan's closed list that is given to it as a
state: a static pipe, a socket, a device, links to them, positions of thirty digits in no time and little
memory, a header line one byte past its bound. The diff is the four declared files; the lock is K2's.

## The item that is open (`todo.md` at `e313475`, item 1)

**A named pipe put in the file's place between the reader's look and its open makes the reader wait for ever.**
The reader looks at the path with `os.stat`, refuses a pipe, a socket or a device, and then opens the path by
its name. If the file is replaced by a pipe between the two calls, `open` blocks until a writer appears. Shown
by the design review and again by the Integrator with a second process that swaps the file and a pipe in a
loop: the reader did not return within 30 seconds; without the racer, 2000 opens and 2000 refusals took a tenth
of a second.

Who can do it: anyone who can write into the directory that holds the file, at the moment it is opened. What it
does: the caller waits. No caller exists yet; the window's work item will be the first.

Beside it, not blocking on their own: two sentences of earlier commit bodies that the plan asked to be
corrected and that were not; the description's "reads at most the bound" where the code reads up to twice the
bound and one byte; a test value for "a time no date holds" that can run on no host as written; the
description's "every refusal" where the plan's list is closed.

## Best understanding of why three attempts were not enough

1. **The plan's own sentence, twice.** B9 said "every refusal is the one error type". The first two reviews
   each found one more input that left the reader as another error. v3 replaced the sentence by a closed list.
2. **The item that is open was put into the third text by the Analyst, and need not have been there.** The
   first two reviews carried "a named pipe given as the file blocks the open" as an advisory, with its fix:
   open without blocking, then look at what was opened. v3 took the advisory in at the last attempt, and wrote
   the behaviour ("refused promptly, neither read nor written to") without the mechanism the review had
   named. The build looked first and opened by name after; the review then found the gap between the two.
   Without that row v3 had no blocking item. For the work item beside it (K5), whose last text was written an
   hour later, the advisories were left out for this reason.
3. **A refusal that depends on a look is not a state, it is a moment.** The plan's values for B9 are states:
   "what the path names: a regular file; a directory; a named pipe; nothing". A value "what the path names
   changes between the look and the open" was not on the list, and no list of states has it.

## What I would have tried next

One function of the reader, and nothing else of it:

- **The behaviour:** what the reader refuses or reads is decided on what it has opened, not on the name it
  looked at before. A pipe, a socket or a device in the file's place is refused at whatever moment it is put
  there, and the reader does not wait.
- **The mechanism the review names:** keep the look; open the path without blocking; look at the open
  descriptor and refuse unless it is a regular file; then read through that descriptor.
- **The guard:** the race itself, with a second process and the test's own time limit. The test shows first
  that an open by name does wait under that racer on the host it runs on, and says so where it cannot show
  it; then that the reader returns every time, with the one error type or a right result.
- **The wording:** the two commit bodies; the description's bound; the test value for a time no date holds
  (a time the filesystem keeps and no date holds, skipped only where the filesystem is seen to round it);
  what "not text" covers.

Everything else of K4 holds at `cf3aa11` and would not be redone.
