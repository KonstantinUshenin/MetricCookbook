# Bug Assessment: Two rows of the loss widget show as source code

- **Slug**: widget-rows-as-code
- **Created**: 2026-12-26
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: medium

## Report (verbatim or summarized)

"Something is broken in widgets". The screenshot shows, above the table of the widget, two grey code boxes with the text `<td><output id="mc-binary-cross-entropy-gradient-p"></o…` and the same for `gradient-z`. The table below has the two last rows without a value.

## Symptom

The two last rows of the table of the widget are broken: the cells that hold the two gradient values are shown as code, and the rows in the table have no value.

## Reproduction

1. Open `pages/part-i/binary-classification/binary-cross-entropy.html` on the local site.
2. Go to "Interactive widgets".

## Suspected Code Paths

- `plots/part-i/binary-classification/binary-cross-entropy_main.py` — in `WIDGET`, the last two `<tr>` rows are written on two lines, and the second line starts with `<td>`.

## Root Cause Hypothesis

The widget is an HTML fragment that Quarto reads as Markdown. A line that starts with `<td>` ends the HTML block it is in, and the line, which is indented, is then read as a code block. The built page holds those two lines in `<pre><code>`. Confidence: high.

## Proposed Remediation

**Preferred**: write each row of the table on one line, so no line starts with `<td>`.

**Files likely to change**:
- `plots/part-i/binary-classification/binary-cross-entropy_main.py`
- `tests/test_widget.py` (new)

**Tests to add or update**:
- A test that no line of the widget file starts with `<td>` or `<th>`.

## Risks & Considerations

- None.

## Open Questions

- None.
