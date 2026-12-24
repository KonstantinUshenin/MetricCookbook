# Page template, session 00 — MetricCookbook

- **Date:** 2026-12-24
- **Purpose:** the default `.qmd` template for one page of the handbook
- **Status:** written by the agent from the decisions in `technical_s00.md`. The ten section names come from the grill session (`grill_me_s00.md`, Q7), which was a first pass, so they still need your confirmation.

## Where the files of one page live

| What | Path |
|---|---|
| The page | `pages/{section}/{entry}.qmd` |
| The code shown on the page | `code_samples/{section}/{entry}_torch.py` and `{entry}_jax.py` |
| Generated figures | `figures/{section}/{entry}_{name}.svg` |
| The figure scripts | `plots/{section}/{entry}_{name}.py` |
| The bibliography | `literature/references.bib`, set once in `_quarto.yml` |
| Section-wide settings | `pages/{section}/_metadata.yml`: which sidebar the section uses, and `draft: true` while the section is unreleased |

## Main page template

Everything in `<!-- -->` is an instruction. Delete the instructions once the page is written; until then they stay in the HTML source of the page, where readers do not see them.

````qmd
---
# --- Quarto fields ---
title: "Binary Cross Entropy"
order: 1                      # position in the section's reading path
draft: true                   # remove when the page is released
# --- Handbook fields ---
entry: bce                    # unique id, used in file names, labels and links
abbr: "BCE"                   # short name; omit the line when the entry has none
kind: loss                    # loss | metric | both
counterpart:                  # the entries in the other half of the book
  - accuracy
  - brier-score
sources:                      # citation keys from literature/references.bib
  - key-of-the-origin-paper
tested:                       # library versions the code was tested against
  torch: "..."
  jax: "..."
---

## In one sentence

<!-- One sentence on what the entry optimises or measures, then the formula. -->

$$
\mathcal{L}(p, y) = - \bigl[\, y \log p + (1 - y) \log (1 - p) \,\bigr]
$$ {#eq-bce-1}

## Intuition

<!-- What the formula is trying to achieve, in words, before any algebra. -->

## Definition

<!-- The formula with every symbol declared, and its range or unit stated. -->

| Symbol | Meaning | Range |
|--------|---------|-------|
| $p$    |         |       |
| $y$    |         |       |

## Where it comes from

<!-- The derivation, starting from a principle the reader already knows. Cite the origin paper. -->

## Behaviour

<!-- For a loss: gradients, scale, saturation, failure modes. For a metric: range, interpretation, sensitivities, blind spots. -->

![One sentence that can be understood without the text around it.](../../figures/classification/bce_gradient.svg){#fig-bce-gradient}

As @fig-bce-gradient shows, ...

## When to use it, when not

<!-- When to use it, when not, and what to use instead. -->

## Implementation

::: {.panel-tabset group="framework"}

### PyTorch

```{.python filename="code_samples/classification/bce_torch.py"}
{{< include ../../code_samples/classification/bce_torch.py >}}
```

### JAX

```{.python filename="code_samples/classification/bce_jax.py"}
{{< include ../../code_samples/classification/bce_jax.py >}}
```

:::

**Library call.** <!-- The standard library call. -->

**Where the library differs.** <!-- Each place where the library default differs from the formula above. -->

## Counterpart

<!-- The link into the other half: the metric this loss stands in for, or the losses that target this metric. -->

- [Accuracy](accuracy.qmd)
- [Brier score](brier-score.qmd)

## Variants

<!-- What the entry was modified into, and why. One line each, with a citation. -->

## References

<!-- The origin paper and the two or three that matter, one line each on why it matters. -->

::: {#refs}
:::

## Going deeper

<!-- Optional. Anything long that a first reading does not need: an extended derivation, a worked example. Leave the whole section out when there is nothing to put here. -->
````

## Short page template

Used when an entry is also needed in another section. A short page does not have the ten sections: it has an explanation and a reference to the main page.

````qmd
---
title: "Binary Cross Entropy in Segmentation"
order: 12
draft: true
entry: bce                      # the entry this short page points to
main-page: classification/bce   # the page that holds the full entry
---

## In this section

<!-- How the entry is used here, and what to watch for. A few sentences at most. -->

## The full entry

The complete entry is in [Binary Cross Entropy](../classification/bce.qmd).
````

## What the template fixes

- **The ten `##` headings**, with this exact text and in this order. The only headings allowed besides them are the tab names (`### PyTorch`, `### JAX`).
- **The optional last section** may be left out. Every other section is always present.
- **No code runs at render.** Code reaches the page only through `{{< include ... >}}` inside a fenced code block, so the page shows the tested file itself.
- **Tabs share `group="framework"`**, so one click switches every tabset on the page.
- **Labels** are `eq-{entry}-{n}` for equations and `fig-{entry}-{name}` for figures.
- **Figures** are SVG files made by the scripts in `plots/{section}/`.
- **Drafts** stay out of the site: `draft: true` on a page, or in the `_metadata.yml` of a whole section.
- **References**: the formatted list is generated inside the `::: {#refs}` block, so there is one References heading, not two.

## Not yet chosen

- The text of the ten section names.
- The name of the optional last section; "Going deeper" is the agent's proposal.
- The names of the header fields.
- The two headings of the short page; the agent's proposal.
- Whether the tab names (`PyTorch`, `JAX`) should appear in the page table of contents. With `toc-depth: 3` they do.
- The template of a section's landing page (`pages/{section}/index.qmd`), which is not written yet.
