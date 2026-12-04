# Poster: Adaptive Execution Horizons for Diffusion Policies

Single-page research poster for the CMU 10-703 final project. Built 2026-12-01 from the completed final report (`../Final_Report/main.pdf`) and its saved results. No experiment was run and no result file was changed.

## Files

| File | What it is |
|---|---|
| `poster.pdf` | The poster: 1 page, **60 × 36 in landscape** (MediaBox 4320 × 2592 pt, verified). Vector, with all fonts embedded. |
| `poster.tex` | Editable LaTeX source (pdfLaTeX; packages: FiraSans, newtxsf, tcolorbox, tikz, anyfontsize). |
| `poster_preview.png` | High-resolution preview, 6000 × 3600 px (100 dpi at full size) |
| `poster_thumbnail.png` | 1800 × 1080 px preview for screens |
| `figures/` | Poster versions of report Figs 1, 3, 4 and 7 |
| `scripts/make_poster_figures.py` | Regenerates `figures/` by running the unmodified report figure scripts on a smaller canvas, so figure text prints larger. Needs pandas and matplotlib (the `rl_env` conda env). Refuses to overwrite. |
| `scripts/check_poster_numbers.py` | Checks the 30 result numbers on the poster against the saved result files in `../Final_Report/source_results/` (30/30 OK). |
| `scripts/latex_build.log` | Last build log |

## Build

```
latexmk -pdf poster.tex
```

On Overleaf, upload `poster.tex` and `figures/` and select the pdfLaTeX compiler.

## Format

Size is 60 × 36 in landscape, one of the three main-conference sizes in the ICML 2026 poster instructions you supplied, as permitted by your instructor. I did not re-read the ICML page myself.

Layout:
- A title banner, then three columns: 21.0, 18.8 and 16.4 in wide, with 1.0 in outer margins and 0.9 in gutters.
- Every column ends at least 0.73 in above the bottom edge (checked on the rendered page).

Type sizes:
- Title: 104 pt
- Block headings: 52 pt
- Body text: 33 pt
- Secondary text: 28 pt
- Captions: 26 pt
- References: 21 pt

Figure text prints at about 17–25 pt. Fig 1 is the smallest, at about 17 pt for its finest labels.

## Content and evidence tiers

Each block carries its evidence tier: T1 for the registered held-out test, T2 for supplementary analysis of the same test, T4 for exploratory work. Stage 8 (H = 10) is labelled **validation only**, and the poster states that no held-out test was run. The poster's claims follow the report:
- the bandit is reliably better only than fixed h = 2 after Holm correction;
- there is no reliable advantage over random horizons, which is not the same as equivalence.

## Known limitations

- Fig 6 (horizon by feature) is left out: its five small panels become unreadable at poster scale. Its two main associations are given in the text.
- In Fig 4, one uniform-random seed point is hidden behind its family star (as in the report).
- The figures use DejaVu Sans; the poster text uses Fira Sans.
- Add teammates, an Andrew ID or a QR code if the course asks for them.
