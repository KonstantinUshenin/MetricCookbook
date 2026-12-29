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

## Phase 4: Convergence

- [X] T009 [US5] Create `.zcode/skills/mc-full/SKILL.md`: takes `{part}/{section}/{term}`, the topic and the page type; runs `mc-skeleton`, then `mc-math-lean`, then `mc-code`, then `mc-figures`, each once and only after the one before it has finished; writes nothing itself that the four write; on a Short Page runs `mc-skeleton` only; refuses an existing page; when one skill stops with an error or a failure, runs no later skill, keeps what was written, and names the skill that stopped and why (FR-002, FR-002a, FR-002b) (missing)
- [X] T010 [US2] Rewrite `.zcode/skills/mc-math-lean/SKILL.md` so that the Lean file holds a small definition of the term in Lean and no proof: remove the theorems, the proofs, `sorry` and its report; a term that cannot be defined is a comment `-- not defined in Lean: <why>`; change the `description` and the "Report" part to match (FR-004, FR-015) (contradicts)
- [X] T011 [US2] Reduce `lean/part-i/binary-classification/binary-cross-entropy.lean` to the small definitions of the term with their doc comments, with no theorem, proof or `sorry`, and check that the site still builds (FR-015) (contradicts)
- [X] T012 [US5] [US6] `tests/test_skills.py`: `test_every_skill_file_states_what_an_agent_needs` lists the five skills, and `mc-full` passes it; change the docstring of the file from four skills to five (FR-002, FR-007) (partial)
- [X] T013 [US5] `tests/test_skills.py`: read `.zcode/skills/mc-full/SKILL.md` and check that it names `mc-skeleton`, `mc-math-lean`, `mc-code`, `mc-figures` in that order, says that a Short Page runs `mc-skeleton` only, and says that it stops at the first skill that fails (FR-002a, SC-006) (missing)
- [X] T014 [US2] [US5] `README.md`: the skill table has a row for `mc-full` with an example of how to ask for it, the row of `mc-math-lean` no longer says "proofs", and the first paragraph no longer says "formal proofs in Lean" (T008, FR-002, FR-015) (partial)
