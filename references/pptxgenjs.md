# PptxGenJS Reference Pointers

Do not duplicate the full PptxGenJS API in this skill. The official docs are good enough and more current than a copied reference.

Use these pages when details matter:

- Official docs home: https://gitbrent.github.io/PptxGenJS/
- Introduction and quick start: https://gitbrent.github.io/PptxGenJS/docs/introduction/
- Text API: https://gitbrent.github.io/PptxGenJS/docs/api-text/
- Image API: https://gitbrent.github.io/PptxGenJS/docs/api-images/
- Shape API: https://gitbrent.github.io/PptxGenJS/docs/api-shapes/
- Chart API: https://gitbrent.github.io/PptxGenJS/docs/api-charts/
- Tables: https://gitbrent.github.io/PptxGenJS/docs/api-tables/
- Slide options: https://gitbrent.github.io/PptxGenJS/docs/usage-slide-options/
- Type interfaces: https://gitbrent.github.io/PptxGenJS/docs/types.html
- Working demos: https://github.com/gitbrent/PptxGenJS/tree/master/demos

Useful reminders:

- PptxGenJS uses inches for numeric `x`, `y`, `w`, `h`; strings like `"50%"` are also supported for many position fields.
- Prefer explicit dimensions. Avoid relying on PowerPoint auto layout for academic slides.
- For Chinese text, set `fontFace` and `lang` deliberately.
- Avoid `fit: "shrink"` as the default. It hides layout problems that should be fixed during visual review.
