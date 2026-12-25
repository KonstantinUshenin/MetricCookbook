---
name: "mc-skeleton"
description: "Creates the skeleton of a page at {part}/{section}/{term} from a topic, with the files that go with it"
---

# mc-skeleton

Create the skeleton of one page of MetricCookbook and the files that go with it.
Nothing else is written: the text, mathematics, Lean, code, figures and widgets
are left as marked empty blocks for the other skills.

## What you are given

- `path`: `{part}/{section}/{term}`. Each of the three names uses lowercase
  letters, digits and `-` only.
- `topic`: what the term is about, in the words of the author.
- Page type: `Long` (the default) or `Short`. A Short Page is given together
  with the path of its Long Page.

If the topic is missing, ask for it and create nothing.

## Rules

1. A path with other characters, with fewer or more than three names, or that
  leads anywhere under `docs/.ideas/` is refused with a message.
2. If `pages/{path}.qmd` exists, stop and say so. Never overwrite a page.
3. If a companion file already exists, leave it as it is and say so.
4. Take the structure of the page and of every file from this file only.
5. Do not read or change `docs/.ideas/`. Read `notation.md` at the root: the
   header of the page lists the symbols the page will use, one per line.
6. Use the topic for the header: `title` is the term in words, `topic` is the
   topic as it was given. Do not write the text of the page.

## Steps for a Long Page

Write `pages/{path}.qmd` with this content. Replace `{P}` by the three names,
`{TITLE}` and `{TOPIC}` by the header, and drop the comment lines that start
with "mc-skeleton:".

```qmd
---
title: "{TITLE}"
topic: "{TOPIC}"
type: Long Page
aliases: []
symbols: []
---

<!-- mc:start text -->

<!-- mc-skeleton: the author's agent writes the text between the markers -->

<!-- mc:end text -->

## Mathematics {#sec-math}

<!-- mc:start math -->

_Not written yet._

<!-- mc:end math -->

## Formal statement {#sec-lean}

<!-- mc:start lean -->

```{.lean}
{{< include /lean/{P}.lean >}}
```

<!-- mc:end lean -->

## Code examples {#sec-code}

<!-- mc:start code -->

::: {.panel-tabset group="library"}
## PyTorch

```{.python}
{{< include /code_samples/{P}_torch.py >}}
```

## JAX

```{.python}
{{< include /code_samples/{P}_jax.py >}}
```

:::

<!-- mc:end code -->

## Figures {#sec-figures}

<!-- mc:start figures -->

<!-- mc:end figures -->

## Interactive widgets {#sec-widgets}

<!-- mc:start widgets -->

<!-- mc:end widgets -->
```

Then create these companion files.

`code_samples/{P}_torch.py` and `code_samples/{P}_jax.py`:

```python
"""{TITLE} in PyTorch. Written by mc-code."""


def implementation_of_the_term(*args, **kwargs):
    """Written by mc-code."""
    raise NotImplementedError
```

In the JAX file the docstring says "in JAX".

`tests/{part}/{section}/test_{term}.py`:

```python
"""Tests of the code shown on the page of {term}. Written by mc-code."""
```

`plots/{P}_main.py`:

```python
"""Figures of the page of {term}. Written by mc-figures."""

INPUTS = []
OUTPUTS = []
```

`lean/{P}.lean`:

```lean
-- Formal statement of {term}. Written by mc-math-lean.
```

## Steps for a Short Page

Write `pages/{path}.qmd` and no companion file:

```qmd
---
title: "{TITLE}"
topic: "{TOPIC}"
type: Short Page
long-page: "{LONG}"
---

<!-- mc:start text -->

<!-- mc-end text -->

## Definition {#sec-definition}

<!-- mc:start math -->

_Not written yet._

<!-- mc-end math -->
```

`{LONG}` is the path of the Long Page the author gave.

## Landing pages

A part or a section that has no landing page yet gets one. A part's landing
page is `pages/{part}/index.qmd`, a section's is `pages/{part}/{section}/index.qmd`:

```markdown
---
title: "{Part or section in words}"
type: Landing page
---

<!-- mc:start text -->

<!-- mc-end text -->

## Entries

<!-- mc:start entries -->

- [{TITLE}]({term}.qmd)

<!-- mc:end entries -->
```

If the landing page exists, add `- [{TITLE}]({term}.qmd)` inside the
`entries` markers when the term is not listed yet. Change nothing else in it.

## Report

Say which files were created, which were left alone, and which skill to run
next: `mc-math-lean`, then `mc-code`, then `mc-figures`.
