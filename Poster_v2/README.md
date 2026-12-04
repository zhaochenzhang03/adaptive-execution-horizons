# Poster v2: Adaptive Execution Horizons for Diffusion Policies

This is a 60 × 36 in landscape poster with three columns, designed as the second version of the v1 poster. It does not overwrite v1.

## Files

| Path | What it is |
|---|---|
| `poster_v2.pdf` | Print-ready poster: 1 page, MediaBox 4320 × 2592 pt (exactly 60 × 36 in), all fonts subset-embedded, no Type 3 fonts |
| `poster_v2.tex` | Editable LaTeX source (pdfLaTeX) |
| `poster_v2_preview.png` | Preview at 6000 × 3600 px (100 dpi) |
| `poster_v2_thumbnail.png` | Small preview (1200 × 720) |
| `figures/` | Fig 1 is copied unchanged from the final report. `fig3_v2_*`, `fig4_v2_*` and `fig7_v2_*` are redrawn for the poster from saved results |
| `scripts/make_poster_v2_figures.py` | Redraws Figs 3, 4 and 7. It reads only `source_results/` and asserts that its values match the CSVs. It skips existing files, so delete a figure to redraw it |
| `scripts/check_poster_v2_numbers.py` | Checks every result number on the poster against `source_results/` (the last run is saved in `check_poster_v2_numbers.out`) |
| `scripts/build_logs/` | LaTeX build log |
| `source_results/` | Read-only copies of the saved analysis outputs (Stage 7 test and validation, Stage 8 H=10 validation) and the final report PDF |

## Build

Fonts: Fira Sans (TeX Live); maths uses newtxsf.

```bash
cd ~/Documents/CMU_10703_Final_Project/Poster_v2
~/miniforge3/envs/rl_env/bin/python scripts/make_poster_v2_figures.py   # optional; figures already exist
latexmk -pdf poster_v2.tex
~/miniforge3/envs/rl_env/bin/python scripts/check_poster_v2_numbers.py  # expect "65 OK, 0 FAIL"
```

## Changes from v1, by request point

1. **Text density.** Body text is cut by roughly 25–30% overall, mostly in Method, Protocol, Robustness and Setup:
   - Method: the separate Setup note was removed. The cost line now covers what it said.
   - Protocol: 3 bullets, down from 5.
   - Robustness: 3 bullets of one or two lines each.
   
   All equations remain: the LinUCB score, the Stage 7 chunk reward, the Stage 8 window reward and the cost definition.
2. **Fig 3.**
   - Width grows from about 16.8 in to about 19.9 in (+18%).
   - Tick labels are 26 pt, axis labels 28 pt and annotations 26 pt.
   - The figure carries a right-hand table of "Δ return [95% CI]" and "Holm p", with the significant row in bold.
   - Figs 4 and 7 were also redrawn with larger type and direct labels, so they need no lookup legend.
3. **Two central findings.**
   - Section 4 opens with two coloured cards: Finding 1 (blue) is "+8.4 vs fixed h=2" and Finding 2 (orange) is "+3.0, +2.7 vs random".
   - Fig 3 is split into two shaded bands with matching headers.
   - Conclusions items 1 and 2 restate the two findings.
4. **The compute limit.**
   - The Fig 4 dashed line is labelled "0.50 = validation selection limit".
   - The Protocol bullet gives the validation value (0.461 c/s).
   - The Fig 4 caption says that on the test the 3 pooled copies used 0.503, the same as fixed h=2 (0.501).
5. **Training instability.** "Convergence" is replaced by "…suggesting single-pass training may be unstable".
6. **H=10.**
   - Fig 7 is now one simple plot: validation return against calls/step, with the eligible region (≤ 0.50) and the non-eligible region shaded, three H=10 points, and the Stage 7 selected setting for reference.
   - A grey verdict box below it reads: "No compute-eligible setting. None selected; no Stage 8 test run."
7. **Palette and layout** are unchanged: CMU red banner, blue/orange/aqua, three columns. All plotted values come from the saved CSVs.
8. **Size** is exactly 60 × 36 in (4320 × 2592 pt).
9. **No values, tests, CIs or conclusions were changed.** "No reliable advantage over random" still states explicitly that this is *not* equivalence.
10. **Visual check.**
   - The full poster and zoomed crops of every plot, equation and card were inspected.
   - Fixes made:
     - Fig 3 label clipping and hyphen minus signs;
     - a Fig 7 label crossing the limit line, and the α=0.25 label clipped;
     - column overflow;
     - justified-text gaps in the cards;
     - one-word orphan lines in Conclusions.
   - Column bottoms sit 0.7–1.3 in above the page edge. One 1.4 pt (0.02 in) overfull box remains inside the Column B minipage and is not visible.

## Number verification

`scripts/check_poster_v2_numbers.py` reports **65 OK, 0 FAIL**. For each number it does two things:

- it re-derives the value from `source_results/`;
- for text numbers, it confirms that the exact string appears in `poster_v2.tex`.

Numbers checked:

- the six paired comparisons (mean, CI, Holm p);
- the finding-card values (including the "+6.2 to +8.5" and "Holm p ≥ 0.057" ranges);
- the selection rule (0.461 c/s, best eligible validation return);
- compute (0.503 pooled, 0.501 fixed h=2);
- family means (−91.0 / −93.9 / −93.7);
- the long-episode sensitivity (+2.5 [−4.2, 9.3], +7.9);
- the horizon associations (1.61 / 2.20 / 1.51);
- every H=10 value (−93.7 / −105.3 / −83.1; 0.54–0.78 c/s; none eligible; none selected).

These are the same source files used by the final report, whose own checker reports 292/292.

## Limitations

- Fig 1 (the framework diagram) is reused unchanged from the report. It is about 19.7 in wide on the poster. Its smallest labels are readable at about 1 m but not across a room.
- Fig 6 (horizon behaviour) is not included. Those numbers appear as text in Robustness.
- No new experiments were run. No checkpoint, configuration, raw result or earlier report or plot was modified.
