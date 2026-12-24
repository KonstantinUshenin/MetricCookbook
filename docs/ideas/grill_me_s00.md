# Grill-me, session 00 — MetricCookbook

- **Date:** 2026-12-24
- **Skill:** grill-me → grilling, run one question per turn
- **Mode:** questions only; the project itself was not investigated
- **Opening request (verbatim):**

  > WORK WITH ME IN ASK MODE. DO NOT INVESTIGATE PROJECT. ASK ME QUESTIONS ONE BY ONE
  >
  > `$grill-me` I want to create online handbook about all major loss and metrics in the deep learning. Starting from binary cross etropy and MSE to complex ideas like DDPO, GRPO, DDPM, etc.

- **Status of this document:** a first pass, not a specification. The answers were given to move the interview along; the project will be specified again later, so nothing here is binding.

**How to read the transcript.** Agent text is verbatim. `➡️` marks the recommendation the agent gave before the user answered. "Result" is the option the user chose.

## Answers at a glance

| # | Question | Result | Recommended | Status |
|---|---|---|---|---|
| Q1 | Primary reader | B — Learners, taught like a textbook | A | answered |
| Q2 | What is one entry? | B — Objective-first | B | answered |
| Q3 | What are "metrics"? | B — Full parity with objectives | C | answered |
| Q4 | Entry level and foundations | A — Grad level assumed, no Foundations part | B | answered |
| Q5 | Code | B — Minimal reference implementation | B | answered |
| Q6 | Figures | B — Static everywhere, curated interactives | B | answered |
| Q7 | Page skeleton | Yes — fixed ten sections, long extras trailing | Yes | answered |
| Q8 | Organisation | A — By task | B | answered |
| Q9 | Shared entries | C — Full duplication under every task | A | answered |
| Q10 | Producing the copies | — | B | **skipped** by the user |
| Q11 | Task list | A — Core eight | B | answered |
| Q12 | Depth bar | A — The standard set | A | answered |
| Q13 | Reading order | B — Per task, plus an order over the tasks | B | answered |
| Q14 | Order within a task path | C — Metrics first, then objectives | A | answered |
| Q15 | Task landing page | A — The minimum | B | answered |
| Q16 | Going live | B — Task by task | B | answered |
| Q17 | Authoring | B — Agent drafts, user reviews | B | answered |
| Q18 | Verification gate | C — Executed code plus independent re-derivation | C | answered |
| Q19 | Reference language and libraries | C — PyTorch and JAX side by side | A | answered |
| Q20 | Standard set with JAX in | A — One fixed list | A | answered |
| Q21 | Entries with no task | — | A | **postponed** by the user |
| Q22 | Making the figures | A — Plots from scripts, diagrams by hand | A | answered |
| Q23 | Site features | A — Bare | B | answered |
| Q24 | Running the interactives | — | A | **postponed** by the user |
| Q25 | First writing | — | C | **postponed** by the user |

## Open questions

**Skipped**

- **Q10 — Producing the copies.** Every task gets the complete page (Q9). It is not settled whether the copies are written by hand, assembled from one source with per-task overrides, or identical.

**Postponed, to be decided later**

- **Q21 — Entries with no task.** Where cross-task objectives that belong to no single task go (distillation losses, L2 / weight decay, gradient penalties used as regularisers): filed under the nearest task and duplicated, a ninth "General" section, or out of scope.
- **Q24 — Running the interactives.** What computes an interactive's curve: plain JavaScript fed by the repository's Python, Python in the browser, or a server.
- **Q25 — First writing.** What is produced first: Classification as a full task, the task the user most wants to read, or a short pilot of three or four entries.

**Planned but never asked**

- Tech stack: static site generator, math rendering, and how the PyTorch / JAX code pair is displayed on a page.
- Hosting and domain.
- Whether the site is English-only.
- Public name and title (the repository is called MetricCookbook; the book is about losses and metrics).
- Licence, and whether outside contributions are accepted.
- Whether a task path is flat or grouped by sub-task (for example VAE / GAN / diffusion under Image generation).
- The rule for when a task counts as "using" an entry, which decides where it is duplicated.
- Per-page trust metadata: tested library versions, date of re-derivation, the paper it was checked against.

**Housekeeping.** During the session the agent kept the settled decisions in its memory. They were deleted at the user's request at the end of the session; this file is the only record.

## Transcript

### Q1 — Primary reader

**Agent**

