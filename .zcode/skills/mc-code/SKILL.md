---
name: "mc-code"
description: "Writes the PyTorch and JAX code examples of a term, with their test, and shows them on the page"
---

# mc-code

Write the code examples of one term: one file in PyTorch, one file in JAX, and
the test of both. The page shows the files; it holds no code of its own.

## What you are given

- `path`: `{part}/{section}/{term}` of a page made by `mc-skeleton`.
- Optional: what to write or to revise.

## Rules

1. Work only in `code_samples/{path}_torch.py`, `code_samples/{path}_jax.py`,
   `tests/{part}/{section}/test_{term}.py`, and between
   `<!-- mc:start code -->` and `<!-- mc:end code -->` of the page.
2. Stop with a message when the page does not exist, has no code markers, or
   is a Short Page. A Short Page has no code.
3. Read the mathematics of the page first. If the math block is not written,
   stop and ask for `mc-math-lean`. Both files compute what that block defines.
4. Do not read or change `docs/.ideas/`.
5. The page keeps its `{{< include >}}` listings. Add to the code block only
   prose that says what the code does and where the two libraries differ.

## The two files

- Same function names and the same order in both files.
- One function for the definition of the page, written so that it stays finite
  at the ends. Small helper functions only when they are explained.
- A module docstring that names the term and the equation of the page.
- Types on every function. No printing, no plotting, no file writing.

## The test

One test for each property the mathematics block states: the value at a known
point, the behaviour at the ends, the symmetry, and that both files give the
same value on the same input. Load the files with `runpy.run_path` on their
path, because the folder names contain `-`.

## Before you report

Run the test and the style check:

```bash
uv run pytest "tests/{part}/{section}/test_{term}.py"
uv run ruff check code_samples tests
```

A failing test is reported as not done, with its output.

## Report

Say which functions were written, which tests pass, and anything a reader of
the page should know about the two libraries.
