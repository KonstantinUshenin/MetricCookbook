# Contract: Commands and Skills in README

**Feature**: [spec.md](./spec.md) | **Date**: 2026-12-25

This is the agreement between `README.md` and the check in `tests/test_run_instructions.py`. People write README; the check reads it only through this contract.

## 1. Job labels

The first 30 lines of README contain these three labels, spelled exactly: `Build the site`, `Open the site locally`, `Write a page`.

## 2. Command blocks

- A documented command is a fenced code block tagged `bash` in `README.md`.
- One command per block. Lines that start with `#` are comments and are not part of the command.
- A block may begin with two comment lines: `# run-from: <directory, relative to the repository root>` and `# serve: <url>`.
- A block with `# serve:` starts a server that keeps running. The check starts it, waits until the URL answers, then stops it.
- Every other block is run to completion.
- A block that should not be run (an illustration, for example) is tagged `text`, not `bash`.

## 3. Skill table

- It stands in the section "Write a page".
- Its columns, in this order: `Skill`, `What it does`, `How to ask`.
- It has one row for each skill found under `.zcode/skills/mc-*/SKILL.md`: no row without a skill, no skill without a row.
- `Skill` is the skill's folder name. `What it does` is the skill's `description` from its front matter, unchanged. `How to ask` is `/<skill-name>` followed by an example of the arguments.
- Invocations are shown in `text` blocks; the check does not run them.

## 4. Scanned documents

The check looks for a command written a second time in every `*.md` outside `.git/`, `.venv/`, `_site/`, `figures/`, `specs/`, `docs/.ideas/`, `.specify/` and `.zcode/`. `README.md` is where the commands come from.

## 5. What the check reports

- On success it prints nothing beyond the usual test summary.
- On failure it prints one block per problem: the name of the test, the command, row or line concerned, and the detail. For a command the detail is its exit code and the last lines of its output.
- The check exits with a non-zero code when anything fails.

## 6. Environment

- The long check needs `uv` and `quarto` on the `PATH`. When one is missing it fails with a message that names the tool.
- `MC_INSTRUCTION_CHECK=1` makes the long check skip itself. The check sets it for the commands it runs.
