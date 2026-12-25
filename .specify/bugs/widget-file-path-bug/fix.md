# Bug Fix: Code listings show the path of their file

- **Slug**: widget-file-path-bug
- **Fixed**: 2026-12-26
- **Assessment**: ./assessment.md
- **Status**: applied

## Summary

The option `filename="…"` was removed from the code chunks of the BCE page and from the page template of `mc-skeleton`, so a listing shows the code only. A test keeps the option out of the template.

## Changes

| File | Change | Notes |
|------|--------|-------|
| `pages/part-i/binary-classification/binary-cross-entropy.qmd` | modified | `filename="…"` removed from the Lean, PyTorch and JAX chunks |
| `.zcode/skills/mc-skeleton/SKILL.md` | modified | the same option removed from the three chunks of the template |
| `tests/test_skills.py` | modified | the block-writing check writes the chunks without the option; one test added |

## Tests Added or Updated

- `tests/test_skills.py::test_skeleton_page_does_not_name_the_file_of_a_listing` — the page template of `mc-skeleton` has no `filename=` on its chunks.

## Local Verification

- Commands run: `uv run pytest tests/test_skills.py -k does_not_name` → 1 passed.
- Commands run: `uv run ruff check tests plots code_samples` → all checks passed.
- Commands run: `uv run doit site` → the page rendered; the built HTML holds 0 `code-with-filename` blocks, it held 3 before.
- Manual checks: none in a browser.

## Deviations from Assessment

- None.

## Follow-ups

- `pages/pipeline-check.qmd` still has the option. That page is temporary and was left alone.
- The four slow tests of `tests/test_skills.py` (the ones that build) were not run after the change.
