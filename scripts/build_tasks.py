"""The tasks of the site build: what there is, what depends on what, and what is stale.

`dodo.py` hands the dictionaries made here to doit. Nothing outside the standard
library is imported: this module is loaded every time the build starts, and a run
that has nothing to do must be quick. The rules are in
specs/002-incremental-site-build/contracts/doit-tasks.md.

Paths in the task dictionaries start from the project root and use `/`.
"""

from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

SITE_DIR = "_site"
QUARTO_CACHE_DIR = ".quarto"
FIGURES_DIR = "figures"
PAGE_PATTERNS = ("index.qmd", "pages/**/*.qmd")
FIGURE_PATTERNS = ("plots/**/*.py",)
# Folders that Quarto copies into the site as they are. A file in the site whose
# name is not also in the project is stale.
MIRRORED_DIRS = ("figures", "libs")
# Folders of the site that Quarto fills itself. They hold no pages.
SITE_OWN_DIRS = ("site_libs",)
# Read by every page, when they exist. A change to one makes every page out of date.
SHARED_INPUTS = (
    "_quarto.yml",
    "_variables.yml",
    "theme.scss",
    "literature/references.bib",
)
METADATA_FILE = "_metadata.yml"
INPUTS = "INPUTS"
OUTPUTS = "OUTPUTS"

_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_INCLUDE = re.compile(r"\{\{<\s*include\s+(.+?)\s*>\}\}")
_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*([^)\s]+)")
_NOT_A_FILE = ("http://", "https://", "//", "data:", "mailto:")
_POLYFILL = re.compile(
    r'^[ \t]*<script src="https://cdnjs\.cloudflare\.com/polyfill/[^"]*"></script>\r?\n',
    re.MULTILINE,
)


class BuildError(Exception):
    """A file of the project does not follow the rules of the build."""


@dataclass(frozen=True)
class Page:
    """A Quarto source file and the files it depends on."""

    source: str
    includes: tuple[str, ...] = ()
    images: tuple[str, ...] = ()
    shared: tuple[str, ...] = ()

    @property
    def name(self) -> str:
        """The name of the task, inside the group `render`."""
        return self.source.removesuffix(".qmd")

    @property
    def target(self) -> str:
        """The page as it is written into the site."""
        return f"{SITE_DIR}/{self.name}.html"

    @property
    def inputs(self) -> tuple[str, ...]:
        return (self.source, *self.includes, *self.images, *self.shared)


@dataclass(frozen=True)
class FigureScript:
    """A Python file under `plots/` and the files it reads and writes."""

    script: str
    inputs: tuple[str, ...] = ()
    outputs: tuple[str, ...] = ()

    @property
    def name(self) -> str:
        """The name of the task, inside the group `figure`."""
        return self.script.removesuffix(".py")


def pages(root: Path) -> list[Page]:
    """Every page of the project, in alphabetical order."""
    found = [
        _page(root, path)
        for pattern in PAGE_PATTERNS
        for path in sorted(root.glob(pattern))
        if path.is_file()
    ]
    return sorted(found, key=lambda page: page.source)


def figure_scripts(root: Path) -> list[FigureScript]:
    """Every figure script of the project, in alphabetical order."""
    return [
        _figure_script(root, path)
        for pattern in FIGURE_PATTERNS
        for path in sorted(root.glob(pattern))
        if path.is_file()
    ]


def figure_tasks(root: Path) -> list[dict]:
    """One task per figure script. Each runs its script when an input is newer than an output."""
    return [
        {
            "name": item.name,
            "doc": f"make the figures of {item.script}",
            "actions": [(run_script, [item.script, item.outputs])],
            "file_dep": [item.script, *item.inputs],
            "targets": list(item.outputs),
            "clean": [(remove_figure, [root, item.outputs])],
        }
        for item in figure_scripts(root)
    ]


def render_tasks(root: Path) -> list[dict]:
    """One task per page. Each runs Quarto for that page alone when an input is newer than the page."""
    return [
        {
            "name": page.name,
            "doc": f"render {page.source}",
            "actions": [
                (run_quarto, [root, "render", page.source]),
                (drop_polyfill, [page.target]),
            ],
            "file_dep": list(page.inputs),
            "targets": [page.target],
            "clean": True,
        }
            for page in pages(root)
    ]


