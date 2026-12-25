# Feature Specification: Static Site Serving (Local Server & GitHub Pages)

**Feature Branch**: `001-static-site-serving`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "This is static site that can be served with GitHub Pages, and also with local server (for test)."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build a Self-Contained Static Site Bundle (Priority: P1)

A contributor generates a complete, self-contained static site bundle from the repository's source content so that every page and asset can be hosted without an application server.

**Why this priority**: Without a verified, self-contained static bundle, neither local testing nor public GitHub Pages hosting can function. This also directly enforces the constitution's Static by Construction and Supported Content Kinds principles.

**Independent Test**: Run the site build against representative pages containing text, mathematical equations, Python code, Lean mathematics, static plots, and interactive widgets, then verify that a standalone output directory is produced with all referenced pages and assets included and no internal-only repository files leaked.

**Acceptance Scenarios**:

1. **Given** a clean checkout of the repository with valid source pages, **When** the contributor builds the static site, **Then** a self-contained output bundle is produced containing all rendered pages, equations, code listings, plots, interactive widgets, and static assets with zero build errors.
2. **Given** source pages representing all six constitution content kinds (text, mathematical equations, Python code, Lean mathematics, static plots, and interactive widgets), **When** the static bundle is built, **Then** every content kind is present and renderable in the output without requiring an application server.
3. **Given** a repository containing both published site pages and internal-only files (such as design notes, specifications, or build tooling), **When** the static bundle is built, **Then** only the intended site pages and their required static assets appear in the output bundle.

---

### User Story 2 - Preview and Test the Site on a Local Server (Priority: P2)

A contributor starts a local web server to preview, navigate, and test the site in a browser before publishing changes.

**Why this priority**: Local testing lets authors verify equations, code listings, plots, interactive widgets, and navigation links before merging changes to the public site.

**Independent Test**: Start the local server with a single documented command, open the reported local address in a browser, navigate across pages and interactive widgets, modify a source page to confirm updates appear cleanly, and stop the server.

**Acceptance Scenarios**:

1. **Given** the repository is checked out locally, **When** the contributor starts the local test server, **Then** the server displays the local address where the site is being served and serves the home page and linked pages in a standard web browser.
2. **Given** the local test server is running, **When** the contributor opens a sample page containing equations, Python code, Lean mathematics, static plots, and interactive widgets, **Then** all six content kinds display and behave properly using only client-side assets.
3. **Given** the local test server is running, **When** the contributor edits a source page and refreshes the browser, **Then** the updated content is served without requiring manual cleanup or server reconfiguration.
4. **Given** the local test server is running, **When** the contributor requests a non-existent path, **Then** the server displays a clear "page not found" view with a link back to the home page.

---

### User Story 3 - Publish and Access the Site Publicly on GitHub Pages (Priority: P3)

Readers anywhere on the public internet can browse the MetricCookbook handbook hosted on GitHub Pages without authentication, and approved updates on the main branch publish automatically once verified.

**Why this priority**: Public GitHub Pages hosting makes the handbook openly accessible to all readers under the MIT License while keeping hosting simple and zero-server.

**Independent Test**: Trigger a publish from the main branch, wait for the automated publish flow to finish, then open the public GitHub Pages URL in an unauthenticated browser window and verify navigation, subpath asset loading, and all six content kinds.

**Acceptance Scenarios**:

1. **Given** a verified build on the main branch, **When** the publication workflow completes, **Then** the latest version of the site is publicly accessible at the GitHub Pages address without requiring login or authentication.
2. **Given** the site is hosted on GitHub Pages under a repository subpath (such as `/<repository>/`), **When** a reader navigates between pages and views equations, plots, and interactive widgets, **Then** all internal links and bundled assets load without broken paths or missing-resource errors.
3. **Given** a commit on the main branch introduces a broken page or build failure, **When** the publication check runs, **Then** the publish step stops with a clear failure report and the previously published live site remains intact.
4. **Given** a reader visits the published GitHub Pages site in a desktop or mobile browser, **When** they view any published page, **Then** the page renders legibly, displays the MIT License notice, and provides a "page not found" fallback for unknown URLs.

---

### Edge Cases

