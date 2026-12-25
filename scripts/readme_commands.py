"""Read the run instructions out of README.md.

README.md is the only place where the project's commands are written. The check in
tests/test_run_instructions.py reads it through this module, following the contract in
specs/008-run-instructions/contracts/readme-commands.md.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

README = "README.md"

# The three job labels, in the order in which README must name them.
JOB_LABELS = ("Build the site", "Open the site locally", "Write a page")
# The job labels must stand within this many lines from the top of README.
TOP_LINES = 30

# Seconds the check waits. The first command is the set-up, which downloads packages.
SETUP_TIMEOUT_S = 1200
BLOCKING_TIMEOUT_S = 900
SERVE_TIMEOUT_S = 60

SKILL_TABLE_HEADING = "Write a page"
SKILL_TABLE_COLUMNS = ("Skill", "What it does", "How to ask")
SKILLS_PATTERN = ".zcode/skills/mc-*/SKILL.md"

# Folders that are not scanned for a command written a second time.
NOT_SCANNED = (
    ".git",
    ".venv",
    "_site",
    "figures",
    "specs",
    "docs/.ideas",
    ".specify",
    ".zcode",
)

_FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_RUN_FROM = re.compile(r"#\s*run-from:\s*(\S+)\s*$")
_SERVE = re.compile(r"#\s*serve:\s*(\S+)\s*$")
_FIELD = re.compile(r"^([A-Za-z_][\w-]*):(?:\s+(.*))?\s*$")
_BLOCK_SCALARS = {
    ">": "fold",
    ">-": "fold",
    ">+": "fold",
    "|": "literal",
    "|-": "literal",
    "|+": "literal",
}


class ReadmeError(ValueError):
    """README.md or a skill file breaks the contract, so that it cannot be read."""


@dataclass(frozen=True)
class Command:
    """One documented command."""

    order: int
    text: str
    run_from: str
    mode: str  # "blocking" or "serve"
    serve_url: str | None
    timeout_s: int


@dataclass(frozen=True)
class Skill:
    """One mc- skill, read from the front matter of its SKILL.md."""

    name: str
    description: str | None
    path: Path  # relative to the repository root


@dataclass(frozen=True)
class SkillRow:
    """One row of the table of skills in README.md, without code backticks."""

    skill: str
    description: str
    how_to_ask: str


def commands(text: str) -> list[Command]:
    """Return the documented commands, in the order in which README gives them."""
    result = []
    for tag, body, line_number in _fenced_blocks(text):
        if tag != "bash":
            continue
        run_from = "."
        serve_url = None
        words = []
        for raw in body:
            stripped = raw.strip()
            if not stripped.startswith("#"):
                words.append(stripped)
                continue
            match = _RUN_FROM.fullmatch(stripped)
            if match:
                run_from = match.group(1)
            match = _SERVE.fullmatch(stripped)
            if match:
                serve_url = match.group(1)
        command = _join_continuations(words)
        if not command:
            raise ReadmeError(
                f"{README} line {line_number}: a bash block without a command"
            )
        if "\n" in command:
            raise ReadmeError(
                f"{README} line {line_number}: a bash block must hold one command"
            )
        order = len(result) + 1
        mode = "serve" if serve_url else "blocking"
        if mode == "serve":
            timeout = SERVE_TIMEOUT_S
        elif order == 1:
            timeout = SETUP_TIMEOUT_S
        else:
            timeout = BLOCKING_TIMEOUT_S
        result.append(Command(order, command, run_from, mode, serve_url, timeout))
    if not result:
        raise ReadmeError(f"{README} documents no command: it has no bash block")
    return result


def job_label_lines(text: str) -> dict[str, int | None]:
    """Return, for each job label, the number of the first line that names it."""
    lines = text.splitlines()
    result = {}
    for label in JOB_LABELS:
        result[label] = next(
            (n for n, line in enumerate(lines, start=1) if label in line), None
        )
    return result


def front_matter(text: str) -> dict[str, str]:
    """Return the top-level fields of a YAML front matter.

    It covers what a skill file uses: a ``key: value`` line with a plain, quoted or
    block scalar. It is not a YAML parser.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    index = 1
    while index < len(lines) and lines[index].strip() != "---":
        line = lines[index]
        match = _FIELD.match(line)
        if match is None or line[0].isspace():
            index += 1
            continue
        key = match.group(1)
        value = (match.group(2) or "").strip()
        block, index = _indented_block(lines, index + 1)
        if value in _BLOCK_SCALARS:
            joined = " ".join if _BLOCK_SCALARS[value] == "fold" else "\n".join
            fields[key] = joined(part.strip() for part in block)
            continue
        parts = [_unquote(value)] if value else []
        parts += [part.strip() for part in block]
        fields[key] = " ".join(part for part in parts if part)
    return fields


def skills(root: Path) -> list[Skill]:
    """Return the mc- skills of the repository at ``root``."""
    result = []
    for path in sorted(root.glob(SKILLS_PATTERN)):
        fields = front_matter(path.read_text(encoding="utf-8"))
        result.append(
            Skill(
                name=fields.get("name") or path.parent.name,
                description=fields.get("description"),
                path=path.relative_to(root),
            )
        )
    names = [skill.name for skill in result]
    twice = sorted({name for name in names if names.count(name) > 1})
    if twice:
        raise ReadmeError(f"skill name used twice: {', '.join(twice)}")
    return result


