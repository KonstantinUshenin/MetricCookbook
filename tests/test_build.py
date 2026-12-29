"""Real builds on a copy of the project.

Slow: every test copies the project and runs doit and Quarto in the copy.
What counts as written again is the time of each page in `_site/` and of each
figure in `figures/`. Quarto copies libraries and refreshes caches on every run,
so other files in `_site/` are not compared.
"""

from __future__ import annotations

import html
import os
import re
import shutil
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from scripts import build_tasks

ROOT = Path(__file__).resolve().parents[1]
HOME = "_site/index.html"
PAGE = "_site/pages/pipeline-check.html"
BCE_SAMPLE = "code_samples/pipeline-check/bce_numpy.py"
BCE_CURVE = "figures/pipeline-check/bce_curve.svg"
BCE_WIDGET = "figures/pipeline-check/interactive.html"
THRESHOLD_CURVE = "figures/pipeline-check/threshold_curve.svg"
MATHJAX = "../libs/mathjax/tex-chtml-full.js"
# What may be at the top of the site.
SITE_ENTRIES = {"index.html", "figures", "libs", "pages", "robots.txt", "search.json", "site_libs", "sitemap.xml"}
# Left out of every copy: version control, the environment, what the build makes, caches.
NOT_COPIED = (".git", ".venv", "_site", ".quarto", "figures")
CACHES = ("__pycache__", ".pytest_cache", ".ruff_cache")
IDLE_LIMIT_S = 2.0
EXTRA_PAGES = 12

pytestmark = pytest.mark.slow


@pytest.fixture(autouse=True)
def tools() -> None:
    if shutil.which("quarto") is None or not Path(_doit()).is_file():
        pytest.skip("this check needs quarto and doit on the PATH")


@pytest.fixture
def project(tmp_path: Path) -> Iterator[Path]:
    copy = tmp_path / "project"
    shutil.copytree(ROOT, copy, ignore=_ignore)
    yield copy
    shutil.rmtree(copy, ignore_errors=True)


def test_clean_build_publishes_pages_and_every_content_kind(project: Path) -> None:
    _build(project)

    assert set(os.listdir(project / "_site")) - SITE_ENTRIES == set()
    page = (project / PAGE).read_text(encoding="utf-8")

    # Text.
    assert "Binary cross-entropy is the loss of a classifier with two classes." in page
    # Mathematics, rendered by MathJax that comes from the site.
    assert 'class="math display"' in page
    assert re.findall(r'<script src="([^"]*mathjax[^"]*)"', page) == [MATHJAX]
    assert (project / "_site/pages" / MATHJAX).is_file()
    # Nothing is loaded from the Internet. The canonical address is a link, not a load.
    loaded = [
        tag
        for tag in re.findall(r"<(?:script|link)\b[^>]*>", page)
        if re.search(r'(?:src|href)="https?://', tag) and "canonical" not in tag
    ]
    assert loaded == []
    # The Python listing is the file, read and shown.
    assert _squashed(_code_block(page, "python")) == _squashed(_file(project, BCE_SAMPLE))
    # The Lean listing is the file, read and shown.
    assert _squashed(_code_block(page, "lean")) == _squashed(_file(project, "lean/pipeline-check/bce.lean"))
    # The plots are files that exist next to the page.
    images = re.findall(r'<img src="([^"]+)"', page)
    assert images == [
        "../figures/pipeline-check/bce_curve.svg",
        "../figures/pipeline-check/threshold_curve.svg",
    ]
    for image in images:
        assert (project / "_site/pages" / image).is_file(), image
    # The widget is on the page with its script.
    assert 'id="mc-bce-slider"' in page
    assert 'slider.addEventListener("input", show)' in page

    assert (project / HOME).is_file()


def test_only_what_changed_is_written_again(project: Path) -> None:
    _build(project)

    # Nothing changed: nothing is written.
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == []

    # One page changed: only that page.
    _edit(project / "index.qmd", project)
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == [HOME]

    # One figure input changed: its figures and the page that shows them, no other figure.
    _edit(project / BCE_SAMPLE, project)
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == sorted([PAGE, BCE_CURVE, BCE_WIDGET])

    # A shared input changed: every page.
    _edit(project / "_quarto.yml", project)
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == _every_page(project)

    # A page is added: its HTML is made, and every other page again, because the navigation lists it.
    added = project / "pages/part-i/added.qmd"
    added.write_text("---\ntitle: Added\n---\n\nA new page.\n", encoding="utf-8")
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == _every_page(project)

    # The text of the new page changed: only that page, the navigation being the same.
    _edit(added, project)
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == ["_site/pages/part-i/added.html"]

    # A page is retitled: the navigation of every page changed, so every page again.
    added.write_text("---\ntitle: Added later\n---\n\nA new page.\n", encoding="utf-8")
    _edit(added, project)
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == _every_page(project)

    # A figure file is gone: its script runs again and makes all its files, before the page.
    (project / BCE_CURVE).unlink()
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == sorted([PAGE, BCE_CURVE, BCE_WIDGET])

    # A page in the site is gone: it is written again, and nothing else.
    (project / PAGE).unlink()
    before = _outputs(project)
    _build(project)
    assert _rewritten(before, _outputs(project)) == [PAGE]
    assert THRESHOLD_CURVE not in _rewritten(before, _outputs(project))


