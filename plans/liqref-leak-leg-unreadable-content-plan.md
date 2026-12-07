# Plan: `liqref-leak-leg-unreadable-content` — the leak leg stops on added content it cannot read, whichever way that comes about, and two of its pins take the values they name

**Campaign:** `liqref` · **Leaf:** `liqref-leak-leg-unreadable-content` (split from K1 by the maintainer; refs `triage/liqref-leak-leg-unreadable-content`, `feature/liqref-leak-leg-unreadable-content`, `qa/liqref-leak-leg-unreadable-content`) ·
**Seed:** `liqref-engine-environment` (K1) at `3a14159`: the three items of its fourth rejection (`todo.md` at `79e556a` on K1's branch), taken out of K1's scope by the maintainer on 2026-12-06 ·
**Status:** dispatched 2026-12-06 as v1, attempt 1 of 3 ·
**Base:** K1's branch at `3a14159`: the feature branch is cut from that commit. It takes K1's passing tip by one regular merge, and its `qa/` tag is not pushed before that merge. The base is `feature/liqref` once K1 is merged ·
**PR:** draft; stacked on K1's request; only the human merges ·
**Requirement:** R14, as far as the guard for the private reference goes · **Review domains:** test (block), security (block, on the private reference only), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** Four existing files of K1's, and nothing else. K1's plan lets its bottom layer be changed, once it is
accepted, by a work item of its own; this is one.

1. `gate/leak.py`: how added content is found and read (B1 to B4).
2. `gate/legs/reference_leak.py`: only where the leg prints what the scan names (B4).
3. `tests/gate_test.py`: the leak leg's tests only: T27 and T39 amended, T40 to T43 added (section 6).
4. `doc/liqref-engine-environment.md`: only the sentences on what the leg reads and when it cannot run (B6).

**Out.**

- Every other file, and every other part of those four: the rules for what a token is and where it stands as
  one, the reading of the reference's tables, the commits and their messages, the rows machinery, the other
  legs. A finding there goes to the ledger's list of limits (`todo-k1-gate-known-limits.md`).
- A control character between a run's setting and its number, which hides the match: on that list since K1's
  fourth review; not asked here.
- Any change to the library; Mantid; anything of the reference.

## 1. Request and symptom

K1's fourth attempt passed the gate and was rejected at the review gate on three items (`todo.md` at `79e556a`
on K1's branch). The maintainer accepted K1 as built at `3a14159` and made the three items this work item.

1. A tracked file changed in the working tree is passed over when its directory cannot be searched: git
   reports the file as deleted, and the leg leaves deletions out. No leak follows, since git refuses to commit
   such a file; the leg still passes where its own clause says that it cannot run.
2. K1's T39 says that a symbolic link to a file is read as the path it points to, and its link points at a
   path that holds no token: the behaviour is right and not pinned.
3. K1's T27 pins each recipe field the document lists but one: the nine-digit hashes, which are the only place
   where the per-angle nine-digit hashes become tokens.

The same review named, as advisories, four more of the same kind in the same functions. They are asked here
too, because each is another way for the leg to pass or to hang where it should say that it cannot run, or
to stop where it need not: a tracked file replaced by a FIFO is opened, and the scan waits; an untracked
directory that is a repository of its own stops the leg; no test holds a refusal's text free of tokens; the
error that carries a refusal still holds the path as it was.

## 2. Verified facts (2026-12-06; K1's branch at `3a14159`)

| # | Fact | Where |
|---|---|---|
| V1 | `_changed` lists what changed between two trees, or between a tree and the working tree, from `git diff --name-status -z --no-renames`, and leaves every path out whose status is a deletion | `gate/leak.py:221-232` |
| V2 | `_working_content` gives, for a path of the working tree, a symbolic link's target (not what it points to) or the file's bytes, and raises `Unattributable` when the system refuses; it opens whatever the path is | `gate/leak.py:255-266` |
| V3 | `_unaddable` names untracked paths that git cannot add; `scan` returns the findings and raises `Unattributable` for content it cannot read | `gate/leak.py:281-302, 383-409` |
| V4 | The review's reproduction of item 1: a tracked file with an added line, its directory without search permission: `git status` says "Permission denied", `git diff --name-status` prints `D` for the file, and the leg finds nothing and says nothing | `todo.md` at `79e556a`, item 1 |
| V5 | T39's link to a file points at a path with no token; its links to a directory and to nothing hold a made-up run in their target paths | `tests/gate_test.py:1442-1495`, at `:1488-1490` |
| V6 | `RECIPE_FIELDS` lists the recipe fields T27's companion test asserts; `data_sha1_9digits` is written into the made-up recipe and is not among them | `tests/gate_test.py:1173-1215` |
| V7 | The review's advisories at `79e556a`: a tracked file replaced by a FIFO is reported by git as modified and opened by the scan; an untracked nested repository makes the leg unable to run with `IsADirectoryError`; no test checks that a token in an unreadable path's name is left out of the refusal's text; `scan` raises again without cutting the chain, which still holds the path as it was | `todo.md` at `79e556a`, "Advisory" |

## 3. Design — behaviours

"Values" are the values a guard's test takes. Each one named is taken by a test. For each kind, the ways it
comes about are listed: K1's fourth review found a listed kind through a way the list did not name.

| # | Behaviour | Values |
|---|---|---|
| B1 | **Added content that cannot be read stops the leg, whichever way that comes about.** The leg cannot run, and names the path with every token left out. The kinds and their ways: **a committed file** whose content git cannot give; **a tracked file changed in the working tree** that cannot be read by its own mode, or whose directory cannot be searched, or whose directory cannot be listed; **an untracked regular file** that cannot be read by its own mode, or that lies in a directory git cannot list or enter. A path that git reports as deleted is looked at: if the system says that it is not there, it is a deletion and adds nothing; if the system refuses to say, it is content that cannot be read. Where git itself says that it could not open a directory, the leg cannot run | each kind by each of its ways, as listed; a file that was really deleted (passes); a directory really removed (passes); git's own notice that it could not open a directory |
| B2 | **A tracked path that is no longer a file is not opened.** Where a tracked path is, in the working tree, a FIFO or a socket, the leg cannot run and names it; it does not wait on it. A tracked path that is now a directory is read as git reports it: the file deleted, and what the directory holds as untracked content | a FIFO in a tracked file's place; a socket; a directory |
| B3 | **A repository inside the working tree is named and passed.** An untracked directory that git lists as one entry, because it is a repository of its own, is not read: git adds it as a pointer to a commit, not as content. The leg names it and goes on | a nested repository with a made-up token in a file of its own (no finding, named); an ordinary untracked directory beside it (read) |
| B4 | **What the leg prints for a refusal holds no token.** For each refusal of B1 and B2, for git's own failure and for git's time limit: the text the leg prints, and every error in the chain of the error that carries it, show the path with the token left out | a made-up run in the file's name and one in its directory's name, for: content that cannot be read; a FIFO; git ending with an error; git not ending in its time (a stand-in for git) |
| B5 | **Two pins take the values they name.** T39: an untracked symbolic link to a file whose target path holds a made-up token is a finding, and a token inside the file it points to is none. T27: the recipes' nine-digit hashes, of the combined file and of an angle, each a made-up hash of its own, are tokens | as named |
| B6 | **The document and the descriptions in the code say this and no more:** which content the leg reads, the ways it cannot be read that stop the leg, what is named and passed, and what is not looked at | — |

## 4. Files to change

| File | What |
|---|---|
| `gate/leak.py` | deletions looked at before they are left out; a tracked path that is no longer a file; a nested repository; refusals without tokens and without the chain (B1 to B4) |
| `gate/legs/reference_leak.py` | the leg's text for what the scan names and passes, if it changes (B3, B4) |
| `tests/gate_test.py` | T27 and T39 amended; T40 to T43 added |
| `doc/liqref-engine-environment.md` | the sentences of B6 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a seat changes a tracked file and the file's directory has lost its search permission | edge, found by K1's fourth review | the leg cannot run and names the path | B1; T40 |
| 2 | a tracked file is really deleted on a branch | common | nothing added; passes | B1; T40 |
| 3 | an untracked file lies in a directory git cannot list | edge | the leg cannot run; it does not pass on what it could not see | B1; T40 |
| 4 | a FIFO stands where a tracked file was | pathological | the leg cannot run, names it, and ends | B2; T41 |
| 5 | a clone of another repository lies untracked in the working tree | common on a seat's machine | named and passed; the leg does not stop on it | B3; T42 |
| 6 | the path that cannot be read holds a run of the reference in its name | edge | the refusal shows the path with the token left out, in its text and in its error's chain | B4; T43 |
| 7 | a link to a file on the mount, whose target path names an experiment | edge | a finding: committing the link would publish the path | B5; T39 |
| 8 | the tests that make directories unreadable are run by the superuser | not in the campaign's seats or in the repository's CI | such a test says that permissions do not bind for this user and is counted as not run, never as passed | section 6 |
| 9 | the mount fails while the leg reads the reference | common on the analysis cluster | as K1's leg does today: not changed here | Declared scope |

## 6. Red-Green seed

Every token in the tests is made up, as in K1's tests. The scratch repositories do not read the user's or the
system's git configuration. A test that takes permissions away gives them back before it ends, and says so if
it is run by a user for whom permissions do not bind.

| Test | Pins |
|---|---|
| T27, K1's `test_each_listed_recipe_field_is_read`, amended | B5: `RECIPE_FIELDS` holds the nine-digit hash of the combined file and of an angle, each a made-up hash of its own |
| T39, K1's `test_added_content_that_cannot_be_read`, amended | B5: the link to a file points at a path that holds a made-up token: a finding; a token inside the file it points to is none |
| T40 `test_content_that_cannot_be_reached` | B1: every value of B1's row: each kind by each of its ways; a real deletion and a removed directory pass; git's own notice stops the leg |
| T41 `test_a_tracked_path_that_is_no_longer_a_file` | B2: every value of B2's row; the leg ends within the test's own limit with the FIFO never opened (the opening calls are counted) |
| T42 `test_a_nested_repository_is_named_and_passed` | B3: every value of B3's row |
| T43 `test_a_refusal_shows_no_token` | B4: every value of B4's row; the text and the chain |

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.
For every value named in section 3, the guard is broken for that value alone and the test is seen to go red.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M46 | B1 | T40 | deletions left out without being looked at (K1's `3a14159`); a refusal of the system read as "not there"; an untracked file in a directory that cannot be listed passed over; git's notice ignored; a real deletion refused | T40, each |
| M47 | B2 | T41 | a FIFO opened; a socket opened | T41, each |
| M48 | B3 | T42 | a nested repository read; a nested repository stops the leg; an ordinary untracked directory passed like one | T42, each |
| M49 | B4 | T43 | the token left in the refusal's text; the chain kept, each for one kind of refusal in turn | T43, each |
| M50 | B5 | T39, T27 | a link to a file gives nothing instead of its target path (the review's mutation); the nine-digit field left unread (the review's mutation) | T39; T27 |

## 8. Acceptance criteria

1. From the repository root on the facility, with the charter's exports: `pixi run gate` returns zero with
   every leg of the branch, each with its wall time.
2. The three reproductions of the fourth rejection of K1 (`todo.md` at `79e556a`) are run again and give the
   opposite result: item 1's scratch repository makes the leg unable to run and names the path; the two
   mutations of items 2 and 3 leave the suite red. Written in the commit bodies that answer them.
3. Each value named in section 3 is taken by a test, and the mutation ledger says where; every row of section 7
   has its observed result in a commit body.
4. What this branch changes beyond K1's branch is in the four files of the declared scope and no other: `git
   diff --stat <K1's commit that this branch holds>..HEAD`.
5. The suite passes with warnings as errors. No test asserts an elapsed time; each new test that waits on
   something has a limit of at least ten times its time alone.
6. The leak leg passes on this branch, and the ledger's check of the leg's tokens finds none unknown.
7. Every sentence of the kind "doing X causes Y" or "cannot" in comments, commit bodies and the pull request
   is checked by the command that would falsify it, with the observation, or marked as inferred.
8. The branch holds K1's passing tip.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`). *A guard that holds one shape is
the defect*, and what the fourth review added to it: a kind that is listed has ways of coming about, and
each way is listed too (B1's row). *Make the guard's test see the case it claims:* each value is broken alone
(section 7); the two pins of B5 are the cases where that was not done. *A sentence that says every, never,
always, cannot or whatever* is pinned by a named test, or reworded to what a test shows, or marked as
inferred (B6). From K1's tests on a loaded node: no elapsed time is asserted (acceptance 5).

## 10. Decisions

- **D-1 — a deletion is looked at, not trusted.** Git reports a file it cannot reach as deleted. The leg asks
  the system about each such path: "not there" is a deletion, anything else is content it cannot read.
- **D-2 — four of the review's advisories are asked with the three items.** They are in the same functions
  and of the same kind, and each is small. What is of another kind stays on the list of limits and is named
  in the declared scope.
- **D-3 — a nested repository is passed, and named.** Git does not add its content. Stopping on it would stop
  every seat that keeps a clone inside its working tree.
- **D-4 — permissions are taken away for real in the tests.** A stand-in for the system's refusal is what let
  the directory's way through at K1; the superuser's case is said, not hidden (row 8).

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| added content that cannot be read stops the leg, by each of its ways | B1 | T40 | M46 |
| a tracked path that is no longer a file is not opened | B2 | T41 | M47 |
| a nested repository is named and passed | B3 | T42 | M48 |
| a refusal shows no token | B4 | T43 | M49 |
| the two pins take the values they name | B5 | T39, T27 | M50 |
| the document and the descriptions say this and no more | B6 | read | — |

## Revision history

- **v1 — 2026-12-06 (A-33), dispatched, attempt 1 of 3.** Split from K1 by the maintainer's decision of the
  same day: the three items of K1's fourth rejection, and four advisories of the same review that are of the
  same kind. Read at K1's `3a14159`. Type domains: added content: committed, tracked and changed, untracked;
  the way it cannot be read: its own mode, a directory that cannot be searched, a directory that cannot be
  listed, an object git cannot give; a path git reports as deleted: not there, or refused; a tracked path's
  kind in the working tree: a file, a link, a FIFO, a socket, a directory; an untracked directory: ordinary,
  or a repository of its own; a refusal's source: the system, git's error, git's time limit.
