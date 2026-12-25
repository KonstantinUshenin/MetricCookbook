"""The HTML files the widget scripts write are read as Markdown by Quarto.

A line that starts with `<td>` or `<th>` ends the HTML block it is in and is
shown as code. Every row of a table is written on one line.
"""

from pathlib import Path

import pytest

WIDGETS = sorted(Path(__file__).resolve().parents[1].glob("figures/**/*.html"))


@pytest.mark.parametrize("widget", WIDGETS, ids=lambda path: str(path.relative_to(Path(__file__).resolve().parents[1])))
def test_no_line_of_a_widget_starts_with_a_table_cell(widget):
    lines = widget.read_text(encoding="utf-8").splitlines()
    assert not [number for number, line in enumerate(lines, start=1) if line.lstrip().startswith(("<td", "<th"))]