def test_the_sidebar_lists_every_page_of_the_part(project: Path) -> None:
    _build(project)
    part_page = (project / "_site/pages/part-i/index.html").read_text(encoding="utf-8")
    linked = {os.path.normpath(os.path.join("pages/part-i", link)) for link in _sidebar_links(part_page)}
    pages_of_the_part = [
        page.target.removeprefix("_site/")
        for page in build_tasks.pages(project)
        if page.source.startswith("pages/part-i/")
    ]
    assert pages_of_the_part
    assert sorted(pages_of_the_part) == sorted(linked)


def test_output_without_a_source_is_removed(project: Path) -> None:
    _build(project)
    short_lived = project / "pages/short-lived.qmd"
    short_lived.write_text("---\ntitle: Short-lived\n---\n\nHere for a moment.\n")
    orphan = project / "_site/figures/nobody/made-this.svg"
    orphan.parent.mkdir(parents=True)
    orphan.write_text("<svg/>\n")
    _build(project)
    assert (project / "_site/pages/short-lived.html").is_file()

    short_lived.unlink()
    before = _outputs(project)
    result = _build(project)
    assert not (project / "_site/pages/short-lived.html").exists()
    assert not orphan.exists()
    assert "prune: removed _site/pages/short-lived.html" in result.stdout
    # The navigation changed with the page, so every page is written again.
    assert _rewritten(before, _outputs(project)) == _every_page(project)

    # Nothing to remove: the step does not run.
    before = _outputs(project)
    result = _build(project)
    assert "-- prune" in result.stdout
    assert _rewritten(before, _outputs(project)) == []


def test_a_broken_page_fails_the_build_and_names_the_file(project: Path) -> None:
    _build(project)
    broken = project / "pages/broken.qmd"

    # A file the page shows does not exist.
    broken.write_text(
        "---\ntitle: Broken\n---\n\n{{< include /code_samples/pipeline-check/missing.py >}}\n"
    )
    before = _outputs(project)
    result = _run(project, "site")
    assert result.returncode != 0
    assert "code_samples/pipeline-check/missing.py" in result.stdout + result.stderr
    assert not (project / "_site/pages/broken.html").exists()
    assert _rewritten(before, _outputs(project)) == []

    # The page itself cannot be read.
    broken.write_text("---\ntitle: [unterminated\n---\n\nText\n")
    result = _run(project, "site")
    assert result.returncode != 0
    assert "pages/broken.qmd" in result.stdout + result.stderr
    assert not (project / "_site/pages/broken.html").exists()
    # The new page changed the navigation, so the other pages are written again, and none is lost.
    assert _rewritten(before, _outputs(project)) == [
        target for target in _every_page(project) if target != "_site/pages/broken.html"
    ]


def test_code_on_a_page_is_shown_and_never_run(project: Path) -> None:
    marker = project / "the-code-ran"
    (project / "pages/with-code.qmd").write_text(
        "---\ntitle: With code\n---\n\n"
        "```{.python}\nfrom pathlib import Path\nPath('the-code-ran').write_text('ran')\n```\n"
    )
    _build(project)
    assert not marker.exists()
    page = (project / "_site/pages/with-code.html").read_text(encoding="utf-8")
    assert "the-code-ran" in page


def test_clean_leaves_nothing_and_the_next_build_is_complete(project: Path) -> None:
    _build(project)
    result = _run(project, "clean")
    assert result.returncode == 0, result.stdout + result.stderr
    assert sorted(name for name in os.listdir(project) if name in {*_site_and_figures(), ".quarto"}) == []
    assert not (project / ".quarto").exists()

    for number in range(EXTRA_PAGES):
        (project / f"pages/extra-{number:02}.qmd").write_text(
            f"---\ntitle: Extra {number}\n---\n\nPage {number}.\n"
        )
    start = time.monotonic()
    _build(project)
    full = time.monotonic() - start
    for number in range(EXTRA_PAGES):
        assert (project / f"_site/pages/extra-{number:02}.html").is_file()
    assert (project / PAGE).is_file()
    assert (project / THRESHOLD_CURVE).is_file()

    # Rebuilding one page takes under a quarter of a clean build.
    _edit(project / "pages/extra-03.qmd", project)
    before = _outputs(project)
    start = time.monotonic()
    _build(project)
    one = time.monotonic() - start
    assert _rewritten(before, _outputs(project)) == ["_site/pages/extra-03.html"]
    assert one < 0.25 * full, f"one page took {one:.2f} s and a clean build {full:.2f} s"


