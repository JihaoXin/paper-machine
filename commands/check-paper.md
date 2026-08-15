---
description: Audit an existing paper for invented citations, unsourced numbers, and broken figures
---

Audit the paper in $ARGUMENTS (default: the current directory).

This is a verification pass, not a writing pass. Change nothing until you
have reported what you found.

## 1. Citations

Extract every entry from `references.bib`. For each, search the title in
Semantic Scholar, DBLP, CrossRef or arXiv. Require a close title match, not
a thematic one.

Report: `N of M references verified`, and list every entry that did not
resolve. Do not delete anything yet, and if **nothing** resolved, suspect
the network rather than the bibliography (see `citation-discipline`).

## 2. Numbers

Find every numeric claim in the text. For each, locate the file under
`results/` that produced it and compare the values.

Report: `N of M numbers traced`, and list every number you could not
source, with its location in the paper.

## 3. Figures

For each image in the paper:

- do the file's magic bytes match its extension?
- is it displayed wider than its native resolution supports?
- is it referenced by `\ref` in the prose?

## 4. Compile integrity

Run the full chain and check the rendered PDF for `?` markers, undefined
references, and overfull boxes.

## 5. Disclosure

Confirm the AI-assistance statement survives into the rendered PDF text,
and that no internal tool names, file paths or stack traces leaked into the
acknowledgements.

## Report

```
Citations   18/20 verified   2 unresolved (listed below)
Numbers     11/14 traced     3 unsourced (listed below)
Figures     4/4 valid format, 1 not referenced in text
Compile     clean, 0 unresolved markers
Disclosure  present
```

Then propose fixes, ordered by severity, and ask before making changes.
