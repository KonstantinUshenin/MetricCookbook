# Quickstart: Incremental Static Site Build

**Date**: 2026-12-26
**Status**: done

The commands a person runs are written in `README.md` only. This file describes them by their task names, for whoever changes the build.

## Use the build

| Job | doit task | What happens |
|---|---|---|
| Build the site | `site` (also the default) | runs the figure scripts whose inputs changed, renders the pages whose inputs changed, removes output of deleted pages |
| Run the checks | `test` | `ruff check`, then `pytest`; the slow tests build copies of the project and take about two minutes |
| Run everything | `all` | `test`, then `figures`, then `site` |
| Make the figures | `figures` | every `figure:*` task that is out of date |
| Open the site locally | `preview` | `figures`, then Quarto's preview server on port 4321 |
| Start from zero | `clean` (subcommand) | removes every target, `_site/` and `.quarto/` |

All of them run through `uv run` inside the project environment (FR-002).

A file counts as changed when its content changed. Touching a file without changing it rebuilds nothing.

## Add a page

1. Write `pages/<part>/<section>/<page>.qmd`.
2. Show code with `{{< include /code_samples/<section>/file.py >}}`, also inside a code block; show an image with `![...](/figures/<section>/file.svg)` or a path relative to the page.
3. Build. The new page is found the next time `doit` starts; nothing has to be registered.

## Add a figure

1. Write `plots/<section>/name.py` with two literal lists right under its docstring:

   ```python
   INPUTS = ["code_samples/<section>/file.py"]
   OUTPUTS = ["figures/<section>/name.svg", "figures/<section>/name.html"]
   ```

2. The script writes every path in `OUTPUTS` when it is run. The build makes the folders. Import what it needs after the two lists, as usual; the build reads the two lists without running the script.
3. Show the files from a page. The figure is made before the page that shows it.

## Change the layout

Edit `_quarto.yml`, `theme.scss`, a `_metadata.yml` or `literature/references.bib`. The next build renders every page. Keep every pattern in `_quarto.yml` starting with `./`: without it Quarto takes `libs/**` as every folder named `libs` anywhere in the project.

## Upgrade MathJax

Replace the files under `libs/mathjax/` with the same files from a newer `mathjax` npm package: `es5/tex-chtml-full.js`, `es5/output/chtml/fonts/woff-v2/` and `LICENSE`. Check the SHA-512 value that the npm registry publishes for the archive. No page changes.

## Change the build

`scripts/build_tasks.py` finds the pages and the figure scripts and returns the task dictionaries. `dodo.py` hands them to `doit` and defines the groups. `tests/test_build_tasks.py` checks the finding on small folders made for the test. `tests/test_build.py` runs real builds on a copy of the project.
