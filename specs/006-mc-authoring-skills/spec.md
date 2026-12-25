# Feature Specification: Modular AI Authoring Skills (`mc-***`)

**Feature Branch**: `006-mc-authoring-skills`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "All content is AI generated with various model. I need a set of skills with one prefix (`md-***`) that create page with specific path and basic skeleton. Other commands must write important blocks in the pages one by one" — prefix corrected by the user on 2026-12-25: `mc-`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create a New Page with Path and Basic Skeleton (Priority: P1)

An author invokes a page-creation skill from the `mc-***` family with a target `{part}/{section}/{term}` path and page type (Long Page or Short Page) so the skill generates a valid, ready-to-fill page skeleton in the exact right location without manual formatting.

**Why this priority**: Consistent paths, metadata headers, and section skeletons ensure that all downstream AI models—regardless of model family—start from a uniform, predictable page structure that fits the handbook hierarchy and build pipeline.

**Independent Test**: Invoke the page-scaffolding skill with a new `{part}/{section}/{term}` path for a Long Page and separately for a Short Page (including target canonical path); verify both files are created at the exact expected paths with all required skeleton sections and valid metadata, without modifying any existing pages.

**Acceptance Scenarios**:

1. **Given** an author specifies a new `{part}/{section}/{term}` path and selects the Long Page type, **When** the page-creation `mc-***` skill runs, **Then** a new page file is created at the exact target path containing the required header metadata and ordered empty/marked skeleton blocks for the handbook's supported content kinds.
2. **Given** an author specifies a new `{part}/{section}/{term}` path and selects the Short Page type with a canonical Long Page reference, **When** the page-creation `mc-***` skill runs, **Then** a Short Page skeleton is created with brief-definition placeholders and a direct reference slot pointing to the canonical Long Page.
3. **Given** an author invokes the page-creation skill for a `{part}/{section}/{term}` path that already exists, **When** the skill checks the target path, **Then** it refuses to silently overwrite the existing page and reports the conflict clearly.
4. **Given** an author scaffolds a Long Page, **When** the skill finishes, **Then** the entry's companion files (the PyTorch and JAX code files, their test file, a figure script, and the Lean file) exist at the paths the naming rules prescribe.
5. **Given** an author scaffolds a new part or a new section, **When** the skill finishes, **Then** its landing page exists with a skeleton made of a short description of the part or section and the list of its entries.

---

### User Story 2 - Author Individual Content Blocks One by One (Priority: P2)

An author invokes dedicated block-writing skills from the `mc-***` family one at a time to populate or refine a single content block on a page (such as prose explanation, LaTeX mathematical definition, switchable PyTorch/JAX Python examples, code-generated plots, interactive widgets/plots, or Lean definitions and proofs) without disturbing any other block on the page.

**Why this priority**: Writing complex handbook entries one block at a time lets the author combine different AI models for different strengths (for example, one model for LaTeX derivations, another for PyTorch/JAX code, another for Lean proofs), review incrementally, and retry any single block without regenerating the entire page.

**Independent Test**: Take a freshly scaffolded Long Page, invoke one block-writing `mc-***` skill (for example, to author the LaTeX mathematical definition or the switchable PyTorch/JAX code block), and verify that only the targeted block is populated/updated while all other skeleton blocks and page metadata remain intact.

**Acceptance Scenarios**:

1. **Given** a scaffolded Long Page with empty or placeholder blocks, **When** the author invokes a specific block-writing `mc-***` skill for one target block, **Then** only that targeted block is written with complete, render-ready content and all other blocks on the page remain unchanged.
2. **Given** a Long Page where one block has already been authored, **When** the author invokes a different `mc-***` block-writing skill for another block (or re-runs the same skill to revise its own block), **Then** the targeted block is updated cleanly while previously completed unrelated blocks are preserved verbatim.
3. **Given** the set of block-writing `mc-***` skills, **When** an author reviews available `mc-***` skills, **Then** every supported handbook content kind (prose/header, LaTeX math, switchable PyTorch/JAX Python examples, code-generated plots, interactive widgets/plots, and Lean definitions/proofs) is covered by a clearly named, focused `mc-***` skill.