> Starting from the root of the design tree and working one question per turn. Everything downstream (scope, depth, code, site structure) hangs off this first one.
>
> ❓ **Q1** - **Primary reader**: Who is the handbook written for, first and foremost?
>
> - **A) Practitioners** — ML engineers and researchers who already train models. They arrive with a task or a training problem ("which loss for imbalanced segmentation?", "why is my GRPO loss flat?") and want a fast, precise answer: formula, gradient behaviour, when to use it, known pitfalls.
> - **B) Learners** — students and engineers new to the field. They read it more like a textbook: step-by-step derivations, prerequisites, a suggested reading order.
> - **C) Both equally** — a dual-layer page: a quick-reference block on top, a tutorial-style deep dive below.
>
> This choice decides derivations vs. lookups, whether code is central, and whether navigation is organised by task (A) or by learning path (B).
>
> ➡️ **A**, with a light touch of C: write for the practitioner as the primary reader, and keep each entry self-contained enough (intuition plus a short derivation, not just the formula) that a motivated learner can still follow. Serving both equally tends to make every page twice as long and serve neither well.

**User**

> B

**Result:** B — learners, taught like a textbook.

---

### Q2 — What is one entry?

**Agent**

> B it is — a textbook, not a lookup table. That means full derivations from stated prerequisites, an explicit prerequisite chain, and a recommended reading order, so the site is a curriculum rather than an index.
>
> Next branch out from the root: what one page actually contains.
>
> ❓ **Q2** - **What is one entry?**: Your examples straddle a line. BCE and MSE are plain scalar functions you differentiate. GRPO and DDPO are fine-tuning *algorithms*, and DDPM is a generative *model* — each contains an objective, but none of them simply *is* one. So what earns a page?
>
> - **A) Strict losses only** — one page per scalar function that is directly minimised by gradient descent (BCE, MSE, hinge, CTC, …). GRPO, DDPO and DDPM are out.
> - **B) Objective-first** — every page is still organised around one scalar objective, including ones that only make sense inside a larger algorithm (DDPM's noise-prediction loss, GRPO's group-relative clipped objective, DDPO's expected-reward policy-gradient objective). The page teaches the minimum of the surrounding algorithm needed to understand that objective, and no more.
> - **C) Whole training methods** — pages may be entire algorithms or models (PPO, DPO, DDPM, classifier-free guidance), with the loss as one section among several.
>
> Litmus test for B: something earns a page if you can write down the scalar that gets differentiated. If it has no scalar of its own, it is context inside someone else's page.
>
> ➡️ **B**. A contradicts the examples you gave. C would turn this into a general deep-learning textbook: unbounded, and already covered well elsewhere. B gives the book one clear identity — *everything is explained through what is being optimised and why* — which also ages well, because algorithms change faster than their objectives do.

**User**

> B

**Result:** B — objective-first.

---

### Q3 — What are "metrics" in this book?

**Agent**

> B — so the book's spine is "the scalar that gets differentiated", and algorithms are only ever explained as far as needed to understand their objective.
>
> That makes the other half of your title the next thing to settle, because evaluation metrics break the litmus test: nothing is differentiated against accuracy or FID.
>
> ❓ **Q3** - **What are "metrics" in this book?**: "Loss and metrics" can mean two very different things. Which do you intend?
>
> - **A) Objectives only** — "metrics" in the title is loose wording. The book covers training objectives, and where one doubles as a reported number (cross-entropy → perplexity, BCE → log-loss), the page gets a short section on that second role. No standalone metric pages.
> - **B) Full parity** — evaluation metrics are first-class pages with the same template and depth as objectives (accuracy, F1, IoU, mAP, BLEU/ROUGE, FID, WER, …). The book is two parallel halves: *what we optimise* and *how we measure*.
> - **C) Metrics in service of objectives** — every objective page gets a section on **what you optimise vs. what you actually care about** (cross-entropy vs. accuracy, dice loss vs. IoU, adversarial loss vs. FID). A metric only gets its own page when no objective page can host it (FID, mAP, BLEU-style scores).
>
> ➡️ **C**. It honours the title without giving up the objective-first identity, and for learners the gap between surrogate and true measure is one of the most valuable lessons in the field — it's the root of most "my loss goes down but the model is bad" confusion. B would roughly double the book with content that has no derivation to teach.

**User**

> B

**Result:** B — full parity: metrics are first-class pages with the same template and depth as objectives.

---

### Q4 — Entry level and foundations

**Agent**

