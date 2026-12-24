# Technical specification, session 00 — MetricCookbook

- **Date:** 2026-12-24
- **Purpose:** choose the software stack for the project, one section per choice
- **Status:** in progress. Decisions are recorded under a section as they are taken; an empty section is not yet decided.

## 1. Site generator

**Decision: Quarto.** Fixed on 2026-12-24.

- **Quarto CLI** (`quarto render`): builds `_quarto.yml` and the `.qmd` pages into a static site.
- **`pre-render` scripts** (`project: pre-render`, Python): generate the per-task pages and run the figure scripts before each render.
- **`include` shortcode** (`{{< include file.py >}}` inside a fenced code block): puts the tested `.py` file on the page without executing it.
- **`panel-tabset`** (`::: {.panel-tabset group="..."}`): shows the PyTorch and JAX code as tabs; `group` switches all tabsets on a page together.
- **Cross-references**: numbered equations (`{#eq-...}`, `@eq-...`) and figures (`{#fig-...}`, `@fig-...`).
- **Math renderer**: MathJax by default, or KaTeX via `html-math-method`.
- **Lua filters** (`filters:`): check that every page has the fixed sections in the fixed order.
- **`sidebar`**: one per task; the order of `contents` is the reading path.
- **`page-navigation: true`**: previous and next links.
- **`repo-actions: [edit, issue]`** with `repo-url`: error-report and edit links on every page.
- **`theme`**: Bootstrap 5 with SCSS overrides.

Not yet chosen: project type (`website` or `book`), MathJax or KaTeX.

## 2. Page authoring format

## 3. Page template

## 4. Shared entries across tasks

## 5. Page metadata

## 6. Math rendering

## 7. Code presentation

## 8. Figures

## 9. Interactives

## 10. Navigation and reading path

## 11. Styling and theme

## 12. Site features at launch

## 13. Python environment and dependencies

**Decision: uv.** Fixed on 2026-12-24.

- **`pyproject.toml` + `uv.lock`**: the dependencies, pinned in one lock file shared by the local machine and CI.
- **`uv sync`**: install Python and the libraries.
- **`uv run <command>`**: run pytest, the figure scripts and doit inside the project environment.
- **`uv add --dev <package>`**: dev tools (pytest, doit) go into the `dev` dependency group, apart from the ML libraries.

Not yet chosen: the Python version and the library versions.

## 14. Task runner

**Decision: doit, run through uv.** Fixed on 2026-12-24.

- **`dodo.py`** at the repository root: all tasks in one file.
- **`uv run doit <task>`**: run one task; `uv run doit` runs the default tasks.
- **`file_dep` and `targets`**: a figure is rebuilt only when the content of its inputs changed.
- **`task_dep`**: groups tasks (`figures`) and orders them (`site` after `figures`).
- **`clean: True`**: `doit clean` removes the generated files.
- **Tasks**: `test` (pytest), `figures` (the figure scripts), `site` (`quarto render`), `all` (test, figures, site).
- **Hook into Quarto**: `pre-render: uv run doit figures` in `_quarto.yml`.

Not yet chosen: how the modules imported by a figure script are tracked (`file_dep` on the whole source directory, or `calc_dep`).

## 15. Testing framework

## 16. Continuous integration

## 17. Preview and release process

## 18. Hosting, deployment and domain

**Decision: GitHub Pages.** Fixed on 2026-12-24.

- **Static output only**: GitHub Pages serves the `_site` directory that `quarto render` produces; no server runs at visit time.
- **GitHub Actions workflow** (`.github/workflows/`), on every push to `main`: install uv and Quarto, run `uv run doit all`, publish `_site`. A failing test or a broken page stops the publish.
- **Repository setting**: Settings → Pages → source set to "GitHub Actions".
- **Custom domain**: one `CNAME` file in the site source.

Not yet chosen: how the workflow publishes. Either the official Pages actions (`actions/upload-pages-artifact`, then `actions/deploy-pages`), or `quarto-dev/quarto-actions` (`setup@v2`, then `publish@v2` with `target: gh-pages`, which pushes a `gh-pages` branch). Also not chosen: the domain name.

## 19. Repository layout

## 20. Code quality tools