---

### User Story 3 - Run Skills Reliably Across Diverse AI Models (Priority: P3)

An author invokes any `mc-***` skill using different AI models and receives consistent, structurally valid output that follows the project's specifications and constitution without relying on model-specific hidden conventions.

**Why this priority**: Because content is generated across various AI models, every skill must encode explicit, self-contained instructions, input expectations, block boundaries, and output constraints so weaker or unfamiliar models still produce valid, buildable pages.

**Independent Test**: Execute the same `mc-***` scaffolding skill and a block-writing skill with two different AI models on equivalent test inputs and verify both produce structurally compatible outputs that pass site build checks and respect constitution boundaries.

**Acceptance Scenarios**:

1. **Given** any `mc-***` skill definition, **When** a human or AI agent inspects it, **Then** it shares the common `mc-` naming prefix, states its exact scope, required inputs, target block markers, and constraints clearly without depending on external undocumented conventions.
2. **Given** an AI model executes any `mc-***` skill, **When** the skill completes, **Then** its output conforms to the project constitution (static by construction, supported content kinds, open by default, Spec Kit specifications as single source of truth) and does not touch `docs/.ideas/`.

---

### Edge Cases

- **Invoking a block-writing skill on an unscaffolded page or incompatible page type**: If a block-writing skill (for example, Lean proof authoring) is invoked on a Short Page or a file missing expected block boundaries, the skill MUST stop with a clear explanation instead of corrupting the page structure.
- **Partial or noisy output from a weaker AI model**: Skill instructions MUST enforce clear block delimiters and self-check criteria so a single block-writing run does not leak edits into adjacent sections or delete neighboring blocks.
- **Missing prerequisite context**: If a block-writing skill needs the term's mathematical definition or page header metadata and that prerequisite block is still an empty placeholder, the skill MUST clearly warn or request the prerequisite block rather than inventing conflicting notation.
- **Invalid target path**: If an author supplies a malformed path that does not conform to `{part}/{section}/{term}` (or attempts to target `docs/.ideas/`), the skill MUST reject the path with a clear error message.
- **Skill discovery across tools**: Every skill in the suite MUST share the exact `mc-` prefix and follow a consistent structure so contributors and agents can discover the entire authoring suite at a glance.
- **Companion file that already exists**: When a page is scaffolded and one of its companion files already exists, the skill MUST leave that file untouched and report it.
- **Short Page**: The scaffolding skill MUST NOT create companion files for a Short Page, because a Short Page carries no code, figures, or Lean.
- **Two models, two notations**: Without a shared notation two models may write the same quantity with different symbols; every skill that writes mathematics MUST take its symbols from the shared notation.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: All AI authoring skills in the project MUST share a single uniform naming prefix `mc-***` so the entire authoring toolkit is immediately recognizable and discoverable.
- **FR-002**: The `mc-***` skill suite MUST include a page-scaffolding skill that creates a new page at a specified `{part}/{section}/{term}` path with its basic skeleton and header metadata, supporting both Long Page and Short Page types (aligning with `004-page-hierarchy-aliases`).
- **FR-003**: The page-scaffolding skill MUST reject invalid paths and MUST NOT silently overwrite an already existing page at the target path.
- **FR-004**: The `mc-***` skill suite MUST provide dedicated, single-purpose block-writing skills that write or update the handbook's important content blocks one by one, covering at minimum:
  - page header metadata and conceptual prose explanation,
  - mathematical definitions and derivations in LaTeX,
  - switchable PyTorch and JAX Python code examples,
  - code-generated static plots,
  - client-side interactive widgets and interactive plots,
  - formal definitions and proofs in Lean.
