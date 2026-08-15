---
name: page-fitting
description: Fit a paper to a venue page limit without gutting it, or expand a thin draft to fill the space. Use when the paper is over or under the limit, or when preparing a camera-ready. Covers what actually counts against the limit and which compressions are safe.
---

# Page Fitting

## Count the right pages

Most venues limit **body pages**. References usually do not count, and
appendices often do not either. Before compressing anything, find out what
the call for papers actually says, then measure the body, not the file.

A 10-page PDF against a 4-page limit may already comply if five of those
pages are references. Compressing it would destroy a paper that was fine.

To measure the body, find the page where the bibliography starts and count
up to there.

## Over the limit

Apply in this order. The early moves cost nothing, the later ones cost
content.

1. **Tighten prose.** Cut hedging, repetition, and sentences that restate
   the previous one. This alone often reclaims half a page and improves the
   paper.
2. **Move detail to the appendix.** Hyperparameter tables, extra ablations,
   proofs, dataset statistics.
3. **Resize figures.** Only down to the point where labels stay readable,
   and never below the point in `figure-integrity`.
4. **Merge tables.** Two small tables with a shared column often become one.
5. **Cut the weakest experiment.** Painful, and better than a rejection for
   length.

Never do these:

- shrink the font or margins below what the template sets, which most
  venues check and desk-reject
- delete the limitations section
- remove citations to fit, which changes the scholarship to fit the layout

## Under the limit

An under-length paper wastes the space you were given, and reviewers read
whitespace as thin work. Expand with substance:

- a related-work paragraph that actually engages with the closest paper
- a limitations section
- an ablation you ran but did not report
- a worked example or a clearer figure

Do not pad with restatement. Do not add an experiment you did not run.

## Fitting modes

Pick a mode and hold to it:

- **Strict.** Fill the budget closely, for example 3.85 to 4.0 pages of a
  4-page limit. Use for camera-ready, where whitespace is wasted space.
- **Balanced.** Stay under the limit, do not chase the last line. Use for
  drafts under review.
- **Off.** Do not adjust. Use when the content is still moving.

Strict mode is iterative: compile, measure body pages, adjust, repeat.
Cap the iterations. If several passes have not converged, the content is
genuinely too large and something has to move to the appendix.

## After any adjustment

Recompile the **full** chain and re-check. Page fitting often runs a bare
`pdflatex`, which can strand `?` citations that were resolved before the
adjustment. Verify the delivered PDF, not the one from two steps ago.
