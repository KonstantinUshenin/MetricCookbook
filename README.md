# MetricCookbook

A handbook of deep-learning losses and metrics. Every term has one page with its definition, the maths, code in PyTorch and JAX, plots, and formal proofs in Lean.

## What to run

**1. Set up once.** Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Quarto](https://quarto.org/docs/get-started/) by hand, then run:

```bash
uv sync
```

The first run downloads the Python packages and is slow. Later runs take seconds.

**2. Build the site** with:

```bash
uv run doit site
```

The site is written to `_site/`. The first build makes the figures, so it is slower than later ones.

**3. Open the site locally** with the command under [Open the site locally](#open-the-site-locally). It is served at http://127.0.0.1:4321.

**4. Write a page** with the `mc-` skills, as described under [Write a page](#write-a-page).

The commands are the same on every operating system.

### Other commands

Run the tests, build the figures and build the site:

```bash
uv run doit all
```

This takes the longest of all commands. The first run is the slowest, because it makes the figures.

Remove everything that was generated:

```bash
uv run doit clean
```

## Open the site locally

```bash
# serve: http://127.0.0.1:4321
uv run doit preview
```

- **Address**: http://127.0.0.1:4321. When that port is taken, another one is chosen and printed.
- **Changes**: a page is rendered again as soon as its file changes. Reload the browser to see it.
- **Stop**: press `Ctrl+C`.

The first start renders the site before it is served, so it takes a moment.

## Write a page

All content is written by the agent, one `mc-` skill per step:

1. Create the page with the skill that scaffolds it. It makes the page and the files that go with it.
2. Write the blocks of the page one by one, one skill per block.

| Skill | What it does | How to ask |
|---|---|---|
| `mc-skeleton` | Creates the skeleton of a page at {part}/{section}/{term} from a topic, with the files that go with it | `/mc-skeleton losses/regression/mean-squared-error: the squared error between a prediction and its target, averaged` |
| `mc-math-lean` | Writes the mathematics of a term on its page and its Lean definitions and proofs | `/mc-math-lean losses/regression/mean-squared-error` |
| `mc-code` | Writes the PyTorch and JAX code examples of a term, with their test, and shows them on the page | `/mc-code losses/regression/mean-squared-error` |
| `mc-figures` | Makes the figures and interactive widgets of a term with scripts and shows them on the page | `/mc-figures losses/regression/mean-squared-error` |
