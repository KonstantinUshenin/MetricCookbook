# Feature Specification: Three-Level Page Hierarchy and Short Alias Pages

**Feature Branch**: `004-page-hierarchy-aliases`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "There are three level of hierarchy of pages `{part}/{section}/{term}`. There are two type of pages. Long page define a term, short page define a term and refer to long page with full definition. This approach is helpful, because some terms mention the same math and ideas, but have differ names."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Organize and Browse Pages in a Three-Level `{part}/{section}/{term}` Hierarchy (Priority: P1)

A reader navigates the handbook through a consistent three-level taxonomy—Part, Section, and Term—so every loss and metric lives at a predictable location `{part}/{section}/{term}` with clear landing views at the part and section levels.

**Why this priority**: A clean three-level hierarchy is the structural backbone of a Wikipedia-like handbook, enabling predictable URLs, logical reading paths, and scalable growth across all domains of Deep Learning losses and metrics.

**Independent Test**: Populate representative pages under a `{part}/{section}/{term}` layout, build the static site, and verify that each term page is reachable at its `{part}/{section}/{term}` address and listed under its parent section and part.

**Acceptance Scenarios**:

1. **Given** authored pages organized under a part, section, and term, **When** the site is built, **Then** every term page is published at the predictable `{part}/{section}/{term}` URL path.
2. **Given** a reader navigates to a section within a part, **When** the section view loads, **Then** all terms belonging to that section (both long pages and short pages) are listed in their intended reading order with direct links.
3. **Given** a reader views any term page, **When** they inspect the page location cues (URL and breadcrumbs), **Then** the page accurately displays its `{part} / {section} / {term}` position in the hierarchy.

---

### User Story 2 - Define a Term Completely on a Long Page (Priority: P2)

A reader opens a canonical long page for a term and finds its complete, self-contained explanation, mathematical formulation, code examples, plots, interactive widgets, and Lean formalization.

**Why this priority**: Long pages are the authoritative encyclopedia entries of the handbook; every concept must have one canonical full definition to avoid fragmented or duplicated content.

**Independent Test**: Create a canonical long page for a term at `{part}/{section}/{term}`, build the site, and verify the full entry renders cleanly and is directly linkable as the canonical definition URL.

**Acceptance Scenarios**:

1. **Given** a term has a canonical long page at `{part}/{section}/{term}`, **When** a reader opens that page, **Then** it provides the complete definition and full supporting content for that term.
2. **Given** a canonical long page is referenced by one or more short pages elsewhere in the handbook, **When** a reader views the long page, **Then** they can see links to the other sections/names under which this same term appears.
3. **Given** two sections discuss the same loss or metric under different names, **When** an author decides where the canonical definition lives, **Then** one `{part}/{section}/{term}` location holds the long page and all alternate section names use short pages pointing to it.

---

### User Story 3 - Bridge Alternate Term Names via Short Alias Pages (Priority: P3)

A reader exploring a specific Deep Learning section encounters a term under the name familiar to that domain, reads a concise definition on a short page, and clicks straight through to the canonical long page for the full mathematical treatment.

**Why this priority**: Many Deep Learning subfields use different names for the same mathematical object (for example, cross-entropy / negative log-likelihood or identical distance/loss metrics across domains); short pages make every local name discoverable in context without duplicating full pages.

**Independent Test**: Create a short page under one `{part}/{section}/{alias-term}` that briefly defines the term in local context and links to a canonical long page under another `{part}/{section}/{canonical-term}`, then verify navigation works seamlessly in both directions.

**Acceptance Scenarios**:

1. **Given** a term is known by another name in a different part or section, **When** a reader opens its short page at `{part}/{section}/{term}`, **Then** the short page displays the term's title, a concise explanation/definition of the term, and a prominent direct link to the canonical long page containing the full definition.
2. **Given** the reader is on a short page, **When** they click the reference link to the canonical long page, **Then** they arrive directly at the full long page without broken links or intermediate redirects.
3. **Given** a short page points to a target long page path that does not exist or has been moved, **When** the site is validated or built, **Then** the broken reference is detected and reported clearly before publication.
4. **Given** a term whose Long Page lives in another section and that is used in this section, **When** the pages of this section are listed, **Then** the list includes a Short Page for that term.

---

### Edge Cases

