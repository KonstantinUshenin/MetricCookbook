# Feature Specification: Incremental Static Site Build with uv, Quarto, and doit

**Feature Branch**: `002-incremental-site-build`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "I want the project to use `uv` as package manager. Site is statically generated from Quatro templates. I prefere use `doit` for build site, because elementary changes requires without rebuild all project from zero."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reproducible Dependency Setup with `uv` (Priority: P1)

A contributor sets up the project's package environment using `uv` from a single lockfile so that every local machine and automated build shares identical dependency versions without manual environment configuration.

**Why this priority**: Reproducible, fast environment setup is the foundation for every local build and automated publication run; without locked dependencies managed by `uv`, builds can drift across machines.

**Independent Test**: On a clean environment with `uv` installed, run the documented dependency sync command and verify all project and build dependencies install from the lockfile and match the pinned versions.

**Acceptance Scenarios**:

1. **Given** a clean checkout of the repository with `uv` available, **When** a contributor syncs project dependencies, **Then** `uv` installs the exact pinned dependency versions defined in the repository lockfile with zero manual package installation.
2. **Given** a contributor adds, updates, or removes a project dependency via `uv`, **When** the change is saved, **Then** both the project manifest and lockfile update together so future syncs remain reproducible.
3. **Given** an already-synced local workspace, **When** the contributor runs any project build task through `uv`, **Then** the task executes inside the managed environment without activating a virtual environment manually.

---

### User Story 2 - Generate Static Pages from Quarto Templates (Priority: P2)

A contributor authors site pages using Quarto templates so that static HTML pages and bundled assets are generated consistently while supporting all six constitution content kinds.

**Why this priority**: Static generation from Quarto templates turns authored source pages into the self-contained static site required by the constitution and by local/GitHub Pages serving.

**Independent Test**: Run the site generation task against valid Quarto source pages covering text, mathematical equations, Python code, Lean mathematics, static plots, and interactive widgets, and verify a complete static output directory is generated.

**Acceptance Scenarios**:

1. **Given** valid Quarto templates and authored source pages, **When** the contributor triggers a site build via `doit`, **Then** Quarto statically renders the pages into a self-contained static output directory without requiring an application server.
2. **Given** source pages containing all six constitution content kinds (text, mathematical equations, Python code, Lean mathematics, static plots, and interactive widgets), **When** the site is statically generated from Quarto templates, **Then** all six content kinds appear properly in the generated static pages.
3. **Given** a broken Quarto template or malformed source page, **When** the contributor runs the build, **Then** the build fails with a clear error message identifying the failing source file and does not silently publish incomplete output.

---

### User Story 3 - Fast Incremental Rebuilds with `doit` (Priority: P3)

A contributor edits a single page or a single figure/asset source and runs `doit` so that only the affected outputs and dependent pages are rebuilt rather than regenerating the entire project from zero.

**Why this priority**: Avoiding full rebuilds from zero on elementary edits is the core workflow goal requested by the user, dramatically shortening the authoring feedback loop as the handbook grows.

**Independent Test**: Run an initial full build, record which generated artifacts change and how long a no-op run takes, then modify one source page (and separately one asset source) and verify `doit` rebuilds only the affected targets and skips unchanged tasks.

**Acceptance Scenarios**:

1. **Given** the site has already been built once with `doit`, **When** the contributor runs the build command again with no source files changed, **Then** `doit` detects all targets are up to date and skips every build step without regenerating pages or assets.
2. **Given** the site has already been built once with `doit`, **When** the contributor edits a single Quarto page, **Then** `doit` rebuilds only the outputs affected by that change and does not regenerate unrelated figures or untouched pages from zero.
3. **Given** the site has already been built once with `doit`, **When** the contributor edits a single asset or figure source, **Then** `doit` regenerates only that dependent asset and updates the affected page(s), leaving all other generated assets untouched.
4. **Given** the contributor wants to force a fresh build from scratch (for example, before a release or to clear stale artifacts), **When** the contributor runs the documented clean and rebuild command, **Then** `doit` removes generated artifacts and rebuilds the entire static site cleanly.

---

### User Story 4 - Run Checks on Every Proposed Change (Priority: P4)

A contributor proposes a change to the handbook, and the automated tests and the code style checks run on it before the change is accepted, so that a change which breaks an entry's code or its figures is caught when it is made.

**Why this priority**: The handbook's code and figures are its evidence; a check that runs on every change keeps them correct as the handbook grows, and costs the contributor nothing.

**Independent Test**: Propose a change that makes a test fail, run the checks, and verify the change is reported as failing and is not accepted; repeat with a correct change and verify it passes.

**Acceptance Scenarios**:

1. **Given** a proposed change to pages, code, figure scripts, or build files, **When** its checks run, **Then** the automated tests and the code style checks both run and each reports pass or fail.
2. **Given** a proposed change that makes a test or a style check fail, **When** the checks are evaluated, **Then** the change is reported as failing with the failing check named, and it is neither accepted nor published.

---

### Edge Cases