> B — two halves of equal standing. So the page template has to work for both a differentiated scalar and a non-differentiated measure, and metric pages carry real derivations of their own (the Fréchet distance behind FID, the edit-distance DP behind WER, AP integration).
>
> With learners as the audience and a reading order to design, the next thing to settle is where the book starts.
>
> ❓ **Q4** - **Entry level and foundations**: What does a reader know when they open page one?
>
> - **A) Grad level assumed** — comfortable with probability, calculus, linear algebra and basic ML. The book opens directly on losses; shared machinery (maximum likelihood, KL divergence, expectation, gradient estimators) is referenced, not taught.
> - **B) Undergrad STEM + Python, with a Foundations part** — assumes calculus, linear algebra, basic probability and Python. The book opens with a Part 0 that builds the handful of ideas that most later objectives are special cases of: maximum likelihood, cross-entropy and KL, expectation and variance, reparameterisation vs. score-function gradient estimators, ELBO, reward maximisation. Every later page names the foundations it uses and links back to them.
> - **C) From zero** — also teaches the calculus and probability themselves.
>
> ➡️ **B**. It is what makes objective-first work for learners: most later entries become "a known idea, applied under a new constraint", which is far easier to absorb, and it gives you a natural family tree for navigation. C doubles the book with material every university already teaches; A leaves gaps that force each page to re-explain its own fundamentals.

**User**

> A

**Result:** A — grad level assumed, no Foundations part.

---

### Q5 — Code

**Agent**

> A — grad level assumed, no Foundations part; shared machinery is referenced, not taught. A reading order can still exist, though: cross-entropy, KL divergence and REINFORCE all pass the Q2 litmus test, so they can sit at the root of the order as ordinary entries rather than as a taught prerequisite course.
>
> Next: the most consequential ingredient of a page.
>
> ❓ **Q5** - **Code**: Does each entry ship code, and how much?
>
> - **A) None** — math and prose only, with links to reference implementations elsewhere.
> - **B) A minimal reference implementation** — a short, self-contained function per entry that mirrors the formula line by line, plus a pointer to the standard library call (`torch.nn.functional…`, `torchmetrics`, …) and a note on where the library default quietly differs from the textbook form (logits vs. probabilities, `eps` clamping, reduction, class weights, `ignore_index`).
> - **C) A full worked training example** — a small end-to-end script per entry (tiny dataset, training loop, loss curves).
>
> ➡️ **B**. For someone learning an objective, the gap between the formula on the page and the library call is where most of the confusion lives, and a line-by-line implementation closes it. C multiplies the writing and maintenance cost by an order of magnitude and shifts attention from the objective to plumbing, which cuts against objective-first. I'd reserve C for a handful of showcase entries, if you want it at all.

**User**

> B

**Result:** B — a minimal reference implementation per entry.

---

### Q6 — Figures

**Agent**

> B — every entry carries a line-by-line reference implementation next to the formula, the standard library call, and the places where the two quietly disagree.
>
> Next ingredient: figures.
>
> ❓ **Q6** - **Figures**: Static, or interactive?
>
> - **A) Static only** — a few hand-designed diagrams and plots per page (loss curves, gradient magnitudes, the geometry of the objective). Nothing moves.
> - **B) Static everywhere, interactive where it earns its place** — every page gets static figures; on top of that, a curated set of interactive *explorables* (sliders and inputs feeding a live plot) only where manipulation genuinely teaches something: BCE vs. MSE gradients near 0 and 1, class weights reshaping a loss surface, β in β-VAE, DDPM noise schedules, advantage normalisation inside a GRPO group.
> - **C) Interactive on every page.**
>
> ➡️ **B**. A handful of good explorables are worth more to a learner than dozens of token ones, and many entries (CTC, SSIM, spectral normalisation penalties) have no natural interactive. Static figures also keep the book printable, searchable and fast. C is a front-end project as large as the book itself.

**User**

> B

**Result:** B — static figures everywhere, a curated set of interactives.

---

### Q7 — Page skeleton

**Agent**

> B — static figures everywhere, explorables only where manipulation actually teaches something.
>
> The ingredients of a page are now settled (derivation, reference implementation, figures). Next: how they are arranged.
>
> ❓ **Q7** - **Page skeleton**: Is this the fixed structure for every entry, in the same order on every page?
>
> 1. **In one sentence** — what it optimises (or measures), plus the formula, up front.
> 2. **Intuition** — what the formula is trying to achieve, before any algebra.
> 3. **Definition** — the formula with every symbol declared, and range or units stated.
> 4. **Where it comes from** — the derivation from a principle the reader already knows (MLE → BCE, ELBO → DDPM, policy gradient → GRPO).
> 5. **Behaviour** — for objectives: gradients, scale, saturation, failure modes; for metrics: range, interpretation, sensitivities, blind spots.
> 6. **When to use it, when not** — and what to use instead.
> 7. **Implementation** — reference code, library call, where the two disagree.
> 8. **Counterpart** — the cross-link into the other half: the metric this objective is a surrogate for, or the objectives that target this metric.
> 9. **Variants** — the family tree: what it was modified into and why (BCE → focal loss, label-smoothed BCE).
> 10. **References** — the origin paper and the two or three that matter.
>
> The alternative is free-form pages with only formula and code mandatory.
>
> ➡️ **Yes — fixed, with one exception**: anything long that a first reading doesn't need (a full derivation of a variant, an extended analysis, a worked example) goes into an optional section at the end instead of bloating the fixed parts. A fixed order is what makes it a handbook: readers learn the shape once, then can jump straight to "when not" or "where it comes from" on any page without hunting.

