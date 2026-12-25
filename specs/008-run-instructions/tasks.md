# Tasks: Obvious Run Instructions

**Input**: Design documents from `/specs/008-run-instructions/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/readme-commands.md, quickstart.md

**Tests**: This feature's product is a check, so the tasks that say "check" are pytest tests. The specification asks for no other tests, and none are included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1 to US4)
- Include exact file paths in descriptions

## Path Conventions

- Single project: `scripts/` and `tests/` at the repository root.
- The feature's main artifact is `README.md` at the repository root.
- The rules for reading README are in `specs/008-run-instructions/contracts/readme-commands.md`.
- Field definitions are in `specs/008-run-instructions/data-model.md`; tasks cite them as `Entity.field`.

## External prerequisites

This feature documents commands that other features build. Do not build those features here.

| Needed for | Built by | What |
|---|---|---|
| Build, full and clean commands | `002-incremental-site-build` | `dodo.py` with the tasks `site`, `figures`, `clean`, `all`, `test` |
| Local command | `001-static-site-serving`, `002-incremental-site-build` | the `preview` task in `dodo.py`, and `_quarto.yml` |
| Table of skills | `006-mc-authoring-skills` | `.zcode/skills/mc-*/SKILL.md` |

T001 records which of them exist. The fast checks (T005, T009) and the README text (T006, T008, T010) can be finished without them. The long check (T012), its proof (T014) and the by-hand verifications (T007, T011) pass only when the first two rows exist.

---

## Phase 1: Setup

**Purpose**: Confirm what exists and prepare the test settings

- [X] T001 Check the prerequisites in the repository and write down which are missing: `dodo.py` with the tasks `site`, `figures`, `preview`, `clean`, `all`, `test`; `_quarto.yml`; `.zcode/skills/mc-*/SKILL.md`; `uv` and `quarto` on the `PATH`; pytest in the dev group of `pyproject.toml`. Missing items that belong to other features are reported, not built. *Done on 2026-12-26. Missing: `dodo.py`, `_quarto.yml` and every `mc-` skill. Present: `uv` and `quarto` on the `PATH`.*
- [X] T002 [P] Add the pytest settings to `pyproject.toml`: under `[tool.pytest.ini_options]` set `testpaths = ["tests"]` and register the marker `slow` ("runs the documented commands on a clean copy of the project"). Add pytest to the dev group with `uv add --dev pytest` if it is missing. *Done on 2026-12-26; ruff was added to the dev group for T016, and `pythonpath = ["."]` so that the tests can import `scripts/`.*

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The module that reads README, and the fast checks that define what a correct README is

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Implement the command reader in `scripts/readme_commands.py`: a function that takes the text of `README.md` and returns the documented commands in order, each with `Command.order`, `Command.text`, `Command.run_from`, `Command.mode`, `Command.serve_url` and `Command.timeout_s` as defined in `data-model.md`. It follows sections 1 and 2 of `contracts/readme-commands.md`: the job labels, the `bash` blocks, and the `# run-from:` and `# serve:` lines. *Done on 2026-12-26.*
- [X] T004 Implement the skill reader in `scripts/readme_commands.py`: a function that finds every `.zcode/skills/mc-*/SKILL.md` and reads `Skill.name`, `Skill.description` and `Skill.path` from its front matter, with unique names; and a function that reads the skill table of `README.md` into `SkillRow.skill`, `SkillRow.description`, `SkillRow.how_to_ask` and `RunInstructions.skill_table`. It follows section 3 of `contracts/readme-commands.md`. *Done on 2026-12-26.*
- [X] T005 Create `tests/test_run_instructions.py` with the three fast checks, built on T003 and T004. (a) The three `RunInstructions.job_labels` stand within the first 30 lines of `RunInstructions.path`. (b) `RunInstructions.skill_table` has one row for each skill, `SkillRow.description` equals the skill's description, and `SkillRow.how_to_ask` starts with `/<skill-name>`. (c) No `Command.text` appears a second time in the documents listed in section 4 of `contracts/readme-commands.md`. Every failure message names its subject, as `CheckResult.check`, `CheckResult.subject` and `CheckResult.detail`. *Done on 2026-12-26: the three checks failed against the old `README.md` before it was rewritten.*

**Checkpoint**: `uv run pytest tests/test_run_instructions.py -m "not slow"` runs the three checks; (a) and (b) fail against the old `README.md`.

