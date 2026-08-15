---
name: paper-machine
description: Run a research idea to a finished, submission-shaped paper. Use when the user asks to write a paper, run a study end to end, turn results into a draft, or take an idea to a PDF. Orchestrates literature, experiments, writing, and a pre-delivery check, and pulls in the other paper-machine skills at the right moment.
---

# Paper Machine

A pipeline for taking a research idea to a compiled PDF without producing
something that falls apart when a human reads it closely.

The failure mode this exists to prevent is not "the agent cannot write". It
is that agents write **plausible** papers: references that do not exist,
numbers that appear from nowhere, figures nobody looked at, an Experiments
section describing runs that never happened. Every rule here comes from
that failing in production.

## The pipeline

Work in this order. Each phase has a gate, and a gate that fails means you
stop and fix, not continue and hope.

### 1. Understand the idea

Read what the user gave you. Write `idea.md` stating, in your own words:
the question, why it is not already answered, and what result would count
as an answer. If you cannot state what would count as an answer, the idea
is not ready and you should say so rather than start writing.

### 2. Literature

Apply **`literature-survey`**. You need real, verifiable prior work before
writing anything. A paper with no literature is worse than no paper: it
reads authoritative while being ungrounded.

Gate: `references.bib` exists and every entry resolves in an academic
database. See **`citation-discipline`**.

### 3. Experiments

Apply **`experiment-discipline`** and **`env-isolation`**.

Write real code, run it, save outputs under `results/`. Never simulate a
result to keep the pipeline moving. If an experiment cannot run, mark it
blocked and say so in the paper. A paper reporting a blocked experiment
honestly is publishable. A paper reporting a fabricated one is misconduct.

Gate: every claim you intend to make has a file under `results/` behind it.

### 4. Figures

Apply **`figure-integrity`**.

Generate figures from result files, never from imagination. Check that the
bytes match the file extension, that nothing is upscaled past its native
resolution, and that every figure is referenced in the text.

### 5. Writing

Apply **`numbers-traceable`** while drafting.

Before writing any number, open the result file and read it. Copy exact
values. Do not round in a direction that flatters the method. Do not write
comparisons you have not computed.

### 6. Compile and fit

Apply **`latex-compile`** and **`page-fitting`**.

Compile with the full BibTeX chain, fix overfull boxes, then fit to the
venue's page budget. Count body pages, not total pages: references and
appendices usually do not count against the limit.

### 7. Deliver

Apply **`delivery-contract`**.

Run every acceptance check before declaring the paper done. A run that ends
with unresolved citations, a stub PDF, or an undisclosed AI-generated draft
is not finished, however complete the narrative sounds.

## Working rules

**Announce the gate you are at.** A long silent phase reads as a hang. Say
which phase you are in and what would end it.

**Never mark work done on control flow alone.** "The writing step returned"
is not evidence. A PDF over 50 KB that compiles, with resolved citations,
is evidence. See **`delivery-contract`**.

**Prefer stopping to inventing.** Every rule in these skills exists because
an agent, at some point, preferred to invent.

## Related skills

| Skill | Use it for |
|---|---|
| `research-integrity` | The non-negotiables. Read this one first. |
| `literature-survey` | Finding and grounding prior work |
| `citation-discipline` | Bibliography that survives verification |
| `experiment-discipline` | Running experiments that produce real evidence |
| `numbers-traceable` | Every number in the paper traces to a file |
| `figure-integrity` | Figures that are real, readable, and referenced |
| `page-fitting` | Meeting a venue page limit without gutting content |
| `latex-compile` | Getting a clean PDF out of LaTeX |
| `delivery-contract` | The checks that decide whether it ships |
| `env-isolation` | Not breaking the machine you run on |
| `agent-cost-control` | Not spending $30 on a 2-page draft |