**User**

> Yes

**Result:** Yes — the fixed ten-section skeleton, with long extras in an optional section at the end.

---

### Q8 — Organisation

**Agent**

> Fixed skeleton, with long extras trailing at the end. I've checkpointed the seven settled decisions so they survive if this session is interrupted.
>
> Next: how entries are arranged — the table of contents.
>
> ❓ **Q8** - **Organisation**: What is the primary tree the reader browses?
>
> - **A) By task** — segmentation, RLHF, diffusion, retrieval… with objectives and metrics listed together under each. Natural to look up, but BCE, MSE and KL belong under a dozen tasks each, so they either get duplicated or split into fragments.
> - **B) By family** — each half gets a tree that follows the logic of its own section 4. Objectives are grouped by the principle they derive from (likelihood, margin, distance, adversarial, variational bound, reward maximisation). Metrics are grouped by what they measure (classification quality, overlap, distribution distance, sequence edit distance, perceptual similarity). Every entry has exactly one home. Tasks are handled by short **hub pages** ("Losses and metrics for segmentation") that only link out. The reading order follows the family tree.
> - **C) One linear curriculum** — a single numbered sequence through the whole book, like textbook chapters.
>
> ➡️ **B**. It is the same tree as your "where it comes from" and "variants" sections, so navigation, reading order and page content reinforce each other, and a learner meets each principle once instead of re-deriving it under every task. A breaks the one-home rule. C is brittle the moment an entry is inserted and forces readers through unrelated areas in sequence.

**User**

> A

**Result:** A — by task.

---

### Q9 — Shared entries

**Agent**

> A — by task. Objectives and metrics sit together under segmentation, RLHF, diffusion and so on, which makes each task a self-contained place to start.
>
> That brings the problem the option came with: cross-entropy, BCE, MSE and KL are used by half the tasks in the book. Where do those live?
>
> ❓ **Q9** - **Shared entries**: How is an entry that many tasks use handled?
>
> - **A) One full page, plus usage cards elsewhere** — each entry has exactly one full page, filed under the task where it is canonical (with a top-level **General** group for the truly universal ones: cross-entropy, BCE, MSE, KL, hinge). Every other task that uses it shows a short **usage card**: a few lines on how it is configured and what to watch for in that task (`pos_weight` in segmentation, per-channel reduction in colour images), linking to the full page.
> - **B) Core page plus per-task pages** — the full page as in A, but each other task also gets its own separate short page (own URL) with the task-specific configuration, pitfalls and figures.
> - **C) Full duplication** — the complete page repeated under every task that uses it, adapted each time.
>
> ➡️ **A**. One URL per entry means one place to fix an error and one search hit instead of five near-identical ones. The usage card still gives the reader the task-specific angle, which is the only part that really differs between tasks. B fragments each entry across URLs, and C is a maintenance trap where the copies drift apart.

**User**

> C

**Result:** C — the complete page repeated under every task that uses it, adapted each time.

---

### Q10 — Producing the copies

**Agent**

> C — every task gets the complete page, adapted to that task, so each task reads as fully self-contained.
>
> That moves the real question to how the copies are produced, because a page repeated by hand starts to drift within a few edits.
>
> ❓ **Q10** - **Producing the copies**: One page under many tasks — written how?
>
> - **A) By hand** — each task's copy is an independent page file, written and edited separately. Total freedom per task; nothing keeps the copies in agreement.
> - **B) From one source with per-task overrides** — each entry has one base source holding what the tasks share (formula, derivation, reference code). A task's copy declares only what it changes or adds: a different example, a task-specific "when not", its own figures and pitfalls. The build assembles a complete page per task. The reader sees your Q9 choice; you edit one base.
> - **C) From one source with no overrides** — identical pages under each task, differing only in the surrounding navigation.
>
> ➡️ **B**. It gives the reader exactly what you chose in Q9 — a full page that speaks to their task, with nothing held elsewhere — while a correction to the derivation or the code lands in every copy at once. A is the version where the segmentation copy still says `eps = 1e-8` a year after the others were fixed.