---

## Phase 3: User Story 1 - Find the Three Instructions at Once (Priority: P1) 🎯 MVP

**Goal**: The top of README says what to run: the one-time set-up, then the build, with the other two jobs named and linked.

**Independent Test**: Open the repository's front page as a newcomer: the three jobs are visible without searching. On a clean checkout, run the set-up command and then the build command as written; both succeed.

### Implementation for User Story 1

- [X] T006 [US1] Rewrite the top of `README.md`, which today holds only a title and one line. Keep the title, add a one-line description, then a section "What to run" inside the first 30 lines. It contains the labels `Build the site`, `Open the site locally` and `Write a page` (`RunInstructions.job_labels`) in this order: (1) Set up once: name uv and Quarto as installed by hand, with links to their official install pages, then the `bash` block `uv sync` and a note that the first run is slow. (2) Build the site: the `bash` block `uv run doit site`, and where the site is written. (3) Open the site locally: the label and a pointer to the section written in T010. (4) Write a page: the label and a pointer to the section written in T008. Then "Other commands" with `uv run doit all` and `uv run doit clean`, each in its own `bash` block (`RunInstructions.commands`, `Command.text`). Narrowing of `RunInstructions.commands`: none of these commands may be written in any other document. *Done on 2026-12-26: the three labels stand on lines 15, 23 and 25.*
- [X] T007 [US1] Verify story 1: `uv run pytest tests/test_run_instructions.py -m "not slow"` passes check (a). Then, on a clean copy of the project, run against `README.md` the set-up command and the build command exactly as written; both end without error. If `dodo.py` has no `site` task yet (spec 002 not implemented), record the result as blocked. *Done on 2026-12-26. Check (a) passes. On a clean copy, the set-up command and the build command, run exactly as README writes them, both ended without error (the long check of T012). Until spec 002 was built this was blocked: `dodo.py` had no `site` task.*

**Checkpoint**: The three jobs are visible at the top of README, and the set-up and build commands work on a clean copy.

---

## Phase 4: User Story 2 - Write a Page with the `mc-` Skill Family (Priority: P2)

**Goal**: README tells a reader which `mc-` skills exist, what each does, in which order to run them, and how to ask the agent to run one.

**Independent Test**: Someone who has not used the skills creates one page by following only the instructions: the page exists at the path asked for, and the instructions say which skill to run next.

### Implementation for User Story 2

- [X] T008 [US2] Add the section "Write a page" to `README.md`: the order to work in (create the page with the page-creating skill, then write its blocks one by one); the table with the columns `Skill`, `What it does`, `How to ask` and one row for each skill found by T004 (`RunInstructions.skill_table`, `SkillRow.skill`, `SkillRow.description`, `SkillRow.how_to_ask`); and, for each skill, a `text` block showing how to ask for it. If no `mc-` skill exists yet (spec 006 not implemented), write the prose, leave the table with its header only, and record that 006 must fill the rows. *Done on 2026-12-26, prose only: no `mc-` skill exists, so the table has its header only. Spec 006 must fill the rows.*
- [X] T009 [US2] Verify story 2: `uv run pytest tests/test_run_instructions.py -m "not slow"` passes check (b) against `README.md`. If the skills exist, follow the section once by hand and confirm that a page is created at the path asked for. *Done on 2026-12-26: check (b) passes, with an empty table and no skill.*

**Checkpoint**: README lists every `mc-` skill that exists, with its description and how to ask for it.

---

## Phase 5: User Story 3 - Open the Site Locally (Priority: P3)

**Goal**: README gives the command to open the site locally, the address, how a change becomes visible, and how to stop.

**Independent Test**: From a set-up checkout, run the local command as written, open the address README states, change a page, reload, and stop the command.

### Implementation for User Story 3