def skill_rows(text: str) -> list[SkillRow]:
    """Return the rows of the table of skills, in order."""
    section = _section(text, SKILL_TABLE_HEADING)
    table = []
    for line in section.splitlines():
        if line.strip().startswith("|"):
            table.append(line)
        elif table:
            break
    if len(table) < 2:
        raise ReadmeError(
            f"{README}: the section '{SKILL_TABLE_HEADING}' has no table of skills"
        )
    columns = ", ".join(SKILL_TABLE_COLUMNS)
    if tuple(_cells(table[0])) != SKILL_TABLE_COLUMNS:
        raise ReadmeError(
            f"{README}: the table of skills must have the columns {columns}"
        )
    if not all(re.fullmatch(r":?-+:?", cell) for cell in _cells(table[1])):
        raise ReadmeError(
            f"{README}: under {columns}, the second row must separate the columns"
        )
    rows = []
    for line in table[2:]:
        cells = _cells(line)
        if len(cells) != len(SKILL_TABLE_COLUMNS):
            raise ReadmeError(
                f"{README}: the table of skills has a row without three cells: {line.strip()}"
            )
        rows.append(SkillRow(*cells))
    return rows


def scanned_documents(root: Path) -> list[Path]:
    """Return the Markdown files that are looked at for a command written twice.

    README.md itself is not among them: it is where the commands come from.
    """
    readme = root / README
    result = []
    for directory, subdirectories, files in os.walk(root):
        here = Path(directory)
        base = here.relative_to(root).as_posix()
        base = "" if base == "." else base + "/"
        subdirectories[:] = sorted(
            name for name in subdirectories if not _is_not_scanned(base + name)
        )
        for name in sorted(files):
            path = here / name
            if name.endswith(".md") and path != readme:
                result.append(path)
    return result


def _is_not_scanned(relative: str) -> bool:
    return any(
        relative == name or relative.startswith(name + "/") for name in NOT_SCANNED
    )


def _fenced_blocks(text: str):
    """Yield (tag, body, line number) for each fenced code block in ``text``."""
    closing = None
    tag = ""
    body = []
    start = 0
    for number, line in enumerate(text.splitlines(), start=1):
        if closing is not None:
            # Inside a block: only a closing fence of the same kind ends it.
            if closing.fullmatch(line):
                yield tag, body, start
                closing = None
            else:
                body.append(line)
            continue
        match = _FENCE.match(line)
        if match:
            fence = match.group(1)
            closing = re.compile(
                r"\s*" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*"
            )
            info = match.group(2).strip()
            tag = info.split()[0] if info else ""
            body = []
            start = number
    if closing is not None:
        raise ReadmeError(f"{README} line {start}: a code block that is never closed")


def _join_continuations(lines: list[str]) -> str:
    """Join the lines that end with a backslash; separate the others with a newline."""
    joined: list[str] = []
    for line in lines:
        if joined and joined[-1].endswith("\\"):
            joined[-1] = joined[-1][:-1].rstrip() + " " + line
        else:
            joined.append(line)
    return "\n".join(joined)


def _outside_fences(lines: list[str]):
    """Yield (line number, line) for the lines that are not inside a code block."""
    char = ""
    for number, line in enumerate(lines, start=1):
        if char:
            if re.fullmatch(r"\s*" + re.escape(char) + r"{3,}\s*", line):
                char = ""
            continue
        match = _FENCE.match(line)
        if match:
            char = match.group(1)[0]
        else:
            yield number, line


def _section(text: str, heading: str) -> str:
    """Return the text under ``heading``, up to the next heading of the same or a higher level."""
    lines = text.splitlines()
    level = None
    start = None
    body = []
    for number, line in _outside_fences(lines):
        found = _HEADING.match(line)
        if level is None:
            if found and found.group(2) == heading:
                level = len(found.group(1))
                start = number
            continue
        if found and len(found.group(1)) <= level:
            break
        body.append(line)
    if start is None:
        raise ReadmeError(f"{README} has no heading '{heading}'")
    return "\n".join(body)


def _cells(row: str) -> list[str]:
    """Split a table row into its cells, without the backticks that mark code."""
    inner = row.strip()
    inner = inner.removeprefix("|")
    if inner.endswith("|") and not inner.endswith(r"\|"):
        inner = inner[:-1]
    cells = []
    for cell in re.split(r"(?<!\\)\|", inner):
        cell = cell.strip().replace(r"\|", "|")
        if len(cell) > 1 and cell.startswith("`") and cell.endswith("`"):
            cell = cell[1:-1].strip()
        cells.append(cell)
    return cells


def _indented_block(lines: list[str], start: int) -> tuple[list[str], int]:
    """Return the indented lines from ``start`` on, and the number of the first line after them."""
    block = []
    index = start
    while index < len(lines):
        line = lines[index]
        if line.strip() and not line[0].isspace():
            break
        block.append(line)
        index += 1
    while block and not block[-1].strip():
        block.pop()
    return block, index


def _unquote(value: str) -> str:
    if len(value) > 1 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value
