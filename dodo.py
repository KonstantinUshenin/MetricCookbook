"""The tasks that build the site. README.md says how to run them.

The names and rules of the tasks are in
specs/002-incremental-site-build/contracts/doit-tasks.md. Finding the pages and
the figure scripts is done in scripts/build_tasks.py.
"""

from __future__ import annotations

import shutil
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

from doit.tools import config_changed

from scripts import build_tasks

ROOT = Path(__file__).parent.resolve()
GENERATED_DIRS = (build_tasks.SITE_DIR, build_tasks.QUARTO_CACHE_DIR)

DOIT_CONFIG = {"default_tasks": ["site"]}


def task_render() -> Iterator[dict]:
    """Render the pages whose inputs changed, or whose navigation did."""
    navigation = config_changed(build_tasks.navigation_signature(ROOT))
    for task in _found(build_tasks.render_tasks):
        yield {**task, "uptodate": [navigation]}


def task_figure() -> Iterator[dict]:
    """Make the figures whose inputs changed."""
    yield from _found(build_tasks.figure_tasks)


def _found(make: Callable[[Path], list[dict]]) -> Iterator[dict]:
    """Hand over the tasks, or end with one line when a file breaks the rules."""
    try:
        yield from make(ROOT)
    except build_tasks.BuildError as error:
        sys.exit(f"The build cannot read the project: {error}")


def task_prune() -> dict:
    """Remove the output of pages and files whose source is gone."""
    return {
        "actions": [(build_tasks.remove_stale, [ROOT])],
        "uptodate": [(build_tasks.nothing_to_prune, [ROOT])],
        # doit keeps what a Python action prints to itself unless told not to.
        "io": {"capture": False},
        "clean": [
            *((shutil.rmtree, [str(ROOT / name), True]) for name in GENERATED_DIRS),
        ],
    }


def task_figures() -> dict:
    """Every figure, each one only when its inputs changed."""
    return {
        "actions": None,
        "task_dep": [f"figure:{task['name']}" for task in build_tasks.figure_tasks(ROOT)],
    }


def task_pages() -> dict:
    """Every page whose inputs changed, then the removal of stale output."""
    return {
        "actions": None,
        "task_dep": [f"render:{task['name']}" for task in build_tasks.render_tasks(ROOT)]
        + ["prune"],
    }


def task_site() -> dict:
    """Build the site: the figures, then the pages."""
    return {"actions": None, "task_dep": ["figures", "pages"]}


def task_test() -> dict:
    """Run the code style check, then the tests."""
    return {
        "actions": [
            [sys.executable, "-m", "ruff", "check", "."],
            [sys.executable, "-m", "pytest"],
        ],
        "uptodate": [False],
    }


def task_all() -> dict:
    """Run the checks, make the figures, build the site."""
    return {"actions": None, "task_dep": ["test", "figures", "site"]}


def task_preview() -> dict:
    """Serve the site at http://127.0.0.1:4321 until it is stopped."""
    return {
        "actions": [(build_tasks.run_quarto, [ROOT, "preview", "--no-browser"])],
        "task_dep": ["figures"],
        "uptodate": [False],
    }
