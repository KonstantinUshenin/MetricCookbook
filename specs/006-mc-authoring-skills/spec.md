# Feature Specification: Modular AI Authoring Skills (`mc-***`)

**Feature Branch**: `006-mc-authoring-skills`

**Created**: 2026-12-25

**Updated**: 2026-12-26: the user fixed the list of skills to four. Later on 2026-12-26 the user changed two things: "`mc-math-lean` should add only small definition in Lean terms", and "Add SKILL `mc-full` that create full page sequentially call `mc-skeleton`, `mc-math-lean`, `mc-code`, `mc-figures`".

**Status**: Draft

**Input**: User description: "All content is AI generated with various model. I need a set of skills with one prefix (`md-***`) that create page with specific path and basic skeleton. Other commands must write important blocks in the pages one by one" — prefix corrected by the user on 2026-12-25: `mc-`. Added by the user on 2026-12-26: "do not include specific skill list. I need 1. Skill to create skeleton of the page (must accept `{part}/{section}/{term}` and topic) 2. Skill that write math and lean 3. Skill that create code examples 4. Skill that create figures and widgets".

## The Five Skills

The authoring suite is these five skills and no others. The names of the first four are the agent's choice; `mc-full` is named by the user (see Assumptions).

| # | Skill | It creates | The author gives it |
|---|---|---|---|
| 1 | `mc-skeleton` | The skeleton of a page, the files that go with it, and the landing page of a new part or section | `{part}/{section}/{term}`, the topic, and the page type (Long Page or Short Page) |
| 2 | `mc-math-lean` | The mathematics of the term, and a small definition of the term in Lean | `{part}/{section}/{term}` |
| 3 | `mc-code` | The code examples, in PyTorch and in JAX, with their test | `{part}/{section}/{term}` |
| 4 | `mc-figures` | The figures and the interactive widgets | `{part}/{section}/{term}` |
| 5 | `mc-full` | A full page: it runs the four skills above one after another | `{part}/{section}/{term}`, the topic, and the page type (Long Page or Short Page) |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create the Skeleton of a Page (Priority: P1)

An author gives the skeleton skill a `{part}/{section}/{term}` path and a topic, so that the skill makes a valid, ready-to-fill page skeleton at the right place, with a header about that topic, without manual formatting.

**Why this priority**: Consistent paths, metadata headers, and section skeletons ensure that all downstream AI models—regardless of model family—start from a uniform, predictable page structure that fits the handbook hierarchy and build pipeline. The topic is what makes the header describe the term instead of a placeholder.

**Independent Test**: Give the skill a new `{part}/{section}/{term}` path and a topic, once for a Long Page and once for a Short Page; both files exist at the expected paths with every part of the skeleton and a header that describes the topic, and no existing page is changed.

**Acceptance Scenarios**:

1. **Given** an author gives a new `{part}/{section}/{term}` path and a topic and selects the Long Page type, **When** `mc-skeleton` runs, **Then** a new page file is created at the exact target path with a header written from the topic and the marked, empty blocks of the template in their order.
2. **Given** an author gives a new path and a topic and selects the Short Page type with a canonical Long Page reference, **When** `mc-skeleton` runs, **Then** a Short Page skeleton is created with brief-definition placeholders and a direct reference slot pointing to the canonical Long Page.
3. **Given** an author invokes `mc-skeleton` for a `{part}/{section}/{term}` path that already exists, **When** the skill checks the target path, **Then** it refuses to silently overwrite the existing page and reports the conflict clearly.
4. **Given** an author scaffolds a Long Page, **When** the skill finishes, **Then** the entry's companion files (the PyTorch and JAX code files, their test file, a figure script, and the Lean file) exist at the paths the naming rules prescribe, each in a state that the site builds.
5. **Given** an author scaffolds a new part or a new section, **When** the skill finishes, **Then** its landing page exists with a skeleton made of a short description of the part or section and the list of its entries.
6. **Given** a Long Page that was just scaffolded and has nothing written on it yet, **When** the site is built, **Then** the build succeeds and the page is part of the site.

---

### User Story 2 - Write the Mathematics and the Lean (Priority: P2)

