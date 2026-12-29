"""Check that the build finds the right pages, inputs and figure scripts.

Fast: it works on small folders made for the test and on the real project
without building anything.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts import build_tasks
from scripts.build_tasks import BuildError

ROOT = Path(__file__).resolve().parents[1]

PAGE_WITH_EVERYTHING = (
    "---\ntitle: One\n---\n\n"
    "{{< include /code_samples/x.py >}}\n\n"
    "![](/figures/f/a.svg)\n\n"
    "![pic](img/pic.png \"A title\")\n\n"
    "![elsewhere](https://example.org/x.png)\n"
)


def _make(root: Path, /, **files: str) -> None:
    """Write files given as `folder/name = content`."""
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def test_page_inputs_are_what_the_page_shows(tmp_path: Path) -> None:
    _make(
        tmp_path,
        **{
            "_quarto.yml": "project: {}\n",
            "pages/_metadata.yml": "lang: en\n",
            "pages/a/one.qmd": PAGE_WITH_EVERYTHING,
            "code_samples/x.py": "x = 1\n",
            "figures/f/a.svg": "<svg/>\n",
            "pages/a/img/pic.png": "not really a picture\n",
            "pages/index.qmd": "---\ntitle: I\n---\nHome\n",
        },
    )
    by_source = {page.source: page for page in build_tasks.pages(tmp_path)}
    assert sorted(by_source) == ["pages/a/one.qmd", "pages/index.qmd"]

    page = by_source["pages/a/one.qmd"]
    assert sorted(page.includes) == ["code_samples/x.py"]
    assert sorted(page.images) == ["figures/f/a.svg", "pages/a/img/pic.png"]
    assert sorted(page.shared) == ["_quarto.yml", "pages/_metadata.yml"]
    assert sorted(page.inputs) == sorted(
        {"pages/a/one.qmd", *page.includes, *page.images, *page.shared}
    )
    assert page.target == "_site/pages/a/one.html"
    assert page.name == "pages/a/one"

    home = by_source["pages/index.qmd"]
    assert home.name == "pages/index"
    assert home.target == "_site/pages/index.html"


def test_shared_inputs_are_the_shared_files_and_the_metadata_on_the_way_down(
    tmp_path: Path,
) -> None:
    _make(
        tmp_path,
        **{
            "_quarto.yml": "project: {}\n",
            "_variables.yml": "version: 1\n",
            "theme.scss": "body {}\n",
            "literature/references.bib": "@book{a}\n",
            "_metadata.yml": "lang: en\n",
            "pages/_metadata.yml": "title: Pages\n",
            "pages/a/b/deep/_metadata.yml": "title: Deep\n",
            "pages/not-mine/_metadata.yml": "title: Another branch\n",
            "pages/a/b/deep/page.qmd": "Text\n",
        },
    )
    (page,) = build_tasks.pages(tmp_path)
    assert sorted(page.shared) == [
        "_metadata.yml",
        "_quarto.yml",
        "_variables.yml",
        "literature/references.bib",
        "pages/_metadata.yml",
        "pages/a/b/deep/_metadata.yml",
        "theme.scss",
    ]


def test_an_include_inside_a_code_block_is_an_input(tmp_path: Path) -> None:
    # The way a page shows a code file: inside a fenced block, where Quarto still runs the shortcode.
    _make(
        tmp_path,
        **{
            "pages/one.qmd": (
                "```{.python}\n{{< include /code_samples/x.py >}}\n```\n"
            ),
            "code_samples/x.py": "x = 1\n",
        },
    )
    (page,) = build_tasks.pages(tmp_path)
    assert page.includes == ("code_samples/x.py",)
    assert page.images == ()


def test_an_image_inside_a_code_block_is_only_text(tmp_path: Path) -> None:
    _make(
        tmp_path,
        **{
            "pages/one.qmd": "```\n![not an image](no.svg)\n```\n\n![a](pic.svg#fragment)\n",
            "pages/pic.svg": "<svg/>\n",
        },
    )
    (page,) = build_tasks.pages(tmp_path)
    assert page.includes == ()
    assert page.images == ("pages/pic.svg",)


def test_an_address_outside_the_project_is_named(tmp_path: Path) -> None:
    _make(tmp_path, **{"pages/one.qmd": "![outside](../../outside.png)\n"})
    with pytest.raises(BuildError) as caught:
        build_tasks.pages(tmp_path)
    message = str(caught.value)
    assert "pages/one.qmd" in message
    assert "../../outside.png" in message


def test_a_figure_script_is_read_without_running(tmp_path: Path) -> None:
    _make(
        tmp_path,
        **{
            "plots/f/make.py": (
                '"""A figure script that must not run when the build starts."""\n'
                'INPUTS = ["code_samples/x.py"]\n'
                'OUTPUTS = ["figures/f/a.svg", "figures/f/b.html"]\n'
                "\n"
                'raise SystemExit("the script ran")\n'
            ),
            "code_samples/x.py": "x = 1\n",
        },
    )
    (item,) = build_tasks.figure_scripts(tmp_path)
    assert item.name == "plots/f/make"
    assert item.inputs == ("code_samples/x.py",)
    assert item.outputs == ("figures/f/a.svg", "figures/f/b.html")

    (task,) = build_tasks.figure_tasks(tmp_path)
    assert task["name"] == "plots/f/make"
    assert task["file_dep"] == ["plots/f/make.py", "code_samples/x.py"]
    assert task["targets"] == ["figures/f/a.svg", "figures/f/b.html"]


@pytest.mark.parametrize(
    ("script", "rule"),
    [
        ('INPUTS = []\n', "OUTPUTS"),
        ('INPUTS = "code_samples/x.py"\nOUTPUTS = ["figures/a.svg"]\n', "INPUTS"),
        ('INPUTS = [] + ["x"]\nOUTPUTS = ["figures/a.svg"]\n', "INPUTS"),
        ('INPUTS = []\nOUTPUTS = ["elsewhere/a.svg"]\n', "figures/"),
    ],
)
def test_a_figure_script_that_breaks_a_rule_is_named(
    tmp_path: Path, script: str, rule: str
) -> None:
    _make(tmp_path, **{"plots/f/make.py": script})
    with pytest.raises(BuildError) as caught:
        build_tasks.figure_scripts(tmp_path)
    message = str(caught.value)
    assert "plots/f/make.py" in message
    assert rule in message


def test_every_page_of_the_project_is_a_render_task() -> None:
    tasks = build_tasks.render_tasks(ROOT)
    assert sorted(task["name"] for task in tasks) == sorted(
        page.name for page in build_tasks.pages(ROOT)
    )
    assert "pages/pipeline-check" in {task["name"] for task in tasks}
    assert "index" in {task["name"] for task in tasks}


def test_the_navigation_changes_with_the_pages_and_not_with_their_text(tmp_path: Path) -> None:
    one = "---\ntitle: One\norder: 2\n---\n"
    _make(
        tmp_path,
        **{
            "_quarto.yml": "project: {}\n",
            "index.qmd": "---\ntitle: Home\n---\nHome\n",
            "pages/part-i/index.qmd": "---\ntitle: Part I\n---\nPart\n",
            "pages/part-i/a/one.qmd": one + "Text\n",
        },
    )
    before = build_tasks.navigation_signature(tmp_path)

    # The text of a page: the navigation is the same.
    _make(tmp_path, **{"pages/part-i/a/one.qmd": one + "Other text\n"})
    assert build_tasks.navigation_signature(tmp_path) == before

    # A page retitled, reordered, added, renamed and removed: each changes the navigation.
    _make(tmp_path, **{"pages/part-i/a/one.qmd": "---\ntitle: Once\norder: 2\n---\nText\n"})
    retitled = build_tasks.navigation_signature(tmp_path)
    _make(tmp_path, **{"pages/part-i/a/one.qmd": "---\ntitle: One\norder: 1\n---\nText\n"})
    reordered = build_tasks.navigation_signature(tmp_path)
    two = tmp_path / "pages/part-i/a/two.qmd"
    two.write_text("---\ntitle: Two\n---\nText\n", encoding="utf-8")
    added = build_tasks.navigation_signature(tmp_path)
    three = two.with_name("three.qmd")
    two.rename(three)
    renamed = build_tasks.navigation_signature(tmp_path)
    three.unlink()
    removed = build_tasks.navigation_signature(tmp_path)
    assert retitled != before
    assert reordered != retitled
    assert added != reordered
    assert renamed != added
    assert removed != renamed
    # Without the page that came and went, the folder is as after the reordering.
    assert removed == reordered


def test_the_navigation_of_the_project_names_every_page() -> None:
    signature = build_tasks.navigation_signature(ROOT)
    for page in build_tasks.pages(ROOT):
        assert page.source in signature


def test_pipeline_check_page_depends_on_what_it_shows() -> None:
    (page,) = [page for page in build_tasks.pages(ROOT) if page.name == "pages/pipeline-check"]
    assert sorted(page.includes) == [
        "code_samples/pipeline-check/bce_numpy.py",
        "figures/pipeline-check/interactive.html",
        "lean/pipeline-check/bce.lean",
    ]
    assert sorted(page.images) == [
        "figures/pipeline-check/bce_curve.svg",
        "figures/pipeline-check/threshold_curve.svg",
    ]
    assert "_quarto.yml" in page.shared


def test_the_two_figures_share_no_input() -> None:
    by_name = {item.name: item for item in build_tasks.figure_scripts(ROOT)}
    first = by_name["plots/pipeline-check/bce_curve"]
    second = by_name["plots/pipeline-check/threshold_curve"]
    assert not set(first.inputs) & set(second.inputs)


def test_every_input_exists_or_is_made_and_no_name_is_used_twice() -> None:
    tasks = build_tasks.figure_tasks(ROOT) + build_tasks.render_tasks(ROOT)
    made = {target for task in tasks for target in task["targets"]}
    problems = []
    names: dict[str, str] = {}
    for task in tasks:
        kind = "figure" if task["name"].startswith("plots/") else "render"
        full = f"{kind}:{task['name']}"
        if full in names:
            problems.append(f"two tasks are named {full}")
        names[full] = task["name"]
        for dependency in task["file_dep"]:
            if not (ROOT / dependency).is_file() and dependency not in made:
                problems.append(f"{full}: {dependency} neither exists nor is made by a task")
        for target in task["targets"]:
            if not target.startswith(("figures/", "_site/")):
                problems.append(f"{full}: target {target} is neither a figure nor a page")
    assert not problems, "\n".join(problems)


def test_stale_output_is_what_has_no_source(tmp_path: Path) -> None:
    _make(
        tmp_path,
        **{
            "_quarto.yml": "project: {}\n",
            "index.qmd": "Home\n",
            "pages/a/one.qmd": "Text\n",
            "figures/f/a.svg": "<svg/>\n",
            "libs/mathjax/new.js": "x\n",
            "_site/index.html": "home\n",
            "_site/sitemap.xml": "<urlset/>\n",
            "_site/pages/a/one.html": "page\n",
            "_site/pages/gone.html": "stale\n",
            "_site/pages/gone_files/keep.png": "stale\n",
            "_site/figures/f/a.svg": "<svg/>\n",
            "_site/figures/f/orphan.svg": "stale\n",
            "_site/libs/mathjax/new.js": "x\n",
            "_site/libs/mathjax/old.js": "stale\n",
            "_site/site_libs/quarto-html/part.html": "Quarto's own\n",
        },
    )
    stale = sorted(path.relative_to(tmp_path).as_posix() for path in build_tasks.stale_outputs(tmp_path))
    assert stale == [
        "_site/figures/f/orphan.svg",
        "_site/libs/mathjax/old.js",
        "_site/pages/gone.html",
    ]
    assert build_tasks.nothing_to_prune(tmp_path) is False

    assert build_tasks.remove_stale(tmp_path) is None

    for gone in ("_site/pages/gone.html", "_site/pages/gone_files", "_site/figures/f/orphan.svg", "_site/libs/mathjax/old.js"):
        assert not (tmp_path / gone).exists(), gone
    for kept in ("_site/pages/a/one.html", "_site/figures/f/a.svg", "_site/libs/mathjax/new.js", "_site/site_libs/quarto-html/part.html", "_site/sitemap.xml"):
        assert (tmp_path / kept).exists(), kept
    assert build_tasks.nothing_to_prune(tmp_path) is True


def test_the_polyfill_from_the_internet_is_removed(tmp_path: Path) -> None:
    page = tmp_path / "page.html"
    page.write_text(
        "<head>\n"
        '  <script src="https://cdnjs.cloudflare.com/polyfill/v3/polyfill.min.js?features=es6"></script>\n'
        '  <script src="../libs/mathjax/tex-chtml-full.js" type="text/javascript"></script>\n'
        "</head>\n",
        encoding="utf-8",
    )
    build_tasks.drop_polyfill(str(page))
    text = page.read_text(encoding="utf-8")
    assert "cdnjs.cloudflare.com" not in text
    assert '<script src="../libs/mathjax/tex-chtml-full.js" type="text/javascript"></script>' in text

    build_tasks.drop_polyfill(str(page))
    assert page.read_text(encoding="utf-8") == text
