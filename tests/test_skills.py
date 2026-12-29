"""The five authoring skills, followed as written, on a copy of the project.

An agent executes a skill; here the test takes the templates out of each skill
file and fills them, so that what is checked is what the skill says to write.

Slow: it builds a copy of the project.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".zcode" / "skills"
PATH = "losses/regression/mean-squared-error"
TOPIC = "the squared error between a prediction and its target, averaged"
TITLE = "Mean squared error"
BLOCKS = ("text", "math", "lean", "code", "figures", "widgets")

pytestmark = pytest.mark.slow


@pytest.fixture
def project(tmp_path: Path) -> Iterator[Path]:
    if shutil.which("quarto") is None:
        pytest.skip("this check needs quarto")
    copy = tmp_path / "project"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "_site", "figures", ".quarto", "__pycache__", ".pytest_cache", ".ruff_cache", ".doit.db*"))
    yield copy
    shutil.rmtree(copy, ignore_errors=True)


def _skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def _block(language: str, text: str, number: int = 0) -> str:
    """The `number`-th fenced block of a language in a skill file."""
    found = re.findall(rf"^```{language}\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert len(found) > number, f"no {language} block number {number}"
    return found[number]


def _page_template(kind: str) -> str:
    text = _skill("mc-skeleton")
    parts = text.split("```qmd\n")
    if kind == "Long":
        body = parts[1].split("```\n\nThen create")[0]
    else:
        body = parts[2].split("```")[0]
    part, section, term = PATH.split("/")
    filled = body.replace("{P}", f"{part}/{section}/{term}").replace("{TITLE}", TITLE)
    filled = filled.replace("{TOPIC}", TOPIC).replace("{LONG}", "elsewhere/other/term")
    return "\n".join(line for line in filled.splitlines() if "mc-skeleton:" not in line) + "\n"


def _skeleton(root: Path, kind: str = "Long") -> Path:
    """Do what `mc-skeleton` says: the page and, for a Long Page, its companion files."""
    part, section, term = PATH.split("/")
    page = root / "pages" / f"{PATH}.qmd"
    assert not page.exists()
    page.parent.mkdir(parents=True)
    page.write_text(_page_template(kind), encoding="utf-8")
    if kind == "Long":
        stubs = re.findall(r"```python\n(.*?)```", _skill("mc-skeleton"), re.DOTALL)
        assert len(stubs) == 3, f"mc-skeleton must hold three Python templates, found {len(stubs)}"
        files = {
            f"code_samples/{PATH}_torch.py": stubs[0].replace("{TITLE}", TITLE),
            f"code_samples/{PATH}_jax.py": stubs[0].replace("{TITLE}", TITLE).replace("PyTorch", "JAX"),
            f"tests/{part}/{section}/test_{term}.py": stubs[1].replace("{term}", term),
            f"plots/{PATH}_main.py": stubs[2].replace("{term}", term),
            f"lean/{PATH}.lean": _block("lean", _skill("mc-skeleton")).replace("{term}", term),
        }
        for name, text in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    for folder in (root / "pages" / part, root / "pages" / part / section):
        landing = folder / "index.qmd"
        entry = f"- [{TITLE}]({term}.qmd)"
        if landing.exists():
            landing.write_text(landing.read_text(encoding="utf-8").replace("<!-- mc:start entries -->", f"<!-- mc:start entries -->\n\n{entry}"), encoding="utf-8")
        else:
            text = _block("markdown", _skill("mc-skeleton")).replace("{Part or section in words}", folder.name).replace("{TITLE}", TITLE).replace("{term}", term)
            landing.write_text(text, encoding="utf-8")
    return page


def _outside_blocks(page: str) -> list[str]:
    """Everything that no skill may change: the page without its blocks."""
    kept = []
    inside = False
    for line in page.splitlines():
        if line.startswith("<!-- mc:start "):
            inside = True
        elif line.startswith("<!-- mc:end "):
            inside = False
            continue
        if not inside:
            kept.append(line)
    return kept


def _replace_block(page: str, name: str, content: str) -> str:
    start, end = f"<!-- mc:start {name} -->", f"<!-- mc:end {name} -->"
    assert start in page and end in page, name
    before, rest = page.split(start)
    _, after = rest.split(end)
    return f"{before}{start}\n\n{content.strip()}\n\n{end}{after}"


def _run(project: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    doit = shutil.which("doit") or str(Path(sys.executable).parent / "doit")
    return subprocess.run([doit, *arguments], cwd=project, capture_output=True, encoding="utf-8", errors="replace", check=False)


def test_every_skill_file_states_what_an_agent_needs() -> None:
    names = sorted(path.parent.name for path in SKILLS.glob("mc-*/SKILL.md"))
    assert names == ["mc-code", "mc-figures", "mc-full", "mc-math-lean", "mc-skeleton"]
    for name in names:
        text = _skill(name)
        assert re.search(rf'^name: "{name}"$', text, re.MULTILINE), name
        assert re.search(r'^description: ".+"$', text, re.MULTILINE), name
        assert "{part}/{section}/{term}" in text, name
        assert "docs/.ideas/" in text, name
        assert "mc:start" in text or "mc:end" in text or "markers" in text or "notation.md" in text, name


def test_full_runs_the_four_skills_in_order_and_stops_at_a_failure() -> None:
    text = _skill("mc-full")
    steps = text.split("## Steps for a Long Page")[1].split("## Steps for a Short Page")[0]
    places = [steps.index(f"`{name}`") for name in ("mc-skeleton", "mc-math-lean", "mc-code", "mc-figures")]
    assert places == sorted(places)
    assert "For a Short Page run `mc-skeleton` only" in text
    assert "run no later skill" in text
    assert "Write no file yourself" in text


def test_math_lean_writes_a_small_definition_and_no_proof() -> None:
    text = _skill("mc-math-lean")
    assert "Write no theorem and no proof" in text
    assert "not defined in Lean" in text
    assert "proofs" not in text.split("---")[1]


def test_skeleton_builds_and_makes_landing_pages(project: Path) -> None:
    page = _skeleton(project)
    result = _run(project, "site")
    assert result.returncode == 0, result.stdout + result.stderr
    assert (project / "_site/pages" / f"{PATH}.html").is_file()
    assert (project / "_site/pages/losses/index.html").is_file()
    assert (project / "_site/pages/losses/regression/index.html").is_file()
    assert TITLE in (project / "_site/pages/losses/regression/index.html").read_text(encoding="utf-8")
    for name in ("math", "lean", "code", "figures", "widgets"):
        assert f"<!-- mc:start {name} -->" in page.read_text(encoding="utf-8")


def test_short_page_gets_no_companion_files(project: Path) -> None:
    _skeleton(project, "Short")
    part, section, term = PATH.split("/")
    assert not (project / f"code_samples/{PATH}_torch.py").exists()
    assert not (project / f"lean/{PATH}.lean").exists()
    assert not (project / f"tests/{part}/{section}/test_{term}.py").exists()
    result = _run(project, "site")
    assert result.returncode == 0, result.stdout + result.stderr


def test_writing_skills_change_only_their_own_blocks(project: Path) -> None:
    page = _skeleton(project)
    _run(project, "site")
    untouched = _outside_blocks(page.read_text(encoding="utf-8"))
    part, section, term = PATH.split("/")

    def write(name: str, text: str) -> None:
        path = project / name
        path.write_text(text, encoding="utf-8")

    # mc-math-lean
    write(f"lean/{PATH}.lean", "import Mathlib.Data.Real.Basic\n\ndef meanSquaredError (p y : ℝ) : ℝ := (p - y) ^ 2\n")
    math = "The mean squared error is the mean of the squared differences.\n\n$$\n\\operatorname{MSE}(p, y) = \\frac{1}{n} \\sum_{i=1}^{n} (p_i - y_i)^2\n$$ {#eq-mean-squared-error-definition}\n"
    # mc-code
    body = "def mean_squared_error(prediction, target):\n    \"\"\"The mean of the squared differences.\"\"\"\n    return sum((p - y) ** 2 for p, y in zip(prediction, target, strict=True)) / len(prediction)\n"
    write(f"code_samples/{PATH}_torch.py", f'"""{TITLE} in PyTorch."""\n\n' + body)
    write(f"code_samples/{PATH}_jax.py", f'"""{TITLE} in JAX."""\n\n' + body)
    write(f"tests/{part}/{section}/test_{term}.py", '"""Tests of the code shown on the page."""\n\nimport runpy\nfrom pathlib import Path\n\nROOT = Path(__file__).resolve().parents[3]\n\n\ndef test_both_files_agree():\n    torch = runpy.run_path(str(ROOT / "code_samples/losses/regression/mean-squared-error_torch.py"))\n    jax = runpy.run_path(str(ROOT / "code_samples/losses/regression/mean-squared-error_jax.py"))\n    assert torch["mean_squared_error"]([2.0, 4.0], [1.0, 2.0]) == jax["mean_squared_error"]([2.0, 4.0], [1.0, 2.0]) == 2.5\n')
    # mc-figures
    write(f"plots/{PATH}_main.py", f'''"""Figures of the page of {term}: the loss against the prediction."""

INPUTS = ["code_samples/{PATH}_torch.py"]
OUTPUTS = ["figures/{PATH}_curve.svg", "figures/{PATH}_slider.html"]

import runpy
from pathlib import Path

from matplotlib import pyplot as plt

SAMPLE = Path(__file__).resolve().parents[3] / INPUTS[0]


def main() -> None:
    loss = runpy.run_path(str(SAMPLE))["mean_squared_error"]
    values = [loss([p], [0.0]) for p in range(4)]
    _, ax = plt.subplots()
    ax.plot(values)
    ax.figure.savefig(OUTPUTS[0], metadata={{"Date": None}})
    Path(OUTPUTS[1]).write_text('<p id="mc-{term}-widget">2.5</p>', encoding="utf-8")


if __name__ == "__main__":
    main()
''')
    text = page.read_text(encoding="utf-8")
    text = _replace_block(text, "math", math)
    text = _replace_block(text, "code", f"::: {{.panel-tabset}}\n## PyTorch\n\n```{{.python}}\n{{{{< include /code_samples/{PATH}_torch.py >}}}}\n```\n\n## JAX\n\n```{{.python}}\n{{{{< include /code_samples/{PATH}_jax.py >}}}}\n```\n\n:::")
    text = _replace_block(text, "figures", f"![The loss against the prediction.](/figures/{PATH}_curve.svg){{#fig-{term}-curve}}")
    text = _replace_block(text, "widgets", f"{{{{< include /figures/{PATH}_slider.html >}}}}")
    page.write_text(text, encoding="utf-8")
    assert _outside_blocks(text) == untouched

    result = _run(project, "site")
    assert result.returncode == 0, result.stdout + result.stderr
    built = (project / "_site/pages" / f"{PATH}.html").read_text(encoding="utf-8")
    assert f"mc-{term}-widget" in built
    assert "mean_squared_error" in built
    checks = subprocess.run([sys.executable, "-m", "pytest", "-q", f"tests/{part}/{section}/test_{term}.py"], cwd=project, capture_output=True, encoding="utf-8", check=False)
    assert checks.returncode == 0, checks.stdout


def test_skeleton_page_does_not_name_the_file_of_a_listing() -> None:
    """The listing of a page shows the code only: no bar with the path of the file."""
    assert "filename=" not in _page_template("Long")
    assert "filename=" not in _page_template("Short")
