# Feature Specification: Obvious Run Instructions

**Feature Branch**: `008-run-instructions`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "There should be obvious instruction about what to run to compile site, write page (mc- skill family) and open it locally."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Find the Three Instructions at Once (Priority: P1)

A newcomer opens the project and, on the page they land on, sees a short list of what to run for the three everyday jobs: build the site, write a page with the `mc-` skill family, and open the site locally.

**Why this priority**: Nothing can be built, written, or checked until the reader knows what to run. "Obvious" means the instructions are the first thing the reader sees.

**Independent Test**: Open the project's front page as a newcomer and confirm that the three instructions are visible without searching; then follow each one on a clean checkout.

**Acceptance Scenarios**:

1. **Given** a newcomer who has just opened the project, **When** they read the main instructions, **Then** they find near the top what to run to build the site, to write a page, and to open the site locally.
2. **Given** a clean checkout, **When** the newcomer runs the setup command as written, **Then** everything the project needs is installed and no step is left to guess.
3. **Given** a set-up checkout, **When** the newcomer runs the build command as written, **Then** the site is built.

---

### User Story 2 - Write a Page with the `mc-` Skill Family (Priority: P2)

An author wants a new page. The instructions tell them which `mc-` skills exist, what each one does, in which order to use them, and how to ask the agent to run one, so that following them produces a new page and its blocks.

**Why this priority**: All content is written through the skill family; a reader who cannot find or invoke the skills cannot write anything.

**Independent Test**: Ask someone who has not used the skills to create one page by following only the instructions; the page must exist at the path asked for, with its blocks written in the stated order.

**Acceptance Scenarios**:

1. **Given** the instructions, **When** an author looks up how to write a page, **Then** they find every `mc-` skill listed with one line on what it does, and the order to run them in: create the page, then write its blocks one by one.
2. **Given** an author who has never used the skills, **When** they follow the instructions for one page, **Then** a page is created at the path they asked for and the instructions say which skill to run next.
3. **Given** the instructions, **When** a reader wants the exact words to give the agent, **Then** an example of how to ask for each skill is shown.

---

### User Story 3 - Open the Site Locally (Priority: P3)

A contributor opens the site on their own machine to check a page. The instructions give the command, say where the site is served, how a change becomes visible, and how to stop.

**Why this priority**: Checking a page in a browser is how every change is reviewed before it is published.

**Independent Test**: From a set-up checkout, run the local command as written, open the address it prints, change a page, reload, and stop the command.

**Acceptance Scenarios**:

1. **Given** a set-up checkout, **When** the contributor runs the local command as written, **Then** the site is served at a local address that the command states.
2. **Given** the site is open locally, **When** the contributor changes a page and reloads, **Then** the change is visible.
3. **Given** the site is open locally, **When** the contributor stops it the way the instructions describe, **Then** it stops and the address is free again.

---

### User Story 4 - Keep the Instructions True (Priority: P4)

A maintainer changes the build or a skill. A check runs every command the instructions give, so the instructions cannot quietly stop working.

**Why this priority**: Instructions that are wrong are worse than none; a check is what keeps them right.

**Independent Test**: Run the check with the instructions as they are, then break one documented command on purpose and run it again; the first passes, the second names the command.

**Acceptance Scenarios**:

1. **Given** the instructions, **When** the check runs, **Then** every command in them is run as written on a clean checkout and each failure is reported with its command.
2. **Given** a change that breaks a documented command, **When** the change is proposed, **Then** the check fails and the change is not accepted until the command or the instruction is fixed.

### Edge Cases

- **Tools the setup command does not install**: Every tool that has to be installed by hand MUST be named in the instructions, with how to install it, before the setup command.
- **Different operating systems**: The commands MUST be the same everywhere, or the differences MUST be stated next to the command.
- **Address already in use**: If the default local address is taken, the instructions MUST say what the local command does.
- **First run on a new machine**: The build command MUST produce everything the site needs, figures included, in one run.
- **A command that is slow the first time**: The instructions MUST say so.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The project MUST have one page of run instructions, kept in the document a reader sees first when opening the project.
- **FR-002**: The instructions MUST state near the top what to run for each of three jobs: build the site, write a page with the `mc-` skill family, and open the site locally.
- **FR-003**: The instructions MUST begin with the one-time setup: every tool that has to be installed by hand and how, then one command that installs everything else.
- **FR-004**: Every instruction MUST be a command that can be copied and run as written, from a clean checkout to the stated result.
- **FR-005**: The instructions on writing a page MUST list every `mc-` skill with one line on what it does, state the order to run them in, and show for each skill an example of how to ask the agent to run it.
- **FR-006**: The instructions on opening the site locally MUST give the command, state the address the site is served at, say how a change becomes visible, and say how to stop.
- **FR-007**: The instructions MUST be the only place where these commands are written; other documents MUST link to them instead of repeating them.
- **FR-008**: A check MUST run every command the instructions give on a clean checkout and report each command that fails.
- **FR-009**: The check MUST run on every proposed change, and a change that breaks a documented command MUST NOT be accepted.
- **FR-010**: The instructions MUST be understandable without reading the specifications.

### Key Entities

- **Run instructions**: The one document that says what to run.
- **Setup command**: The command that installs everything the project needs after the tools that are installed by hand.
- **Build command**: The command that turns the pages into the site.
- **Local command**: The command that serves the site on the reader's own machine.
- **Skill invocation**: The words with which a reader asks the agent to run one `mc-` skill.
- **Instruction check**: The check that runs every documented command and reports failures.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A newcomer goes from a clean checkout to reading the site at a local address in under 10 minutes, following only the instructions, with 0 undocumented steps.
- **SC-002**: All three jobs' instructions appear within the first 30 lines of the run instructions.
- **SC-003**: 100% of the commands in the instructions pass the check on a clean checkout.
- **SC-004**: 0 of these commands are written a second time in another project document.
- **SC-005**: 5 of 5 newcomers can name the command for each of the three jobs after reading the top of the instructions once.

## Assumptions

- The document a reader sees first is the project's README, so the instructions live there; agent's default, not chosen by the user.
- The commands themselves are defined by other specifications: the build and the local serving by `001-static-site-serving` and `002-incremental-site-build`, the skill family by `006-mc-authoring-skills`. This feature requires only that they are written down, easy to find, and checked.
- The instructions are written in English.
- Instructions on publishing the site and on how to write good content are out of scope.
