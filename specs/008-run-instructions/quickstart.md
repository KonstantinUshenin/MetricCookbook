# Quickstart: Obvious Run Instructions (feature 008)

**Feature**: [spec.md](./spec.md) | **Date**: 2026-12-25

This guide checks feature 008 from outside: a reader finds the instructions, follows them, and they work.

## Prerequisites

- uv and Quarto installed by hand, both on the `PATH`.
- Features 002 (doit tasks), 001 (local serving) and 006 (`mc-` skills) implemented. Without them the documented commands do not exist and the long check fails by design.

## 1. Fast checks: under two seconds, needs only the repository

```
uv run pytest tests/test_run_instructions.py -m "not slow"
```

Expected: all pass. They confirm that
- the three job labels stand within the first 30 lines of `README.md`;
- the skill table has one row for each `mc-` skill, with the skill's own description;
- no documented command is written a second time in the scanned documents.

## 2. Long check: runs every documented command on a clean copy

```
uv run pytest tests/test_run_instructions.py
```

Expected: all pass, including the test marked `slow`. It copies the working tree to a temporary directory and runs there, in README order, the set-up command, the build, the local server (started, waited for, stopped), and the remaining commands. A failure message names the command and shows the end of its output.

The same test runs as part of the default checks, so `uv run doit test` and `uv run doit all` include it.

## 3. By hand, as a newcomer

1. Open the repository page and read the top of `README.md`. The three jobs must be visible without scrolling past 30 lines.
2. Run the set-up command as written. Expected: it ends without error.
3. Run the build command as written. Expected: the site is built into `_site/`.
4. Run the local command as written. Expected: the site answers at the address README states. Change a page, reload, see the change. Stop the command the way README says.
5. Follow "Write a page": ask the agent to run the page-creating skill for one path, then one block-writing skill. Expected: the page exists at that path and gains the block.

## 4. Prove the check catches a wrong instruction

1. Change one command in `README.md` to something that fails (for example a task name that does not exist).
2. Run the long check. Expected: it fails and names that command.
3. Put the command back.

See [contracts/readme-commands.md](./contracts/readme-commands.md) for the format README must keep.