**User**

> I want to miss this decision. Ask about other

**Result:** skipped — the question stays open.

---

### Q11 — Task list

**Agent**

> Deferred — how the copies are produced stays open.
>
> Since the site is organised by task, the task list is now the backbone: navigation, hub pages and reading order all hang off it.
>
> ❓ **Q11** - **Task list**: Which tasks are top-level sections?
>
> - **A) Core eight** — Classification, Regression, Segmentation & detection, Image generation (VAE, GAN, diffusion), Language modelling, Alignment (RLHF, DPO, GRPO), Representation learning, Speech.
> - **B) Core eight plus the long tail** — add Retrieval & ranking, RL for control, Multimodal & text-to-image, Time series & anomaly detection, Graph learning, 3D & point clouds.
> - **C) Open-ended** — no fixed list; any task with at least one notable loss or metric gets a section whenever it is written.
>
> ➡️ **B**. Excluding retrieval (NDCG), control (TD, SAC) or point clouds (Chamfer) would leave visible holes in a book that claims "all major". With by-task organisation the list should also be fixed up front rather than open-ended: navigation, hubs and reading orders hang off it, so a section added later reshapes all three. An open-ended rule makes the goal unfalsifiable, too — there is no point at which the book counts as complete. Fixing the list does not mean writing it all before launch; that is a separate question.

**User**

> A

**Result:** A — the core eight tasks.

---

### Q12 — Depth bar

**Agent**

> A — eight top-level sections: Classification, Regression, Segmentation & detection, Image generation, Language modelling, Alignment, Representation learning, Speech. Retrieval, control, multimodal, time series, graphs and 3D are out as sections.
>
> That fixes the width of the book. The next question fixes its depth: within a task, hundreds of losses and metrics have been published.
>
> ❓ **Q12** - **Depth bar**: What earns an entry its own page?
>
> - **A) The standard set** — an entry gets a page if it is implemented in a standard library (`torch.nn`, `torchmetrics`, Hugging Face) or is a default choice in practice for that task. Everything else is covered in its parent's **Variants** section: a short description, the formula, and a reference.
> - **B) Everything notable** — any loss or metric from a paper with sustained use gets its own page, however niche.
> - **C) Both, in two visibility tiers** — a page for everything notable, with the niche ones flagged and kept out of the default reading order (reachable through search and the parent's Variants section).
>
> ➡️ **A**. It bounds each task to roughly 15–30 entries by my rough count, so the book lands somewhere around 150–200 entries before duplication — a size that can actually be finished and kept correct. The Variants section still records the long tail, so nothing is silently missing. B makes a book of thousands of pages, most of them stale. C is a cheap upgrade later: once the Variants sections exist, promoting one of them to a full page is a small job.

**User**

> A

**Result:** A — the standard set; everything else lives in the parent page's Variants section.

---

### Q13 — Reading order

**Agent**

> A — the standard set: a page when it is in a standard library or is a default choice in practice; the rest live in the parent's Variants section.
>
> Next: the reading order that came with choosing learners.
>
> ❓ **Q13** - **Reading order**: How is the path through the book prescribed?
>
> - **A) Per task only** — each task page lists its entries in a recommended order. The eight tasks themselves are unordered: readers pick the task they came for.
> - **B) Per task, plus an order over the tasks** — as in A, and the landing page recommends a sequence through the eight (Classification → Regression → Segmentation & detection → Representation learning → Image generation → Language modelling → Alignment → Speech), so the book can also be read cover to cover. Each task page states which earlier tasks it leans on.
> - **C) None** — no prescribed order; pages only link to their prerequisites.
>
> ➡️ **B**. A numbered path per task is the minimum a learner needs, and the order across tasks costs one sentence per task page (Alignment leans on Language modelling; Image generation leans on Representation learning for its perceptual and CLIP-based metrics). C leaves the reader to rebuild the curriculum from cross-links, which is the job you chose learners to have the book do.

**User**

> B

**Result:** B — a numbered path per task, plus a recommended order across the eight tasks.

---

### Q14 — Order within a task path

**Agent**