- [X] T010 [US3] In `README.md`, under the label `Open the site locally`, write the `bash` block for `uv run doit preview` with the first comment line `# serve: http://127.0.0.1:4321` (`Command.mode` is `serve`, `Command.serve_url` is that address). In prose, state the address; that another port is chosen and printed when this one is taken; that a changed page is rendered again and shows after a reload; and that the command is stopped with Ctrl+C. If `_quarto.yml` exists and does not fix the port, set `preview: port: 4321` and `browser: false` there (`research.md`, section 4). If `_quarto.yml` does not exist, record it as belonging to spec 002. *Done on 2026-12-26, the README part. `_quarto.yml` does not exist, so the port setting is left to spec 002.*
- [X] T011 [US3] Verify story 3 by hand on a set-up checkout, following only `README.md`: run the local command, open the address, change a page and reload, stop the command. If there is no `preview` task yet, record the result as blocked. *Done on 2026-12-26 by hand, following only README. The documented address answered with status 200 about a second after the command started. A line added to a page appeared after a reload. The interrupt of Ctrl+C ended the command, left nothing listening on the port and no process behind. Blocked before this day: there was no `preview` task. The address was wrong at the first full run: the port setting must sit under `project` in `_quarto.yml` (research.md, section 4).*

**Checkpoint**: The local command, its address and how to stop it are written in README, and following them works.

---

## Phase 6: User Story 4 - Keep the Instructions True (Priority: P4)

**Goal**: A check runs every documented command on a clean copy of the project and fails naming what is wrong.

**Independent Test**: Run the long check with README as it is (it passes), then break one documented command on purpose and run it again (it fails and names the command).

### Implementation for User Story 4

- [X] T012 [P] [US4] Implement the long check in `tests/test_run_instructions.py`, marked `slow`. Require `uv` and `quarto` on the `PATH`. Copy the working tree to a temporary directory without `.git/`, `.venv/`, `_site/`, `figures/`, `.doit.db*` and caches. Run every command from T003 in `Command.order`, from `Command.run_from`, with `MC_INSTRUCTION_CHECK=1` in the environment. A `blocking` command must exit with code 0 within `Command.timeout_s`. A `serve` command is started, `Command.serve_url` must answer within `Command.timeout_s`, and the process is then stopped with `terminate()` and `kill()`. Skip the whole check when `MC_INSTRUCTION_CHECK` is already set. Remove the temporary directory. Report every failure with its command, its exit code and the last lines of its output (`CheckResult.check`, `CheckResult.subject`, `CheckResult.passed`, `CheckResult.detail`). The check must not modify the working tree. *Done on 2026-12-26. It fails today only because the commands do not exist, and names each one. On POSIX the command and its children are stopped as one group.*
- [ ] T013 [US4] Confirm that the long check is part of every proposed change: `uv run pytest` finds it through `testpaths` in `pyproject.toml`, and the `test` and `all` tasks in `dodo.py` run pytest (spec 002). If `dodo.py` does not run pytest yet, record it as belonging to spec 002. *Half done: `uv run pytest` collects the long check. Blocked for the rest: `dodo.py` does not exist (spec 002).*
- [X] T014 [US4] Prove that the check catches a wrong instruction (`specs/008-run-instructions/quickstart.md`, section 4): change one command in `README.md` to one that fails, run `uv run pytest tests/test_run_instructions.py`, confirm that the failure names that command, then restore the command. Do this only once T012 passes with the real commands. *Done on 2026-12-26. With the build command changed to a task that does not exist, the long check failed and named only that command, with its exit code and the end of its output. With the command put back, the long check passed (1 passed in 89 s).*

**Checkpoint**: All four stories work on their own.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Confirm the whole feature from outside

- [X] T015 [P] Run `specs/008-run-instructions/quickstart.md` from start to end and record the outcome. *Done on 2026-12-26. Section 1: the fast checks pass (3 passed). Section 2: the long check passes (1 passed in 89 s). Section 3, by hand: the three jobs stand within the first 30 lines of README; the set-up command and the build command work on a clean copy; the local command answers at the address README states, shows a change after a reload, and stops with Ctrl+C. Step 5 of section 3, "Write a page", cannot be followed yet: no `mc-` skill exists, because spec 006 is specified and not built. Section 4: proven in T014. Blocked before this day: steps 2 to 4 needed the commands of spec 002.*
- [X] T016 [P] Run the style checks on `scripts/readme_commands.py` and `tests/test_run_instructions.py` (`uv run ruff check` and `uv run ruff format`; add ruff to the dev group if it is missing) and fix what they report. *Done on 2026-12-26: both pass.*
- [X] T017 [P] Read the first 30 lines of `README.md` as a newcomer who has not seen the specifications: each of the three jobs can be named after one reading, and nothing refers to a specification (SC-002, SC-005, FR-010). *Done on 2026-12-26.*

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: no dependencies. T001 and T002 can run in parallel.
- **Foundational (Phase 2)**: T003 before T004 (same file), T005 after both. Blocks all user stories.
- **User Stories 1 to 3 (Phases 3 to 5)**: each depends on Phase 2. All three edit `README.md`, in different sections: run them in order (US1, US2, US3) to avoid conflicts.
- **User Story 4 (Phase 6)**: T012 needs only Phase 2 and can run in parallel with Phases 3 to 5. T013 and T014 come after T012 and after README is complete.
- **Polish (Phase 7)**: after everything else.

