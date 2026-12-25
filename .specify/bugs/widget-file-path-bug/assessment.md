# Bug Assessment: Code listings show the path of their file

- **Slug**: widget-file-path-bug
- **Created**: 2026-12-26
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: low

## Report (verbatim or summarized)

"Widget for code show path to file also, I do not need this". The screenshot shows the PyTorch tab of the code panel on the page `part-i/binary-classification/binary-cross-entropy`, where the listing has a header bar with the text `.../binary-classification/binary-cross-entropy_torch.py` and a scrollbar.

## Symptom

Each listing of the page (Lean, PyTorch, JAX) is rendered with a bar above the code that holds the path of the included file. The reader should see the code only.

## Reproduction

1. Open `pages/part-i/binary-classification/binary-cross-entropy.html` on the local site.
2. Go to "Code examples" and look at the bar above the code of either tab.

## Suspected Code Paths

- `pages/part-i/binary-classification/binary-cross-entropy.qmd:71`, `:86`, `:92` — the three fenced chunks carry the option `filename="…"`.
- `.zcode/skills/mc-skeleton/SKILL.md:67`, `:80`, `:86` — the template that `mc-skeleton` copies puts the same option on every new page.
- `tests/test_skills.py:204` — writes the option again in the block-writing check.

## Root Cause Hypothesis

The chunk option `filename` tells Quarto to show the name of the file above the listing. Quarto renders it as a `code-with-filename` block; the built page holds three of them. The option comes from the template of `mc-skeleton`, so every page made by it has it. Confidence: high.

## Proposed Remediation

**Preferred**: remove `filename="…"` from the three chunks of the page and from the template in `mc-skeleton/SKILL.md`, and change the test to the same text. The `{{< include … >}}` lines stay, so the page still shows the files.

**Alternatives** (optional):
- Hide the bar with CSS (`code-with-filename-file { display: none }`). The path would still be sent to every reader. Not chosen.

**Files likely to change**:
- `pages/part-i/binary-classification/binary-cross-entropy.qmd`
- `.zcode/skills/mc-skeleton/SKILL.md`
- `tests/test_skills.py`

**Tests to add or update**:
- A test that the page template of `mc-skeleton` has no `filename=` option on its chunks.

## Risks & Considerations

- A reader no longer sees which file the listing comes from. The page can say it in its text where that matters.
- `pages/pipeline-check.qmd` has the same option. That page is temporary and is left alone.

## Open Questions

- None.