> B — a numbered path per task, and a recommended order across the eight so the book can be read cover to cover.
>
> Each task path now has to carry two kinds of entry, so the next thing to settle is how it interleaves them.
>
> ❓ **Q14** - **Order within a task path**: Taking Classification as the example, how do objectives and metrics alternate?
>
> - **A) In counterpart units** — the path is built from short units, each starting with the metric and continuing with the objectives that serve as its surrogate: accuracy and its failure under imbalance → ROC-AUC / PR-AUC → BCE → class-weighted BCE → focal loss. Entries with no natural pair (calibration / ECE, ordinal losses) are placed at the nearest sensible point.
> - **B) Objectives first, then metrics** — the task path is two consecutive blocks.
> - **C) Metrics first, then objectives** — the reverse.
>
> ➡️ **A**. It turns the Counterpart section into the spine of the curriculum: by the time a learner reaches a loss, the page before it has already shown the thing that loss exists to approximate. B and C are easier to maintain as two lists, but they teach the two halves as separate worlds, which is the opposite of putting them side by side under one task.

**User**

> C

**Result:** C — metrics first, then objectives, as two consecutive blocks.

---

### Q15 — Task landing page

**Agent**

> C — metrics first, then objectives. Each task path teaches how the task is measured before it teaches what is optimised on its behalf.
>
> Next: the page that opens each task.
>
> ❓ **Q15** - **Task landing page**: What does the page at the top of each of the eight sections contain?
>
> - **A) The minimum** — a one-paragraph definition of the task (inputs, outputs, how it is framed), which earlier tasks it leans on, and the numbered path in two blocks.
> - **B) The minimum plus decision aids** — as in A, and additionally two comparison tables, one per block, with a column for each property that actually decides between entries (for metrics: range, what it rewards, when it misleads; for objectives: gradient behaviour, sensitivity to imbalance, scale, typical use); a short "which one when" guide; and a list of the Variants-only entries for that task, each linking to the parent page where it is described.
> - **C) A chapter introduction** — as in B, plus a multi-page tutorial on the task itself: models, architectures, datasets.
>
> ➡️ **B**. The comparison tables are where by-task organisation pays off: a reader who arrived with a task wants to see the options side by side before reading any of them. Each table cell can be generated from a structured field on the entry page, so the tables cannot drift from the pages. C writes a general deep-learning textbook around the book, which the grad-level choice already ruled out.

**User**

> A

**Result:** A — the minimum.

---

### Q16 — Going live

**Agent**

> A — the minimum: a definition of the task, its dependencies, and the numbered path in two blocks.
>
> The book's shape is settled. Next: how it reaches the public.
>
> ❓ **Q16** - **Going live**: When does the site go public, and with what?
>
> - **A) Complete** — all eight tasks written and checked, then launched as a finished book.
> - **B) Task by task** — the site goes live as soon as the first task is complete, and each further task is published when it is finished. Unfinished tasks are not shown, or are listed only as "coming".
> - **C) Page by page** — live from the first week with the full task tree visible; pages appear as they are written, and unfinished ones are marked as drafts.
>
> ➡️ **B**. Learners follow a task path from start to end, so a complete task is already a whole, usable product on its own, while a half-finished task breaks the numbered path and the "next page" links. C gets feedback earlier but makes the first impression a construction site and lets search engines index drafts. A defers launch until everything is done, which for a book of this size usually means never.

**User**

> B

**Result:** B — task by task.

---

### Q17 — Authoring

**Agent**

> B — task by task: the site goes live with the first finished task, and each new task is published when it is done.
>
> Next: who produces the pages, since that decides what tooling and checking the project needs.
>
> ❓ **Q17** - **Authoring**: Who drafts an entry?
>
> - **A) You write, I assist** — you draft each page yourself; I'm used for questions, checks and the site itself.
> - **B) I draft, you review** — I draft every page from the primary sources into the fixed skeleton, with the reference code and figures. Your role is to read each page, correct it, and approve a task before it is published.
> - **C) Split by task** — you write the tasks you know best; I draft the rest.
>
> ➡️ **B**. A book of 150–200 entries under a rigid skeleton is well suited to drafting from primary sources, and your time then goes to the part only you can do: judging whether a page actually teaches. I'd choose A instead if writing the pages is itself how you want to learn the material — then the book is a by-product and the drafting is the point.

**User**

> B

**Result:** B — the agent drafts, the user reviews and approves each task.

---

### Q18 — Verification gate

**Agent**

> B — I draft every page from the primary sources; you read, correct, and approve each task before it goes out.
>
> Then the next question is what stands between my draft and your review, because a draft I only reread myself carries the same blind spots twice.
>
> ❓ **Q18** - **Verification gate**: What does every page pass through before it reaches you?
>
> - **A) Self-check only** — I reread my own draft; your review is the only real check.
> - **B) Executed code** — every reference implementation is run: it must agree numerically with the library call it documents on random inputs, and pass a gradient check. Those tests live in the repository and run on every change. Derivations and prose are only read.
> - **C) Executed code, plus independent re-derivation** — as in B, and each page additionally goes through a separate pass by a reviewer with no memory of the draft: it re-derives every formula from the cited paper and checks every claimed property and every "where the library differs" note. Disagreements come to you flagged.
>
> ➡️ **C**. The numeric tests are cheap and catch code errors deterministically, so I would not go below B. But the most damaging error for a handbook is a confidently wrong derivation, and that is exactly what a self-reread cannot catch. The independent pass roughly doubles the drafting effort per page; for a book whose only product is being right, that is the right trade.

