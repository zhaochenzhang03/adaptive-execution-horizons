# Poster v4, 48 × 36 in edition

This is the same poster as `../Poster_v4/` (unchanged), reflowed for a 48 × 36 in landscape print. It has the same content, numbers, wording, colours and three-column layout.

- `poster_v4_48x36.pdf`: 1 page, MediaBox 3456 × 2592 pt (exactly 48 × 36 in), all fonts embedded.
- `poster_v4_48x36.tex`: the source.
- **Columns:** 13.6 / 18.6 / 13.0 in, instead of 17.8 / 22.4 / 16.6 in.
- **Scaled to the narrower columns:** the method diagram, finding cards and takeaways. The motivation question is 64 pt, down from 76.
- **Figures:** the three plots were redrawn at their new print widths (`figures/*_48.*`, `scripts/make_poster_v4_48x36_figures.py`), so their type stays the same size. The return-vs-compute x-axis starts at 0.2 to make room for the matched-mix label.
- **Checks:** `scripts/check_poster_v4_48x36_numbers.py` reports 68 OK, 0 FAIL.

Build: `latexmk -pdf poster_v4_48x36.tex`
