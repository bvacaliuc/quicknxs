# Plan: `liqref-leak-leg-unreadable-content` — the leak leg stops on added content it cannot read, whichever way that comes about, and two of its pins take the values they name

**Campaign:** `liqref` · **Leaf:** `liqref-leak-leg-unreadable-content` (K21, split from K1 by the maintainer; refs `triage/liqref-leak-leg-unreadable-content-v4` for the merge of K1's branch, which is not an attempt; `triage/liqref-leak-leg-unreadable-content-v3`, `feature/liqref-leak-leg-unreadable-content`, `qa/liqref-leak-leg-unreadable-content`) ·
**Seed:** `liqref-engine-environment` (K1) at `3a14159`: the three items of its fourth rejection (`todo.md` at `79e556a` on K1's branch), taken out of K1's scope by the maintainer on 2026-12-06 ·
**Status:** v3 dispatched 2026-12-07, attempt 3 of 3, the last before the cap. v1 was built at `2e323a6`: the gate passed, and the review gate rejected it on two items of B1 (`todo.md` at `5c931c0`). v2 was built at `24f3cd2`: the gate passed, the leg does what B1, B1.1 and B1.2 ask, and the review gate rejected it on two values that no test takes (`todo.md` at `6a97bce`). **This text is the work order.** The first text of all, at `e88dcb9`, asked four advisories beside the three items and is superseded: what it asked beyond the three is out of scope (the declared scope, D-2) ·
**Base:** K1's branch at `3a14159`: the feature branch is cut from that commit and holds K1's passing tip `c4b04b3`. v3 continues it from `6a97bce`, the second review's commit. The base is `feature/liqref` once K1 is merged ·
**PR:** draft; stacked on K1's request; only the human merges ·
**Requirement:** R14, as far as the guard for the private reference goes · **Review domains:** test (block), security (block, on the private reference only), design (advise) ·
**Gate:** `pixi run gate` from the repository root.

Campaign: liqref

## Declared scope

**In.** The three items of K1's fourth rejection, in four existing files of K1's and nothing else. K1's plan
lets its bottom layer be changed, once it is accepted, by a work item of its own; this is one.

1. `gate/leak.py`: a path that git reports as deleted is looked at before it is left out; content in a
   directory that cannot be entered (B1, and what v2 adds to it: B1.1 to B1.3).
2. `gate/legs/reference_leak.py`: only where the leg prints what B1 names, if that changes.
3. `tests/gate_test.py`: K1's T27 and T39 amended, T40 added and extended, T44 to T46 added (section 6).
4. `doc/liqref-engine-environment.md`: only the sentences on content that cannot be read (B3).

**Out.**

- Every other file, and every other part of those four: the rules for what a token is and where it stands as
  one, the reading of the reference's tables, the commits and their messages, the rows machinery, the other
  legs.
- The advisories of K1's fourth review: a tracked file replaced by a FIFO, which the scan opens; an untracked
  repository inside the working tree, which stops the leg; the chain of the error that carries a refusal; a
  control character between a run's setting and its number. They are on the ledger's list of limits
  (`todo-k1-gate-known-limits.md`) for the maintainer, and a finding of that kind goes there.
- **(v2)** What git says when it fails outright (a non-zero exit), and how that is printed: as K1 built it.
  A notice about the seat's own git configuration, and what it names. Both go to the same list.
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

### What v2 asks

v1's build answers all three: the gate passed, the three reproductions give the opposite result, and every
value of B1 and B2 is pinned (77 mutations, all red). It was rejected on how one sentence of B1 was built:
"where git itself says that it could not open a directory, the leg cannot run". The build listens for git's
notice on every call the leg makes to git, and in English. Two things follow (`todo.md` at `5c931c0`):

1. A notice that git gives while the leg reads **the base**, or while it lists **ignored paths**, now stops
   the leg, although nothing the branch adds was out of reach; K1's tip gave a finding there. And that refusal
   leaves the scan without its tokens taken out: the leg prints a path of the base with the experiment in it.
2. Under a seat's other language git says the same thing in other words, the notice is not seen, and the leg
   passes over content it could not list.

v2 states where a refusal may come from, what it may show, and that the language does not matter (B1.1 to
B1.3). It also corrects one rule of this plan's own, for a path that git reports as deleted. The first text
said that anything but "not there" is content that cannot be read; the build followed it and now stops the
leg for a file that was only taken out of the index (B1, the values marked v2; D-1).

### What v3 asks

v2's build answers both items of the first rejection, and the leg need not change again. Two values of this
plan are not taken by a test, so a regression of each would pass (`todo.md` at `6a97bce`):

1. **The file taken out of the index and still on disk** (B1). The tests take the file out of the index and then
   commit. After the commit git reports nothing as deleted, so the state this plan names, the one before the
   commit, is never built. Four mutants pass there, and each changes the verdict in that state.
2. **The token across the cut** (B1.1). The test places its made-up run across the 300th character of git's own
   line. The cut is made in the refusal's reason, which begins with words of the leg's own, so in the reason
   the run lies wholly after the cut. A build that cuts before it takes the tokens out passes, and shows three
   digits of the run.

v3 asks for those two tests, each built so that it shows first that it built the case it names; for one
assertion that looked at the scan and not at the leg's text (T46, D-6); and for the wording the same review
corrects (B3). One sentence of this plan was wider than what was asked or built, and is narrowed: B1.2 said
"only what the branch adds can stop the leg".

## 2. Verified facts (2026-12-06, K1's branch at `3a14159`; V7 to V14 on 2026-12-07, this branch at `2e323a6`; V15, V16 on 2026-12-07, this branch at `24f3cd2`)

| # | Fact | Where |
|---|---|---|
| V1 | `_changed` lists what changed between two trees, or between a tree and the working tree, from `git diff --name-status -z --no-renames`, and leaves every path out whose status is a deletion | `gate/leak.py:221-232` at `3a14159` |
| V2 | `_working_content` gives, for a path of the working tree, a symbolic link's target (not what it points to) or the file's bytes, and raises `Unattributable` when the system refuses | `gate/leak.py:255-266` at `3a14159` |
| V3 | `scan` returns the findings and raises `Unattributable` for content it cannot read; the path it names is shown with tokens left out | `gate/leak.py:200-208, 346-352, 383-409` at `3a14159` |
| V4 | The review's reproduction of item 1: a tracked file with an added line, its directory without search permission: `git status` says "Permission denied", `git diff --name-status` prints `D` for the file, and the leg finds nothing and says nothing. The review's fix, as behaviour: a path git reports as deleted whose examination raises anything but "not found", and a directory the walk cannot enter, make the leg unable to run and are named, tokens left out | `todo.md` at `79e556a`, item 1 |
| V5 | T39's link to a file points at a path with no token; its links to a directory and to nothing hold a made-up run in their target paths | `tests/gate_test.py:1442`, at `:1488-1490`, at `3a14159` |
| V6 | `RECIPE_FIELDS` lists the recipe fields T27's companion test asserts; `data_sha1_9digits` is written into the made-up recipe and is not among them | `tests/gate_test.py:1173-1215` at `3a14159` |
| V7 | `_git` is the one way the leg calls git for text. It raises `Unattributable` when a line of git's standard error matches `GIT_NOTICE`, on every call; the notice's line is cut to 300 characters there, before any token is taken out | `gate/leak.py:218-233` |
| V8 | `GIT_NOTICE` is three English phrases, and git is run with the seat's environment as it is | `gate/leak.py:218, 225` |
| V9 | `scan` takes the tokens out of a refusal only when it comes from `_added`. Outside that are: the merge base, the listing of ignored paths in `_unaddable`, the commits' list and messages, the branch's name, and `_base_holds` (the base's tree, the search of it, its files) | `gate/leak.py:418-428, 316-319, 389-400` |
| V10 | The leg's own text for a refusal is the refusal's path and reason as `scan` raised them | `gate/legs/reference_leak.py:40-41` |
| V11 | `_deleted` refuses when git reports a path deleted and a file is there. That is also the state after `git rm --cached` of a file that stays on disk: git reports it deleted against `HEAD`, and lists it as untracked unless it is ignored | `gate/leak.py:237-249`; `todo.md` at `5c931c0`, the advisories |
| V12 | The review's reproductions of item 1, with made-up tokens. (a) The base tracks a file in a directory named for an experiment; the branch ignores the directory above it, untracks the file, and commits a file holding a raw file name; the directory then loses its permissions. At `2e323a6` the leg cannot run and prints the experiment; K1's tip gives the finding for the committed line. (b) An ignored directory holds a committed directory named for a run, which then cannot be listed. At `2e323a6` the leg cannot run and prints the run; K1's tip gives a finding with the token left out | `todo.md` at `5c931c0`, item 1 |
| V13 | The review's reproduction of item 2: an untracked file in a directory that cannot be listed. In the default locale the leg cannot run; with `LANGUAGE=de` and with `LC_ALL=fr_FR.UTF-8`, on a host whose git has those translations, it finds nothing and passes | `todo.md` at `5c931c0`, item 2 |
| V14 | Git reports a path as deleted against `HEAD` in seven states, each built in a scratch repository with git 2.52.0: the file is gone; a directory above it cannot be searched; the file was taken out of the index and is on disk, not ignored (git lists it as untracked) or ignored (git does not); the file became a directory (its content is listed as untracked); a directory above it became a file (listed as untracked); a directory above it became a symbolic link to a directory outside (the link is listed as untracked). The system refuses to say whether the path is there in the second state only | `git diff --name-status HEAD`, `git ls-files --others --exclude-standard` and `os.lstat` in each state, 2026-12-07 |
| V15 | T40's two cases for a file taken out of the index run `git rm --cached` and then commit. After the commit `git diff --name-status HEAD` lists nothing, and the look at a path reported as deleted is never reached. The review's mutants, each green in T40 and each changing the verdict in the state before the commit: a regular file there refused; the same, ignored, refused; an untracked path that `HEAD` still holds passed over; an ignored file read | `todo.md` at `6a97bce`, item 1 |
| V16 | The leg cuts the refusal's reason, not git's line. The reason begins with 24 characters of the leg's own before git's line. T44's made-up run starts four characters before the 300th of git's line, so at the 320th of the reason, after the cut. A build that cuts first passes T44 and prints three digits of the run | `todo.md` at `6a97bce`, item 2 |

## 3. Design — behaviours

"Values" are the values a guard's test takes. Each one named is taken by a test. For each kind, the ways it
comes about are listed: K1's fourth review found a listed kind through a way the list did not name, and this
work item's first review found two more.

| # | Behaviour | Values |
|---|---|---|
| B1 | **Added content that cannot be read stops the leg, whichever way that comes about.** The leg cannot run, and names the path with every token left out. K1 built this for a committed file whose content git cannot give, for a tracked file and for an untracked regular file that cannot be read by their own mode; those stand. Added here are the ways through a directory: **a tracked file changed in the working tree whose directory cannot be searched**, which git reports as deleted; and **content in a directory that cannot be entered or listed**, tracked or untracked. A path that git reports as deleted is looked at. **(v2)** It stops the leg only where the system refuses to say whether it is there: that is content that cannot be read. In every other state the path adds nothing as a deletion, and what stands at its place now, if anything, falls under the leg's rules for untracked paths: it is listed and read, or it is a link read as its target, or git would not add it | a tracked and changed file in a directory without search permission (the review's reproduction); in a directory two levels up without it; an untracked file in a directory that cannot be listed; a file that was really deleted (passes); a directory that was really removed (passes); a made-up token in the name of the file and one in the name of its directory (the refusal's text shows neither). **(v2)** the other ways git comes to report a path as deleted: a tracked file taken out of the index and still on disk, not ignored (passes; a made-up token in it is a finding, as for any untracked file); the same, ignored (passes, and nothing of it is read); **(v3)** both of these in the state before any commit, the file written again after it left the index: there git reports the path as deleted, and after a commit it reports nothing; a tracked file that became a directory (passes); a tracked file whose directory became a file (passes); a tracked file whose directory became a symbolic link to a directory outside the working tree that holds a file of its name (passes; a made-up token in that file is no finding, since git would not add it) |
| B1.1 | **(v2) A refusal never shows a token, wherever it arises.** Every refusal for content that cannot be read, as the leg prints it, names its path and gives its reason with every token left out. Where its text is cut, it is cut after the tokens are left out | the refusal arises from each way of B1 that stops the leg: a committed file whose content git cannot give; a tracked file and an untracked file unreadable by their own mode; a tracked file in a directory that cannot be searched; an untracked file in a directory that cannot be listed. For each: a made-up token in the file's name, and one in a directory's name. Where the build puts text of git's into a refusal: a made-up token in the path git quotes; and that text longer than the cut, with a token lying across the cut (no part of the token shows). **(v3)** The cut is the one the leg makes, in the refusal's reason as the leg builds it, and the token lies across that one. If the build puts none of git's text into a refusal, the delivery says so and these two are not taken. Each asserted on the leg's own text |
| B1.2 | **(v2) A notice about the base or about ignored paths does not stop the leg.** A notice that git gives while the leg reads the base (the listing of its tree, the search of it, one of its files) or while it lists ignored paths does not stop the leg, and no token of that notice is in the leg's text. The leg's result is the one it gives without the notice. **(v3)** The first text's title said "only what the branch adds can stop the leg". That was wider than this: on the calls where the leg does listen, a notice stops it whatever path the notice names (B3) | the review's two reproductions (V12): (a) gives the finding for the committed line, by commit, place and class; (b) gives the finding K1's tip gives, the token left out. In both, the leg's text holds no token |
| B1.3 | **(v2) The verdict does not depend on the language git speaks.** | an untracked file in a directory that cannot be listed, with git speaking German (`LANGUAGE=de`) and French (`LC_ALL=fr_FR.UTF-8`): the leg cannot run, as in the default locale. Where the host's git does not answer in that language, the test says so and is counted as not run for that value, never as passed |
| B2 | **Two pins take the values they name.** T39: an untracked symbolic link to a file whose target path holds a made-up token is a finding, and a token inside the file it points to is none. T27: the recipes' nine-digit hashes, of the combined file and of an angle, each a made-up hash of its own, are tokens | as named |
| B3 | **The document's sentences and the descriptions in the code say this and no more:** the ways content cannot be read that stop the leg; **(v2)** that a refusal shows no token; which calls to git can stop the leg, and on which of git's notices, if the build listens for any; that the language does not matter; and that a path reported as deleted is looked at in the working tree, which is where it is done. A description that names a respect in which the leg does not depend on the seat counts this one too. **(v3)** Said as they are, in the document and in the code's descriptions: the two calls on which the leg listens for a notice of git's, and that a notice there stops the leg whatever path it names, the seat's own git configuration included (a known limit, not a promise); that the fixed language is given to the calls whose words the leg reads, and that the other calls to git read no words; a directory above a path that cannot be searched as an example of the system's refusal, not as the only one. No sentence says "only" of what can stop the leg | — |

## 4. Files to change

| File | What |
|---|---|
| `gate/leak.py` | deletions looked at before they are left out; a directory that cannot be entered (B1); what a refusal shows, where one may come from, the language (B1.1 to B1.3) |
| `gate/legs/reference_leak.py` | the leg's text for what B1 names, if it changes |
| `tests/gate_test.py` | T27 and T39 amended; T40 added and extended; T44 to T46 added |
| `doc/liqref-engine-environment.md` | the sentences of B3 |

## 5. Failure-mode matrix

| # | Case | Class | Expected | Covered by |
|---|---|---|---|---|
| 1 | a seat changes a tracked file and the file's directory has lost its search permission | edge, found by K1's fourth review | the leg cannot run and names the path | B1; T40 |
| 2 | a tracked file is really deleted on a branch | common | nothing added; passes | B1; T40 |
| 3 | an untracked file lies in a directory git cannot list | edge | the leg cannot run; it does not pass on what it could not see | B1; T40 |
| 4 | the path that cannot be read holds a run of the reference in its name | edge | the refusal shows the path with the token left out | B1, B1.1; T40, T44 |
| 5 | a link to a file on the mount, whose target path names an experiment | edge | a finding: committing the link would publish the path | B2; T39 |
| 6 | the tests that take a directory's permissions away are run by the superuser | not in the campaign's seats or in the repository's CI | such a test says that permissions do not bind for this user and is counted as not run, never as passed | section 6 |
| 7 | the mount fails while the leg reads the reference | common on the analysis cluster | as K1's leg does today: not changed here | Declared scope |
| 8 | **(v2)** a seat untracks a file and keeps it, ignored or not, and runs the gate before it commits | common: it is how a generated file is taken out of a repository | the leg goes on; the file is read as untracked, or not at all if it is ignored | B1; T40 |
| 9 | **(v2)** a refusal is raised at a place where the tokens are not taken out, or its text is cut first | found by this work item's first review | the leg's text shows no token and no part of one | B1.1; T44 |
| 10 | **(v2)** a directory of the base, or an ignored one, cannot be reached while the branch adds a leak elsewhere | found by the same review | the leak is found and reported; the leg does not answer with a refusal instead | B1.2; T45 |
| 11 | **(v2)** a seat whose git speaks another language | common where the host has git's translations | the same verdict as in English | B1.3; T46 |
| 12 | **(v2)** the host has no translation of git for a language the test names | common on a bare host and in the CI | said, and counted as not run for that value | B1.3; T46 |
| 13 | **(v2)** the review's `todo.md` is still in the branch at the tag | common: each new attempt starts from a review's commit | removed before the tag; acceptance 9 and 10 | — |
| 14 | **(v3)** a test builds another state than the one it names, and passes | found twice by the second review | the test shows first that it built the state: git's own report for the path, or where the cut falls | section 6; T40, T44 |

## 6. Red-Green seed

Every token in the tests is made up, as in K1's tests. The scratch repositories do not read the user's or the
system's git configuration. A test that takes permissions away gives them back before it ends, and says so if
it is run by a user for whom permissions do not bind.

T41 to T43 are not used: they named tests of the first text of all, which is superseded.

**(v3) A test that builds a state shows that it built it.** Where a value of section 3 is a state of the
repository or of a text (a path that git reports as deleted; a token across a cut), the test asserts the
state before it asserts the leg's outcome. Both items of the second rejection were tests that built another
state than the one they named, and passed.

| Test | Pins |
|---|---|
| T27, K1's `test_each_listed_recipe_field_is_read`, amended | B2: `RECIPE_FIELDS` holds the nine-digit hash of the combined file and of an angle, each a made-up hash of its own |
| T39, K1's `test_added_content_that_cannot_be_read`, amended | B2: the link to a file points at a path that holds a made-up token: a finding; a token inside the file it points to is none |
| T40 `test_content_that_cannot_be_reached`, extended in v2 and v3 | B1: every value of B1's row. **(v3)** For every value that is a path git reports as deleted, the test first asserts that git does report it so (`git diff --name-status HEAD` in the scratch repository), and then the leg's outcome. The file taken out of the index is built before any commit, written again with a made-up token: not ignored, the finding; ignored, no finding and no refusal |
| T44 **(v2)**, a refusal shows no token | B1.1: every value of its row, asserted on the leg's own text. **(v3)** For the token across the cut, the test first shows, with no token given to leave out, that the leg's text ends inside the made-up run; then, with the tokens given, that no three digits of the run are in the leg's text |
| T45 **(v2)**, a notice about the base or about ignored paths does not stop the leg | B1.2: the two reproductions of V12; the result is compared with the finding named there |
| T46 **(v2)**, the language | B1.3: the two languages. **(v3)** Asserted on the leg's own text, as D-6 says: it names the directory and says that it cannot run. The test first shows that git on the host answers differently under that setting than in the default locale; where it does not, it says so for that value |

## 7. Mutate-once gate

Each mutation is tried once; the suite is red each time. A mutation that leaves the suite green is a finding.
For every value named in section 3, the guard is broken for that value alone and the test is seen to go red.

| # | Clause | Test | Mutation | Red |
|---|---|---|---|---|
| M46 | B1 | T40 | deletions left out without being looked at (K1's `3a14159`); a refusal of the system read as "not there"; an untracked file in a directory that cannot be listed passed over; a real deletion refused; the token left in the refusal's text. **(v2)** a file taken out of the index and still on disk refused (this branch at `2e323a6`); a file that became a directory refused; a file whose directory became a file refused; a file whose directory became a symbolic link refused. **(v3)** in the state before the commit (the review's four): a regular file there refused; the same, ignored, refused; an untracked path that `HEAD` still holds passed over; an ignored file read | T40, each |
| M47 | B2 | T39, T27 | a link to a file gives nothing instead of its target path (the review's mutation); the nine-digit field left unread (the review's mutation) | T39; T27 |
| M48 | B1.1 | T44 | **(v2)** for each way of B1.1's row in turn, the tokens left in that refusal's text; the text cut before the tokens are taken out (this branch at `2e323a6`). **(v3)** the reason cut before the tokens are taken out, with the token across the reason's cut (the review's): a fragment shows | T44, each |
| M49 | B1.2 | T45 | **(v2)** a notice while the base is read stops the leg; a notice while ignored paths are listed stops the leg (both: this branch at `2e323a6`) | T45, each |
| M50 | B1.3 | T46 | **(v2)** the leg's verdict taken from git's English words with the seat's language left as it is (this branch at `2e323a6`) | T46, where the host has the language |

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
9. **(v2)** The reproductions of this work item's first rejection (`todo.md` at `5c931c0`) are run again and
   give: item 1's two, the finding that K1's tip gives, with no token in the leg's text; item 2's, the leg
   unable to run under both languages, on a host that has them. Written in the commit bodies that answer
   them. No `todo.md` is in the tree at the tag.
10. **(v3)** The mutants of this work item's second rejection (`todo.md` at `6a97bce`: the four of item 1, the
    one of item 2) each leave the suite red, and the commit body says which test. The two lines of `d84fedf`'s
    mutation ledger that the review found untrue are corrected in the ledger's record of the mutations. No
    line of `gate/leak.py` that the leg runs is changed in v3: its descriptions only.

## 9. Learnings relied on

K1's learnings (the ledger's `plans/liqref-engine-environment-learning.md`). *A guard that holds one shape is
the defect*, and what the fourth review added to it: a kind that is listed has ways of coming about, and
each way is listed too (B1's row). *Make the guard's test see the case it claims:* each value is broken alone
(section 7); the two pins of B2 are the cases where that was not done. *A sentence that says every, never,
always, cannot or whatever* is pinned by a named test, or reworded to what a test shows, or marked as
inferred (B3). From K1's tests on a loaded node: no elapsed time is asserted (acceptance 5).

From this work item's first review: a sentence of a plan that names a signal ("where git says …") without
naming where the signal counts is built at the widest place, and then stops the leg for things the sentence
never meant. B1.2 names where.

From its second review: K1's learning *make the guard's test see the case it claims* has a second half. A test
can take the right value by name and build another state: it then passes for every build. The test says what
state it is in before it says what the leg did (section 6).

## 10. Decisions

- **D-1 — a deletion is looked at, not trusted.** Git reports a file it cannot reach as deleted. The leg asks
  the system about each such path. **(v2)** The first text said: "not there" is a deletion, anything else is
  content it cannot read. That was wrong for every way but two. Git also reports a path as deleted when it
  was taken out of the index and is still on disk, when it became a directory, when a directory above it
  became a file or a symbolic link. In each of those nothing is out of the leg's reach: what stands there now
  is an untracked path, and the leg has a rule for each kind of those. Only the system's refusal to say is
  content that cannot be read, which is what K1's fourth review asked for (V4).
- **D-2 — the three items, and no more.** The maintainer's decision names them. The same review's advisories
  are of a like kind and in the same functions; whether they are worth a change is the maintainer's, and
  they stay on the list of limits until then. Each further thing asked here would also be further ground
  for the review.
- **D-3 — permissions are taken away for real in the tests.** A stand-in for the system's refusal is what let
  the directory's way through at K1; the superuser's case is said, not hidden (row 6).
- **D-4 — (v2) where a notice of git's may count.** The leg is unable to run when what the branch adds is out
  of its reach. The base is not what the branch adds, and neither is an ignored path. A notice about them can
  at most make the leg report a name the base already holds; it cannot hide a leak. So it changes nothing,
  and the leg does not print it: it holds paths of the base.
- **D-5 — (v2) how the leg learns that a directory cannot be listed is the Developer's.** The review names two
  ways: git is run in a fixed language, or the directory is found without git's words, by the leg's own walk.
  Either passes B1.1 to B1.3 or does not; the plan asks for the behaviour.
- **D-6 — (v2) the assertion is on what the leg prints.** v1's tests looked at what the scan raised from
  inside its own guard. What reaches a seat's screen, a log or a request's text is the leg's text.
- **D-7 — (v2) what stays out.** Of this review's advisories: the cut is B1.1's; the file taken out of the
  index and the two ways not pinned are B1's (D-1); the document's exactness is B3's. What git says when it
  fails outright, and a notice about the seat's own git configuration, stay on the list of limits: they are
  K1's build, and the first text of all was narrowed to leave them out.

- **D-8 — (v3) the leg is not touched again.** The second review found the leg right in behaviour, by 66 cases
  of its own. v3 changes tests, descriptions and the document. A change to what the leg runs would be new
  ground at the last attempt, for nothing the review asked.
- **D-9 — (v3) the wording follows the build, not the other way.** The leg listens on two calls and stops on a
  notice there whatever it names. That the seat's own git configuration can stop it is on the list of limits
  (D-7). The document says so; it does not promise that only added content can stop the leg.
- **D-10 — (v3) what of the second review stays out.** Its advisories on T45 (a copy of the notice without a
  token in the leg's text; the commit field of a place) and on the path field cut at an apostrophe: no leak
  and no clause. They go to the list of limits.

## Clause, test, mutation (the table the gate audits)

| Clause | Behaviour | Test | Mutation |
|---|---|---|---|
| added content that cannot be read stops the leg, also through its directory; a path reported as deleted that adds nothing does not | B1 | T40 | M46 |
| a refusal never shows a token, wherever it arises | B1.1 | T44 | M48 |
| a notice about the base or about ignored paths does not stop the leg | B1.2 | T45 | M49 |
| the verdict does not depend on the language git speaks | B1.3 | T46 | M50 |
| the two pins take the values they name | B2 | T39, T27 | M47 |
| the document and the descriptions say this and no more | B3 | read | — |

## The branch takes K1's branch as merged (2026-12-09; work order `triage/liqref-leak-leg-unreadable-content-v4`)

**This is not an attempt at K21.** K21 has passed at `6e75f5e`, and nothing of its scope is built, changed or
reviewed again. The work order is on the bus only because the bus is how the Developer takes work.

**Why.** K22 and K23 are in the base, and K1's branch holds the base since 2026-12-08 (`f7ad3c6`, gated by the
Integrator). This branch is cut from K1's, and takes that line by one regular merge before its own request is
merged.

**What is done.**

1. On `feature/liqref-leak-leg-unreadable-content` at `6e75f5e`: one regular merge of K1's branch at `f7ad3c6`. No rebase, no squash.
2. **No conflict is expected.** This branch changed none of the files the base brought, and neither
   `pyproject.toml`, `setup.py`, `setup.cfg` nor `pixi.lock`; a merge of the two commits made without a working
   tree (`git merge-tree`) is clean (2026-12-09). **A conflict stops the work:** it is written to the campaign's
   ledger, and nothing is merged by hand.
3. The gate on the merge commit, and the clean-worktree locked install.
4. `qa/liqref-leak-leg-unreadable-content` at the merge commit.

**Declared scope.** In: the merge commit. Out: every other content of every file; any change to what
K21 built.

**Acceptance.**

1. The commit at the tag has two parents: `6e75f5e` and `f7ad3c6`.
2. `git diff f7ad3c6..<the tag> --stat` names what this branch added to K1's and no other file; `git diff
   6e75f5e..<the merge commit> --stat` names what K1's branch brought: K22's and K23's files, and `pixi.lock`.
3. `pixi.lock` at the tag is byte for byte K1's at `f7ad3c6`.
4. `pixi run gate` returns zero at the tag, each leg with its wall time; the locked install from a clean
   worktree returns zero.
5. No `todo.md` is in the tree at the tag.

## Revision history

- **2026-12-09 (A-76): the branch takes K1's branch as merged.** A work order on the bus (`triage/liqref-leak-leg-unreadable-content-v4`) that is not an attempt: the section above.
- **v1 — 2026-12-06 (A-33), dispatched, attempt 1 of 3.** Split from K1 by the maintainer's decision of the
  same day. Read at K1's `3a14159`.
- **v1 narrowed before it was taken up — 2026-12-07 (A-34).** The first text also asked four advisories of
  K1's fourth review (a tracked file replaced by a FIFO; a repository inside the working tree; a refusal's
  chain; git's own failures in a refusal's text). They were not in what was put to the maintainer, whose
  decision names the three items, and the backlog's row says the same. They are out again (the declared
  scope, D-2) and stay on the list of limits. Still v1, attempt 1 of 3: nothing was gated. The triage ref was moved to the narrowed text before the Developer's entry of pickup; that entry names the first text, so the header now says which one counts. Type
  domains: added content: tracked and changed, untracked; the way it cannot be read: a directory that cannot
  be searched, one that cannot be listed, at the file's own level or above it; a path git reports as deleted:
  not there, or refused; a token: in the file's name, in a directory's name.

### v2 — 2026-12-07, dispatched, attempt 2 of 3: rejected at the review gate on two items of B1

**The rejection** (`todo.md` at `5c931c0`; the gated commit `2e323a6`; the gate passed, 77 mutations red):

1. B1 ("the refusal's text shows neither") and B3: a refusal raised outside the scan's own guard prints a
   token, and the leg refuses where K1's tip found. Cause: git's notice is listened for on every call (V7),
   and the tokens are taken out for one caller only (V9).
2. B1 ("where git itself says that it could not open a directory"): in another language the notice is not seen
   and the leg passes (V8, V13).

**What changes in this text.** B1's sentence on git's own notice is replaced by B1.2 and B1.3: the first text
named a signal and not where it counts. New: B1.1, B1.2, B1.3; five values of B1 and the rule for a path
reported as deleted (D-1); B3's list; V7 to V14; failure modes 8 to 13; T44 to T46 and T40 extended; M48 to
M50 and four mutations of M46; acceptance 9; D-4 to D-7. The declared scope names the same four files.
Nothing v1 built for B2 changes.

**Type domains** (what each changed path acts on):

- a refusal: the way it arises (a committed file git cannot give; a file unreadable by its own mode, tracked
  or untracked; a tracked file in a directory that cannot be searched; an untracked file in a directory that
  cannot be listed); what it carries (a path; a reason; text of git's, short or longer than the cut);
- a token in a refusal: in the file's name; in a directory's name; in the path git quotes; across the cut;
- a notice of git's: where it arises (the listing of untracked paths; the working tree's diff; the listing of
  the base's tree; the search of the base; a file of the base; the listing of ignored paths); the language it
  is in (the default; German; French; a language the host does not have);
- a path git reports as deleted: not there; a directory above it cannot be searched; still there, not ignored;
  still there, ignored; a directory now; a directory above it a file now; a directory above it a symbolic
  link now;
- the leg's result: unable to run; a finding; no finding.

### v3 — 2026-12-07, dispatched, attempt 3 of 3: rejected at the review gate on two values no test takes

**The rejection** (`todo.md` at `6a97bce`; the gated commit `24f3cd2`; the gate passed; 80 mutations, 79 red):

1. B1 (v2), "a file taken out of the index and still on disk": T40 commits the removal, so the state is never
   built (V15).
2. B1.1, "a token lying across the cut": T44's token lies across the 300th character of git's line and not
   across the cut of the reason (V16).

Both are in the tests. The review found the leg right in behaviour and asked for no change to it.

**What changes in this text.** New: "What v3 asks"; V15, V16; the two v3 values of B1 and of B1.1; B1.2's
sentence narrowed (the first text's "only" was this plan's over-claim, and the document repeated it); B3's
v3 list; failure mode 14; the rule that a test shows the state it built, and T40, T44, T46 as amended; the
review's five mutants in M46 and M48; acceptance 10; the second learning; D-8 to D-10. The declared scope
names the same four files; of `gate/leak.py`, descriptions only.

**Type domains** (what each changed test acts on):

- a file taken out of the index: before a commit, after a commit; ignored, not ignored; written again with a
  made-up token, left as it was;
- what git reports for it against `HEAD`: deleted (before the commit); nothing (after it);
- a made-up token and a cut: the cut of git's line, the cut of the refusal's reason; the token before the cut,
  across it, after it; the tokens given to the leg, none given;
- where an outcome is asserted: on what the scan raises; on the leg's own text.
