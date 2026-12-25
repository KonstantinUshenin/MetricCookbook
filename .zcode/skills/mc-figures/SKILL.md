---
name: "mc-figures"
description: "Makes the figures and interactive widgets of a term with scripts and shows them on the page"
---

# mc-figures

Make the figures and the interactive widgets of one term. A figure is a file a
script computes; a widget is a small HTML file with its own script. The page
shows them.

## What you are given

- `path`: `{part}/{section}/{term}` of a page made by `mc-skeleton`.
- Optional: which figures or widgets to make or to revise.

## Rules

1. Work only in `plots/{path}_*.py`, in the `figures` and `widgets` markers of
   the page, and in files under `figures/{path}_*` that your scripts make.
2. Stop with a message when the page does not exist, has no such markers, or
   is a Short Page. A Short Page has no figures.
3. If a figure shows what the code of the page computes, the script reads that
   code file: load it with `runpy.run_path` and name it in `INPUTS`. No
   numbers typed by hand in its place. If the code is not written, stop and
   ask for `mc-code`.
4. Do not read or change `docs/.ideas/`. Do not create, overwrite or remove
   any other file under `figures/`: the user places images there by hand.
5. A widget loads no library and no file from the Internet.

## A figure script

Each script is `plots/{path}_{name}.py`. The build reads the first two lists
without running the file, so they are written out in full, right under the
docstring:

```python
"""Figures of the page of {term}: <what this script makes>."""

INPUTS = ["code_samples/{path}_torch.py"]
OUTPUTS = ["figures/{path}_{name}.svg", "figures/{path}_{widget}.html"]

import runpy
from pathlib import Path

import numpy as np
import seaborn as sns
from matplotlib import pyplot as plt
```

- Every path starts from the root of the project. Outputs stay under
  `figures/`.
- Use NumPy, seaborn and Matplotlib. Save as SVG with
  `bbox_inches="tight"` and `metadata={"Date": None}`.
- Put the work in `main()` and call it under `if __name__ == "__main__":`.
- The code of the page, when the figure uses it: `SAMPLE = Path(__file__).resolve().parents[3] / INPUTS[0]`.

## A widget

An HTML fragment saved by a script, with its own `<script>` and no library.
Every element has an id that starts with `mc-{term}-`. Compute in the browser
what the mathematics defines, and state the numbers with several digits.

## The page

Inside the `figures` markers, one image per figure:

```markdown
![<What the figure shows>.](/figures/{path}_{name}.svg){#fig-{term}-{name}}
```

Inside the `widgets` markers, one include per widget:

```markdown
{{< include /figures/{path}_{widget}.html >}}
```

## Before you report

Run the scripts through the build and the style check:

```bash
uv run doit figures
uv run doit site
uv run ruff check plots
```

## Report

Say which files were made, which inputs each script reads, and what each
widget does.
