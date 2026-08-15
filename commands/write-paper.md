---
description: Take a research idea to a compiled, checked paper PDF
---

Run the paper-machine pipeline for: $ARGUMENTS

Follow the `paper-machine` skill. Work through the phases in order and stop
at any gate that fails rather than continuing.

1. **Idea** — restate the question, the gap, and what result would answer it.
   If you cannot state what would count as an answer, say so and stop.
2. **Literature** — real papers from academic APIs only (`literature-survey`,
   `citation-discipline`). Never write a BibTeX entry from memory.
3. **Experiments** — real runs, outputs under `results/`
   (`experiment-discipline`, `env-isolation`). Never simulate a result.
4. **Figures** — generated from result files (`figure-integrity`).
5. **Writing** — every number read from its file (`numbers-traceable`,
   `paper-structure`).
6. **Compile and fit** — full BibTeX chain, then the page budget
   (`latex-compile`, `page-fitting`).
7. **Review** — critique it as a hostile reviewer would (`reviewer-mindset`).
8. **Deliver** — run every acceptance check (`delivery-contract`).

Before saying it is done, confirm and report:

- `main.pdf` exists, opens, and is more than 50 KB
- zero `?` citation markers in the rendered text
- every reference resolves in an academic database, with the count stated
- every number traces to a file under `results/`, with the count stated
- the AI-assistance disclosure appears in the rendered PDF

If any of these fails, report the failure and what would fix it. Do not
report success.