- **Subpath vs. root hosting**: All internal page links, navigation menus, images, plots, equations, and interactive widgets MUST work consistently both at the local server root (`/`) and under a GitHub Pages repository subpath (`/<repository>/`).
- **Build failure on malformed content**: If a source page has broken syntax, missing referenced assets, or invalid metadata, the build MUST fail with an actionable error message and MUST NOT publish partial or corrupted output.
- **Unknown URLs**: Requesting a missing path on either the local server or GitHub Pages MUST return a readable "page not found" page rather than a raw server error or blank screen.
- **Port conflict on local server**: If the default local port is already occupied, the local test server MUST report the conflict clearly or bind to an announced available local port.
- **Offline or restricted third-party access**: Bundled site assets required to display equations, styling, static plots, and interactive widgets MUST be packaged with the static site so pages do not break when external asset hosts are unavailable.
- **Internal repository files**: Working notes, specifications, agent workflows, and raw scripts living alongside site sources MUST NOT be exposed as browsable pages in the published static bundle.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The site MUST be built into a self-contained static bundle of pages and static assets that requires no application server at visit time (Constitution Principle I: Static by Construction).
- **FR-002**: The site build and serving pipeline MUST support pages carrying all six constitution content kinds: formatted text, rendered mathematical equations, Python code listings, Lean mathematics listings, static plots, and client-side interactive widgets (Constitution Principle II: Supported Content Kinds).
- **FR-003**: The published site and its source repository MUST be publicly readable without authentication and display the repository's MIT License notice (Constitution Principle III: Open by Default).
- **FR-004**: Building, locally testing, and reading the site MUST NOT require committed secrets or private credentials (Constitution Principle III: Open by Default).
- **FR-005**: Contributors MUST be able to generate the complete static site output bundle locally via a single documented command without starting a web server.
- **FR-006**: Contributors MUST be able to start a local test server via a single documented command that announces its local address and serves the site for browser testing.
- **FR-007**: The local test server MUST reflect edits made to source pages and assets during an active testing session so authors can review changes rapidly.
- **FR-008**: The static site bundle MUST be directly servable by GitHub Pages with no server-side execution or runtime backend.
- **FR-009**: Merging changes to the repository's main branch MUST automatically build and publish the static site bundle to GitHub Pages only if the build succeeds without errors.
- **FR-010**: All internal links, navigation elements, static assets, plots, equations, and interactive widgets MUST resolve accurately both when served at a root path (local server) and when served under a repository subpath (GitHub Pages).
- **FR-011**: The built static site bundle MUST exclude internal-only repository files (such as planning notes, specifications, and build scripts) from the published pages.
- **FR-012**: Both the local test server and the GitHub Pages deployment MUST serve a user-friendly "page not found" page for non-existent URLs.
- **FR-013**: Every published page MUST be readable on both desktop and mobile viewports in standard modern web browsers without requiring login or browser extensions.

### Key Entities

- **Source Content**: Authored handbook pages and their referenced assets (equations, Python and Lean code listings, static plots, interactive widgets, and images) stored in the public repository.
- **Static Site Bundle**: The self-contained directory of generated pages and bundled client-side assets produced from source content, ready to be served by any static file host.
- **Local Test Session**: A temporary local web server instance serving the site on a loopback address so contributors can inspect and test pages before publishing.
- **Published Site**: The publicly accessible GitHub Pages deployment serving the latest verified Static Site Bundle from the main branch.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A contributor can build the static site bundle from a clean checkout and open it on the local test server in under 2 minutes.
- **SC-002**: 100% of internal links, mathematical equations, Python code listings, Lean mathematics listings, static plots, and interactive widgets on verified sample pages load and render with zero broken links or missing assets on both the local test server and GitHub Pages.
- **SC-003**: An unauthenticated reader on the public internet can load any published page on GitHub Pages in under 3 seconds on a standard broadband connection.
- **SC-004**: 100% of published pages remain readable (text, equations, code listings, and static plots visible) with no application server running and no user authentication.
- **SC-005**: Verified updates pushed to the main branch become publicly live on GitHub Pages automatically within 10 minutes, while failing builds result in 0 broken publications and leave the prior live version undisturbed.
- **SC-006**: 0 internal-only repository files (specifications, working notes, or tooling files) are exposed in the published static site bundle.

## Assumptions

- The project repository is hosted publicly on GitHub with GitHub Pages enabled to serve static content without authentication.
- Readers use modern desktop or mobile web browsers with standard client-side support enabled for interactive widgets; all other content kinds remain readable as static content.
- The default public address on GitHub Pages uses the standard repository subpath URL; adding a custom domain later is out of scope for this initial feature but is not precluded.
- Site search, web analytics, user accounts, and server-side comments are out of scope for this feature.
- Authoring the complete catalog of deep-learning handbook entries is out of scope for this feature; representative sample pages covering all six constitution content kinds are sufficient to validate the build, local server, and GitHub Pages publishing flow.