### External Dependencies

- T007, T011, T012, T013 and T014 need the doit tasks and the Quarto project of specs 002 and 001.
- T008 has rows in its table only when the skills of spec 006 exist.
- Until then, these can be finished: T001 to T006, T008 (prose), T009, T010 (the README part), T016, T017.

### User Story Dependencies

- **User Story 1 (P1)**: after Phase 2. No dependency on another story.
- **User Story 2 (P2)**: after Phase 2. Independent of story 1; it edits a different section of `README.md`.
- **User Story 3 (P3)**: after Phase 2. Independent of stories 1 and 2; it edits a different section of `README.md`.
- **User Story 4 (P4)**: after Phase 2. The long check reads whatever `README.md` contains, so it does not need stories 1 to 3 to be finished, but it passes only when their commands exist.

### Within Each User Story

- The checks come before the README text they check: T005 before T006, T008 and T010.
- The README section comes before its verification.

### Parallel Opportunities

- T001 with T002.
- T012 with any task of Phases 3 to 5 (it touches only `tests/test_run_instructions.py`).
- T015, T016 and T017 with each other.

---

## Parallel Example: User Story 4

```bash
# While README is being written (T006, T008, T010), build the long check in its own file:
Task: "T012 [P] [US4] Implement the long check in tests/test_run_instructions.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational (CRITICAL: blocks all stories).
3. Complete Phase 3: User Story 1.
4. **STOP and VALIDATE**: the three jobs stand within the first 30 lines of `README.md`, and the set-up and build commands work on a clean copy, or are recorded as blocked on spec 002.

### Incremental Delivery

1. Complete Setup and Foundational: the checks exist and fail against the old README.
2. Add User Story 1: the top of README says what to run. Validate on its own (MVP).
3. Add User Story 2: the section "Write a page". Validate on its own.
4. Add User Story 3: the section "Open the site locally". Validate on its own.
5. Add User Story 4: the long check. Validate on its own.
6. Each story adds value without changing what the earlier stories wrote.

### Parallel Team Strategy

With several people:

1. The team completes Setup and Foundational together.
2. Then one person writes the README sections in story order, while another builds the long check (T012) in `tests/test_run_instructions.py`.

---

## Notes

- [P] tasks = different files, no dependencies.
- [Story] label maps a task to its user story, for traceability.
- Each user story can be completed and tested on its own.
- Commit after each task or logical group.
- Stop at any checkpoint to validate the story on its own.
- Avoid: vague tasks, two tasks editing the same file at once, cross-story dependencies that break independence.
- This feature is documentation about commands that do not exist yet. When a verification is blocked on another spec, record it and move on; do not implement the other spec here.

---

## Phase 8: Convergence

**Purpose**: Work found on 2026-12-26 by `$speckit-converge` after `$speckit-implement`. The gaps that wait for specs 001, 002 and 006 are not repeated here; they stay on T007, T008's rows, T011, T013, T014 and T015.

- [X] T018 [P] Say in `README.md` that the first build is slow and why, under "Build the site" and under "Other commands" per spec 008, Edge Cases, "A command that is slow the first time" (partial) *Done on 2026-12-26.*
- [X] T019 [P] Decide where the two lines added to `.gitignore` on 2026-12-26 belong, `.doit.db*` and `_site/`: keep them as what the build makes, or leave them to spec 002 per plan: Project Structure (unrequested) *Done on 2026-12-26: kept. Both are what the build makes, the plan names doit and Quarto as the stack, and the clean copy of the check already leaves them out, so removing them would only bring them back with spec 002.*
- [X] T020 [P] Let `job_label_lines` in `scripts/readme_commands.py` serve the first check in `tests/test_run_instructions.py`, or remove the function per T003, T005 (unrequested) *Done on 2026-12-26: the first check now uses it.*
