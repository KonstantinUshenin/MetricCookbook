# Feature Specification: Shared Long Page and Short Page Templates

**Feature Branch**: `007-page-templates`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "There should be obvious example page for human reading `Long Page` and `Short Page`. The same templates must be used for `mc-***` skills that fill pages."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the Example Pages as a Human (Priority: P1)

A contributor opens the example Long Page and the example Short Page and sees, in a form written for people, what each kind of page contains and in which order, so they know what a finished page should look like before they write one or review what a skill produced.

**Why this priority**: The two templates are the pattern every page follows. If a person cannot read them, they cannot judge whether the pages the skills write are right.

**Independent Test**: Give the two templates to a contributor who has not seen the project before and ask them to name the parts of a Long Page and of a Short Page and what belongs in each; every answer must come from the templates alone.

**Acceptance Scenarios**:

1. **Given** a contributor looking for the example pages, **When** they start from the project's main instructions, **Then** they reach both templates in at most two steps.
2. **Given** the Long Page template, **When** a person reads it, **Then** every part of the page is shown in its intended order, and each part carries a short note in plain words on what belongs in it.
3. **Given** the Short Page template, **When** a person reads it, **Then** it shows the parts of a Short Page: its header, the brief definition in the section's context, and the link to the Long Page.

---

### User Story 2 - Let the Skills Build Pages from the Same Templates (Priority: P2)

An author has the `mc-***` skills create and fill pages. The skills take the structure of every page from the same two templates that people read, so a page written by a skill has exactly the shape a person sees in the example.

**Why this priority**: The templates have to be the one source of the page shape. If the skills carry their own idea of the structure, the examples people read and the pages the skills write drift apart.

**Independent Test**: Have the skills create one Long Page and one Short Page and compare them part by part with the templates; then change one template and check that the next page created follows the change without any skill file being edited.

**Acceptance Scenarios**:

1. **Given** the two templates, **When** the page-scaffolding skill creates a Long Page or a Short Page, **Then** the new page has exactly the parts, in the same order, as the matching template.
2. **Given** a block-writing skill, **When** it writes a block into a page, **Then** it finds the block's place by the marker the template defines for that part.
3. **Given** a change to a template, **When** the scaffolding skill runs again, **Then** the new page follows the changed template and no skill file had to be edited.
4. **Given** a change to a template, **When** pages created before the change are inspected, **Then** they have not been rewritten.

---

### User Story 3 - Keep the Two Uses from Drifting Apart (Priority: P3)

A maintainer changes a template and wants to be sure that the pages the skills create still match what people read.

**Why this priority**: A template serves two readers, people and skills. A check is what keeps the two in step over time.

**Independent Test**: Run the check on a page that matches its template and on one that does not; the first passes and the second is reported with the part that differs.

**Acceptance Scenarios**:

1. **Given** pages created by the skills, **When** the check runs, **Then** every page is compared with its template and each mismatch is reported with the page and the part that differs.
2. **Given** a template that no longer has a marker a block-writing skill needs, **When** the skills are checked, **Then** the missing marker is reported and no page is written.

### Edge Cases

- **Guidance notes must not be published**: The plain-language notes in a template are for people. A page created from the template MUST NOT show them once it is published.
- **Unwritten parts**: When a page has been created and a part has not yet been written, the page MUST show the author that the part is unwritten and MUST NOT look finished.
- **Template file missing**: If a template cannot be found, the skills MUST stop with a clear error and write nothing.
- **Two markers with the same name**: A template in which two parts carry the same marker is invalid; the check MUST report it.
- **Page created before a template change**: Such a page MUST NOT be rewritten; the check reports that it differs from the current template.
- **Wrong page type**: A block that only a Long Page carries (code, figures, Lean) MUST NOT be written into a Short Page; the skill MUST stop and say so.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The project MUST hold exactly one Long Page template and one Short Page template, in a fixed place that is easy to find.
- **FR-002**: Both templates MUST be written for people first: they show every part of the page in order, and each part carries a short note in plain words on what belongs in it.
- **FR-003**: The Long Page template MUST cover every kind of content block a page can carry, as listed in `005-page-content-blocks`.
- **FR-004**: The Short Page template MUST show the parts of a Short Page defined in `004-page-hierarchy-aliases`: the header, the brief definition in the section's context, and the link to the Long Page.
- **FR-005**: The Long Page template MUST fix [NEEDS CLARIFICATION: are the parts of a Long Page a fixed list in a fixed order that every Long Page has, with long extras in an optional part at the end — and if so, which parts — or a set of optional parts that a page uses in any subset?].
- **FR-006**: The `mc-***` skills MUST take the structure of every page from these two templates: the page-scaffolding skill MUST create pages from them, and no skill file may hold its own copy of the page structure.
- **FR-007**: Every part that a block-writing skill fills MUST have a marker in the template, and the markers MUST be the same for every page of a kind.
- **FR-008**: A page created by the skills MUST NOT contain the templates' guidance notes when it is published.
- **FR-009**: A change to a template MUST affect only pages created afterwards; existing pages MUST NOT be rewritten unless the author asks.
- **FR-010**: The project's main instructions MUST point to both templates, and every `mc-***` skill description MUST say which template the skill works with.
- **FR-011**: A check MUST compare the pages the skills create with their template and report every mismatch with the page and the part that differs.

### Key Entities

- **Long Page template**: The example of a complete entry, showing every part in order with a guidance note on each.
- **Short Page template**: The example of a brief entry that points to a Long Page, with its parts and guidance notes.
- **Part marker**: The label in a template by which a skill finds the place where a block is written.
- **Guidance note**: The plain-language text in a template that tells a person what belongs in a part.
- **Page created from a template**: A page whose parts and their order come from one of the two templates.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A contributor who has never seen the project reaches both templates from the main instructions in at most two steps.
- **SC-002**: 100% of the Long Pages and Short Pages the `mc-***` skills create have exactly the parts, in the same order, as their template.
- **SC-003**: 0 skill files contain a copy of the page structure.
- **SC-004**: 0 published pages show a template's guidance notes.
- **SC-005**: A change to a template takes effect on the next page the skills create, with 0 edits to skill files.
- **SC-006**: 5 of 5 first-time readers can say, from the templates alone, what belongs in each part of a Long Page and of a Short Page.

## Assumptions

- "Example page" means the template itself: a page that shows every part with a note on what belongs in it. A fully written sample entry with real content is not part of this feature.
- The templates are files in the format pages are written in, kept together in one folder at the root of the repository; the folder's name is the agent's default, not chosen by the user.
- Landing pages for parts and sections are not covered; the parts of a landing page are not chosen yet (`006-mc-authoring-skills`, FR-011).
- The skills and their prefix are defined in `006-mc-authoring-skills`; this feature only requires that they use the templates.
