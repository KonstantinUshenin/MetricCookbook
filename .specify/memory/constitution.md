# MetricCookbook Constitution

## Core Principles

### I. Static by Construction

The site is a static site of educational material. Everything a reader sees MUST be part of the
published static output. No page, equation, plot, or widget MAY depend on an application server at
visit time.

Rationale: all content must be available on the client side without a server.

### II. Supported Content Kinds

A page MUST be able to carry each of six kinds of content: text, mathematical equations, Python
code, mathematics written in Lean, plots, and interactive widgets. A content pipeline that cannot
carry all six does not satisfy this constitution.

Rationale: the material is educational, and these are the forms it takes.

### III. Open by Default

The code and the content of the site MUST be publicly available. The repository and the published
site MUST be readable without authentication. Both are published under the repository's open
license, the MIT License. Secrets MUST NOT be committed.

Rationale: the user has fixed that code and content are public.

### IV. Specification as Single Source of Truth

Spec Kit specifications (under `specs/`, governed by this constitution) MUST be treated as the
single source of truth for building, planning, and verifying the project. Materials in
`docs/.ideas/` are non-binding drafts whose ideas MAY change and MUST NOT override `specs/`. Agent
memory MAY be used only when it does not collide with Spec Kit specifications or this constitution;
whenever a conflict arises, the Spec Kit specification MUST prevail.

Rationale: draft notes evolve and memory accumulates across sessions, so anchoring build work to
Spec Kit specifications prevents superseded drafts or stale notes from driving implementation.

### V. User-Owned Draft Ideas

Changes to the project, codebase, or Spec Kit specifications (`specs/`) MUST NOT affect
`docs/.ideas/`. All work inside `docs/.ideas/` is performed independently by the user; agents
MUST NOT edit, delete, rename, or automatically sync files in `docs/.ideas/` when updating
specifications or project artifacts.

Rationale: `docs/.ideas/` is the user's personal workspace for early drafts and must stay isolated
from automated updates or downstream specification changes.

## Source Precedence

When project artifacts disagree, agents and contributors MUST resolve conflicts in this strict
order of precedence (highest first):

1. **Project Constitution (`.specify/memory/constitution.md`)**: Non-negotiable principles and
   governance rules.
2. **Spec Kit Specifications (`specs/`)**: Single source of truth for feature requirements,
   implementation plans, task lists, and build decisions.
3. **Agent Memory**: Supporting cross-session context; usable only when it does not collide with
   the constitution or `specs/`.
4. **Draft Ideas (`docs/.ideas/`)**: User-managed draft notes and brainstorming material; never
   authoritative over `specs/` and never modified by project or specification changes.

## Governance

This constitution supersedes conflicting drafts, memory entries, and informal practices.

- **Amendment Procedure**: Changes MUST be recorded in this file with a Sync Impact Report,
  approved by the project owner, and reflected in any affected specifications or conflicting memory
  entries. Amendments and specification updates MUST NOT modify `docs/.ideas/`.
- **Versioning Policy**: Semantic versioning (`MAJOR.MINOR.PATCH`) applies: MAJOR for backward-
  incompatible removals or redefinitions of principles; MINOR for new principles, new sections, or
  materially expanded guidance; PATCH for clarifications, wording, or non-semantic refinements.
- **Compliance Review**: Every specification, plan, and task review MUST verify adherence to all
  Core Principles and the Source Precedence hierarchy before implementation proceeds.

**Version**: 1.2.0 | **Ratified**: 2026-12-25 | **Last Amended**: 2026-12-25
