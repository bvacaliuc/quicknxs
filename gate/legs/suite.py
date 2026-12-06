"""Leg `suite`: everything QuickNXS already tests passes, with warnings as errors (pyproject.toml's
`filterwarnings`, whose first entry must stay "error")."""
import os
import subprocess
import sys

from gate.runner import LegResult

NAME = "suite"
ORDER = 10
TIMEOUT = 3600


def warnings_are_errors(repo):
    import tomllib

    with open(os.path.join(repo, "pyproject.toml"), "rb") as handle:
        options = tomllib.load(handle).get("tool", {}).get("pytest", {}).get("ini_options", {})
    filters = options.get("filterwarnings") or []
    return bool(filters) and filters[0] == "error"


def run(ctx):
    if not warnings_are_errors(ctx.repo):
        return LegResult(False, "the suite does not treat warnings as errors (pyproject.toml filterwarnings)")
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ctx.repo,
                                capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return LegResult(False, "the suite did not finish in %d s" % TIMEOUT)
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    summary = lines[-1].strip("= ") if lines else "no output (exit %d)" % result.returncode
    failing = [line for line in lines if line.startswith(("FAILED", "ERROR"))]
    return LegResult(result.returncode == 0, summary, failing[:30])
