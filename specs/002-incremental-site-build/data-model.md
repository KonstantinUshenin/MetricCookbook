# Data model: Incremental Static Site Build

**Date**: 2026-12-26
**Status**: done

The build keeps no database of its own. Everything below is either a file on disk or a value computed from files when `doit` starts. `doit` stores its own state in `.doit.db` at the project root; it is not committed. That file holds, for every task, the time, the size and the MD5 value of each input. So a file counts as changed when its content changed, not when only its time changed. When the file is gone, every task runs once more and then the build is incremental again.

## Entities

### Page

A Quarto source file that becomes one HTML page.

| Field | Value | Kept in |
|---|---|---|
| `source` | `index.qmd` or a `.qmd` file under `pages/` | repository |
| `target` | `_site/` + the source path with `.html` | generated |
| `includes` | files the page prints with `{{< include >}}`, also inside a code block | repository or generated |
| `images` | files the page shows with `![](...)` outside a code block | repository or generated |
| `shared` | `_quarto.yml`, `_variables.yml`, `theme.scss`, `literature/references.bib`, `_metadata.yml` on the way down | repository |
| `navigation` | the path, the `title` and the `order` of every page, which the sidebar of every page shows | computed |
| `task` | `render:` + the source path without `.qmd` | computed |

Rules: `includes`, `images` and `shared` together are the task's `file_dep`; `target` is its only target. Every input must exist when the build starts, or be the target of a figure task. A path that starts with `/` is relative to the project root, any other path is relative to the page. `navigation` is not a file: `doit` keeps its value for the task and compares it at each start, so a page added, removed, renamed or retitled makes every page task out of date.

### FigureScript

A Python file under `plots/` that makes files for pages.

| Field | Value | Kept in |
|---|---|---|
| `script` | the `.py` file | repository |
| `inputs` | the literal list `INPUTS` in the script | repository |
| `outputs` | the literal list `OUTPUTS` in the script | repository |
| `task` | `figure:` + the script path without `.py` | computed |

Rules: the task's `file_dep` are the script and `inputs`; `targets` are `outputs`, all under `figures/`. The action makes the folders of the outputs and runs the script with the environment's Python. `inputs` and `outputs` must be lists of string literals, written right under the docstring of the script. The build makes the folders of the outputs before the script runs.

### SharedInput

A file that every page depends on. A change to one makes every page out of date (FR-008).

### StaleOutput

An HTML file under `_site` whose source page does not exist, or a file under `_site/figures/` or `_site/libs/` whose file of the same name is gone from the project. The `prune` task deletes it, and the folder `_files` that Quarto makes next to a page when it exists.

### Task

The column "Runs when" is about a run after the task has run once.

| Name | Inputs | Outputs | Runs when |
|---|---|---|---|
| `figure:<script>` | script + `INPUTS` | `OUTPUTS` | the content of an input changed, the list of inputs changed, or an output is missing |
| `render:<page>` | page + `includes` + `images` + `shared` + `navigation` | `_site/<page>.html` | the same, or a figure it shows was made again, or the navigation changed |
| `prune` | none | none | a stale output exists |
| `figures` | group of every `figure:*` | | |
| `pages` | group of every `render:*`, then `prune` | | |
| `site` | group: `figures`, then `pages` | | |
| `test` | none | none | always: `ruff check`, then `pytest` |
| `all` | group: `test`, then `figures`, then `site` | | |
| `preview` | none | none | always: `figures` first, then Quarto's preview server |

`site` is the default task, so `uv run doit` and `uv run doit site` do the same. Right after a render, the build removes from the page the polyfill script that pandoc loads from the Internet (research.md, D9).

## State changes

1. **Clean checkout.** No targets exist. Every figure task runs, then every page task, and the site is complete (FR edge case "clean checkout").
2. **Nothing changed.** Every target exists and no input changed its content since its task ran. No action runs (FR-006, SC-002). A file that was only touched does not count as changed.
3. **One page edited.** One page task is out of date. Only its HTML is written again (FR-007, SC-003).
4. **One figure input edited.** One figure task runs and makes all its files. Their times change, so the pages that show them are out of date and no other figure runs (FR-007, FR-013, SC-004).
5. **Shared input edited.** Every page task is out of date and runs (FR-008).
6. **Page deleted.** Its task no longer exists. `prune` finds its HTML in `_site` and removes it (FR edge case "deleted or renamed").
7. **Figure output deleted.** Its figure task runs before any page that shows the file (FR edge case "missing prerequisite").
8. **Interrupted build.** A target that was not written is missing, so its task runs again (FR edge case "interrupted").
9. **`doit clean`.** Every figure file and the folders left empty are removed, then `_site/` and `.quarto/` (FR-010).
10. **`.doit.db` gone.** Every task runs once more, because `doit` no longer knows what its inputs looked like.
11. **Page added, removed, renamed or retitled.** The navigation of every page changed, so every page task is out of date and runs. A page whose source is gone has no task; `prune` removes its HTML. The text of a page does not count: it is state 3.

## Validation rules

- A page whose include or image is missing stops its own task with the name of the file. The other pages are still rendered, and `doit` ends with a non-zero code, so nothing is published (User Story 2, scenario 3).
- A figure script whose `INPUTS` or `OUTPUTS` is not a literal list of strings is reported when the tasks are read, before anything runs.
- An output declared outside `figures/` is refused: `clean` removes targets, and only generated files may be targets.
- An include or an image address that leads outside the project is reported with the name of the page.
- A page that Quarto cannot read, or a figure script that fails, fails its task with a line that names the file. The build ends with a non-zero code.
