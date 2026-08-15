---
name: figure-integrity
description: Produce figures that are real, readable, and actually referenced. Use when generating, inserting, resizing, or debugging figures in a paper, and when a vision model rejects an image. Covers data honesty, the JPEG-named-PNG failure that kills whole runs, upscaling, and dense bitmaps crushed into a column.
---

# Figure Integrity

## Data honesty

**Every figure plots values that exist in `results/`.** No smoothing a
curve because it looks noisy, no extending a trend past the data, no
inventing a baseline bar. If a figure needs a number you do not have, the
figure does not get made.

A figure is a claim. It carries the same burden as a sentence, and it is
read first.

## The bytes must match the extension

**A file named `.png` must contain PNG bytes.**

Image models return whatever format they like. Save that response as
`figure.png` and you get a file whose name says PNG and whose content is
JPEG. LaTeX sniffs content, so the paper compiles and nothing complains.
The lie surfaces later, when a vision model is asked to look at the draft
and the provider rejects the request:

```
The image was specified using the image/png media type,
but the image appears to be a image/jpeg image
```

That is a hard 400 in the middle of a run. Observed killing an entire paper
at the review stage, twice, before it was understood.

Check magic bytes after generating any image:

```python
from PIL import Image
img = Image.open(path)           # actual format
if img.format != expected_from_extension:
    img.save(path, expected)      # re-encode, keep the filename
```

**Re-encode, do not rename.** The filename is already referenced by
`main.tex`, the figure manifest, and possibly a JSON spec. Changing the
bytes keeps every reference valid. Changing the name breaks all of them.

## Never upscale

`\includegraphics[width=\linewidth]` on a small bitmap produces a blurry
figure that reviewers read as carelessness. Check the native pixel width
before choosing a display width. If the image is 600 px wide, it does not
belong at 7 inches. Regenerate it larger or place it smaller.

Vector output (PDF from matplotlib) has no such limit and should be your
default for plots.

## Do not crush dense figures into one column

A pipeline diagram or a heatmap with twenty labels, shrunk into a
single-column figure, becomes unreadable. In a two-column layout, dense
content belongs in `figure*` spanning both columns.

Decide placement from what the figure contains, not from what fits:

- a two-panel plot with large labels: single column is fine
- a system diagram, a wide table-like heatmap, anything with small text:
  full width

## Every figure must be referenced

A figure that no sentence points at is either unnecessary or a sign the
text is incomplete. Before delivery, confirm that each `\includegraphics`
has a matching `\ref` in the prose. Generated-but-orphaned figures are a
common artifact of agents that made a figure and then forgot about it.

## Checklist

- [ ] Values come from `results/`
- [ ] File bytes match the file extension
- [ ] Not displayed wider than its native resolution supports
- [ ] Dense content spans both columns
- [ ] Referenced by `\ref` in the text
- [ ] Caption states what the reader should conclude, not just what is drawn