**User**

> C

**Result:** C — executed code plus an independent re-derivation.

---

### Q19 — Reference language and libraries

**Agent**

> C — every page passes numeric tests and an independent re-derivation before you see it.
>
> Those tests compare the reference implementation against a library, and the depth bar is defined by libraries as well, so the next decision is which ecosystem.
>
> ❓ **Q19** - **Reference language and libraries**: What is the code on each page written in, and which libraries count as "standard"?
>
> - **A) PyTorch, with a fixed standard set** — every reference implementation is plain PyTorch. "Standard library" for the depth bar means `torch.nn` / `torchvision` / `torchaudio`, `torchmetrics`, and the Hugging Face packages (`transformers`, `diffusers`, `trl`, `peft`). Being implemented only in TensorFlow, Keras or JAX does not by itself qualify an entry.
> - **B) NumPy only** — framework-free implementations that show the math directly; library calls are mentioned but never tested against.
> - **C) PyTorch and JAX side by side** — both implementations per entry, both tested.
>
> ➡️ **A**. PyTorch is the ecosystem your eight tasks are mostly trained and evaluated in, and the Hugging Face packages are where the alignment and diffusion objectives live. NumPy would give up the automatic "does my implementation match `F.binary_cross_entropy_with_logits`" test and the gradient check you just approved. C doubles the code and the tests for readers who almost always want one framework.

**User**

> C

**Result:** C — PyTorch and JAX side by side, both tested.

---

### Q20 — Standard set with JAX in

**Agent**

> C — PyTorch and JAX side by side, both tested. Under the gate you chose, that means each implementation is checked against its own library call and the two are checked against each other.
>
> That leaves the depth bar half-defined, because "standard library" now has two ecosystems to draw from.
>
> ❓ **Q20** - **Standard set with JAX in**: Which libraries qualify an entry for its own page?
>
> - **A) One fixed list** — PyTorch side: `torch.nn`, `torchvision`, `torchaudio`, `torchmetrics`, the Hugging Face packages. JAX side: `jax.nn`, Optax, Flax. Nothing else qualifies, and TensorFlow and Keras stay out.
> - **B) The fixed list plus the wider JAX ecosystem** — as in A, and also other established JAX libraries and reference codebases (Equinox, CLU, Google and DeepMind training repos).
> - **C) Any well-known library** — in any framework.
>
> ➡️ **A**. The depth bar only works if it is quick to check, and "established" or "well-known" turns every borderline entry into a judgement call. B mostly widens the list with JAX codebases that implement the same objectives A already covers.

**User**

> A

**Result:** A — one fixed list: `torch.nn`, `torchvision`, `torchaudio`, `torchmetrics`, the Hugging Face packages, `jax.nn`, Optax, Flax.

---

### Q21 — Entries with no task

**Agent**

> A — one fixed list: PyTorch (`torch.nn`, `torchvision`, `torchaudio`, `torchmetrics`, Hugging Face) plus `jax.nn`, Optax and Flax.
>
> Eight tasks and a fixed library list raise a scope problem: some objectives pass every test but belong to no single task. Distillation losses (soft-label KL), L2 / weight decay and gradient penalties used as regularisers are the obvious ones.
>
> ❓ **Q21** - **Entries with no task**: Where do cross-task objectives go?
>
> - **A) The nearest task, duplicated like any other** — each is filed under the task where it is most used, and repeated under every other task where it is standard practice, with that task's own adaptation.
> - **B) A ninth section** — a "General" section for cross-task objectives, in addition to the eight.
> - **C) Out of scope** — an entry that is not tied to one of the eight tasks is dropped.
>
> ➡️ **A**. It keeps both the eight-section rule and the "every task is self-contained" rule intact, and a reader of the Alignment path meets distillation where it is used instead of being sent elsewhere. B reintroduces the shared-home design you rejected in Q9. C would silently drop objectives that are clearly major.

**User**

> I do not know. Let us decide later

**Result:** postponed.

---

### Q22 — Making the figures

**Agent**

