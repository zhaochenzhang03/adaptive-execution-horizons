# Poster v4: targeted revision of v3

See `CHANGELOG.md` for exactly what changed from `../Poster_v3/`, which is unchanged.

| Path | What it is |
|---|---|
| `poster_v4.pdf` | Print-ready poster: 1 page, 60 × 36 in, all fonts embedded |
| `poster_v4.tex` | Editable LaTeX source (pdfLaTeX) |
| `poster_v4_preview.png` / `poster_v4_thumbnail.png` | Previews: 6000 × 3600 and 1200 × 720 px |
| `figures/` | `fig3_v4_forest`, `fig4_v4_compute`, `fig7_v4_h10` (PDF and PNG) |
| `scripts/make_poster_v4_figures.py` | Redraws the figures from `source_results/`. It never overwrites, so delete a figure to redraw it |
| `scripts/check_poster_v4_numbers.py` | Checks every number and claim (last run: `check_poster_v4_numbers.out`, 68 OK, 0 FAIL) |
| `source_results/` | Read-only copies of the analysis outputs used by the final report |

Build:

```bash
cd ~/Documents/CMU_10703_Final_Project/Poster_v4
latexmk -pdf poster_v4.tex
python3 scripts/check_poster_v4_numbers.py
```
