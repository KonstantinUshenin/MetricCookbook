# Research: Incremental Static Site Build with uv, Quarto, and doit

**Date**: 2026-12-26
**Status**: done
**Machine**: Linux, Quarto CLI 1.8.27, uv 0.9.28, Python 3.12, doit 0.37.0

Every statement marked "measured" was run on this machine on 2026-12-26: in throwaway Quarto and doit projects under `/tmp`, in the real project, and in its tests.

## Decisions

### D1. One Quarto call per page, one doit task per page

- `quarto render pages/a/b/one.qmd` inside a `website` project writes only `_site/pages/a/b/one.html` and leaves every other page untouched (measured). That is what makes a per-page task possible: its target is one file.
- Cost of one call: 1.4 to 2.1 s (measured). One `quarto render` of the whole 3-page project took 2.2 s (measured), so most of the cost of a call is starting Quarto.
- A single-page call does not remove the output of a page whose source was deleted. A project-wide render does (measured). So stale files are removed by a separate step, see D5.
- A single-page call creates a redirect stub `_site/index.html` only when no `_site/index.html` exists (measured). It is replaced when `index.qmd` is rendered.
- Each call also refreshes `search.json`, `sitemap.xml` and `robots.txt` for the whole project (measured: the sitemap lists both pages after a render of one of them).
- Alternatives not taken: one project-wide render for the first build (faster from about a dozen pages on, but two render modes to keep correct); `doit -j 4` (several Quarto processes share the `.quarto/` cache, not tested). Both can be added later without changing the task contract.

### D2. MathJax, served from inside the site

The user decided on 2026-12-26: "Use MathJax. Not KateX".

