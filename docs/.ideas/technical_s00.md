# Technical specification, session 00 — MetricCookbook

- **Date:** 2026-12-24
- **Purpose:** choose the software stack for the project, one section per choice
- **Status:** in progress. Decisions are recorded under a section as they are taken; an empty section is not yet decided.

## 1. Site generator

**Decision: Quarto.** Fixed on 2026-12-24.

- **Quarto CLI** (`quarto render`): builds `_quarto.yml` and the `.qmd` pages into a static site.
- **Quarto version**: pinned to the newest stable release, the same locally and in CI, and raised deliberately. Agent's default, not chosen by the user.
- **`pre-render` scripts** (`project: pre-render`, Python): generate the per-task pages and run the figure scripts before each render.
- **`include` shortcode** (`{{< include file.py >}}` inside a fenced code block): puts the tested `.py` file on the page without executing it.
- **`panel-tabset`** (`::: {.panel-tabset group="..."}`): shows the PyTorch and JAX code as tabs; `group` switches all tabsets on a page together.
- **Cross-references**: numbered equations (`{#eq-...}`, `@eq-...`) and figures (`{#fig-...}`, `@fig-...`).
- **Math renderer**: MathJax (Quarto's default), served from the site itself. Fixed on 2026-12-24. Switching to KaTeX later is one line (`html-math-method: katex`).
- **Page sections and their order**: checked by agent skills before review, not by build-time code.
- **`sidebar`**: one per task; the order of `contents` is the reading path.
- **`page-navigation: true`**: previous and next links.
- **`repo-actions: [edit, issue]`** with `repo-url`: error-report and edit links on every page.
- **`theme`**: Bootstrap 5 with SCSS overrides.
- **Extensions** (from [Quarto's extensions listing](https://quarto.org/docs/extensions/listing-filters.html)):
  - `external`: show only part of a `.py` file on a page.
  - `language-cell-decorator`: label each code cell with its language.
  - `lightbox`: click a figure to enlarge it. To confirm: whether this is built into Quarto as `lightbox: true` or must be added.
  - `stamp`: show the render date on each page.

**Project type: `website`.** Fixed on 2026-12-24.

## 2. Page authoring format

**Decision: `.qmd` with YAML front matter, and no code executed at render.** Fixed on 2026-12-24.

- Every page is one `.qmd` file with a YAML header.
- No code runs at render. Code reaches the page through the `include` shortcode (section 1), and figures are files made beforehand by the figure scripts.
- So rendering needs only Quarto, not PyTorch or JAX.

## 3. Page template

**Decision: one `.qmd` per page, with the ten headings typed out.** Fixed on 2026-12-24.

- The ten sections are written as headings in the page itself, in the fixed order.
- `mc-skeleton-check` (section 21) checks them before review.
- **References**: one bibliography, `literature/references.bib`, cited by every page and rendered numbered, in order of first citation. Agent's default, not chosen by the user.

## 4. Shared entries across tasks

**Decision: one main page, plus a short page in every other section that uses the entry.** Fixed on 2026-12-24.

- **Main page**: each entry has one main page, stored in the section where it belongs.
- **Short page**: if the entry is also used in another section, that section gets a new, short page with a short explanation and a reference to the main page.
- This replaces the earlier idea of repeating the full page under every section (grill-me, Q9).

**Agent's defaults, not chosen by the user.**

- The main page lives in the section where the entry is a standard choice. If several qualify, in the earliest of them in the reading order.
- A short page is written by hand, because its explanation is specific to that section.
- A short page stands in its section's reading path, at the position where the section uses the entry.
- `mc-skeleton-check` checks a short page against a short template: title, explanation, reference to the main page.

## 5. Page metadata

**Agent's default, not chosen by the user.**

- **Fields in every page's YAML header**: entry id, title, objective or metric, order in its section, counterpart, sources, tested library versions. A short page also names its main page.
- **The page header is the source of truth.** A script builds `sections.yml` and the sidebars from the headers, so nothing is written twice.

## 6. Math rendering

Decided in section 1: MathJax.

## 7. Code presentation

Decided in section 1: code reaches the page through the `include` shortcode (`external` for part of a file), and PyTorch and JAX are shown as `panel-tabset` tabs.

**Agent's default, not chosen by the user:** line numbers on code (`code-line-numbers: true`).

## 8. Figures

**Decision: seaborn for static figures.** Fixed on 2026-12-24.

- **seaborn** (Matplotlib underneath): every static plot is made by a figure script and saved as SVG.
- **Figure scripts**: each one imports the page's tested implementation and is run by the `figures` task (section 14).
- **Style file**: one file for the whole project (see below).
- **Every figure**: SVG, one consistent width, a caption and a number.

## 9. Interactives

**Decision: Plotly.** Fixed on 2026-12-24.

- **Plotly** (Python): each interactive figure is produced by a script and saved as one self-contained HTML file, which the page embeds.
- **Curated only**: an interactive exists only where moving something teaches the reader.
- **Style file**: the same file as for static figures.

**The style file.** One file holds the palette, fonts, sizes and line widths. It is applied to seaborn as a theme and to Plotly as a template, so static and interactive figures look alike. No figure script sets colors or fonts on its own.

**Agent's default, not chosen by the user:** the Plotly script is bundled into the site and loaded once for all pages. Each figure is a fragment, not a full page, so figures also work offline.

## 10. Navigation and reading path

**Agent's default, not chosen by the user.**

- **Sidebar**: one per section, in two blocks (Metrics, then Objectives), with the path number in each title. No separator between the blocks, because a separator stops the previous/next links.
- **Navbar**: the book title on the left, the eight sections as dropdowns in the reading order, the GitHub link on the right.
- **Page table of contents**: three levels deep (`toc-depth: 3`). It has the same anchors on every page, thanks to the fixed ten sections.
- **Switches on**: `page-navigation`, `bread-crumbs`, `reader-mode`.
- **Home page**: a short description of the book, then the eight sections as cards, in reading order.
- **"This entry under other sections"** links on every page that has short pages, generated by a script.
- **Section landing pages** say which earlier sections they lean on.

## 11. Styling and theme

**Agent's default, not chosen by the user.** The Bootswatch theme `cosmo` plus `theme.scss`, in a light and a dark version.

## 12. Site features at launch

**Agent's default, not chosen by the user.** The bare set: previous/next links and the error-report link. No search, no analytics, no comments.

## 13. Python environment and dependencies

**Decision: uv.** Fixed on 2026-12-24.

- **`pyproject.toml` + `uv.lock`**: the dependencies, pinned in one lock file shared by the local machine and CI.
- **`uv sync`**: install Python and the libraries.
- **`uv run <command>`**: run pytest, the figure scripts and doit inside the project environment.
- **`uv add --dev <package>`**: dev tools (pytest, doit) go into the `dev` dependency group, apart from the ML libraries.

**Agent's default, not chosen by the user:** the newest Python that PyTorch and JAX both support on the day the lock file is first made; library versions pinned by `uv.lock` only; CPU-only builds of PyTorch and JAX.

## 14. Task runner

**Decision: doit, run through uv.** Fixed on 2026-12-24.

- **`dodo.py`** at the repository root: all tasks in one file.
- **`uv run doit <task>`**: run one task; `uv run doit` runs the default tasks.
- **`file_dep` and `targets`**: a figure is rebuilt only when the content of its inputs changed.
- **`task_dep`**: groups tasks (`figures`) and orders them (`site` after `figures`).
- **`clean: True`**: `doit clean` removes the generated files.
- **Tasks**: `test` (pytest), `figures` (the figure scripts), `site` (`quarto render`), `preview` (`quarto preview`), `all` (test, figures, site).
- **Hook into Quarto**: `pre-render: uv run doit figures` in `_quarto.yml`.

**Agent's default, not chosen by the user:** every figure task lists the whole `code_samples/{section}` directory and `plot_style.py` as `file_dep`. Coarse, but no import can be missed.

## 15. Testing framework

**Agent's default, not chosen by the user.**

- **pytest**, run by the `test` task, on CPU only.
- **One test file per entry**, importing the entry's PyTorch and JAX files.
- **What each test checks**: the PyTorch implementation against the PyTorch library call, the JAX implementation against the JAX library call, and the two implementations against each other, all on random inputs. Then a gradient check by finite differences.
- **Tolerance**: relative `1e-5` and absolute `1e-6` for the comparisons, `1e-4` for the gradient checks. In float64 where the library allows it.

## 16. Continuous integration

**Agent's default, not chosen by the user.**

- **GitHub Actions**, with the workflows in `.github/workflows/`.
- **On every push and pull request**: ruff, then `uv run doit all`.
- **On `main`**: the same, then publish (section 18).
- **Install**: uv, then Quarto through `quarto-dev/setup-quarto`, pinned to the version from section 1.
- **Caching**: the uv cache is kept between runs.
- **Agent skills do not run in CI.** They run only when the user asks for them.

## 17. Preview and release process

**Local server: `quarto preview`.** Fixed on 2026-12-24.

- **`uv run quarto preview`**: renders the site, serves it at a local address, and re-renders a page when its file changes.
- **Figures stay current**: a re-render also runs the `pre-render` hook, so `doit figures` runs with it and skips the figures that are already up to date.
- **Available as a doit task**: `preview`.

**The release process. Agent's default, not chosen by the user.**

- One branch per task.
- You review the task through the local preview (`uv run quarto preview`).
- After your approval, the branch is merged into `main` and `mc-release` makes the release.

## 18. Hosting, deployment and domain

**Decision: GitHub Pages.** Fixed on 2026-12-24.

- **Static output only**: GitHub Pages serves the `_site` directory that `quarto render` produces; no server runs at visit time.
- **GitHub Actions workflow** (`.github/workflows/`), on every push to `main`: install uv and Quarto, run `uv run doit all`, publish `_site`. A failing test or a broken page stops the publish.
- **Repository setting**: Settings → Pages → source set to "GitHub Actions".
- **Custom domain**: one `CNAME` file in the site source.

**Agent's defaults, not chosen by the user.**

- **Publish route**: the official Pages actions, `actions/upload-pages-artifact` then `actions/deploy-pages`. They create no extra branch.
- **Address**: the default `https://<user>.github.io/<repository>/`, with `site-url` in `_quarto.yml` set to it. A custom domain can be added later.

## 19. Repository layout

**Decision: one repository, with the Quarto project at its root.** Fixed on 2026-12-24. The folders `literature/`, `plots/`, `images/` and `code_samples/` were fixed by the user; everything else in the tree is proposed by the agent.

```
.
├── _quarto.yml               Quarto project config
├── _variables.yml            the version shown in the footer
├── _metadata.yml             defaults applied to every page
├── index.qmd                 front page
├── pages/{section}/          pages: one folder per section, eight in all
│   ├── index.qmd             the section's landing page
│   └── {entry}.qmd           main pages and short pages
├── plots/{section}/          figure scripts; they write into figures/
├── images/{section}/         hand-made images used by pages
├── code_samples/{section}/   the code shown on pages
├── literature/               notes (.md) and PDFs (gitignored)
│   └── references.bib        the one bibliography the pages cite
├── figures/{section}/        generated SVG and Plotly HTML; gitignored
├── tests/{section}/          pytest, one file per entry
├── scripts/                  pre-render scripts
├── sections.yml              manifest: sections, entries, order, home section
├── skills/                   the mc-* skills
├── theme.scss                SCSS overrides
├── plot_style.py             the one plot style file
├── dodo.py, pyproject.toml, uv.lock, CHANGELOG.md, README.md
├── .github/workflows/
└── docs/ideas/               notes, kept out of the site
```

- **Quarto renders pages only.** `_quarto.yml` restricts `project: render` to the page files. Without that, Quarto would also publish the `.md` notes in `literature/` and `docs/`, because by default it renders every `.md` and `.qmd` in the project.
- **URLs:** a page's address is `/pages/<section>/<entry>.html`, because Quarto keeps the input path in the address.
- **Images:** Quarto copies to `_site` every image a page references.

**Naming**

- Code: `{entry}_torch.py` and `{entry}_jax.py`.
- Tests: `tests/{section}/test_{entry}.py`.
- Figures: `plots/{section}/{entry}_{name}.py` writes `figures/{section}/{entry}_{name}.svg` or `.html`.

**Agent's defaults, not chosen by the user.**

- `code_samples/` holds the tested PyTorch and JAX implementations, and the tests import them.
- Generated figures are not committed; the scripts rebuild them.
- The skills live in `skills/` at the root.
- **Section folder names**: `classification`, `regression`, `segmentation`, `image-generation`, `language-modelling`, `alignment`, `representation-learning`, `speech`.

## 20. Code quality tools

**Decision: ruff.** Fixed on 2026-12-24.

- **`ruff check`**: lint the Python code.
- **`ruff format`**: format it.

**Agent's default, not chosen by the user:** both. Ruff runs as pre-commit hooks and again in CI.

## 21. Agent skills

All skill names start with `mc-`. The skills are run by the agent before review, not by the build.

| Skill | What it must do |
|---|---|
| `mc-skeleton-check` | Check that every page has the ten sections, with the exact heading texts, in the fixed order. Report missing, extra and reordered sections. |
| `mc-derivation-check` | Re-derive every formula from the cited paper in a fresh context and compare with the page. Flag each disagreement. |
| `mc-code-check` | Check that the code on the page is the tested `.py` file, that the PyTorch and JAX versions both exist and mirror the formula, and that each "where the library differs" note matches the installed library. |
| `mc-release-gate` | Before a release: run the three checks above on every page of the task being released, and list the open flags. |
| `mc-release` | Release a new version. Require the user's approval of the task and a passing `mc-release-gate`. Then take the task out of `drafts`, raise the version and add the changelog entry, commit, tag and push, and confirm that the GitHub Actions run deployed. |

**Versioning.** Fixed on 2026-12-24; these defaults were proposed by the agent, not chosen by the user.

- `MAJOR.MINOR.PATCH`. A new task or new entries raise MINOR. Corrections raise PATCH. A change that breaks existing URLs raises MAJOR.
- The first published task is `0.1.0`. The version becomes `1.0.0` when all eight tasks are published.
- Git tag: `v` plus the version, for example `v0.1.0`.
- Each version gets a section in `CHANGELOG.md`.

**Where the version shows.** In the site footer on every page. The number lives in `_variables.yml` and is printed with the `var` shortcode. To confirm: that the shortcode renders inside `page-footer`.
