# Escalation: `liqref-engine-environment` (K1) after the one extension of the cap: four attempts

This file supersedes the escalation at three attempts; the prior file is preserved in
`git log -- plans/liqref-engine-environment-escalate.md`.

**Campaign:** `liqref` · **Leaf:** `liqref-engine-environment` · **Tag:** `review/liqref-engine-environment-escalate` ·
**For:** the maintainer. The cap of three and its one extension are used. No fifth attempt is dispatched.

## Where it stands

Four attempts. The gate passed each time, rebuilt independently by the review gate's seat. The review gate
rejected each time, against clauses of the plan (`plans/liqref-engine-environment-plan.md`).

| Attempt | Gated commit | The gate | Rejection (`todo.md` at) | Blocking items |
|---|---|---|---|---|
| 1 | `13f9f22` | PASS: suite 327, ground truth 45 of 45 identical, no leak | `60a4a9a` | 7: the host's faults 1, the leak leg 3, sentences 2, pins 1 |
| 2 | `5500178` | PASS: suite 340, 45 of 45 identical, no leak | `065e979` | 5: the host's faults 2, the leak leg 1, pins 1, sentences 1 |
| 3 | `37af210` | PASS: suite 342, 45 of 45 identical, no leak | `47109a3` | 3: the host's faults 1 (a pin), the leak leg 2 |
| 4, the extension | `3a14159` | PASS: suite 344, 45 of 45 identical, no leak | `79e556a` | 3: the leak leg 1, pins 2 |

What has held through all four rounds, by the review gate's own account at `79e556a`: the environment and its
lock; the copy of the library, equal to upstream; the ground-truth comparison, 45 identical each time; the suite;
the two MAGREF records with no difference; the repository's CI; no leak, by independent scans of every commit.
At the fourth round all 70 of the review gate's mutations were red, and the leak leg knows every token the
reference records.

## The three items that are open (`todo.md` at `79e556a`)

1. A tracked file changed in the working tree is passed over when its directory cannot be searched: git
   reports it as deleted. The same file made unreadable by its own mode is refused, as the plan asks. No leak
   follows: git refuses to commit such a file.
2. A test does not take one value the plan names: a symbolic link to a file, whose target path holds a token.
   The behaviour is right.
3. A test does not pin one recipe field the document lists: the nine-digit hashes. The behaviour is right.

## Best understanding of why four attempts were not enough

- The work item joined two kinds of work. One kind is decided by numbers: the environment, the copy, the
  comparison with the reference. It passed every check from the first attempt on. The other kind is two guards
  whose inputs have no end: what a seat's git and files can look like, and how a host can fail. The review
  found new cases there each time: seven, five, three, three.
- The plan's own faults: until the third attempt its clauses on the guards claimed more than a test can show;
  at the second, a work order was changed after its pickup. At the fourth the plan's lists were finite and
  still left a dimension open: a kind it named (a tracked file that cannot be read) through a mechanism it did
  not name (the file's directory).
- The review gate holds each attempt to what that attempt asks, and each set of asks has had about three
  shortfalls of this size. The items are small now; their number is not going to zero by one more narrow
  attempt with any certainty.
- Nothing found in four rounds touches the numbers, the environment or the copy.

## What I would have tried next

In this order. Each is the maintainer's to grant; none is taken.

1. **Split.** This work item passes as built at `3a14159`: the three items are taken out of its scope by the
   maintainer and become one small work item on the leak leg, seeded at `3a14159`, with its own attempts and a
   declared scope of exactly those three. The work items that build on this one go on at once. Nothing they
   build on is among the three items.
2. **A fifth attempt** of the three items alone, the review held to them and to regressions in the code they
   touch. The review gate's seat recommends this: it keeps the bottom layer whole before it is merged. It
   costs another round, and the question comes back to the maintainer if that round finds a fourth set.

Until the decision no work order is open for this leaf.
