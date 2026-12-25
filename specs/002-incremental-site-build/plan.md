# Implementation Plan: Incremental Static Site Build with uv, Quarto, and doit

**Branch**: `002-incremental-site-build` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Note**: The work is done in the working tree of `main` until the user asks for a commit.

## Summary

One command builds the whole handbook, and after a small edit the same command rebuilds only what the edit touches. `uv` installs every dependency from one lockfile. `doit` holds one task per page and one task per figure script, each with its inputs and outputs, and runs Quarto for the pages that are out of date. A temporary page with all six content kinds proves that the pipeline carries text, mathematics, Python, Lean, plots and an interactive widget. Mathematics is rendered by MathJax, shipped inside the site.

## Technical Context

**Language/Version**: Python 3.12, Quarto CLI 1.8.27, doit 0.37.0, uv 0.9.28

**Primary Dependencies**: Quarto (installed by hand, see `README.md`), `doit`, NumPy, seaborn (the first figure scripts)

**Storage**: the file system. `_site/` is the output; `.doit.db` is doit's state, not committed.

**Testing**: pytest. Fast tests on small folders made for the test; slow tests (`slow` marker) that run real builds on a copy of the project. `ruff check` for the code style.

**Target Platform**: Linux, macOS and Windows, through `uv run`. Quarto is a separate program.

**Project Type**: static site with a Python build

**Performance Goals**: a no-op build in under 2 s (SC-002); rebuilding one page in under a quarter of a full clean rebuild once the site has more than a handful of pages (SC-003). One Quarto call costs about 1.6 s, so on the two-page project of this feature the ratio is not meaningful; the test measures it with twelve added pages.

**Constraints**: the rendering step never runs code from the pages (FR-012); nothing is loaded from the Internet by a page (Constitution Principle I); no secrets (Principle III).

**Scale/Scope**: hundreds of pages later, two now. Full clean builds take about 1.6 s per page; a one-call first build is a possible later addition (research.md, D1).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Result | Evidence |
|---|---|---|
| I. Static by Construction | passes | `_site/` is plain files. MathJax is shipped in `libs/` and loaded from the site, not from a CDN. The preview server is a development tool, not needed to visit the site. |
| II. Supported Content Kinds | passes | the pipeline-check page carries all six kinds. Lean is shown without colours: a syntax definition is work for spec 005. |
| III. Open by Default | passes | every dependency is public and locked in `uv.lock`; MathJax is vendored under Apache-2.0 with its licence file; no credentials. |
| IV. Specification as Single Source of Truth | passes | the plan follows `spec.md` and the command contract of spec 008; `docs/.ideas/` was read and not changed. |
| V. User-Owned Draft Ideas | passes | nothing under `docs/.ideas/` is created, edited, renamed or deleted. |

Re-checked after the design: no change.

## Project Structure

### Documentation (this feature)

```text
specs/002-incremental-site-build/
├── plan.md              # This file
├── research.md          # Measured behaviour of Quarto and doit, decisions D1 to D7
├── data-model.md        # Page, FigureScript, SharedInput, StaleOutput, tasks, state changes
├── quickstart.md        # How to use and change the build
├── contracts/
│   └── doit-tasks.md    # Task names, rules, where each rule is tested
└── tasks.md             # Created by $speckit-tasks
```

### Source Code (repository root)

```text
.
├── dodo.py                     # Entry point: hands the tasks to doit, defines the groups
├── scripts/
│   └── build_tasks.py          # Finds pages and figure scripts, returns task dictionaries
├── _quarto.yml                 # Quarto project: what is rendered, MathJax from libs/, preview port
├── index.qmd                   # Home page, a placeholder until spec 003
├── pages/
│   └── pipeline-check.qmd      # Temporary page with all six content kinds
├── code_samples/
│   └── pipeline-check/
│       ├── bce_numpy.py        # Code shown on the page, tested
│       └── threshold_numpy.py  # Second sample, for the "no unrelated figure" check
├── lean/
│   └── pipeline-check/
│       └── bce.lean            # Lean shown on the page
├── plots/
│   └── pipeline-check/
│       ├── bce_curve.py        # INPUTS, OUTPUTS; an SVG and an interactive HTML fragment
│       └── threshold_curve.py  # INPUTS, OUTPUTS; one SVG
├── figures/                    # Made by the plots scripts, not committed
├── libs/
│   └── mathjax/                # MathJax 3.2.2 with its fonts and licence, committed
└── tests/
    ├── pipeline-check/
    │   └── test_bce_numpy.py   # The code shown on the page gives the right numbers
    ├── test_build_tasks.py     # Fast: finding pages, inputs, figure scripts
    ├── test_build.py           # Slow: real builds on a copy of the project
    └── test_run_instructions.py  # From spec 008
```