def navigation_signature(root: Path) -> str:
    """What the navigation of every page shows of the pages: the path, the title and the `order` of each.

    The sidebar is made from the folder `pages/`, so a page added, removed, renamed
    or retitled changes the navigation of every page. The build keeps this value
    for every page task and compares it at each start.
    """
    return "\n".join(
        f"{page.source}\t{_navigation_fields(root / page.source)}" for page in pages(root)
    )


def _navigation_fields(path: Path) -> str:
    """The `title` and the `order` of a page as its front matter gives them; empty when it has none."""
    text = path.read_text(encoding="utf-8")
    front = text.split("\n---\n", 1)[0] if text.startswith("---\n") else ""
    fields = dict(re.findall(r"^(title|order):[ \t]*(.*)$", front, flags=re.MULTILINE))
    return f"{fields.get('title', '')}\t{fields.get('order', '')}"


def run_script(script: str, outputs: tuple[str, ...]) -> bool:
    """Run a figure script with the Python of the environment, after making its output folders.

    Return True when it worked. When it did not, say which script and return False,
    which makes doit fail the task.
    """
    for output in outputs:
        Path(output).parent.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run([sys.executable, script], check=False)
    if completed.returncode == 0:
        return True
    print(f"The figure script {script} ended with exit code {completed.returncode}.", file=sys.stderr)
    return False


def drop_polyfill(target: str) -> None:
    """Remove from a rendered page the polyfill that pandoc loads from the Internet before MathJax.

    Browsers have had what it provides for years, and the site must not depend
    on the Internet. The build removes the line again if pandoc stops writing it.
    """
    path = Path(target)
    text = path.read_text(encoding="utf-8")
    without, count = _POLYFILL.subn("", text)
    if count:
        path.write_text(without, encoding="utf-8")


def run_quarto(root: Path, *arguments: str) -> bool:
    """Run Quarto in the project. Return True when it worked, else False after saying what failed.

    A string returned to doit is a result, not a failure, so the message is printed.
    """
    if shutil.which("quarto") is None:
        print(
            "Quarto is not installed or not on the PATH. "
            "The section 'Set up once' of README.md says what to install.",
            file=sys.stderr,
        )
        return False
    completed = subprocess.run(["quarto", *arguments], cwd=root, check=False)
    if completed.returncode == 0:
        return True
    print(
        f"Quarto could not deal with {arguments[-1]}. Its messages are above.",
        file=sys.stderr,
    )
    return False


def stale_outputs(root: Path) -> list[Path]:
    """Files in the site whose source is gone: pages, and mirrored files."""
    site = root / SITE_DIR
    if not site.is_dir():
        return []
    expected = {page.target for page in pages(root)}
    stale = []
    for path in sorted(site.rglob("*")):
        if not path.is_file():
            continue
        name = _relative(path, root)
        inside = PurePosixPath(name).parts[1:2]
        if not inside or inside[0] in SITE_OWN_DIRS:
            continue
        if path.suffix == ".html":
            if name not in expected:
                stale.append(path)
        elif inside[0] in MIRRORED_DIRS and not _has_source(root, name):
            stale.append(path)
    return stale


def nothing_to_prune(root: Path) -> bool:
    """True when the site holds nothing whose source is gone."""
    return not stale_outputs(root)


def remove_stale(root: Path) -> None:
    """Delete every stale output and the folders left empty. Say what was deleted."""
    site = root / SITE_DIR
    for path in stale_outputs(root):
        extras = [path]
        # Quarto puts what a page needs next to it, in a folder named after it.
        if path.suffix == ".html" and path.with_name(f"{path.stem}_files").is_dir():
            extras.append(path.with_name(f"{path.stem}_files"))
        for extra in extras:
            if extra.is_dir():
                shutil.rmtree(extra)
            else:
                extra.unlink()
            print(f"prune: removed {_relative(extra, root)}")
        _remove_empty_folders(path.parent, stop=site)


def remove_figure(root: Path, outputs: tuple[str, ...]) -> None:
    """Remove the files a figure script made, and the folders left empty under `figures/`.

    doit removes the targets of a task itself, but it does not know that the
    folders may become empty. This is used as the `clean` of a figure task, so
    it works whatever order doit cleans the tasks in.
    """
    for output in outputs:
        path = root / output
        if path.is_file():
            path.unlink()
        _remove_empty_folders(path.parent, stop=root / FIGURES_DIR)
    _remove_empty_folders(root / FIGURES_DIR, stop=root)