- **Deciding whether a section gets a Short Page**: A Short Page is created when a term is used in a section and its Long Page lives in another section. The term is "used" when it is a standard choice for that section's task, or when it appears there under another name.
- **An objective that belongs to no single part**: Distillation losses, weight decay, and gradient penalties used as regularisers qualify for a Long Page but belong to no single part; where their Long Pages live is not yet decided (FR-011).
- **Multiple short pages pointing to the same long page**: A single mathematical concept may have two, three, or more aliases across different parts/sections; the long page MUST support listing and linking to all of its short-page aliases cleanly.
- **Short page referencing a missing or moved long page**: If the target long page of a short page does not exist, validation MUST flag the dangling reference rather than silently publishing a dead link.
- **Term slug collisions within the same `{part}/{section}`**: Two terms in the same part and section MUST have unique slug identifiers so one page does not overwrite the other.
- **Same term slug in different sections**: The same slug (e.g., `accuracy` or `cross-entropy`) MAY exist under different `{part}/{section}` paths (for example, a long page in one section and a short page in another) without path collision because `{part}/{section}/{term}` uniquely qualifies every page.
- **Self-referential short page**: A short page MUST NOT accidentally point to itself as its canonical long page; validation MUST reject self-references.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every handbook entry MUST be organized and addressable within a three-level hierarchy `{part}/{section}/{term}` (Constitution Principle I: Static by Construction).
- **FR-002**: The handbook MUST support exactly two page types for term entries: **Long Pages** (full canonical definitions) and **Short Pages** (concise local definitions linking to a canonical Long Page).
- **FR-003**: A Long Page MUST present the complete definition and full content of a term at its canonical `{part}/{section}/{term}` location.
- **FR-004**: A Short Page MUST reside at its own `{part}/{section}/{term}` location, provide a concise definition of the term in that section's context, and include a prominent, direct link to its canonical Long Page for the full definition.
- **FR-005**: Multiple Short Pages across different parts or sections MUST be able to reference the same canonical Long Page so alternate names for identical math and ideas all resolve to one authoritative definition.
- **FR-006**: Each canonical Long Page MUST be able to surface links back to the Short Pages (alternate names/sections) that reference it, enabling bidirectional discovery.
- **FR-007**: Every `{term}` slug MUST be unique within its `{part}/{section}`, while identical `{term}` slugs in different `{part}/{section}` paths MUST be allowed without conflict.
- **FR-008**: Validation/build checks MUST detect and report invalid page references, including Short Pages pointing to non-existent Long Pages or pointing to themselves.
- **FR-009**: Both Long Pages and Short Pages MUST appear in their respective section's navigation and reading path as publicly accessible static pages without authentication (Constitution Principles I & III).
- **FR-010**: A section MUST get a Short Page for a term when the term is used in that section and its Long Page lives in another section. The term is "used" when it is a standard choice for that section's task, or when it appears there under another name.
- **FR-011**: Objectives that belong to no single part (such as distillation losses, weight decay, and gradient penalties used as regularisers) MUST have their Long Pages [NEEDS CLARIFICATION: where do cross-cutting objectives live — in a part of their own, in the nearest part with Short Pages in the other parts that use them, or out of scope?].

### Key Entities

- **Part**: Top-level division of the Deep Learning losses and metrics handbook grouping related sections.
- **Section**: Second-level topic grouping within a Part, containing an ordered sequence of Long Pages and Short Pages.
- **Term**: A named loss or metric addressed by its unique slug within `{part}/{section}/{term}`.
- **Long Page**: A canonical, complete handbook entry defining a Term in full.
- **Short Page**: A lightweight entry at a secondary `{part}/{section}/{term}` location that briefly defines an alternate name or contextual occurrence of a Term and links to its canonical Long Page.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of published term pages resolve cleanly under the `{part}/{section}/{term}` URL pattern with 0 slug collisions.
- **SC-002**: From any Short Page, a reader can understand the local term definition and reach its canonical Long Page in 1 click.
- **SC-003**: 100% of Short Pages point to an existing canonical Long Page, with 0 broken cross-references or self-references passing validation.
- **SC-004**: When a single mathematical concept has N alternate names across sections (1 Long Page + N-1 Short Pages), the full mathematical definition is authored and maintained in exactly 1 place (0 duplicated full pages).
- **SC-005**: From any canonical Long Page that has aliases, a reader can discover and navigate to every related Short Page in 1 click.

## Assumptions

- Every mathematical concept with multiple names has exactly one designated canonical Long Page, while all other section occurrences use Short Pages referencing it.
- Short Pages are intentionally concise (brief contextual explanation plus pointer to the canonical Long Page) and do not duplicate full derivations, full code suites, or full Lean proofs.
- The visual shell (cover page, navigation bar, typography) is defined in `003-handbook-shell-design`, and the internal content blocks inside a Long Page are defined in `005-page-content-blocks`.
- Part and section landing pages list their child entries automatically from the hierarchy metadata without requiring manual index maintenance.
- The rule in FR-010 for when a section gets a Short Page is the agent's default, not chosen by the user. It joins the glossary draft's rule (an entry that belongs to several problems is repeated under each) with the reason given for Short Pages (the same math under different names).