- **Deleted or renamed source file**: When a previously built source page or asset source is deleted or renamed, a subsequent `doit` build or clean-and-build MUST NOT leave stale orphaned pages or assets in the published static output.
- **Shared template or style change**: When a shared layout template, navigation config, or site-wide styling file is modified, `doit` MUST detect the global dependency and rebuild all affected pages rather than serving outdated layout output.
- **Missing prerequisite generated asset**: If a generated asset referenced by a Quarto page has never been built or was deleted, `doit` MUST generate the asset before rendering the page that depends on it.
- **Clean checkout with no prior build state**: On a fresh clone where no build metadata or generated artifacts exist yet, `doit` MUST perform a complete initial build cleanly without manual setup steps.
- **Corrupted or partially written prior output**: If a prior build was interrupted mid-run, re-running `doit` (or cleaning first) MUST recover cleanly and produce a valid static bundle.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The project MUST use `uv` as its package and environment manager, maintaining a single declarative project manifest and lockfile for all project and build dependencies.
- **FR-002**: All build tasks MUST be executable via `uv` inside the managed project environment without requiring contributors to manually create or activate virtual environments.
- **FR-003**: The site MUST be statically generated from Quarto templates into a self-contained static output directory that requires no application server at visit time (Constitution Principle I: Static by Construction).
- **FR-004**: The Quarto static generation pipeline MUST support pages carrying all six constitution content kinds: formatted text, mathematical equations, Python code listings, Lean mathematics listings, static plots, and client-side interactive widgets (Constitution Principle II: Supported Content Kinds).
- **FR-005**: The project MUST use `doit` as its task runner and incremental build orchestrator, tracking dependencies between source inputs, generated intermediate assets, and final static site outputs.
- **FR-006**: When no source inputs have changed since the previous successful build, running the default `doit` build MUST skip all up-to-date tasks and avoid regenerating unchanged pages or assets.
- **FR-007**: When a single source page or individual asset input is modified, running `doit` MUST rebuild only the affected asset(s) and dependent page(s) rather than rebuilding the entire project from zero.
- **FR-008**: When a shared site-wide input (such as a Quarto project configuration, shared template, or common style definition) is modified, `doit` MUST invalidate and rebuild all outputs that depend on it.
- **FR-009**: `doit` MUST expose clearly named, documented tasks for at least: building the static site incrementally, regenerating dependent assets, running a local preview, cleaning generated outputs, and running a full build.
- **FR-010**: A clean task MUST remove all generated intermediate artifacts and static site outputs so contributors can reliably force a rebuild from zero when needed.
- **FR-011**: The build workflow MUST produce identical static output locally and in automated publication environments using the same `uv` lockfile and `doit` build entry point, without requiring committed secrets or credentials (Constitution Principle III: Open by Default).
- **FR-012**: The rendering step MUST NOT execute any of the code shown on the pages: a code listing MUST be read from a file, and every figure MUST already exist as a file before rendering begins.
- **FR-013**: The files that hold the code shown on pages and the scripts that produce figures MUST be tracked as build inputs, so that a change to one of them rebuilds the figures and pages that depend on it and nothing else.
- **FR-014**: Every proposed change MUST pass the automated tests and the code style checks before it is accepted, and the same checks MUST pass before anything is published.

### Key Entities

- **Project Dependency Manifest & Lockfile**: The `uv`-managed definition of project dependencies and their exact pinned versions shared across local development and automated builds.
- **Quarto Source & Templates**: Authored pages, shared templates, configuration, and static asset inputs stored in the public repository.
- **Build Dependency Graph**: The `doit`-managed mapping of source inputs to generated intermediate assets and final static site outputs that enables incremental rebuilds.
- **Generated Static Output**: The self-contained collection of rendered pages and assets produced by the build pipeline for local testing and GitHub Pages hosting.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A contributor can set up a clean checkout's entire dependency environment with a single `uv` sync command in under 2 minutes on a standard broadband connection.
- **SC-002**: Re-running the build via `doit` immediately after a completed build with no input changes executes 0 rebuild actions and completes in under 2 seconds.
- **SC-003**: After modifying a single page in a multi-page site, running `doit` rebuilds only the affected page(s) and completes in under 25% of the time required for a full clean rebuild from zero.
- **SC-004**: Modifying a single asset input triggers regeneration of 0 unrelated assets during an incremental `doit` build.
- **SC-005**: A clean rebuild via `doit` reproduces 100% of expected static pages and assets from scratch with zero manual intervention and 0 leftover stale files from deleted sources.
- **SC-006**: 100% of local and automated builds execute through the same `uv` + `doit` workflow and produce a self-contained static site satisfying all six constitution content kinds.

## Assumptions

- The user's spelling "Quatro" refers to **Quarto** (the static site generator already selected for MetricCookbook).
- `uv`, `doit`, and Quarto are installed or installable in the contributor's local environment and in automated GitHub publication workflows.
- This specification defines the dependency management (`uv`), static generation (Quarto), and incremental build orchestration (`doit`) workflow that feeds into the local server and GitHub Pages publishing capability defined in `001-static-site-serving`.
- Detailed authoring conventions for individual deep-learning handbook entries, figure styling palettes, and content validation checks are out of scope for this feature and will be specified separately.
