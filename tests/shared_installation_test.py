"""The shared installation (K13, liqref-shared-installation): one command installs into a directory, one starts the
program from it. The install and the start are tried on a made-up repository that holds the two commands as they are
in the tree under test, with a stand-in for pixi first on the PATH; the real `scripts/quicknxs --version` with an
empty home; the document and the ignore file. No test needs the facility or the network. Every name, path and
version here is made up.
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(REPO, "scripts", "install_shared.py")
START = os.path.join(REPO, "scripts", "quicknxs-shared")
ORIGIN = "https://made.up/quicknxs.git"
STRANGE = "made up $tree"  # a space and a `$`

SMALL_PROGRAM = r'''#!/usr/bin/env python
import json, os, sys
print(json.dumps({"argv": sys.argv[1:], "isolated": sys.flags.isolated, "no_user_site": sys.flags.no_user_site,
                  "ignore_environment": sys.flags.ignore_environment, "path": sys.path,
                  "CONDA_PREFIX": os.environ.get("CONDA_PREFIX"),
                  "PATH": os.environ.get("PATH", "").split(os.pathsep)[0],
                  "MADE_UP": os.environ.get("MADE_UP_ACTIVATED"), "MPLCONFIGDIR": os.environ.get("MPLCONFIGDIR")}))
'''
VERSION_PY = 'try:\n    from ._version import __version__\nexcept ImportError:\n    __version__ = "1.0.0.dev0"\n' \
             'str_version = __version__\n'

STANDIN = r'''#!{python}
import json, os, sys
with open(os.environ["STANDIN_LOG"], "a") as handle:
    handle.write(json.dumps({{"argv": sys.argv[1:], "cwd": os.getcwd(), "cache": os.environ.get("PIXI_CACHE_DIR")}})
                 + "\n")
if sys.argv[1:] == ["--version"]:
    print("pixi 0.0.0-made-up")
    sys.exit(0)
if os.environ.get("STANDIN_EXIT"):
    sys.exit(int(os.environ["STANDIN_EXIT"]))
here = os.getcwd()
cache = os.environ["PIXI_CACHE_DIR"]
if os.environ.get("STANDIN_OUTSIDE"):
    cache = os.path.join(os.path.dirname(here), "beside-cache")
envs = os.path.join(cache, "envs", "made-up-environment", "envs")
env = os.path.join(envs, "default")
for part in ("bin", "conda-meta", os.path.join("etc", "conda", "activate.d")):
    os.makedirs(os.path.join(env, part))
os.symlink({interpreter!r}, os.path.join(env, "bin", "python"))
for number in range(3):
    path = os.path.join(env, "conda-meta", "made-up-%d.json" % number)
    with open(path, "w") as handle:
        handle.write("{{}}")
    os.chmod(path, 0o600)
fc_cache = os.path.join(env, "bin", "fc-cache")
with open(fc_cache, "w") as handle:
    handle.write("#!/bin/sh\necho built > \"$(dirname \"$0\")/../fc-cache-ran\"\n")
os.chmod(fc_cache, 0o755)
tool = os.path.join(env, "bin", "made-up-tool")
with open(tool, "w") as handle:
    handle.write("#!/bin/sh\n")
os.chmod(tool, 0o700)
shared = os.path.join(env, "share-made-up")
os.makedirs(shared)
os.chmod(shared, 0o2775)
site = os.path.join(env, "lib", "python3.99", "site-packages", "made_up_package")
os.makedirs(site)
with open(os.path.join(site, "__init__.py"), "w") as handle:
    handle.write("MADE_UP = 1\n")
with open(os.path.join(env, "etc", "conda", "activate.d", "made-up.sh"), "w") as handle:
    handle.write('export MADE_UP_ACTIVATED="$CONDA_PREFIX/made-up"\n')
os.makedirs(os.path.join(here, ".pixi"), exist_ok=True)
os.symlink(envs, os.path.join(here, ".pixi", "envs"))
with open(os.path.join(here, "quicknxs", "_version.py"), "w") as handle:
    handle.write('__version__ = "1.2.3.dev4"\n')
if os.environ.get("STANDIN_TOUCH_LOCK"):
    with open(os.path.join(here, "pixi.lock"), "ab") as handle:
        handle.write(b"x")
'''


def _git(*args, cwd):
    return subprocess.run(["git", "-c", "user.name=made-up", "-c", "user.email=made-up@example.invalid"] + list(args),
                          cwd=str(cwd), capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def made_up(tmp_path):
    """A made-up checkout holding the two commands under test, and a stand-in for pixi first on the PATH."""
    checkout = tmp_path / "checkout"
    (checkout / "scripts").mkdir(parents=True)
    (checkout / "quicknxs").mkdir()
    shutil.copy(INSTALL, str(checkout / "scripts" / "install_shared.py"))
    shutil.copy(START, str(checkout / "scripts" / "quicknxs-shared"))
    (checkout / "scripts" / "quicknxs").write_text(SMALL_PROGRAM)
    (checkout / "quicknxs" / "__init__.py").write_text("")
    (checkout / "quicknxs" / "version.py").write_text(VERSION_PY)
    (checkout / "pixi.lock").write_text("made up: a lock\n")
    _git("init", "-q", cwd=checkout)
    _git("add", ".", cwd=checkout)
    _git("commit", "-q", "-m", "made up", cwd=checkout)
    _git("tag", "v1.2.0", cwd=checkout)
    _git("remote", "add", "origin", ORIGIN, cwd=checkout)
    standin = tmp_path / "standin"
    standin.mkdir()
    pixi = standin / "pixi"
    pixi.write_text(STANDIN.format(python=sys.executable, interpreter=sys.executable))
    pixi.chmod(0o755)
    log = tmp_path / "standin.log"
    env = dict(os.environ, PATH=str(standin) + os.pathsep + os.environ.get("PATH", ""), STANDIN_LOG=str(log),
               PIXI_CACHE_DIR=str(tmp_path / "the-callers-cache"))
    for name in ("STANDIN_EXIT", "STANDIN_OUTSIDE", "STANDIN_TOUCH_LOCK", "PYTHONPATH"):
        env.pop(name, None)
    return checkout, env, log


def _install(checkout, env, *arguments, umask=-1):
    command = [sys.executable, str(checkout / "scripts" / "install_shared.py")] + [str(a) for a in arguments]
    return subprocess.run(command, env=env, capture_output=True, text=True, timeout=300, umask=umask)


def _calls(log):
    return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []


def _state(path):
    """What stands at ``path`` (not followed), and, for a directory, its names."""
    if os.path.islink(str(path)):
        return ("link", os.readlink(str(path)))
    if path.is_dir():
        return ("directory", sorted(os.listdir(str(path))))
    if path.exists():
        return ("file", path.read_bytes())
    return ("absent",)


# ------------------------------------------------------------------------------------------------ T1
@pytest.mark.timeout(300)
def test_the_install_refuses_before_it_makes_anything(made_up, tmp_path):
    """T1 (B1): each refusal: exit 2, one line on the standard error, pixi not called, the directory and its parent
    as they were; an untracked file in the checkout is no refusal."""
    checkout, env, log = made_up
    target = tmp_path / "target"
    git = os.path.dirname(shutil.which("git"))
    only_git = tmp_path / "only-git"
    only_git.mkdir()
    os.symlink(shutil.which("git"), str(only_git / "git"))
    empty = tmp_path / "empty"
    empty.mkdir()
    link = tmp_path / "a-link"
    os.symlink(str(empty), str(link))
    a_file = tmp_path / "a-file"
    a_file.write_text("made up")
    full = tmp_path / "full"
    full.mkdir()
    (full / "one").write_text("made up")
    cases = [((), env), ((target, tmp_path / "other"), env),
             ((target,), dict(env, PATH=str(only_git))),  # no pixi
             ((target,), dict(env, PATH=env["PATH"].split(os.pathsep)[0])),  # no git
             ((link,), env), ((a_file,), env), ((full,), env),
             ((tmp_path / "no-parent" / "target",), env), ((checkout / "inside",), env)]
    assert git and os.listdir(str(empty)) == [] and os.listdir(str(full)) == ["one"]
    for arguments, case_env in cases:
        watched = [tmp_path / "target", link, a_file, full, empty, tmp_path / "no-parent", checkout / "inside"]
        before = [_state(path) for path in watched]
        done = _install(checkout, case_env, *arguments)
        assert done.returncode == 2 and len(done.stderr.strip().splitlines()) == 1, (arguments, done.stderr)
        assert _calls(log) == [] and [_state(path) for path in watched] == before, arguments
    (checkout / "pixi.lock").write_text("made up: changed\n")  # a tracked file changed
    done = _install(checkout, env, target)
    assert done.returncode == 2 and not target.exists() and _calls(log) == []
    _git("checkout", "--", "pixi.lock", cwd=checkout)
    (checkout / "untracked.txt").write_text("made up")  # an untracked file is no change
    done = _install(checkout, env, target)
    assert done.returncode == 0, done.stderr


# ------------------------------------------------------------------------------------------------ T2
def _walk(top):
    for root, dirs, files in os.walk(str(top)):
        for name in dirs + files:
            yield os.path.join(root, name)
    yield str(top)


@pytest.mark.timeout(300)
def test_what_the_install_makes(made_up, tmp_path):
    """T2 (B2): into a directory not there, named with a space and a `$`: the checkout's commit, detached; pixi once,
    `install --locked`, in the directory, its cache inside it; the origin's URL, or no remote, and no path of the
    checkout in the clone's configuration; the modes over the tree; the bytecode; the record; the lines printed; a
    failing environment, a changed lock, an environment outside: exit 1, no record."""
    import hashlib

    checkout, env, log = made_up
    commit = _git("rev-parse", "HEAD", cwd=checkout)
    target = tmp_path / STRANGE
    # an installer whose umask leaves nothing to the group (S5): the clone's own files are made 600, its directories 700
    done = _install(checkout, env, target, umask=0o077)
    assert done.returncode == 0, done.stderr
    assert _git("rev-parse", "HEAD", cwd=target) == commit
    assert _git("rev-parse", "--abbrev-ref", "HEAD", cwd=target) == "HEAD"  # detached
    installs = [call for call in _calls(log) if call["argv"] != ["--version"]]
    assert installs == [{"argv": ["install", "--locked"], "cwd": os.path.realpath(str(target)),
                         "cache": os.path.join(str(target), ".cache")}], installs
    assert _git("remote", "get-url", "origin", cwd=target) == ORIGIN
    config = (target / ".git" / "config").read_text()
    assert str(checkout) not in config and os.path.realpath(str(checkout)) not in config
    env_dir = target / ".pixi" / "envs" / "default"
    made = {env_dir / "conda-meta" / "made-up-0.json": 0o600, env_dir / "bin" / "made-up-tool": 0o700,
            env_dir / "share-made-up": 0o2775}
    assert all(os.path.exists(str(path)) for path in made)  # the stand-in made them (its modes are in STANDIN)
    for path in _walk(target):
        mode = os.lstat(path).st_mode
        if stat.S_ISLNK(mode):
            continue
        assert mode & stat.S_IRGRP and not mode & (stat.S_IWGRP | stat.S_IWOTH), (path, oct(mode))
        if stat.S_ISDIR(mode) or mode & stat.S_IXUSR:
            assert mode & stat.S_IXGRP, (path, oct(mode))
    assert os.stat(str(env_dir / "share-made-up")).st_mode & stat.S_ISGID
    assert os.stat(str(env_dir / "bin" / "made-up-tool")).st_mode & stat.S_IXGRP
    assert [name for name in os.listdir(str(target / "quicknxs" / "__pycache__")) if name.startswith("version.")]
    # the environment's site-packages too (G1: a start by the installer wrote the bytecode of packages that ship none)
    made_up_package = env_dir / "lib" / "python3.99" / "site-packages" / "made_up_package" / "__pycache__"
    assert made_up_package.is_dir() and [name for name in os.listdir(str(made_up_package)) if name.endswith(".pyc")]
    # and fontconfig's cache built by the environment's own fc-cache (G1: a start by the installer wrote it)
    assert (env_dir / "fc-cache-ran").is_file()
    record = json.loads((target / "INSTALLED.json").read_text())
    mode = os.stat(str(target / "INSTALLED.json")).st_mode
    assert mode & stat.S_IRGRP and not mode & (stat.S_IWGRP | stat.S_IWOTH)
    assert record["commit"] == commit and record["version"] == "1.2.3.dev4" and record["pixi"] == "pixi 0.0.0-made-up"
    assert re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(\+00:00|Z)$", record["installed"]), record["installed"]
    assert record["lock_sha256"] == hashlib.sha256((checkout / "pixi.lock").read_bytes()).hexdigest()
    assert record["origin"] == ORIGIN
    last = "\n".join(done.stdout.strip().splitlines()[-4:])
    assert os.path.realpath(str(target)) in last and "1.2.3.dev4" in last and commit in last
    assert os.path.join(os.path.realpath(str(target)), "scripts", "quicknxs-shared") in last
    # no origin: no remote
    _git("remote", "remove", "origin", cwd=checkout)
    bare = tmp_path / "no-origin"
    assert _install(checkout, env, bare).returncode == 0
    assert _git("remote", cwd=bare) == "" and str(checkout) not in (bare / ".git" / "config").read_text()
    assert json.loads((bare / "INSTALLED.json").read_text())["origin"] is None
    # failures: no record, the directory left
    for name, extra, says in (("exit", {"STANDIN_EXIT": "3"}, "environment"), ("lock", {"STANDIN_TOUCH_LOCK": "1"}, ""),
                              ("outside", {"STANDIN_OUTSIDE": "1"}, "")):
        failing = tmp_path / ("failing-" + name)
        done = _install(checkout, dict(env, **extra), failing)
        assert done.returncode == 1 and failing.is_dir() and not (failing / "INSTALLED.json").exists(), name
        assert says in done.stderr, done.stderr


# ------------------------------------------------------------------------------------------------ T3
@pytest.fixture
def installed(made_up, tmp_path):
    checkout, env, log = made_up
    target = tmp_path / STRANGE
    done = _install(checkout, env, target)
    assert done.returncode == 0, done.stderr
    return target, env, log


def _start(target, env, *arguments, cwd):
    return subprocess.run([str(target / "scripts" / "quicknxs-shared")] + list(arguments), env=env, cwd=str(cwd),
                          capture_output=True, text=True, timeout=120)


@pytest.mark.timeout(300)
def test_the_start(installed, tmp_path):
    """T3 (B3, B5): the arguments as given; isolated; the environment's variables and activation; MPLCONFIGDIR; a
    PYTHONPATH and a working directory not used; the caller's MPLCONFIGDIR kept; --version, and a tree changed after;
    a tree without its record or its python refused; no pixi, no git, no network; nothing written into the tree."""
    target, env, log = installed
    after_install = sorted(_walk(target))
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    base = dict(env, HOME=str(home))
    base.pop("MPLCONFIGDIR", None)
    done = _start(target, base, "--instrument", "ref_l", "a made-up file", cwd=elsewhere)
    assert done.returncode == 0, done.stderr
    seen = json.loads(done.stdout)
    environment = os.path.join(os.path.realpath(str(target)), ".pixi", "envs", "default")
    assert seen["argv"] == ["--instrument", "ref_l", "a made-up file"]
    assert (seen["isolated"], seen["no_user_site"], seen["ignore_environment"]) == (1, 1, 1)
    assert os.path.realpath(seen["CONDA_PREFIX"]) == os.path.realpath(environment)
    assert os.path.realpath(seen["PATH"]) == os.path.realpath(os.path.join(environment, "bin"))
    assert seen["MADE_UP"] == seen["CONDA_PREFIX"] + "/made-up"
    assert seen["MPLCONFIGDIR"] == os.path.join(str(home), ".quicknxs", "matplotlib")
    pythonpath = tmp_path / "made-up-pythonpath"
    pythonpath.mkdir()
    done = _start(target, dict(base, PYTHONPATH=str(pythonpath)), cwd=elsewhere)
    seen = json.loads(done.stdout)
    assert str(pythonpath) not in seen["path"] and str(elsewhere) not in seen["path"] and "" not in seen["path"]
    done = _start(target, dict(base, MPLCONFIGDIR=str(tmp_path / "callers-mpl")), cwd=elsewhere)
    assert json.loads(done.stdout)["MPLCONFIGDIR"] == str(tmp_path / "callers-mpl")
    record = json.loads((target / "INSTALLED.json").read_text())
    done = _start(target, base, "--version", cwd=elsewhere)
    assert done.returncode == 0 and done.stdout.strip() == "QuickNXS 1.2.3.dev4 (commit %s, installed %s)" % (
        record["commit"][:12], record["installed"][:10]), done.stdout
    # B5: no pixi, no git, no network
    marks = tmp_path / "marks"
    marks.mkdir()
    for tool in ("pixi", "git"):
        standin = marks / tool
        standin.write_text("#!/bin/sh\necho %s >> %s\n" % (tool, str(marks / "called")))
        standin.chmod(0o755)
    blocked = dict(base, PATH=str(marks) + os.pathsep + env["PATH"], http_proxy="http://127.0.0.1:9",
                   https_proxy="http://127.0.0.1:9", all_proxy="http://127.0.0.1:9")
    assert _start(target, blocked, "--version", cwd=elsewhere).returncode == 0
    assert _start(target, blocked, cwd=elsewhere).returncode == 0
    assert not (marks / "called").exists()
    assert sorted(_walk(target)) == after_install  # nothing written into the tree by the starts
    # the tree changed after the install
    version_file = target / "quicknxs" / "_version.py"
    original = version_file.read_text()
    version_file.chmod(0o644)
    version_file.write_text('__version__ = "9.9.9"\n')
    done = _start(target, base, "--version", cwd=elsewhere)
    assert done.returncode == 1 and "1.2.3.dev4" in done.stdout + done.stderr and "9.9.9" in done.stdout + done.stderr
    version_file.write_text(original)
    # without the record; without the environment's python
    record_file = target / "INSTALLED.json"
    record_file.rename(target / "INSTALLED.aside")
    done = _start(target, base, cwd=elsewhere)
    assert done.returncode == 1 and len(done.stderr.strip().splitlines()) == 1 and done.stdout == ""
    (target / "INSTALLED.aside").rename(record_file)
    python = target / ".pixi" / "envs" / "default" / "bin" / "python"
    os.rename(str(python), str(python) + ".aside")
    done = _start(target, base, cwd=elsewhere)
    assert done.returncode == 1 and len(done.stderr.strip().splitlines()) == 1 and done.stdout == ""


# ------------------------------------------------------------------------------------------------ T4, T5
@pytest.mark.timeout(120)
def test_the_program_prints_its_version(tmp_path):
    """T4 (B4): the real scripts/quicknxs --version, the home an empty directory: one line, QuickNXS and the tree's
    version, exit 0; the home still empty."""
    import quicknxs.version

    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home))
    for name in ("XDG_CONFIG_HOME", "XDG_CACHE_HOME", "MPLCONFIGDIR"):
        env.pop(name, None)
    done = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "quicknxs"), "--version"], env=env,
                          capture_output=True, text=True, timeout=100)
    assert done.returncode == 0 and done.stdout == "QuickNXS %s\n" % quicknxs.version.str_version, (done.stdout,
                                                                                                   done.stderr[-500:])
    assert os.listdir(str(home)) == []


@pytest.mark.timeout(60)
def test_the_document_and_the_ignore_file():
    """T5 (B6, scope 4): the document names both commands, and each absolute path in it is under /path/to/; the
    ignore file holds .cache/ and INSTALLED.json at the top level, and not a .cache below it."""
    with open(os.path.join(REPO, "doc", "shared-installation.md"), encoding="utf-8") as handle:
        text = handle.read()
    assert "scripts/install_shared.py" in text and "quicknxs-shared" in text
    paths = re.findall(r"(?<![\w.~])/[A-Za-z_][\w./-]*", text)
    assert paths and all(path.startswith("/path/to/") for path in paths), [p for p in paths if
                                                                         not p.startswith("/path/to/")]

    def ignored(path):
        return subprocess.run(["git", "check-ignore", "-q", path], cwd=REPO).returncode == 0

    assert ignored(".cache/x") and ignored("INSTALLED.json") and not ignored("doc/.cache/x")
