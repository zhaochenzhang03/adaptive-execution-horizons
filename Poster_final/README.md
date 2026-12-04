# Poster, final version: Adaptive Execution Horizons for Diffusion Policies

This is a light-touch revision of poster v2. It keeps v2's layout, hierarchy, palette and content. `../Poster_v2/` and `../Poster/` (v1) are unchanged.

## Files

| Path | What it is |
|---|---|
| `poster_final.pdf` | Print-ready poster: 1 page, MediaBox 4320 × 2592 pt (exactly 60 × 36 in, landscape). All fonts are embedded |
| `poster_final.tex` | Editable LaTeX source (pdfLaTeX) |
| `poster_final_preview.png` | Preview at 6000 × 3600 px (100 dpi) |
| `poster_final_thumbnail.png` | 1200 × 720 preview |
| `figures/` | `fig3_final_test_comparisons.*` is new. Figs 1, 4 and 7 are the v2 files, unchanged |
| `scripts/make_poster_final_figures.py` | Redraws Fig 3 only, from `source_results/`. It asserts that the plotted values equal the registered table |
| `scripts/check_poster_final_numbers.py` | Checks every number, the matched-mix definition and the three equations (last run: `check_poster_final_numbers.out`, **73 OK, 0 FAIL**) |
| `scripts/build_logs/` | LaTeX log |
| `source_results/` | Read-only copies of the saved analysis outputs and the final report PDF |

## Build

```bash
cd ~/Documents/CMU_10703_Final_Project/Poster_final
latexmk -pdf poster_final.tex
~/miniforge3/envs/rl_env/bin/python scripts/check_poster_final_numbers.py
```

## Changes from v2

1. **Forest plot (Fig 3) is easier to read.** Its internal text is 12–15% larger:

   | Text | v2 | Final |
   |---|---|---|
   | CI and Holm p values | 27 pt | 31 pt |
   | Column headers | 24 pt | 28 pt |
   | Band headers | 26 pt | 29 pt |
   | Row labels | 28 pt | 31 pt |
   | Tick labels | 26 pt | 29 pt |
   | Axis label | 28 pt | 31 pt |
   | Legend | 25 pt | 28 pt |

   The plot area was narrowed slightly to make room, and the figure is 0.7 in taller at the same 19.9 in width. The legend is now centred, which fixes a clipped legend entry.
2. **Method is simpler.**
   - Removed the parenthetical "(x_t: 13 state and chunk features)"; Fig 1 shows x_t ∈ ℝ¹³.
   - Removed "training only" from the reward line; Fig 1's reward panel says it.
   - Moved the "trained for 50 episodes, then frozen, greedy" sentence onto the LinUCB line.
   - The LinUCB equation and both reward definitions are unchanged. The Stage 8 note now reads "(full window)", because (1/10)Σ_{k<10} is the full-window case of the report's Eq. for the window reward.
3. **Matched-mix definition added** to the Fig 3 caption: "Matched-mix random: samples horizons using validation-derived LinUCB frequencies, without conditioning on state." The report confirms it: P(h=1,2,3) = (0.287, 0.245, 0.469), the selected bandit's validation frequencies. The checker verifies these against `grid_summary.csv`.
4. **Kept unchanged:**
   - both finding cards (resized to 3.95 in, with all text inside the borders);
   - the Stage 8 "No compute-eligible setting. None selected; no Stage 8 test run." box;
   - every other block.
5. **Fig 4 caption shortened to one line.** It still says the 0.50 limit applied to validation selection (0.461) and that pooled LinUCB used 0.503 on the test, the same as fixed h=2. The phrase "half the calls of h=1" was dropped; Fig 4 shows h=1 at 1.0.

## Checks

- **Page:** 1 page, exactly 60 × 36 in.
- **Column bottoms:** A 34.2 in, B 35.2 in, C 34.1 in. All sit at least 0.75 in above the page edge, and no column overflows.
- **Visual inspection:** the full page plus zoomed crops of the finding cards, Fig 3, the Method equations and the Fig 4 caption. No clipping or overlaps were found.
- **Number checker:** 73/73 OK, covering every statistic, the matched-mix frequencies and the three equations, against `source_results/`. Those files are the same ones used by the final report, whose own checker reports 292/292.

## Known limitations

- **Fig 1 (unchanged from the report)** uses DejaVu Sans, embedded as Type 3 vector fonts. They print correctly. Poster v2 contains the same fonts: its README says "no Type 3 fonts", which is wrong. That file was left unchanged because v2 is preserved as-is.
- **A 1.4 pt (0.02 in) overfull box** in column B is reported in the log and is invisible on the page.
- **No experiments were run**, and no result file was modified.