An author gives the mathematics-and-Lean skill a page, so that the mathematical definitions and derivations on the page and a small definition of the term in Lean are written together, from one definition and with the same symbols, without touching any other block.

**Why this priority**: A term's mathematics is what its code, its figures and its Lean definition all express. Writing the mathematics and the Lean together keeps them the same statement.

**Independent Test**: On a scaffolded Long Page run `mc-math-lean`; the mathematics blocks of the page are filled with content that uses the shared notation, the Lean file holds one small definition of the term and no proof, the page shows the Lean file, and every other block is as before.

**Acceptance Scenarios**:

1. **Given** a scaffolded Long Page with empty mathematics blocks, **When** `mc-math-lean` runs, **Then** the mathematics blocks of the page are written, the Lean file holds a small definition of the term in Lean and no proof, the page shows the Lean file as a listing, and every other block of the page is unchanged.
2. **Given** a page whose mathematics is written, **When** `mc-math-lean` runs again, **Then** only the mathematics blocks and the Lean file change, and blocks written by the other skills are preserved verbatim.
3. **Given** a term that the skill cannot express as a small Lean definition, **When** the skill finishes, **Then** it does not present a definition it did not write: the Lean file says in a comment that the term is not defined in Lean.

---

### User Story 3 - Create the Code Examples (Priority: P3)

An author gives the code skill a page, so that the PyTorch and the JAX examples are written as files, with a test, and are shown on the page as listings the reader can switch between, without touching any other block.

**Why this priority**: The code is the evidence of a page. Written as tested files it can be checked by a machine, and one skill for both libraries keeps the two versions the same computation.

**Independent Test**: On a scaffolded Long Page run `mc-code`; the two code files exist, their test passes, the page shows both listings, and every other block is as before.

**Acceptance Scenarios**:

1. **Given** a scaffolded Long Page, **When** `mc-code` runs, **Then** the PyTorch file and the JAX file exist, their test file exists, the page shows both as listings that the reader can switch between, and every other block of the page is unchanged.
2. **Given** the term's mathematics on the page, **When** `mc-code` writes the code, **Then** both versions compute what the mathematics defines.
3. **Given** code whose test fails, **When** `mc-code` finishes a run, **Then** it reports the failure and does not describe the block as done.
4. **Given** a page with code, **When** `mc-code` runs again, **Then** only the code files, the test file and the code blocks of the page change.

---

### User Story 4 - Create the Figures and the Widgets (Priority: P4)

An author gives the figures skill a page, so that the plots are made by scripts and the widgets run in the reader's browser, and the page shows them, without touching any other block.

**Why this priority**: A figure that a script computes can be made again when the term's code changes. A widget that needs nothing from the Internet keeps the site static and works offline.

**Independent Test**: On a scaffolded Long Page run `mc-figures`; each figure exists as a file before the page shows it, the widget works with the connection to the Internet cut, and every other block is as before.

**Acceptance Scenarios**:

1. **Given** a scaffolded Long Page, **When** `mc-figures` runs, **Then** every plot exists as a file, the page shows each plot and each widget in its own block, and every other block of the page is unchanged.
2. **Given** a figure that shows what the code of the page computes, **When** `mc-figures` makes that figure, **Then** the script computes the figure from that code and holds no numbers typed by hand in its place.
3. **Given** a widget on a page, **When** a reader opens the page without a connection to the Internet, **Then** the widget works.
4. **Given** a page with figures, **When** `mc-figures` runs again, **Then** only the figure scripts, the figure files and the figure and widget blocks of the page change.

---

### User Story 5 - Create a Full Page in One Step (Priority: P5)

An author gives the full-page skill a `{part}/{section}/{term}` path and a topic, so that the page and everything the skills can write for it come into being from one invocation, in the order the skills are made to run.

**Why this priority**: The four skills run one after another in a fixed order. One skill that runs them in that order saves the author four invocations and removes the chance of running them in the wrong order.

**Independent Test**: Give `mc-full` a new path and a topic; afterwards the page and its companion files are in the same state as after running `mc-skeleton`, `mc-math-lean`, `mc-code` and `mc-figures` one by one in that order, and the site builds.

