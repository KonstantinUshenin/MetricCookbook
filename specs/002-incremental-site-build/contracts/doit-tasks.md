# Contract: doit tasks of the site build

**Date**: 2026-12-26
**Status**: done
**Owned by**: spec 002. Changed only together with `scripts/build_tasks.py`, `dodo.py` and `README.md`.

The names here are what `doit` shows, what `README.md` names in its commands and what the tests call. Spec 001 (publishing) and spec 008 (run instructions) rely on them.

## Tasks

The column "Runs when" describes a run after the task has run once.

| Task | Kind | Action | Depends on | Output | Runs when |
|---|---|---|---|---|---|
| `site` | group, default | none | `figures`, then `pages` | a complete `_site/` | |
| `pages` | group | none | every `render:*`, then `prune` | | |
| `render:<page>` | file task | Quarto renders the one page; then the build removes the polyfill line that comes from the Internet | the page's inputs; figures it shows; the navigation | `_site/<page>.html` | the content of an input changed, the list of inputs changed, the output is missing, a figure it shows was made again, or the navigation changed |
| `prune` | guarded | deletes stale output and says what | nothing | none | a stale output exists |
| `figures` | group | none | every `figure:*` | | |
| `figure:<script>` | file task | makes the output folders, runs the script | the script and its `INPUTS` | its `OUTPUTS` under `figures/` | as `render:*` |
| `test` | always | `ruff check`, then `pytest` | nothing | none | always |
| `all` | group | none | `test`, then `figures`, then `site` | checks pass and a complete `_site/` | |
| `preview` | always | Quarto's preview server, port 4321, no browser opened | `figures` | none, runs until stopped | always |
| `clean` | subcommand | removes every figure file, `_site/`, `.quarto/` and the folders left empty | | nothing generated remains | |

## Rules

1. **Exit code.** Any task that fails makes `doit` end with a non-zero code. A failed render leaves the previous `_site/<page>.html` in place or none at all; it never writes a half-rendered page. A caller publishes only after code 0.
2. **Exit message.** A missing input is reported by `doit` with the task name and the path. A page Quarto cannot read, a missing Quarto, or a figure script that fails is reported with a line that names the file. Nothing is swallowed.
3. **No code from pages runs while rendering** (FR-012). Code is printed from files; figures are files made earlier by `figure:*` tasks. `_quarto.yml` sets no engine.
4. **Nothing but pages is published.** The top of `_site/` holds only `index.html`, `pages/`, `figures/`, `libs/`, `site_libs/`, `search.json`, `sitemap.xml` and `robots.txt`. `specs/`, `docs/`, `README.md`, `tests/`, `scripts/`, `plots/`, `code_samples/`, `lean/` and `.venv/` never appear there.
5. **Nothing is loaded from the Internet.** Each page with mathematics loads `libs/mathjax/tex-chtml-full.js` through an address relative to the page. The polyfill that pandoc loads from the Internet before MathJax is removed from every rendered page.
6. **Fixed address of the preview.** http://127.0.0.1:4321, taken from `preview.port` in `_quarto.yml`. When the port is taken Quarto chooses another one and prints it.
7. **Page inputs.** As listed in `data-model.md`: the page, its includes (also inside code blocks), its images (outside code blocks), `_quarto.yml`, the existing `_variables.yml`, `theme.scss`, `literature/references.bib`, and every `_metadata.yml` from the root to the page's folder. A page task also depends on the navigation: the path, the title and the `order` of every page, because the sidebar of every page is made from the folder `pages/`. `doit` keeps that value for the task and compares it at each start. A page added, removed, renamed or retitled makes every page out of date; a change to the text of a page makes that page out of date only.
8. **Figure inputs.** The script, plus the literals `INPUTS`; targets are the literals `OUTPUTS`, each under `figures/`.
9. **Discovering tasks is cheap.** Importing `dodo.py` imports nothing heavier than the standard library. The no-op build finishes in under 2 s (SC-002).
10. **What is committed.** Sources, `libs/mathjax/`, `uv.lock`, `pyproject.toml`. Never `_site/`, `figures/`, `.quarto/`, `.doit.db`.
11. **Changed means the content changed.** `doit` compares time, size and checksum of every input. A file that was only touched rebuilds nothing.
12. **Patterns in `_quarto.yml` start with `./`** (or `/`). Quarto takes a pattern without it as "a folder with that name, anywhere in the project".

## Where a rule is checked

| Rule | Test |
|---|---|
| 1, 2 | `tests/test_build.py`: a page with a missing include, and a page Quarto cannot read, each fail the build with a non-zero code, name the file, and leave the other pages in place |
| 3 | `tests/test_build.py`: the listings equal the files they come from; a `{python}` chunk on a page is shown and not run |
| 4, 5 | `tests/test_build.py`: only known names at the top of `_site/`; no script or style sheet from an Internet address; the MathJax tag names a file inside `_site/` |
| 6 | `tests/test_run_instructions.py` (spec 008): the documented preview command answers on that address |
| 7, 8 | `tests/test_build_tasks.py` on folders made for the test, and the navigation against the pages of the project; `tests/test_build.py` with real edits of each kind of input, a page added, and the sidebar of a built page against the pages of the part |
| 9 | `tests/test_build.py`: the time of a run with nothing to do |
| 11 | `tests/test_build.py`: after a run, a second run writes nothing |
| 12 | `tests/test_build.py`: nothing outside the known names is published |