**Structure Decision**: one project at the repository root, because Quarto takes the project from the folder that holds `_quarto.yml` and `doit` from the folder that holds `dodo.py`. The folders `pages/`, `code_samples/`, `plots/`, `figures/`, `lean/` are the ones the content specifications (004, 005) use, with `pipeline-check` standing in for a section. Build logic lives in `scripts/build_tasks.py` so that `dodo.py` stays short and the logic can be tested without doit.

## Design Decisions

| # | Decision | Why | Alternatives |
|---|---|---|---|
| 1 | One Quarto call per page | the only way `doit` can render one page alone | one project-wide call for the first build: later |
| 2 | Page inputs found by reading the page text | Quarto does not report them | `calc_dep` on Quarto's cache: undocumented and slow |
| 3 | Figure scripts declare `INPUTS` and `OUTPUTS` | read with `ast`, no import when tasks are discovered | importing each script: slow, and scripts import seaborn |
| 4 | `prune` guarded by an `uptodate` check | a run with nothing to remove must execute no action (SC-002) | always run: one action on every build |
| 5 | MathJax from `libs/mathjax/`, address relative to each page | works offline and under a sub-path; the user chose MathJax over KaTeX | CDN: refused by Principle I |
| 6 | `project.render` lists `index.qmd` and `pages/**/*.qmd` | nothing else is ever published | rendering everything: would publish `specs/` and `docs/` |
| 7 | `test` runs `ruff check` and `pytest` | FR-014 asks for tests and code style checks together | two tasks: one more name to remember |
| 8 | Default task is `site` | FR-006 speaks of the default build | a `build` alias: not needed |
| 9 | Twelve synthetic pages in the timing test | the ratio of SC-003 is dominated by Quarto's start-up cost on two pages | skipping the measurement: would leave the criterion unchecked |
| 10 | Every pattern in `_quarto.yml` starts with `./` | Quarto takes `libs/**` as every folder named `libs`, and copied files of the Python environment into the site (research.md, D8) | the shorter patterns |
| 11 | The polyfill line from the Internet is removed after each render | pandoc writes it in front of the MathJax script (research.md, D9) | a custom template: a copy of Quarto's template to maintain |
| 12 | A failed action returns `False` and prints its message | a string returned to `doit` is a result, not a failure (research.md, D6) | returning a message: does not fail the build |

## Measured on 2026-12-26

| On the real project | Time |
|---|---|
| A clean build (2 figure scripts, 2 pages) | 6.0 s |
| One page edited, only that page rendered | 2.1 s |
| A run with nothing to do | 0.11 to 0.13 s |
| A copy with 14 pages: clean build, one page edited, nothing to do | 20.3 s, 1.4 s, 0.10 s |

So SC-002 holds with a wide margin, and SC-003 holds from a handful of pages on (7 % with fourteen pages; 35 % with two, where starting Quarto is most of the cost). The numbers and the browser check are in `research.md`.

## Known Limits

- A clean full build takes about 1.5 s per page. At several hundred pages this is minutes. The fix, if it matters, is one project-wide render when many pages are missing at once.
- After a page is deleted, `search.json` and `sitemap.xml` still list it until any page is rendered again.
- Lean code is listed without colours and is not compiled here.
- The interactive widget is hand-written HTML and JavaScript. Plotly embedding is work for spec 005.
- `figures/` is ignored by Git. How images placed by hand are tracked is decided in spec 005.
- The home page and the one-item navigation are placeholders for spec 003.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

None.