**Acceptance Scenarios**:

1. **Given** a new path and a topic for a Long Page, **When** `mc-full` runs, **Then** it runs `mc-skeleton`, then `mc-math-lean`, then `mc-code`, then `mc-figures`, each once, and each only after the one before it has finished.
2. **Given** a `mc-full` run on a Long Page, **When** it finishes, **Then** the page and its companion files hold what the four skills write and nothing more.
3. **Given** a new path and a topic for a Short Page, **When** `mc-full` runs, **Then** it runs `mc-skeleton` only, because a Short Page carries no code, figures, or Lean.
4. **Given** that one of the four skills stops with an error or a failure, **When** `mc-full` reports, **Then** it runs no later skill, keeps what the earlier skills wrote, and names the skill that stopped and why.

---

### User Story 6 - Run Skills Reliably Across Diverse AI Models (Priority: P6)

An author invokes any of the five `mc-***` skills using different AI models and receives consistent, structurally valid output that follows the project's specifications and constitution without relying on model-specific hidden conventions.

**Why this priority**: Because content is generated across various AI models, every skill must encode explicit, self-contained instructions, input expectations, block boundaries, and output constraints so weaker or unfamiliar models still produce valid, buildable pages.

**Independent Test**: Execute `mc-skeleton`, each of the three writing skills and `mc-full` with two different AI models on equivalent inputs and verify both produce structurally compatible outputs that pass site build checks and respect constitution boundaries.

**Acceptance Scenarios**:

1. **Given** any of the five `mc-***` skill definitions, **When** a human or AI agent inspects it, **Then** it shares the common `mc-` naming prefix, states its exact scope, required inputs, target block markers, and constraints clearly without depending on external undocumented conventions.
2. **Given** an AI model executes any `mc-***` skill, **When** the skill completes, **Then** its output conforms to the project constitution (static by construction, supported content kinds, open by default, Spec Kit specifications as single source of truth) and does not touch `docs/.ideas/`.

---

### Edge Cases

- **A writing skill on the wrong page**: If `mc-math-lean`, `mc-code` or `mc-figures` is invoked on a page that was never scaffolded, on a Short Page, or on a file missing the expected block boundaries, the skill MUST stop with a clear explanation instead of corrupting the page structure.
- **No topic given**: If `mc-skeleton` is invoked with a path but without a topic, it MUST NOT invent one; it asks for the topic and creates nothing.
- **Partial or noisy output from a weaker AI model**: Skill instructions MUST enforce clear block delimiters and self-check criteria so a single run of a writing skill does not leak edits into adjacent sections or delete neighboring blocks.
- **Missing prerequisite context**: If `mc-math-lean` needs the page header, or if `mc-code` or `mc-figures` needs the term's mathematics and that block is still an empty placeholder, the skill MUST clearly warn or request the prerequisite block rather than inventing a definition or a notation.
- **Invalid target path**: If an author supplies a malformed path that does not conform to `{part}/{section}/{term}` (or attempts to target `docs/.ideas/`), the skill MUST reject the path with a clear error message.
- **Skill discovery across tools**: Every skill in the suite MUST share the exact `mc-` prefix and follow a consistent structure so contributors and agents can discover the entire authoring suite at a glance.
- **Companion file that already exists**: When a page is scaffolded and one of its companion files already exists, the skill MUST leave that file untouched and report it.
- **Short Page**: `mc-skeleton` MUST NOT create companion files for a Short Page, because a Short Page carries no code, figures, or Lean.
- **Two models, two notations**: Without a shared notation two models may write the same quantity with different symbols; `mc-math-lean` and every other skill that writes mathematics MUST take its symbols from the shared notation.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: All AI authoring skills in the project MUST share a single uniform naming prefix `mc-***` so the entire authoring toolkit is immediately recognizable and discoverable.
- **FR-002**: The authoring skills MUST be exactly the five named in the section "The Five Skills": `mc-skeleton`, `mc-math-lean`, `mc-code`, `mc-figures` and `mc-full`. No other skill belongs to the authoring suite.
- **FR-002a**: `mc-full` MUST create a full page by running `mc-skeleton`, `mc-math-lean`, `mc-code` and `mc-figures` one after another, in that order, each only after the one before it has finished. It MUST write nothing itself that the four skills write. On a Short Page it MUST run `mc-skeleton` only. If one of the four stops with an error or a failure, `mc-full` MUST run no later skill, MUST keep what the earlier skills wrote, and MUST name the skill that stopped and why.
- **FR-002b**: `mc-full` MUST accept a `{part}/{section}/{term}` path, a topic and the page type (Long Page or Short Page), and MUST pass them on to the skills it runs. It MUST NOT overwrite an existing page.
- **FR-003**: The skeleton skill `mc-skeleton` MUST accept a `{part}/{section}/{term}` path and a topic. It MUST support both Long Page and Short Page types (aligning with `004-page-hierarchy-aliases`). It MUST use the topic to write the header of the page. It MUST reject invalid paths and MUST NOT silently overwrite an already existing page at the target path.
- **FR-004**: Each writing skill MUST write the blocks listed for it here and no others:
  - `mc-math-lean`: the mathematical definitions and derivations of the term on the page, and in the Lean file a small definition of the term in Lean. It MUST write no proof;
  - `mc-code`: the PyTorch and the JAX code files, their test file, and the listings on the page;
  - `mc-figures`: the scripts that make the plots, the interactive widgets, and the blocks on the page that show them.
