"""`pixi run liqref-reference`: check that a seat's two directories are ready for the gate (B6).

The subject names the campaign reference only by ``QUICKNXS_LIQREF_REFERENCE`` (the reference as exported) and the
rebuilt numbers only by ``QUICKNXS_LIQREF_CACHE``. The commands that fill them are the campaign reference's own
(doc/liqref-engine-environment.md says where they are). This check reads both: the reference holds its manifest and
every recipe the manifest names; the cache holds a build record and every expected file of every row; the
reference's own ``verify --quick`` passes. It prints the tally and the release the numbers were built under, and
never a row's experiment or runs: a row is named by its number in the manifest.
"""
import csv
import json
import os
import subprocess
import sys

TIMEOUT = 600


def _expected_files(cache, recipe):
    directory = os.path.join(cache, "expected", recipe["ipts"], recipe["sequence"])
    names = ["REFL_%s_combined_reference.dat" % recipe["sequence"]]
    names += ["REFL_%s_%d_%d_reference.dat" % (recipe["sequence"], part["position"], part["run"])
              for part in recipe.get("expected", {}).get("per_angle", [])]
    return [os.path.join(directory, name) for name in names]


def check(reference, cache, python=None):
    """(ok, lines)."""
    lines = []
    if not reference:
        return False, ["QUICKNXS_LIQREF_REFERENCE is not set (the campaign reference, exported)"]
    manifest = os.path.join(reference, "reference", "manifest.tsv")
    if not os.path.isfile(manifest):
        return False, ["the reference directory has no reference/manifest.tsv: %s" % reference]
    if not cache:
        return False, ["QUICKNXS_LIQREF_CACHE is not set (the expected numbers, rebuilt)"]
    if not os.path.isdir(cache):
        return False, ["the cache directory does not exist: %s" % cache]
    with open(manifest, encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    problems = []
    if not rows:
        problems.append("the manifest lists no row")
    if not os.path.isfile(os.path.join(cache, "BUILD.json")):
        problems.append("the cache has no build record (BUILD.json): run the reference's build")
    for number, row in enumerate(rows, 1):
        path = os.path.join(reference, "reference", row.get("recipe", ""))
        if not row.get("recipe") or not os.path.isfile(path):
            problems.append("manifest row %d: its recipe is missing from the reference" % number)
            continue
        with open(path, encoding="utf-8") as handle:
            recipe = json.load(handle)
        absent = [name for name in _expected_files(cache, recipe) if not os.path.isfile(name)]
        if absent:
            problems.append("manifest row %d: %d expected file(s) missing from the cache" % (number, len(absent)))
    script = os.path.join(reference, "scripts", "ground_truth_reference.py")
    if not os.path.isfile(script):
        problems.append("the reference has no scripts/ground_truth_reference.py")
    else:
        try:
            result = subprocess.run([python or sys.executable, script, "verify", "--plan", reference, "--cache", cache,
                                     "--quick"], capture_output=True, text=True, timeout=TIMEOUT)
            lines += [line for line in result.stdout.splitlines() if line.startswith(("verify --quick:", "library:"))]
            if result.returncode != 0:
                problems.append("the reference's verify --quick exited %d" % result.returncode)
        except (OSError, subprocess.TimeoutExpired) as error:
            problems.append("the reference's verify --quick could not run (%s)" % type(error).__name__)
    lines.insert(0, "%d manifest rows; reference and cache read" % len(rows))
    return not problems, lines + problems


def main():
    ok, lines = check(os.environ.get("QUICKNXS_LIQREF_REFERENCE"), os.environ.get("QUICKNXS_LIQREF_CACHE"))
    for line in lines:
        print(line)
    print("liqref-reference: %s" % ("ready" if ok else "NOT READY"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
