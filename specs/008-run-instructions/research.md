# Research: Obvious Run Instructions (feature 008)

**Feature**: [spec.md](./spec.md) | **Date**: 2026-12-25 | **Status**: complete

**Sources**
- Specs 008, 001, 002, 005 and 006 in `specs/`.
- Quarto CLI reference for `quarto preview`: https://quarto.org/docs/cli/preview.html
- doit documentation: task fields (`actions`, `targets`, `file_dep`, `task_dep`, `clean`), `doit list`, `doit <task>`, `doit clean`.

**Dependency stated up front.** None of the commands this feature documents exists yet. They are built by `002-incremental-site-build` (the doit tasks and `dodo.py`), `001-static-site-serving` (local serving) and `006-mc-authoring-skills` (the `mc-` skills). This feature can be finished only after those three.

## 1. Where the instructions live

- **Decision**: `README.md` at the repository root, with the three jobs inside the first 30 lines.
- **Rationale**: it is the first document the git host shows, and it already exists.
- **Alternatives considered**: `CONTRIBUTING.md` (one more click); a page on the site (not visible before the site is built).

## 2. How the commands are marked

- **Decision**: every documented command stands in its own fenced `bash` code block. A block may start with one comment line `# run-from: <directory>` and one `# serve: <url>`.
- **Rationale**: it renders as a command a reader can copy, and the check can read it without markers that people cannot see.
- **Alternatives considered**: HTML comments as markers (invisible, forgotten); a separate commands file (a second place where commands are written, against FR-007).

## 3. The commands themselves

- **Decision**:

  | Job | Command |
  |---|---|
  | Set up once | `uv sync` |
  | Build the site | `uv run doit site` |
  | Open the site locally | `uv run doit preview` |
  | Tests, figures and site | `uv run doit all` |
  | Remove generated files | `uv run doit clean` |

- **Status**: the task names follow the kinds of task in spec 002 (FR-009) and the names in the technical draft; they are to be confirmed when 002 is implemented.
- **Rationale**: one entry point, the figures are built before rendering (002 FR-012 and FR-013), and the commands are the same on every operating system.
- **Alternatives considered**: `uv run quarto render` and `uv run quarto preview` directly; they skip the figure tasks and the checks.

## 4. The local address

- **Decision**: fix the port in the Quarto project settings (`project.preview.port: 4321` and `project.preview.browser: false`, nested under `project`). README states `http://127.0.0.1:4321` and says that another port is chosen and printed when this one is taken. The port number is the agent's default, not chosen by the user.
- **Checked on 2026-12-26**: the `preview` key must sit under `project`. At the top level of `_quarto.yml` Quarto ignores it without a message and listens on a random port; the long check failed on that, and passed after the key was moved (spec 002, research.md, D7).
- **Rationale**: for Quarto, `--port` is a suggestion; the default is a random port between 3000 and 8000, and a busy port is replaced by another random one. A fixed port lets README state the address (FR-006) and lets the check wait for it. Not opening a browser keeps the check usable on a machine without a display.
- **Alternatives considered**: leave the default; README could not state an address.

## 5. The skill list

- **Decision**: a README section "Write a page" holds a table with the columns `Skill`, `What it does`, `How to ask`, one row for each `mc-` skill. The check compares the table with the skills' `SKILL.md` front matter (name and description) found under `.zcode/skills/mc-*/`. "How to ask" shows `/<skill-name>` followed by an example argument.
- **Status**: the skill names are fixed by the plan of 006. `.zcode/skills/` is the folder from which the agent in this checkout loads skills.
- **Rationale**: the list cannot fall behind when a skill is added (FR-005).
- **Alternatives considered**: a hand-written list (goes stale); generating the section into README (README is hand-written prose around it).

## 6. What "clean checkout" means for the check

- **Decision**: copy the working tree to a temporary directory, leaving out `.git/`, `.venv/`, `_site/`, `figures/`, `.doit.db*` and caches. Run every command there from the repository root, in the order README gives them. Set `MC_INSTRUCTION_CHECK=1` in the environment, and let the check skip itself when that variable is set.
- **Rationale**: a proposed change is often not committed, and a copy includes it. The variable stops a documented `uv run doit all` from running the check inside the check.
- **Alternatives considered**: `git worktree` (only the committed state); a container (heavy); only in CI (cannot be run on a proposed change at the desk).

## 7. Where the check lives and when it runs

- **Decision**: `tests/test_run_instructions.py` in pytest: fast tests on the structure of README, and one test marked `slow` that runs the commands. It is part of the default pytest run, so it runs through `uv run doit test` and `uv run doit all`, and in CI (001 FR-009, 002 FR-014).
- **Rationale**: no new task name that would itself have to be documented.
- **Alternatives considered**: a separate doit task (one more command to document); a pre-commit hook (not every proposed change passes through it).

## 8. Tools installed by hand

- **Decision**: README names uv and Quarto and links to their official install pages; it does not restate them. The check requires both on the `PATH` and fails with a clear message when one is missing.
- **Rationale**: the check must not install software on the reader's machine.
- **Alternatives considered**: the check installs Quarto (changes the machine).

## 9. Operating systems

- **Decision**: the documented commands use `uv run` only, so they are the same everywhere. The check stops the local server with `terminate()` and then `kill()`, which also works on Windows.
- **Alternatives considered**: separate commands per system (differences to keep up).

## 10. Which documents are scanned for repeated commands

- **Decision**: every `*.md` file outside `.git/`, `.venv/`, `_site/`, `figures/`, `specs/`, `docs/.ideas/`, `.specify/` and `.zcode/`.
- **Rationale**: specifications and agent tooling name commands on purpose, and `docs/.ideas/` is the user's own (constitution principle V).
- **Alternatives considered**: scanning everything (false failures in `specs/`).
