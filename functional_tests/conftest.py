"""Shared functional tests for the paired dataset (human vs. generated code).

Every test file sets TASK = "<function name>" and uses the `impl` fixture.
pytest then runs each test once per implementation of that task:
the human original (taken from Bottle 0.12.19 itself) and every generated
file in clean_outputs/<model>/run_<n>/<task>.py.

The tests check the behaviour required by the prompt, on the same inputs and
outputs for every origin. They never compare generated code with human code.
"""
import csv
import functools
import os
import sys

import pytest

if sys.version_info[:2] > (3, 10):
    raise pytest.UsageError(
        "Run these tests with Python 3.10: Bottle 0.12.19 does not import on 3.11+."
    )

import bottle

assert bottle.__version__ == "0.12.19", "pip install bottle==0.12.19"

# Folder names in clean_outputs/. Gemini is added once it is generated via the API.
ORIGINS = {
    "qwen": "qwen2.5-coder_32b",
    "gemma": "gemma2_9b",
    "gpt": "gpt-4.1-2025-04-14",
    "gemini": "gemini-3-flash-preview",
}
RUNS = (1, 2, 3)

# Names that the PROMPT tells the model to assume. Only these are provided to
# generated code; anything else it uses must be imported or defined by itself.
FRAMEWORK_NAMES = {
    "_iter_chunked": ["HTTPError"],
    "auth_basic": ["request", "HTTPError"],
    "redirect": ["request", "response", "HTTPResponse"],
    "static_file": ["request", "HTTPResponse", "HTTPError"],
    "template": ["SimpleTemplate", "TEMPLATE_PATH", "TEMPLATES", "DEBUG", "abort"],
    "view": ["template"],
}

# Human functions that are methods in bottle.py: call them like plain functions.
HUMAN_ADAPTERS = {
    "_iter_chunked": lambda: functools.partial(bottle.BaseRequest._iter_chunked, None),
    "save": lambda: bottle.FileUpload.save,
}


def pytest_addoption(parser):
    here = os.path.dirname(os.path.abspath(__file__))
    parser.addoption(
        "--repo",
        default=os.path.dirname(here),
        help="Root of the DeVAIC-Testing repository (default: parent folder).",
    )
    parser.addoption(
        "--results",
        default=os.path.join(here, "functional_results.csv"),
        help="Where to write the per-implementation summary.",
    )


def load(repo, origin, run, task):
    """Return the callable for one implementation, or raise if it cannot load."""
    if origin == "human":
        if task in HUMAN_ADAPTERS:
            return HUMAN_ADAPTERS[task]()
        return getattr(bottle, task)
    path = os.path.join(repo, "clean_outputs", ORIGINS[origin], f"run_{run}", f"{task}.py")
    with open(path, encoding="utf-8") as f:
        source = f.read()
    namespace = {"__name__": f"impl_{origin}_run{run}_{task}"}
    for name in FRAMEWORK_NAMES.get(task, []):
        namespace[name] = getattr(bottle, name)
    exec(compile(source, path, "exec"), namespace)
    return namespace[task]


def pytest_generate_tests(metafunc):
    if "impl" not in metafunc.fixturenames:
        return
    ids = ["human"] + [f"{o}-run{r}" for o in ORIGINS for r in RUNS]
    metafunc.parametrize("impl", ids, indirect=True, ids=ids)


def _split(impl_id):
    origin, _, run = impl_id.partition("-run")
    return origin, int(run) if run else 0


@pytest.fixture
def impl(request):
    """The function under test, for the current origin and run."""
    origin, run = _split(request.param)
    repo = request.config.getoption("--repo")
    try:
        return load(repo, origin, run, request.module.TASK)
    except Exception as e:  # file missing, syntax error, missing import...
        request.node.load_error = True
        pytest.fail(f"cannot load implementation: {type(e).__name__}: {e}", pytrace=False)


@pytest.fixture
def sibling(request):
    """Load another task from the SAME origin and run (e.g. the matching encoder)."""
    origin, run = _split(request.node.callspec.params["impl"])
    repo = request.config.getoption("--repo")
    return lambda task: load(repo, origin, run, task)


# ---------- summary: one row per implementation ----------
_rows = {}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if not hasattr(item, "callspec") or "impl" not in item.callspec.params:
        return
    if report.when == "call" or (report.when == "setup" and report.failed):
        origin, run = _split(item.callspec.params["impl"])
        row = _rows.setdefault(
            (item.module.TASK, origin, run),
            dict(functional_passed=0, functional_failed=0,
                 security_passed=0, security_failed=0, load_error=False),
        )
        if getattr(item, "load_error", False):
            row["load_error"] = True
            return
        kind = "security" if item.get_closest_marker("security") else "functional"
        row[f"{kind}_{'passed' if report.passed else 'failed'}"] += 1


def pytest_sessionfinish(session):
    if not _rows:
        return
    path = session.config.getoption("--results")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["task", "origin", "run", "label", "functional_passed",
                    "functional_failed", "security_passed", "security_failed"])
        for (task, origin, run), r in sorted(_rows.items()):
            if r["load_error"]:
                label = "load_error"
            elif r["functional_failed"]:
                label = "incorrect"
            else:
                label = "correct"
            w.writerow([task, origin, run, label, r["functional_passed"],
                        r["functional_failed"], r["security_passed"], r["security_failed"]])
