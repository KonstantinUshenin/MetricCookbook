# Tasks: Modular AI Authoring Skills (`mc-***`)

**Input**: Design documents from `/specs/006-mc-authoring-skills/`. There is no plan yet; the tasks follow the spec alone.

**Tests**: The specification asks that a page made with the four skills builds cleanly (SC-004) and that a writing skill changes only its own blocks (SC-003). Both are checked on a copy of the project.

## Phase 1: Setup

- [X] T001 Create `notation.md` at the root: the shared table of symbols, empty but for its heading and columns (FR-010).

## Phase 2: The four skills, one user story each

- [X] T002 [US1] Create `.zcode/skills/mc-skeleton/SKILL.md`: takes `{part}/{section}/{term}`, the topic and the page type; creates the page with marked empty blocks and a header from the topic, the five companion files for a Long Page, the landing page of a new part or section; refuses a bad path, a missing topic and an existing page (FR-002, FR-003, FR-009, FR-011).
- [X] T003 [US2] Create `.zcode/skills/mc-math-lean/SKILL.md`: writes the math block and the Lean file from one definition, with the symbols of `notation.md`, and marks what it could not formalize (FR-004, FR-005, FR-010, FR-013).
- [X] T004 [US3] Create `.zcode/skills/mc-code/SKILL.md`: writes the two code files, their test and the code block, runs the test before reporting (FR-004, FR-013, FR-014).
- [X] T005 [US4] Create `.zcode/skills/mc-figures/SKILL.md`: writes the figure scripts with `INPUTS` and `OUTPUTS`, the widgets without anything from the Internet, and the figure and widget blocks (FR-004, FR-006, FR-013).

## Phase 3: Checks

- [X] T006 [US1] `tests/test_skills.py`: on a copy of the project, a Long Page made by `mc-skeleton` builds; a Short Page gets no companion file; a landing page is made for a new part and a new section.
- [X] T007 [US2] [US3] [US4] `tests/test_skills.py`: after the three writing skills fill a page, only their own blocks differ from the skeleton and the site builds.
- [X] T008 [US5] The four skills share the prefix and state purpose, inputs, markers and boundaries; the skill table of `README.md` has one row for each (spec 008).

## Dependencies

T001 first. T002 before T006 and T007. T003 before T007. T008 last.
