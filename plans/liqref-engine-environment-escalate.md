# Escalation: `liqref-engine-environment` (K1) at the cap, three attempts of three

**Campaign:** `liqref` · **Leaf:** `liqref-engine-environment` · **Tag:** `review/liqref-engine-environment-escalate` ·
**For:** the maintainer. No fourth attempt is dispatched. What happens next is the maintainer's decision.

## Where it stands

Three attempts. The gate passed each time, rebuilt independently by the review gate's seat. The review gate
rejected each time, against clauses of the plan (`plans/liqref-engine-environment-plan.md`).

| Attempt | Gated commit | The gate | Rejection (`todo.md` at) | Blocking items |
|---|---|---|---|---|
| 1 | `13f9f22` | PASS: suite 327, ground truth 45 of 45 identical, no leak | `60a4a9a` | 7: the host's faults 1, the leak leg 3, sentences 2, pins 1 |
| 2 | `5500178` | PASS: suite 340, 45 of 45 identical, no leak | `065e979` | 5: the host's faults 2, the leak leg 1, pins 1, sentences 1 |
| 3 | `37af210` | PASS: suite 342, 45 of 45 identical, no leak | `47109a3` | 3: the host's faults 1 (a pin), the leak leg 2 |

What has held through all three rounds, by the review gate's own account at `47109a3`: the environment and its
lock; the copy of the library, equal to upstream; the ground-truth comparison, 45 identical each time; the suite;
the two MAGREF records with no difference; the repository's CI; no leak, by independent scans of every commit;
and at the third round 61 of 62 of the review gate's mutations red.

## The three items that are open (`todo.md` at `47109a3`)

1. A test does not take one value the plan names: the mount recovering before a row's result comes back. The
   behaviour is right; two reviews reproduced all six values. A case is missing.
2. An untracked file that cannot be read is passed over, where the plan and the document say the leg cannot
   run. Committed and tracked content is refused as described, and no test pins that.
3. A commit message is not read past one control character.

Each is small: two cases of one test; one refusal and three pins; one separator and one pin.

## Best understanding of why three attempts were not enough

- The work item joined two kinds of work. One kind is decided by numbers: the environment, the copy, the
  comparison with the reference. It passed every check from the first attempt on. The other kind is two guards
  whose inputs have no end: what a seat's git and files can look like, and how a host can fail. Each review
  found new cases there: seven, then five, then three, always in those two places.
- Two faults were the plan's own. Its clauses on the two guards claimed more than a test can show; they were
  restated as finite lists only at the third attempt. And at the second attempt its author changed the work
  order after it had been picked up, and then took the change back on a wrong reading of what had been built.
- The items get smaller and stay local. Nothing found in three rounds touches the numbers.

## What I would have tried next

In this order. Each is the maintainer's to grant; none is taken.

1. **One more attempt, narrow.** Only the three items, and the margins of the tests that failed on a loaded
   node. Two sentences of the plan's clause on the leak leg would be stated as what is shown: which added content
   must be readable (committed, tracked, and untracked regular files; an untracked file that is not a regular
   file is named and not opened), and how commit messages are read. The review gate's seat recommends this at the
   cap. The reason for it: seven, five, three; the three are local; everything else held three times.
2. **Take the build at `37af210` with the three as named limits.** Items 2 and 3 cannot be reached with ordinary
   tools: git cannot add a file it cannot read, and no tool writes that character into a message. Item 1's
   behaviour is right. The limits join the list the ledger keeps for the maintainer.
3. **Decompose.** The leak leg and the host's faults become work items of their own, seeded at `37af210`; the
   rest is this work item. It is more process than three small items need. It stays the answer if a fourth
   attempt were rejected.

Until the decision no work order is open for this leaf, and the work items that build on it stay staged.
