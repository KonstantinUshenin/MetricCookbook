# Implementation Plan: Obvious Run Instructions

**Branch**: `008-run-instructions` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

Planned on `main`. The work branch `008-run-instructions` is created when implementation starts.

## Summary

README becomes the one obvious place that says what to run. Near its top it gives, for three jobs, what to run: build the site, write a page with the `mc-` skill family, open the site locally. It begins with the one-time set-up. Every command in it is one a reader can copy and run as written.

A check in pytest reads the commands from README, runs each one on a clean copy of the project, compares the table of skills with the skills that exist, and fails naming whatever is wrong. So the instructions cannot stop working without anyone noticing.

**This feature depends on three others.** The commands it documents are built by `002-incremental-site-build` (the doit tasks), `001-static-site-serving` (local serving) and `006-mc-authoring-skills` (the `mc-` skills). None of them is implemented today. The fast checks can be built at once; the long check turns green only when those three exist.

**Order of work** (for `$speckit-tasks`):

1. Fast tests on README's structure, written first and failing.
2. `scripts/readme_commands.py`, the module that reads commands and the skill table out of README.
3. `README.md` rewritten: set-up, the three jobs near the top, the section "Write a page".
4. pytest settings in `pyproject.toml`: the `slow` marker and the test path.
5. The long check, marked `slow`, last.

## Technical Context

**Language/Version**: Python 3.12 (`.python-version`). The documented commands are shell lines built on `uv run`, the same on every system.

**Primary Dependencies**: uv (package and environment manager: `uv sync`, `uv run`); doit (task runner, a development dependency); Quarto CLI (site generator and local server, installed by hand; 1.8 on this machine); pytest (development dependency); ruff (style checks, spec 002 FR-014).

**Storage**: N/A. The artifact is `README.md`. The check works in a temporary directory that it removes afterwards.

**Testing**: pytest. Fast tests on the structure of README (under two seconds) and one test marked `slow` that runs the documented commands on a clean copy (minutes). Both are part of the default run.

**Target Platform**: any operating system with uv and Quarto. The commands are identical everywhere. Verified on Linux; in CI through GitHub Actions (spec 001).

**Project Type**: a static site project with a Python task runner. This feature adds documentation and one check.

**Performance Goals**: the three jobs inside the first 30 lines of README; fast tests under two seconds; the `slow` test under 20 minutes on a broadband connection, because the first set-up downloads packages.

**Constraints**: each command is written in README and nowhere else (FR-007); no secrets; English; the check never modifies the working tree or `docs/.ideas/`; the check cannot run inside itself; README states one fixed local address.

**Scale/Scope**: one README; five documented commands; one table of skills; one test module; one helper module.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Result | Evidence |
|---|---|---|
| I. Static by Construction | PASS | The instructions document a build whose output is static. The local command is a server for the author's own machine only; nothing at visit time depends on it. |
| II. Supported Content Kinds | PASS | The feature adds no content kind. "Write a page" points to the `mc-` skills, which must be able to produce all six kinds (006 FR-004). |
| III. Open by Default | PASS | README is public and holds no secret. The check reads repository files only. README links to official install pages instead of restating them. |
| IV. Specification as Single Source of Truth | PASS | The plan follows spec 008. Where no specification fixes a name (the doit task names, the skills folder), `research.md` marks it as a default to be confirmed by 002 and 006. |
| V. User-Owned Draft Ideas | PASS | `docs/.ideas/` is neither modified nor scanned by the check. |
| Source Precedence, Governance | PASS | Compliance was reviewed here, before implementation. No artifacts conflict. |

Re-checked after the Phase 1 design: no change.

## Project Structure

### Documentation (this feature)

```text
specs/008-run-instructions/
├── plan.md              # This file ($speckit-plan command output)
├── research.md          # Phase 0 output ($speckit-plan command output)
├── data-model.md        # Phase 1 output ($speckit-plan command output)
├── quickstart.md        # Phase 1 output ($speckit-plan command output)
├── contracts/           # Phase 1 output ($speckit-plan command output)
│   └── readme-commands.md
└── tasks.md             # Phase 2 output ($speckit-tasks command - NOT created by $speckit-plan)
```

### Source Code (repository root)

```text
README.md                           # the run instructions: set-up, build, write a page, open locally
pyproject.toml                      # pytest settings: the slow marker, the test path
tests/
└── test_run_instructions.py        # the check: README structure, skill table, clean-copy run
scripts/
└── readme_commands.py              # reads the commands and the skill table out of README.md
```

Made by other features and used here: `dodo.py` and `_quarto.yml` (002, 001) and `.zcode/skills/mc-*/SKILL.md` (006).

**Structure Decision**: a single project. The check sits at the root of `tests/`, because it is about the whole project and not about one entry; the tests of an entry live under `tests/{part}/{section}/`. The code that reads README is a small module in `scripts/`, so the tests stay short and the rules live in one place.

## Complexity Tracking

None. The Constitution Check has no violation to justify.