def _page(root: Path, path: Path) -> Page:
    source = _relative(path, root)
    includes: list[str] = []
    images: list[str] = []
    text = path.read_text(encoding="utf-8")
    for kind, address in _references(text):
        resolved = _resolve(root, source, address)
        if resolved is not None:
            (includes if kind == "include" else images).append(resolved)
    return Page(source, tuple(includes), tuple(images), _shared(root, source))


def _references(text: str) -> Iterator[tuple[str, str]]:
    """Yield `include` or `image` and the address, for every file a page shows.

    Quarto runs shortcodes inside code blocks too, where a listing is included, so
    includes are looked for on every line. An image inside a code block is only text.
    """
    fenced = False
    for line in text.splitlines():
        for match in _INCLUDE.finditer(line):
            yield "include", match.group(1)
        if _FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            for match in _IMAGE.finditer(line):
                yield "image", match.group(1)


def _resolve(root: Path, page: str, address: str) -> str | None:
    """The path from the project root of what an include or image names.

    A leading `/` means the project root, anything else is relative to the page.
    Addresses on the Internet and anchors are None.
    """
    address = address.strip().strip("<>").split("#", 1)[0]
    if not address or address.startswith(_NOT_A_FILE):
        return None
    base = root if address.startswith("/") else root / PurePosixPath(page).parent
    path = Path(os.path.normpath(base / address.lstrip("/")))
    try:
        return path.relative_to(root).as_posix()
    except ValueError as error:
        raise BuildError(f"{page}: {address} is outside the project") from error


def _shared(root: Path, page: str) -> tuple[str, ...]:
    """The files every page reads: the shared inputs that exist and the metadata on the way down."""
    found = [name for name in SHARED_INPUTS if (root / name).is_file()]
    folder = root
    while True:
        if (folder / METADATA_FILE).is_file():
            found.append(_relative(folder / METADATA_FILE, root))
        if folder == root / PurePosixPath(page).parent:
            break
        folder = folder / PurePosixPath(page).parts[len(folder.relative_to(root).parts)]
    return tuple(found)


def _figure_script(root: Path, path: Path) -> FigureScript:
    """Read `INPUTS` and `OUTPUTS` from a figure script without running it."""
    script = _relative(path, root)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=script)
    except SyntaxError as error:
        raise BuildError(f"{script}: cannot be read: {error}") from error
    values: dict[str, list[str]] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            targets: list[ast.expr] = list(node.targets)
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets = [node.target]
        else:
            continue
        for target in targets:
            if isinstance(target, ast.Name) and target.id in (INPUTS, OUTPUTS):
                values[target.id] = _string_list(node.value, script, target.id)
    missing = [name for name in (INPUTS, OUTPUTS) if name not in values]
    if missing:
        raise BuildError(f"{script}: does not define {', '.join(missing)}")
    outside = [name for name in values[OUTPUTS] if not name.startswith(FIGURES_DIR + "/")]
    if outside:
        raise BuildError(
            f"{script}: {OUTPUTS} must stay under {FIGURES_DIR}/: {', '.join(outside)}"
        )
    return FigureScript(script, tuple(values[INPUTS]), tuple(values[OUTPUTS]))


def _string_list(node: ast.expr | None, script: str, name: str) -> list[str]:
    if isinstance(node, ast.List) and all(
        isinstance(item, ast.Constant) and isinstance(item.value, str)
        for item in node.elts
    ):
        return [str(item.value) for item in node.elts]
    raise BuildError(f"{script}: {name} must be a list of strings written out in full")


def _relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _has_source(root: Path, mirrored: str) -> bool:
    """True when a file in the site has a file of the same name in the project."""
    return (root / mirrored.removeprefix(SITE_DIR + "/")).is_file()


def _remove_empty_folders(folder: Path, stop: Path) -> None:
    """Remove `folder` and its parents up to `stop` while they are empty."""
    while folder != stop:
        try:
            folder.rmdir()
        except OSError:
            return
        folder = folder.parent