- **FR-005**: Each block-writing `mc-***` skill MUST scope its edits strictly to its designated block on the target page so that authoring or regenerating one block never alters or erases other blocks on the page (Constitution Principle II).
- **FR-006**: Every `mc-***` skill MUST produce static-compatible outputs that require no application server at visit time and require no committed secrets or credentials (Constitution Principles I & III).
- **FR-007**: Every `mc-***` skill MUST be self-contained and model-agnostic—explicitly documenting its purpose, inputs, target block markers, formatting rules, and boundaries—so different AI models can invoke it reliably.
- **FR-008**: Every `mc-***` skill MUST treat Spec Kit specifications (`specs/`) and the project constitution as the single source of truth (Constitution Principle IV) and MUST NOT read from or modify `docs/.ideas/` during page creation or block authoring unless explicitly instructed by the user (Constitution Principle V).
- **FR-009**: When scaffolding a Long Page, the skill MUST also create the entry's companion files: the PyTorch code file, the JAX code file, their test file, a figure script, and the Lean file. Every companion file MUST be named from the term's path and a fixed suffix per kind of file, and each kind MUST sit in its own folder that mirrors the `{part}/{section}` path, so that every skill finds them without being told.
- **FR-010**: The project MUST hold one shared notation — a list of symbols and what each one means — and every skill that writes mathematics MUST follow it, so that pages written by different models use the same symbol for the same quantity. A page that uses a symbol differently MUST say so in its symbol table.
- **FR-011**: The page-scaffolding skill MUST also create the landing page of a new part and of a new section, with a skeleton made of a short description of the part or section and the list of its entries.
- **FR-012**: Every skill that checks generated pages, whenever one is added, MUST use the same `mc-` prefix as the authoring skills.

### Key Entities

- **Authoring Skill (`mc-***`)**: A reusable, model-agnostic instruction unit sharing the `mc-` prefix that performs one focused authoring action (either scaffolding a page skeleton or authoring one specific content block).
- **Page Skeleton**: A newly created page file at `{part}/{section}/{term}` containing structured header metadata and clearly delimited placeholder blocks ready for incremental block-by-block authoring.
- **Content Block**: A single, clearly bounded section of a handbook page (such as prose, LaTeX math, PyTorch/JAX code, generated plot reference, interactive widget, or Lean formalization) that can be authored, reviewed, or replaced independently.
- **Block Boundary Marker**: A predictable heading or structural delimiter in the page skeleton that lets a block-writing skill locate and replace only its own block safely.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of authoring skills in the repository share the `mc-` prefix and cover page skeleton creation plus every one of the six constitution content kinds.
- **SC-002**: Using the page-scaffolding `mc-***` skill, an author or AI agent can create a structurally valid Long Page or Short Page skeleton at a specified `{part}/{section}/{term}` path in a single invocation with 0 path errors.
- **SC-003**: Running any block-writing `mc-***` skill on a page modifies strictly its designated block and leaves 100% of unrelated blocks on the page unchanged.
- **SC-004**: A page progressively populated block by block using the `mc-***` skills across at least two different AI models builds cleanly into the static site with 0 structural or syntax errors.
- **SC-005**: 0 invocations of `mc-***` skills modify files inside `docs/.ideas/` or require secrets/authentication.

## Assumptions

- The `mc-***` skills are intended for AI-assisted authoring by contributors and agents and are not executed automatically during site builds or GitHub Pages publication.
- Verification, derivation-checking, or release-gating skills may be added later under the same `mc-***` prefix, but this specification focuses on the core page-scaffolding skill and individual block-writing skills.
- Manual image placement under `figures/{part}/{section}` remains a user action; the plot and visual block skills reference figure paths cleanly without fabricating user-supplied manual images.
- Specific skill file packaging format and exact list of individual `mc-***` skill names (for example, separating or grouping PyTorch/JAX code and plot generation) will be finalized during planning.
- Companion file names, not chosen by the user: `code_samples/{part}/{section}/{term}_torch.py` and `{term}_jax.py`, `tests/{part}/{section}/test_{term}.py`, `plots/{part}/{section}/{term}_{figure}.py`, and `lean/{part}/{section}/{term}.lean`.
- The shared notation is one file in the repository that every mathematics-writing skill reads before writing; agent's default, not chosen by the user.
- The skeleton of a landing page (a short description and the list of entries) is the agent's default; its sections are not chosen yet.