"""Check that README.md says what to run, and that what it says is true.

README.md is the only place where the project's commands are written. The rules it must
keep are in specs/008-run-instructions/contracts/readme-commands.md. This module reads
README through scripts/readme_commands.py.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from scripts.readme_commands import (
    JOB_LABELS,
    README,
    TOP_LINES,
    Command,
    ReadmeError,
    commands,
    job_label_lines,
    scanned_documents,
    skill_rows,
    skills,
)

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / README

# Set for the commands the check runs, so that they do not run the check in turn.
CHECK_VARIABLE = "MC_INSTRUCTION_CHECK"
NEEDED_TOOLS = ("uv", "quarto")

# Left out of the clean copy: version control, the environment, what the build makes.
NOT_COPIED = (".git", ".venv", "_site", "figures", ".quarto")
CACHES = ("__pycache__", ".pytest_cache", ".ruff_cache")


def test_three_jobs_near_top() -> None:
    lines = job_label_lines(_readme())
    missing = [label for label, line in lines.items() if line is None]
    assert not missing, f"{README} does not name: " + "; ".join(missing)
    too_low = [
        f"{label} (line {line})"
        for label, line in lines.items()
        if line is not None and line > TOP_LINES
    ]
    assert not too_low, f"below the first {TOP_LINES} lines of {README}: " + "; ".join(
        too_low
    )
    numbers = [line for line in lines.values() if line is not None]
    assert numbers == sorted(numbers), (
        f"{README} must name the jobs in this order: " + ", ".join(JOB_LABELS)
    )


def test_skill_table_matches_skills() -> None:
    try:
        rows = skill_rows(_readme())
        found = skills(ROOT)
    except ReadmeError as error:
        pytest.fail(str(error))
    problems = []
    by_skill: dict[str, object] = {}
    for row in rows:
        if row.skill in by_skill:
            problems.append(f"{README}: the skill {row.skill} has two rows")
        by_skill.setdefault(row.skill, row)
    for skill in found:
        row = by_skill.pop(skill.name, None)
        if row is None:
            problems.append(
                f"{README}: no row for the skill {skill.name} ({skill.path.as_posix()})"
            )
            continue
        if skill.description is None:
            problems.append(
                f"{skill.path.as_posix()}: no description in its front matter"
            )
        elif row.description != skill.description:
            problems.append(
                f"{README}: the row of {skill.name} does not describe it as its file does\n"
                f"  {README}: {row.description!r}\n"
                f"  {skill.path.as_posix()}: {skill.description!r}"
            )
        if not row.how_to_ask.startswith(f"/{skill.name}"):
            problems.append(
                f"{README}: 'How to ask' for {skill.name} must start with /{skill.name}: "
                f"{row.how_to_ask!r}"
            )
    for name in by_skill:
        problems.append(f"{README}: a row for {name}, which is not an mc- skill")
    assert not problems, "\n".join(problems)


def test_commands_are_written_only_in_readme() -> None:
    documents = [
        (path, path.read_text(encoding="utf-8")) for path in scanned_documents(ROOT)
    ]
    problems = [
        f"{path.relative_to(ROOT).as_posix()}: writes a command a second time: {command.text}"
        for command in _commands()
        for path, text in documents
        if command.text in text
    ]
    assert not problems, "\n".join(problems)


@pytest.mark.slow
def test_documented_commands_run_on_a_clean_copy(tmp_path: Path) -> None:
    if os.environ.get(CHECK_VARIABLE) == "1":
        pytest.skip(
            f"{CHECK_VARIABLE} is set: this run was started by the check itself"
        )
    missing = [tool for tool in NEEDED_TOOLS if shutil.which(tool) is None]
    assert not missing, (
        "not on the PATH, so the documented commands cannot be run: "
        + ", ".join(missing)
    )
    copy = tmp_path / "project"
    shutil.copytree(ROOT, copy, symlinks=True, ignore=_ignore_in_copy)
    log = tmp_path / "serve.log"
    failures = []
    try:
        for command in _commands():
            failure = _run(command, copy, log)
            if failure is not None:
                failures.append(failure)
    finally:
        shutil.rmtree(copy, ignore_errors=True)
    assert not failures, "\n\n".join(failures)


def _readme() -> str:
    return README_PATH.read_text(encoding="utf-8")


def _commands() -> list[Command]:
    try:
        return commands(_readme())
    except ReadmeError as error:
        pytest.fail(str(error))


def _ignore_in_copy(directory: str, names: list[str]) -> list[str]:
    if Path(directory).resolve() == ROOT:
        return sorted(
            name
            for name in names
            if name in NOT_COPIED or name in CACHES or name.startswith(".doit.db")
        )
    return sorted(name for name in names if name in CACHES or name.endswith(".pyc"))


def _run(command: Command, copy: Path, log: Path) -> str | None:
    """Run one command in the copy. Return None when it succeeds, else a message."""
    working = copy / command.run_from
    # A virtual environment of the caller would be announced as foreign by uv, and only add noise.
    environment = {
        name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"
    }
    environment[CHECK_VARIABLE] = "1"
    if command.mode == "serve":
        return _run_serving(command, working, environment, log)
    try:
        completed = subprocess.run(
            command.text,
            shell=True,
            check=False,
            cwd=working,
            env=environment,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=command.timeout_s,
        )
    except subprocess.TimeoutExpired:
        return f"{command.text}: did not finish within {command.timeout_s} s"
    if completed.returncode == 0:
        return None
    return f"{command.text}: exit code {completed.returncode}\n" + _tail(
        completed.stdout + completed.stderr
    )


def _run_serving(
    command: Command, working: Path, environment: dict[str, str], log: Path
) -> str | None:
    """Start a command that keeps running, wait for its address to answer, stop it."""
    # On POSIX the command gets a group of its own, so that stopping it stops its children.
    options = {"start_new_session": True} if os.name == "posix" else {}
    with log.open("w", encoding="utf-8") as output:
        process = subprocess.Popen(
            command.text,
            shell=True,
            cwd=working,
            env=environment,
            stdout=output,
            stderr=subprocess.STDOUT,
            **options,
        )
        try:
            problem = _wait_for(command.serve_url or "", command.timeout_s, process)
        finally:
            _stop(process)
    if problem is None:
        return None
    return f"{command.text}: {problem}\n" + _tail(
        log.read_text(encoding="utf-8", errors="replace")
    )


def _wait_for(url: str, timeout_s: int, process: subprocess.Popen) -> str | None:
    """Wait until ``url`` answers. Return None when it does, else the reason it did not."""
    # Proxies from the environment are left out: the address is on this machine.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        code = process.poll()
        if code is not None:
            return f"ended with exit code {code} before {url} answered"
        try:
            opener.open(url, timeout=2)
            return None
        except urllib.error.HTTPError:
            return None  # the server answered, with an error status
        except OSError:
            time.sleep(0.5)
    return f"{url} did not answer within {timeout_s} s"


def _stop(process: subprocess.Popen) -> None:
    if os.name == "posix":
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)
    else:
        process.terminate()
    try:
        process.wait(timeout=10)
        return
    except subprocess.TimeoutExpired:
        pass
    if os.name == "posix":
        os.killpg(process.pid, signal.SIGKILL)
    else:
        process.kill()
    process.wait()


def _tail(output: str) -> str:
    lines = output.strip().splitlines()[-15:]
    return "\n".join("  " + line for line in lines) or "  (no output)"
