---
name: "mc-math-lean"
description: "Writes the mathematics of a term on its page and its Lean definitions and proofs"
---

# mc-math-lean

Write the mathematics of one term on its page, and the Lean definitions and
proofs in its Lean file. Both come from one definition, written first.

## What you are given

- `path`: `{part}/{section}/{term}` of a page made by `mc-skeleton`.
- Optional: what to write or to revise.

## Rules

1. Work only between `<!-- mc:start math -->` and `<!-- mc:end math -->`, and
   only in `lean/{path}.lean`. Every other part of the page stays as it is.
2. Stop with a message when the page does not exist, has no math markers, or
   is a Short Page asked for Lean. A Short Page has no Lean file.
3. Read `notation.md` at the root before writing. Use its symbols. A new
   symbol is added to `notation.md` and to the `symbols` list of the page
   header; nothing else in the header changes.
4. If the header or the topic is missing, ask for it. Do not invent a notation.
5. Do not read or change `docs/.ideas/`.
6. Code on the page is never run by the build, and you do not run Lean here.

## Mathematics block

Write, in this order, inside the markers:

1. One sentence that says what the term is.
2. The definition as one numbered equation:

   ```
   $$
   \operatorname{name}(\ldots) = \ldots
   $$ {#eq-{term}-definition}
   ```

3. What each symbol means, referring to the symbol table.
4. The properties that matter for a reader of the handbook, each with a short
   derivation: range, minimum, behaviour at the ends, gradient.
5. Links to the other pages of the handbook that the text relies on.

When the block is written again, replace it whole.

## Lean file

Write `lean/{path}.lean`:

1. The `import` lines the definitions need.
2. For each statement of the mathematics block, a definition or a theorem with
   a doc comment that names the equation of the page.
3. A proof for each theorem.

A statement that you cannot express or prove is written as a theorem with
`sorry` and a comment `-- not formalized: <what is missing>`. Never write
`native_decide` or an axiom to make a proof pass. The report lists every
`sorry`.

## Report

Say which equations were written, which symbols were added, and each `sorry`.
