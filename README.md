# paper-machine

**Agent skills for writing research papers that survive being read closely.**

Your coding agent can already write a paper. The problem is the paper it
writes: references that do not exist, numbers that appear from nowhere,
figures nobody looked at, an Experiments section describing runs that never
happened. It compiles. It reads well. It falls apart under a reviewer.

These skills come from running an autonomous paper pipeline in production
for real users, and fixing what actually broke. Every rule has an incident
behind it.

```
/write-paper  measure how author rebuttals affect borderline paper outcomes
```

```
/check-paper  ~/my-draft
```

---

## Install

**Claude Code**

```bash
/plugin marketplace add JihaoXin/paper-machine
/plugin install paper-machine
```

Or drop the skills straight into a project:

```bash
git clone https://github.com/JihaoXin/paper-machine
cp -r paper-machine/skills .claude/skills
```

**Codex, Cursor, and other agents**

The skills are plain markdown with no tool dependencies. Copy the `skills/`
directory into your project and point your agent at it, or paste
[`AGENTS.md`](AGENTS.md) into your repo for a condensed version of the
rules.

---

## What is in here

| Skill | The failure it prevents |
|---|---|
| [`paper-machine`](skills/paper-machine/SKILL.md) | No plan. Phases run out of order and nothing gates delivery. |
| [`research-integrity`](skills/research-integrity/SKILL.md) | Simulated results. The temptation to fabricate a number so the pipeline can continue. |
| [`citation-discipline`](skills/citation-discipline/SKILL.md) | Invented references. Audits of agent-written papers find hallucination rates above 20%. |
| [`numbers-traceable`](skills/numbers-traceable/SKILL.md) | A plausible number nobody produced. The quietest and most damaging failure. |
| [`figure-integrity`](skills/figure-integrity/SKILL.md) | JPEG bytes in a `.png` file, upscaled bitmaps, figures nothing references. |
| [`literature-survey`](skills/literature-survey/SKILL.md) | A confident paper with zero literature behind it, because the research call failed silently. |
| [`experiment-discipline`](skills/experiment-discipline/SKILL.md) | Results that live only in the agent's context, unfair baselines, experiments that vanish. |
| [`paper-structure`](skills/paper-structure/SKILL.md) | Grammatical, hollow prose that restates the topic instead of making a claim. |
| [`latex-compile`](skills/latex-compile/SKILL.md) | `?` citations, overfull boxes, venue template traps. |
| [`page-fitting`](skills/page-fitting/SKILL.md) | Gutting a paper that was already within the limit, because references were counted. |
| [`reviewer-mindset`](skills/reviewer-mindset/SKILL.md) | Self-review that produces praise instead of objections. |
| [`delivery-contract`](skills/delivery-contract/SKILL.md) | Reporting "done" when the PDF is a 12 KB template skeleton. |
| [`env-isolation`](skills/env-isolation/SKILL.md) | One `pip install` breaking every other user of a shared machine. |
| [`agent-cost-control`](skills/agent-cost-control/SKILL.md) | Spending $30 on a two-page draft without noticing. |

---

## Three things measured the hard way

**Agents invent references, and LaTeX will not tell you.** Asked to fix
missing citations, an agent wrote nine BibTeX entries in a single edit.
Four described no real paper. The draft compiled, the References section
looked complete, and nothing flagged it. Only an academic database can tell
you a citation is fictional, so `citation-discipline` never lets the model
write a bibliography entry at all.

**A JPEG saved as `.png` kills an entire run.** Image models return
whatever format they like. LaTeX sniffs content, so the paper compiles
fine. Then a vision model is asked to look at the draft and the provider
returns a hard 400: *"specified using the image/png media type, but the
image appears to be a image/jpeg image"*. Two runs died this way before
anyone understood it.

**Compacting agent context to save money cost 2.5x more.** The obvious
optimisation, measured on the same task:

| History budget | Input tokens | Cost | Outcome |
|---|---|---|---|
| 90k | 11.4M | $11.99 | completed |
| 24k | 27.6M | $29.75 | ran out of credit and died |

Starved of working context, the agent re-read files, re-ran commands, and
re-planned, reaching 463 actions in a single session. Per-request size
fell. Turn count exploded. See [`agent-cost-control`](skills/agent-cost-control/SKILL.md)
for the full numbers.

---

## Design principles

**Verify against artifacts, not against the transcript.** "The writing step
returned" is not evidence a paper exists. A PDF that opens, with resolved
citations and a non-empty bibliography, is.

**A thinner result is fine. An invisible one is not.** When the literature
search degrades, say so in the paper. When an experiment is blocked, report
it blocked. Reviewers accept limitations and reject fabrication.

**Prefer stopping to inventing.** Every rule here exists because, at some
point, an agent preferred to invent.

---

## Related projects

[**ARIS**](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)
is a full autonomous-research harness with a much larger skill library,
cross-model review loops, and MCP integrations. If you want a system to run
research for you, start there. Notably it verifies paper existence at
*search* time, before a fabricated reference can propagate, which is a
better place to catch it than after drafting.

paper-machine is smaller on purpose and solves a different part of the
problem. It is a set of guardrails you drop into whatever agent you already
use, plus a deterministic checker that runs against a **finished** paper:
`?` markers in the rendered PDF, image bytes that disagree with the file
extension, figures nothing references, numbers with no evidence tag,
missing disclosure. Those checks are complementary to search-time
verification, and they work on papers you did not generate with any
particular harness.

Also worth reading:
[**ScientistOne**](https://arxiv.org/abs/2605.26340) for the
Chain-of-Evidence framing, and
[**The AI Scientist**](https://github.com/SakanaAI/AI-Scientist) for the
original end-to-end pipeline.

## Status and contributions

These skills are extracted from a running system, not proposed from first
principles. They will keep changing as things keep breaking.

If you hit a failure mode that is not covered, open an issue describing
what the agent did and what it should have done. Incident reports are the
most useful contribution, because that is where every rule here came from.

## License

MIT. See [LICENSE](LICENSE).
