---
name: academic-pptxgenjs
description: >-
  Create original academic or research presentation PPTX files with PptxGenJS,
  without using templates, and use a visual render-review-revise loop to catch
  layout problems such as overflowing text, misplaced cards, clipped images, and
  weak slide composition.
---

# Academic PptxGenJS

Use this skill when the user wants an original academic/research presentation as a `.pptx`, especially when templates are unwanted and visual quality matters.

This skill intentionally does not provide templates, update logic, or broad PptxGenJS tutorials. Use PptxGenJS for free-form slide construction and use the render script for visual closure.

## Core Approach

1. Generate slides with `pptxgenjs`.
2. Render the PPTX to PNGs with `scripts/render_pptx.py`.
3. Inspect the rendered PNGs visually.
4. Revise the slide code.
5. Render again with a new label.
6. Stop only when the rendered slides are visually acceptable.

## PptxGenJS Docs

Read `references/pptxgenjs.md` only when API details are needed. The official PptxGenJS docs are good enough; do not waste context copying them into the task.

## Design Defaults For Academic Decks

- Use `LAYOUT_WIDE` or a custom 16:9 layout.
- Use a small, stable palette: white/off-white background, dark text, one accent color, one muted secondary color.
- Use a consistent slide grid. Keep margins stable across slides.
- Prefer native shapes, lines, text, images, and charts over screenshot-heavy slides.
- Keep each slide to one main claim. Use dense layouts only for comparison, taxonomy, method, architecture, or results slides.
- For Chinese academic decks, use a CJK font such as `Noto Sans CJK SC`, `Source Han Sans SC`, `Microsoft YaHei`, or an available local equivalent.
- Define constants for slide size, margins, fonts, colors, and reusable components in the generation code.

## Visual Review Checklist

After rendering, inspect every slide image for:

- Text clipped, too small, or too close to edges.
- Text extending outside its intended panel/card.
- Images clipped unintentionally, distorted, or overflowing the slide.
- Cards/background shapes not enclosing their content.
- Low contrast between text and background.
- Misaligned columns, uneven gaps, or accidental overlap.
- Headings that change size without semantic reason.
- Dense slides where the intended reading order is unclear.
- Figures/charts without enough caption or axis legibility.

When a problem appears, change the generation code. Do not rely on PowerPoint manual editing unless the user explicitly asks.

## Render Script

Run from the skill directory or pass an absolute path:

```bash
python3 scripts/render_pptx.py path/to/deck.pptx --label v01
```

Output structure:

```text
_renders/
  deck/
    20260605-203000-v01/
      source.pptx
      deck.pdf
      slides/
        slide-001.png
        slide-002.png
      manifest.json
```

Use labels like `v01`, `v02-tighten-text`, `v03-fix-images`. Keep multiple render runs so visual changes can be compared.

The script requires:

- `soffice` from LibreOffice
- `pdftoppm` from Poppler

## Iteration Discipline

- Create one source file that generates the deck, usually `build_deck.mjs` or `build_deck.js`.
- Write output to a stable path such as `out/deck.pptx`.
- Render each version with a distinct label.
- Use the PNGs, not the code, as the source of truth for layout quality.
- If text is too long, shorten it or redesign the layout. Avoid global font shrinking as the first fix.