> Postponed — where cross-task objectives with no single task go stays open, and I'll bring it back when a task's table of contents is being drawn up.
>
> Something more concrete next: how the figures are made.
>
> ❓ **Q22** - **Making the figures**: Every page has static figures. How are they produced?
>
> - **A) Plots from scripts, diagrams by hand** — every plot (loss curves, gradient magnitudes, distributions) is generated by a script in the repository that uses the page's own tested implementation, so a figure cannot disagree with the code and is regenerated when the code changes. Schematic diagrams (the geometry of an objective, a pipeline sketch) are drawn by hand.
> - **B) Everything by hand** — plots are made in whatever tool is convenient and pasted in as images; nothing links them to the code.
> - **C) Data rendered in the browser** — scripts still produce the numbers, but what is committed is the data, and the site draws the charts on the reader's device.
>
> ➡️ **A**. A plot of "BCE gradient against predicted probability" is a claim about the code on the same page; generating it from that code keeps the claim true after any edit, and the verification pass can regenerate every figure with one command. Hand-made plots are the kind of thing that silently goes stale. C adds a client-side charting dependency for no gain over committed images.

**User**

> A

**Result:** A — plots from scripts, diagrams by hand.

---

### Q23 — Site features

**Agent**

> A — every plot is generated by a script from the page's own tested implementation; only schematic diagrams are drawn by hand.
>
> Next: what the site offers beyond the pages themselves.
>
> ❓ **Q23** - **Site features**: What does the site have at launch?
>
> - **A) Bare** — navigation along the numbered path (previous / next), and on every page a link to report an error or propose an edit. Nothing else.
> - **B) Bare, plus full-text search** — as in A, with search across all pages.
> - **C) B, plus learner tooling** — mark-as-read progress tracking, an exercise with a worked solution on every entry, and a printable / PDF export of a task.
>
> ➡️ **B**. With an entry repeated under several tasks, search is how a reader finds out which tasks have a version of it, and an error-report link is the cheapest quality insurance a handbook can have. C's exercises double the content that must be written and verified on every page, and the grad-level, fixed-skeleton book you have designed does not depend on them; progress tracking and PDF are easy to add later.

**User**

> A

**Result:** A — bare.

---

### Q24 — Running the interactives

**Agent**

> A — bare: previous / next along the numbered path, and an error-report link on every page.
>
> Next: how the curated interactives run.
>
> ❓ **Q24** - **Running the interactives**: The explorables are sliders feeding a live plot. What computes the curve?
>
> - **A) Plain JavaScript in the page** — each explorable is a small self-contained widget. Its numbers come from the repository's own Python, the same code that makes the static figure: either precomputed over the slider range and embedded as data, or ported to a few lines of JavaScript and tested against the Python output.
> - **B) Python in the browser** — the widget runs the page's actual code through WebAssembly (PyScript, JupyterLite).
> - **C) A server** — a small backend computes each update on request.
>
> ➡️ **A**. It keeps the whole site static, loads in milliseconds, and still guarantees that the interactive agrees with the static figure, because both come from the same tested code. B sends megabytes of runtime to the reader to move a slider, and cannot run PyTorch or JAX there in practice. C adds a server to run and pay for, for the sake of a handful of widgets.

**User**

> I expect to decide later

**Result:** postponed.

---

### Q25 — First writing

**Agent**

> Postponed — how the interactives run stays open until the first one is built.
>
> Next: where writing starts, since the site goes live task by task.
>
> ❓ **Q25** - **First writing**: What is produced first?
>
> - **A) Classification, as a full task** — first in the reading order, and its entries (cross-entropy, BCE, accuracy, F1, …) are the ones most reused across the other seven tasks.
> - **B) The task you most want to read** — Image generation or Alignment, the ones you named at the start. Highest motivation, and the hardest test of the page skeleton.
> - **C) A short pilot first** — three or four entries before any full task, one simple and one hard, each paired with its metric: say BCE and accuracy for Classification, and the DDPM objective and FID for Image generation. Each goes through the whole pipeline: page, PyTorch and JAX code, tests, figures, independent re-derivation, your review. Then the first full task.
>
> ➡️ **C**. The page skeleton has never been used yet, and an entry like the GRPO objective is where it is most likely to break: how much of the algorithm does "where it comes from" need, and what does "counterpart" even mean for it? A pilot finds that out after four pages instead of after thirty. I would make Classification the first full task afterwards, for the reason in A.

**User**

> We will decide later
>
> Write all our dialog in the file `./docs/ideas/grill_me_s00.md`
> Also, you can forget my decision from the memory, because we will specify the project later

**Result:** postponed. The session was closed here: the dialog was written to this file and the decisions were dropped from the agent's memory, because the project will be specified again later.
