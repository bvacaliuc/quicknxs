"""Leg `reference-leak`: what this branch adds over the campaign's base names nothing of the reference
(gate/leak.py). The base is QUICKNXS_LIQREF_BASE, else the first of `find_base`'s candidates that exists."""
import os
import subprocess

from gate import leak
from gate.runner import BASE_BRANCH, CannotRun, LegResult

NAME = "reference-leak"
ORDER = 40
CANDIDATES = ("refs/remotes/agentic/" + BASE_BRANCH, "refs/remotes/origin/" + BASE_BRANCH, "refs/heads/" + BASE_BRANCH)


def _exists(repo, ref):
    return subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "-q", ref + "^{commit}"],
                          capture_output=True, timeout=60).returncode == 0


def find_base(ctx):
    if ctx.base:
        if not _exists(ctx.repo, ctx.base):
            raise CannotRun("QUICKNXS_LIQREF_BASE names no commit here: %s" % ctx.base)
        return ctx.base
    for ref in CANDIDATES:
        if _exists(ctx.repo, ref):
            return ref
    raise CannotRun("no base branch: set QUICKNXS_LIQREF_BASE, or fetch %s" % BASE_BRANCH)


def run(ctx):
    if not ctx.reference:
        raise CannotRun("QUICKNXS_LIQREF_REFERENCE is not set (the exported campaign reference)")
    if not os.path.isfile(os.path.join(ctx.reference, "reference", "manifest.tsv")):
        raise CannotRun("the reference directory has no reference/manifest.tsv: %s" % ctx.reference)
    base = find_base(ctx)
    tokens = leak.Tokens.from_reference(ctx.reference)
    unread = []
    try:
        findings = leak.scan(ctx.repo, base, tokens, unread)
    except leak.Unattributable as reason:
        refused = CannotRun("added content could not be read, so its lines cannot be attributed (%s)" % reason)
    else:
        refused = None
    if refused is not None:
        raise refused  # raised anew: nothing chained to it (K21, B4)
    summary = "%d findings over %s (%d experiments, %d runs, %d direct-beam names, %d hashes looked for)" % (
        len(findings), base, len(tokens.experiments), len(tokens.runs), len(tokens.beams), len(tokens.hashes))
    details = leak.report(findings).splitlines() + ["not read: %s (%s)" % (path, why) for path, why in unread]
    return LegResult(not findings, summary, details)