- **FR-005**: Each writing skill MUST scope its edits strictly to its own files and blocks on the target page so that authoring or regenerating them never alters or erases other blocks on the page (Constitution Principle II).
- **FR-006**: Every `mc-***` skill MUST produce static-compatible outputs that require no application server at visit time and require no committed secrets or credentials (Constitution Principles I & III). An interactive widget MUST work with no file loaded from the Internet.
- **FR-007**: Every `mc-***` skill MUST be self-contained and model-agnostic—explicitly documenting its purpose, inputs, target block markers, formatting rules, and boundaries—so different AI models can invoke it reliably.
- **FR-008**: Every `mc-***` skill MUST treat Spec Kit specifications (`specs/`) and the project constitution as the single source of truth (Constitution Principle IV) and MUST NOT read from or modify `docs/.ideas/` during page creation or block authoring unless explicitly instructed by the user (Constitution Principle V).
- **FR-009**: When scaffolding a Long Page, `mc-skeleton` MUST also create the entry's companion files: the PyTorch code file, the JAX code file, their test file, a figure script, and the Lean file. Every companion file MUST be named from the term's path and a fixed suffix per kind of file, and each kind MUST sit in its own folder that mirrors the `{part}/{section}` path, so that every skill finds them without being told. Every file the skill creates MUST be in a state that the site builds.
- **FR-010**: The project MUST hold one shared notation — a list of symbols and what each one means — and `mc-math-lean` and every other skill that writes mathematics MUST follow it, so that pages written by different models use the same symbol for the same quantity. A page that uses a symbol differently MUST say so in its symbol table.
- **FR-011**: The skeleton skill MUST also create the landing page of a new part and of a new section, with a skeleton made of a short description of the part or section and the list of its entries.
- **FR-012**: Every skill that checks generated pages, whenever one is added, MUST use the same `mc-` prefix as the authoring skills.
- **FR-013**: Every writing skill MUST accept a `{part}/{section}/{term}` path and MUST find the page and its companion files by the naming rules of FR-009, without being told their paths.
- **FR-014**: `mc-code` MUST run the test of the code it wrote before it reports the block as done, and MUST report a failing test as a failure.
- **FR-015**: The Lean file MUST hold a small definition of the term in Lean terms and no proof. If the term cannot be expressed as a small Lean definition, the file MUST say so in a comment, and no definition MUST be invented for it.

### Key Entities