def test_a_run_with_nothing_to_do_is_quick(project: Path) -> None:
    _build(project)
    start = time.monotonic()
    _build(project)
    idle = time.monotonic() - start
    assert idle < IDLE_LIMIT_S, f"a run with nothing to do took {idle:.2f} s"


def test_the_test_task_fails_when_a_check_fails(project: Path) -> None:
    shutil.rmtree(project / "tests")
    (project / "tests").mkdir()
    (project / "tests/test_failing.py").write_text(
        "def test_fails() -> None:\n    assert len('ab') == 3, 'made to fail'\n"
    )
    result = _run(project, "test")
    assert result.returncode != 0
    output = result.stdout + result.stderr
    assert "All checks passed!" in output
    assert "test_failing.py::test_fails" in output
    assert "1 failed" in output

    (project / "bad_style.py").write_text("import os\n")
    result = _run(project, "test")
    assert result.returncode != 0
    output = result.stdout + result.stderr
    assert "bad_style.py" in output
    assert "F401" in output
    assert "1 failed" not in output


def _doit() -> str:
    found = shutil.which("doit")
    if found:
        return found
    return str(Path(sys.executable).parent / ("doit.exe" if os.name == "nt" else "doit"))


def _ignore(directory: str, names: list[str]) -> list[str]:
    if Path(directory).resolve() == ROOT:
        return sorted(
            name
            for name in names
            if name in NOT_COPIED or name in CACHES or name.startswith(".doit.db")
        )
    return sorted(name for name in names if name in CACHES or name.endswith(".pyc"))


def _run(project: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    # A virtual environment of the caller would only add noise.
    environment = {
        name: value
        for name, value in os.environ.items()
        if name not in ("VIRTUAL_ENV", "PYTEST_CURRENT_TEST")
    }
    return subprocess.run(
        [_doit(), *arguments],
        cwd=project,
        env=environment,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
        check=False,
    )


def _build(project: Path) -> subprocess.CompletedProcess[str]:
    result = _run(project, "site")
    assert result.returncode == 0, "the build failed:\n" + _tail(result)
    return result


def _tail(result: subprocess.CompletedProcess[str]) -> str:
    lines = (result.stdout + result.stderr).strip().splitlines()[-25:]
    return "\n".join("  " + line for line in lines) or "  (no output)"


def _site_and_figures() -> set[str]:
    return {"_site", "figures"}


def _every_page(project: Path) -> list[str]:
    """Every page of the copy, as it is named in `_site/`."""
    return sorted(page.target for page in build_tasks.pages(project))


def _sidebar_links(page: str) -> list[str]:
    """The addresses the sidebar of a built page links to, as they are written."""
    start = page.find('id="quarto-sidebar"')
    assert start >= 0, "the page has no sidebar"
    return re.findall(r'<a\b[^>]*href="([^"]*)"', page[start : page.find("<content", start)])


def _outputs(project: Path) -> dict[str, int]:
    """The time of every page of the site and of every figure."""
    names = [page.target for page in build_tasks.pages(project)]
    names += [output for item in build_tasks.figure_scripts(project) for output in item.outputs]
    return {
        name: (project / name).stat().st_mtime_ns
        for name in names
        if (project / name).is_file()
    }


def _rewritten(before: dict[str, int], after: dict[str, int]) -> list[str]:
    return sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))


def _edit(path: Path, project: Path) -> None:
    """Add an empty line to a file and make it newer than everything that was built."""
    with path.open("a", encoding="utf-8") as stream:
        stream.write("\n")
    newest = max(_outputs(project).values(), default=0)
    stamp = max(path.stat().st_mtime, newest / 1_000_000_000 + 10)
    os.utime(path, (stamp, stamp))


def _file(project: Path, name: str) -> str:
    return (project / name).read_text(encoding="utf-8")


def _code_block(page: str, language: str) -> str:
    """The first listing on the page that is for `language`, as Quarto marks its class."""
    wanted = [
        classes
        for classes in re.findall(r'<pre class="([^"]*)"', page)
        if language in classes.split()
    ]
    assert wanted, f"no listing for {language!r}"
    block = re.search(rf'<pre class="{re.escape(wanted[0])}"[^>]*>(.*?)</pre>', page, re.DOTALL)
    assert block
    return block.group(1)


def _squashed(text: str) -> str:
    """Text without tags, entities or spaces, so that a listing and its file compare equal.

    The highlighting of Quarto splits the code into many elements, so spaces
    cannot be compared.
    """
    return "".join(html.unescape(re.sub(r"<[^>]+>", "", text)).split())