- The setting is `format.html.html-math-method` with `method` and `url`. A key under `format.html.math` is ignored without a message (measured).
- By default Quarto loads MathJax from `https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml-full.js` (measured). That breaks the offline and local-server requirement of spec 001, so the library is shipped inside the site.
- With `url: libs/mathjax/tex-chtml-full.js` (no leading slash), Quarto rewrites the address for every page: the nested page got `../../../libs/mathjax/tex-chtml-full.js`, the home page got `libs/mathjax/tex-chtml-full.js` (measured). Relative addresses also work when the site is hosted under a sub-path such as `github.io/user/repo/`.
- MathJax 3.2.2 is taken from the npm package `mathjax`: `es5/tex-chtml-full.js` and `es5/output/chtml/fonts/woff-v2/` (the fonts it asks for next to the script; 23 files, `.woff`). The npm registry publishes a SHA-512 value for the package archive; it was compared before anything was copied (matched). The result is 25 files, 1.7 MB. MathJax is under the Apache-2.0 licence, and the licence file is kept next to it.
- Only a page with mathematics loads MathJax at all (measured in the browser: the home page has no MathJax script).
- **Checked in the browser** (ZCode's in-app browser, the site served by a plain static server under `/MetricCookbook/`, like GitHub Pages): the page loads MathJax from the site, 6 equations are typeset, the 5 font files it needs are delivered by the site with status 200, no request fails, and nothing is requested from another host.

### D3. What a page depends on

Quarto does not report dependencies, so the build finds them by reading the page text:

| The page contains | The build adds as an input |
|---|---|
| `{{< include /path >}}` (project root) or `{{< include path >}}` (next to the page) | that file, **also when the shortcode stands inside a code block** |
| `![...](path)` or `![](path)` outside a code block | that file, unless the address starts with `http://`, `https://`, `//`, `data:` or `mailto:`, or is only an anchor |
| nothing special | `_quarto.yml`, plus `_variables.yml`, `theme.scss` and `literature/references.bib` when they exist |
| nothing special | every `_metadata.yml` from the project root down to the page's folder |

- `{{< include /code_samples/x.py >}}` from a page three folders deep works (measured). An include never runs code: Quarto reads the file and prints it.
- A page shows a code file by putting the include inside a fenced block. Quarto runs the shortcode there, so the build must read it there too. The first version of the build skipped code blocks and would not have rendered a page again after its code changed; a fast test caught it.
- An image address that starts with `/` is taken from the project root: `![](/figures/pipeline-check/bce_curve.svg)` on `pages/pipeline-check.qmd` became `../figures/pipeline-check/bce_curve.svg` (measured).

### D4. What a figure script declares

A figure script is a plain Python file with two literal lists right under its docstring, `INPUTS` and `OUTPUTS`. The build reads them with `ast` without importing the script, so discovering tasks does not import NumPy, pandas or seaborn. Because the lists come before the imports, `pyproject.toml` tells ruff not to complain about late imports in `plots/`. The build makes the folders of the outputs before it runs a script.

### D5. Removing stale output without a rebuild action

`doit` skips a task without targets only when an `uptodate` check says it is up to date (measured). The `prune` task uses that: its check lists the pages in `_site` and the files under `_site/figures/` and `_site/libs/`, and is false when one of them has no source. So a run with nothing to remove executes no action for it, which is what SC-002 asks for.

### D6. How doit 0.37 behaves (measured, and read in its source)

- A task function must return a dictionary or a generator. A list is refused. A function that yields several dictionaries is a group: the function's name is the group, each dictionary's `name` is the task inside it. A function that returns one dictionary must not set `name`.
- A group is a task with `actions: None` and `task_dep`. In the default single-process mode the listed tasks run first, in order.
- **A Python action fails the task only when it returns `False` or raises.** A string is a result and counts as success. The first version of the build returned a message and a page that Quarto could not render would still have passed; a slow test caught it. The build now prints the message and returns `False`.
- **What a Python action prints is kept by doit**, and shown only when the task fails, unless the task says `"io": {"capture": False}`. The `prune` task says it, so that it reports what it removed.
- **A file counts as changed when its content changed, not when its time changed.** doit stores time, size and MD5 of every input in `.doit.db`. `touch` on a page rebuilds nothing; an appended line rebuilds that page. When `.doit.db` is gone, every task runs once more and then the file is rebuilt. So losing it is harmless but costs one full build.
- When the list of inputs of a task changes, the task runs again.
- When a page task lists a file that is the target of a figure task, `doit` runs the figure task first and renders the page again when the figure was made again (measured).
- A target that is missing is made again (measured).
- `doit clean` runs in reverse order of the build: the `prune` task first, the figure tasks last. So each figure task cleans its own files and the folders left empty, in a callable, instead of `clean: True`.
- `clean` actions take a list of arguments: `(shutil.rmtree, [path, True])`.

### D7. Other findings

- Quarto leaves `.quarto/` (project cache, index, cross-references) in the project root. It is not committed and `clean` removes it.
- Pandoc's highlighter knows 162 languages and none of them is Lean (`quarto pandoc --list-highlight-languages`, measured). `quarto pandoc --syntax-definition=FILE` is accepted. A Lean definition is work for spec 005. Quarto keeps `lean` as the class of the listing, so a definition can be attached to it later.
- With automatic navigation Quarto prints `WARN Unable to resolve link target: pages/index.qmd`. An explicit `navbar` with one entry removes the warning (measured). The navigation of spec 003 replaces it.
- **The port of the preview must be set under `project`:** `project.preview.port` and `project.preview.browser` (Quarto's reference "Projects > Preview"). At the top level of `_quarto.yml` the `preview` key is ignored without a message, and `quarto preview` listens on a random port between 3000 and 8000 (measured twice: 5845 and 6347). README's long check caught it, because the address README states did not answer. With the setting under `project`, the preview listens on 4321 and the address answers with status 200 (measured).

### D8. Quarto patterns must start with `./`

**Quarto takes a pattern without a leading `./` or `/`, such as `libs/**`, as "every folder named `libs` anywhere in the project".** Measured with `resources`: `libs/**`, `libs/*` and `libs` all copied `x/libs/b.js` and `deep/a/libs/d.js`; `./libs/**` and `/libs/**` copied only `libs/a.js`. With the unanchored pattern the real build copied five files of the Python environment, `.venv/…/pandas/tests/libs/`, into `_site/.venv/`. Both `render` and `resources` in `_quarto.yml` are now anchored, and the slow test allows only known names at the top of `_site/`.

### D9. Pandoc adds a polyfill from the Internet

For a page with mathematics pandoc writes `<script src="https://cdnjs.cloudflare.com/polyfill/v3/polyfill.min.js?features=es6">` before the MathJax script (measured). Browsers have had what it provides for years, and the site must not depend on the Internet, so the build removes that line from every rendered page right after Quarto wrote it. If pandoc stops writing it, nothing happens. If it writes another Internet address, the test that looks for outside addresses fails.

### D10. No engine, so no page code runs

`_quarto.yml` sets no engine (no `knitr`, no `jupyter`). A `{python}` chunk on a page is shown as a listing and is not executed (measured in a slow test: the chunk's `write_text` never created its file).

### D11. Numbers a person should know

| On the real project | Measured |
|---|---|
| `uv sync` after the first time | not measured separately; packages were installed in 11 s on 2026-12-26 |
| A clean build (2 figure scripts, 2 pages) | 6.0 s |
| One page edited (only that page is rendered) | 2.1 s |
| A run with nothing to do | 0.11 to 0.13 s |
| On a copy with 14 pages: a clean build | 20.3 s |
| On a copy with 14 pages: one page edited | 1.4 s, which is 7 % of a clean build |
| On a copy with 14 pages: nothing to do | 0.10 s |
| All 8 slow build tests | about 100 s |

SC-003 asks for under a quarter of a clean rebuild. With two pages a one-page rebuild is 35 % of a clean build, because starting Quarto is most of the cost of both. From about five pages on the share falls under a quarter; the test measures it with fourteen pages.

## Known limits

- A clean full build takes about 1.5 s per page. At several hundred pages this is minutes. The fix, if it matters, is one project-wide render when many pages are missing at once.
- After a page is deleted, `search.json` and `sitemap.xml` still list it until any page is rendered again.
- Lean code is listed without colours and is not compiled here.
- The interactive widget is hand-written HTML and JavaScript. Plotly embedding is work for spec 005.
- `figures/` is ignored by Git. How images placed by hand are tracked is decided in spec 005.
- `site-url` in `_quarto.yml` is `https://konstantinushenin.github.io/MetricCookbook/`, the address GitHub Pages gives the repository. It is the agent's default and can be changed.

## Open questions

None that block the build. Deferred to their specifications: Lean highlighting (005), embedding Plotly output (005), how images placed by hand are tracked in Git (005), the real navigation and cover page (003), publishing (001).
