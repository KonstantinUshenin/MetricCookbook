# Tasks: Incremental Static Site Build with uv, Quarto, and doit

**Input**: Design documents from `/specs/002-incremental-site-build/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/doit-tasks.md, quickstart.md

**Tests**: The specification asks that every change pass the automated tests and the code style checks (FR-014) and measures rebuilds (SC-002 to SC-005). So the build logic gets fast tests on folders made for the test, and the build itself gets slow tests that run real builds on a copy of the project.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1 to US4)
- Include exact file paths in descriptions

## Path Conventions

- Single project at the repository root: `dodo.py`, `scripts/`, `tests/`.
- The task names and their rules are in `specs/002-incremental-site-build/contracts/doit-tasks.md`.
- Entities and fields are in `specs/002-incremental-site-build/data-model.md`; tasks cite them as `Entity.field`.
- Commands a person runs are written in `README.md` only (spec 008). This file names tasks, not commands.

## Dependencies on other features

| Needed for | Built by | What |
|---|---|---|
| Publishing, the checks before publishing | `001-static-site-serving` | calls `all`, publishes `_site/` after exit code 0 |
| Cover page, navigation | `003-handbook-shell-design` | replaces the placeholder `index.qmd` and the minimal navigation in `_quarto.yml` |
| Lean colours, Plotly widgets, images placed by hand | `005-page-content-blocks` | a syntax definition; embedding; how `figures/` is tracked |

---

## Phase 1: Setup

**Purpose**: Dependencies, ignored files, the mathematics library

- [X] T001 Add `doit`, `numpy` and `seaborn` as project dependencies with uv, so that `pyproject.toml` and `uv.lock` change together and `uv sync` installs them (FR-001, FR-002). Keep pytest and ruff in the dev group. *Done on 2026-12-26: doit 0.37.0, numpy 2.5.5, seaborn 0.13.2 locked.*
- [X] T002 Add `.quarto/` and `figures/` to `.gitignore` under "Made by the build": Quarto's cache and the generated figures are never committed (contract rule 10). *Done on 2026-12-26.*
- [X] T003 Put MathJax 3.2.2 into `libs/mathjax/`: `tex-chtml-full.js`, `output/chtml/fonts/woff-v2/` and the licence file as `LICENSE`. Take them from the npm package `mathjax`, download the archive into a new empty folder outside the repository, compare its SHA-512 value with the one the npm registry publishes, and copy only these files (research.md, D2). *Done on 2026-12-26: SHA-512 matched, 25 files, 1.7 MB. The fonts are in a folder named `woff-v2`.*

**Checkpoint**: `git status` shows `pyproject.toml`, `uv.lock`, `.gitignore`, `libs/`; `libs/mathjax/LICENSE` exists.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The Quarto project, the code that finds tasks, and the doit entry point

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create `_quarto.yml`: a `website` project writing to `_site`, rendering `index.qmd` and the pages under `pages/` and nothing else, copying `libs/`, MathJax loaded from `libs/mathjax/tex-chtml-full.js` through `format.html.html-math-method`, the preview on port 4321 without opening a browser, no computational engine. Create the placeholder home page `index.qmd` (FR-003, FR-012). *Done on 2026-12-26. Both patterns start with `./`, because Quarto otherwise matches every folder of that name anywhere (research.md, D8). A one-item navbar removes a Quarto warning.*
- [X] T005 Implement `scripts/build_tasks.py`: `Page` finding for `index.qmd` and the pages under `pages/`; `Page.includes`, `Page.images` read from the page text; `Page.shared` as listed in `data-model.md`; `FigureScript.inputs` and `FigureScript.outputs` read with `ast` from `INPUTS` and `OUTPUTS`; the functions that return the task dictionaries `figure:*` and `render:*`, and the check of `prune`. Importing the module imports nothing outside the standard library (FR-005, FR-007, FR-008, FR-013; contract rule 9). *Done on 2026-12-26. An include inside a code block counts as an input, as Quarto runs shortcodes there; a `_metadata.yml` at the project root counts too.*
- [X] T006 Create `tests/test_build_tasks.py`, the fast checks, built on T005. (a) On a folder made for the test: a page's inputs are its includes, its images, the shared files and the `_metadata.yml` files on its way down, and no other file. (b) A path that starts with `/` is taken from the project root, and an Internet address is skipped. (c) A figure script's `INPUTS` and `OUTPUTS` are read without running the script. (d) `INPUTS` or `OUTPUTS` that is not a literal list of strings is reported, and so is an output outside `figures/`. (e) On the real project: every input of every task exists or is the output of a figure task, and no two tasks have the same name. Every failure message names its subject. *Done on 2026-12-26: 15 checks. (c) uses a script that ends the process if it runs; the stale-output check and the polyfill removal are tested here too.*
- [X] T007 Create `dodo.py`: the groups `site` (default task), `pages`, `figures`, `all`, the tasks `test`, `preview`, `prune`, and `clean` that removes `_site/`, `.quarto/` and the folders left empty under `figures/`. It hands the dictionaries of T005 to `doit` and checks before the first run that Quarto is installed, with a message that names the README section that explains it (FR-006, FR-009, FR-010; `contracts/doit-tasks.md`). *Done on 2026-12-26. A task function must return a generator; a file that breaks the rules ends the build with one line.*

**Checkpoint**: `uv run doit list --all` prints the tasks; `uv run doit` builds the site.

---

## Phase 3: User Story 2 - Pages from Quarto templates (Priority: P2)

**Goal**: A temporary page that carries all six content kinds, built from real files

**Independent Test**: After a build, `_site/pages/pipeline-check.html` shows text, an equation, a Python listing, a Lean listing, two plots and a working slider.

- [X] T008 Create `code_samples/pipeline-check/bce_numpy.py` (binary cross-entropy in NumPy, written in the stable form) and `code_samples/pipeline-check/threshold_numpy.py` (precision and recall against the decision threshold). They are plain functions with a short docstring each: the code that the page shows and the figure scripts use (FR-012). *Done on 2026-12-26.*
- [X] T009 Create `tests/pipeline-check/test_bce_numpy.py`: the stable form equals the plain formula away from the ends, stays finite at extreme values, is zero for a perfect prediction and symmetric in the class label (FR-014). *Done on 2026-12-26: 4 checks.*
- [X] T010 Create `lean/pipeline-check/bce.lean`: the same loss as one definition, on the reals. It is listed on the page and is not compiled in this feature. *Done on 2026-12-26.*
- [X] T011 Create `plots/pipeline-check/bce_curve.py`: `INPUTS` is the code sample of T008, `OUTPUTS` is `figures/pipeline-check/bce_curve.svg` (loss against predicted probability, both labels) and `figures/pipeline-check/interactive.html` (a slider for the predicted probability and the loss for both labels, plain HTML and JavaScript, no library). *Done on 2026-12-26. The figure script loads the code sample with `runpy`, so it uses the function the page shows.*
- [X] T012 Create `plots/pipeline-check/threshold_curve.py`: `INPUTS` is `code_samples/pipeline-check/threshold_numpy.py`, `OUTPUTS` is `figures/pipeline-check/threshold_curve.svg`. It shares no input with T011, which the check of SC-004 needs. *Done on 2026-12-26.*
- [X] T013 Create `pages/pipeline-check.qmd`: a title, a paragraph that says the page is temporary, a numbered equation, the two code listings and the Lean file shown with `{{< include >}}`, the two plots shown with `![...]()` and the widget included as HTML. Links to the home page. *Done on 2026-12-26. The link to the page is on the home page.*

**Checkpoint**: With Phase 2 done, `uv run doit site` writes `_site/index.html` and `_site/pages/pipeline-check.html`.

---

## Phase 4: User Story 3 - Fast incremental rebuilds (Priority: P3)

**Goal**: The slow tests that prove what is rebuilt and what is left alone

**Independent Test**: `uv run pytest tests/test_build.py` passes.

- [X] T014 Create `tests/test_build.py` with the check of a clean build on a copy of the project: `_site/index.html` and the page exist; the page holds the six content kinds; the MathJax tag names a file inside `_site`, and no script or style sheet comes from an Internet address; `_site/` holds nothing from `specs/`, `docs/`, `README.md` or `.venv/`; the listings on the page equal the files they were read from (FR-003, FR-004; contract rules 4 and 5). *Done on 2026-12-26. Pandoc writes a polyfill script from the Internet in front of the MathJax script; the build removes that line after each render (research.md, D9). Quarto copied five files of `.venv/` into the site until the patterns in `_quarto.yml` were anchored (D8).*
- [X] T015 Add to `tests/test_build.py` the checks of incremental builds, comparing the times of the files written: a second run writes nothing and takes under 2 s (FR-006, SC-002); an edit of the home page rewrites only `_site/index.html` (FR-007); an edit of `bce_numpy.py` makes `bce_curve.py` run again and the page with it, and leaves the outputs of `threshold_curve.py` alone (FR-007, FR-013, SC-004); an edit of `_quarto.yml` rewrites every page (FR-008); a deleted page's HTML is removed; a deleted figure file is made again before the page is rendered; a deleted HTML file is made again. *Done on 2026-12-26. A figure script makes all its files together, so one deleted file runs the whole script.*
- [X] T016 Add to `tests/test_build.py`: a page with a missing include, and a page Quarto cannot read, each fail the build with a non-zero code and the path of the file in the output (contract rules 1 and 2); `doit clean` leaves no `_site/`, no `.quarto/` and no generated figure; a rebuild after `clean` is complete (FR-010, SC-005); with twelve added pages, rebuilding one page takes under a quarter of a full clean rebuild (SC-003). *Done on 2026-12-26. A page Quarto could not read did not fail the build at first: a string returned to doit is a success. The actions now return `False` and print the file (research.md, D6). With 14 pages: clean build 20.3 s, one page 1.4 s.*

**Checkpoint**: `uv run doit all` runs the checks, the figures and the site, and ends with code 0.

---

## Phase 5: User Story 4 - Checks on every change (Priority: P4)

**Goal**: One task runs the code style check and the tests, and fails when either fails

- [X] T017 Make the `test` task run `ruff check` and then `pytest`, in that order, and add to `tests/test_build.py` the proof that a failing test makes the task fail with the name of the test in its output (FR-014). *Done on 2026-12-26. The proof also checks that a style error stops the task before the tests run. `pyproject.toml` tells ruff to accept imports after `INPUTS` and `OUTPUTS` in `plots/`.*

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: What the tests cannot see, and the features that waited for this one

- [X] T018 Open the built site in a browser at a sub-path and check by hand: the equation is typeset with MathJax's own fonts, both plots show, the slider changes its numbers; the same on the home page. Write the result into `research.md`. *Done on 2026-12-26, in ZCode's in-app browser with the site served under `/MetricCookbook/`: 6 equations typeset, 5 font files delivered by the site, no failed request, nothing from another host; the slider at 0.25 gives 1.386 and 0.288; the home page loads and its link to the page resolves.*
- [ ] T019 Run the tasks of spec 008 that waited for this feature (T007, T011, T013, T014, T015) and mark them there.
- [X] T020 Write the measured times of a no-op run, a one-page rebuild and a clean build into `research.md`. *Done on 2026-12-26, section D11: 0.11 to 0.13 s, 2.1 s, 6.0 s on the real project.*

---

## Dependencies & Execution Order

- **Phase 1** first: T002 and T003 are independent of each other.
- **Phase 2** depends on Phase 1: T004 needs T003, T007 needs T005.
- **Phase 3** needs Phase 2 (T005 and T007 define what a page and a figure script must look like). T008 to T013 are independent of each other; T009, T011 and T013 use the files of T008 and T010.
- **Phase 4 and 5** need Phase 3.
- **Phase 6** last.

## Notes

- Commit only when the user asks; "commit and push" means `main` itself.
- Nothing under `docs/.ideas/` is touched.