- **Authoring Skill (`mc-***`)**: A reusable, model-agnostic instruction unit sharing the `mc-` prefix that performs one focused authoring action. The suite has five: one that scaffolds a page, three that each write one kind of content, and one that runs those four on one page.
- **Topic**: What the page is about, in the author's words. It is given to `mc-skeleton` together with the path and is what the header of the page is written from.
- **Page Skeleton**: A newly created page file at `{part}/{section}/{term}` containing a header written from the topic and clearly delimited placeholder blocks ready for the three writing skills.
- **Content Block**: A single, clearly bounded section of a handbook page (such as prose, LaTeX math, PyTorch/JAX code, generated plot reference, interactive widget, or Lean formalization) that can be authored, reviewed, or replaced independently.
- **Block Boundary Marker**: A predictable heading or structural delimiter in the page skeleton that lets a writing skill locate and replace only its own blocks safely.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The authoring suite consists of exactly 5 skills, all with the `mc-` prefix: one for the page skeleton, one each for mathematics with Lean, for code examples, and for figures with widgets, and one that runs those four on one page.
- **SC-006**: A Long Page made by one invocation of `mc-full` differs in 0 blocks and 0 companion files from a page made by running the four skills one by one in order, and a page made by `mc-full` whose code test fails has its figures block still empty and a report that names `mc-code`.
- **SC-002**: Using `mc-skeleton`, an author or AI agent can create a structurally valid Long Page or Short Page skeleton, with a header that describes the topic, at a specified `{part}/{section}/{term}` path in a single invocation with 0 path errors.
- **SC-003**: Running any writing skill on a page modifies strictly its own files and blocks and leaves 100% of the unrelated blocks on the page unchanged.
- **SC-004**: A page written with the five skills across at least two different AI models builds cleanly into the static site with 0 structural or syntax errors, both right after `mc-skeleton` and after each further skill.
- **SC-005**: 0 invocations of `mc-***` skills modify files inside `docs/.ideas/` or require secrets/authentication.

## Assumptions

- The `mc-***` skills are intended for AI-assisted authoring by contributors and agents and are not executed automatically during site builds or GitHub Pages publication.
- Verification, derivation-checking, or release-gating skills may be added later under the same `mc-***` prefix, but this specification covers the four authoring skills only.
- Manual image placement under `figures/{part}/{section}` remains a user action; `mc-figures` references figure paths cleanly without fabricating user-supplied manual images.
- The names `mc-skeleton`, `mc-math-lean`, `mc-code` and `mc-figures` are the agent's choice, made in the noun style of the check skills the user's draft names (`mc-code-check`, `mc-skeleton-check`). The user asked for the four skills and what each does, not for names. `mc-full` is the user's own name and order of the four skills.
- What "small definition in Lean terms" means: the Lean file states the term as one short definition that follows the mathematics on the page, and carries no proof. A size in lines is not fixed. Agent's reading of the user's words of 2026-12-26, not chosen by the user.
- "Small definition" applies to `mc-full` too: `mc-full` runs `mc-math-lean`, so a page it makes has the same small Lean definition and no proof.
- `mc-full` writes no text of the page either. It only runs the four skills, so a page it makes has its text still unwritten. Agent's default, not chosen by the user.
- On a Short Page `mc-full` runs `mc-skeleton` only; agent's default, not chosen by the user.
- The three writing skills take the path of the page as well as the term, so that they find the page and its companion files by the naming rules. Agent's default, not chosen by the user.
- What `mc-skeleton` does with the topic: it writes the header of the page from it. It does not write the text of the page. Agent's default, not chosen by the user.
- No skill writes the text of a page. The author's agent writes text directly; the skills are for the parts that need fixed rules: the skeleton, mathematics with Lean, code, figures and widgets. Agent's default, not chosen by the user.
- How a skill is stored as a file is decided during planning.
- Companion file names, not chosen by the user: `code_samples/{part}/{section}/{term}_torch.py` and `{term}_jax.py`, `tests/{part}/{section}/test_{term}.py`, `plots/{part}/{section}/{term}_{figure}.py`, and `lean/{part}/{section}/{term}.lean`.
- The shared notation is one file in the repository that `mc-math-lean` reads before writing; agent's default, not chosen by the user.
- The skeleton of a landing page (a short description and the list of entries) is the agent's default; its sections are not chosen yet.
