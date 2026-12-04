# Poster v3: visual redesign for live presentation

This is a substantial redesign of `../Poster_final/` for a poster session, where the visitor understands the work in 30–60 seconds and the technical details come from the speaker. Every earlier version (`Poster/`, `Poster_v2/`, `Poster_final/`) and `Final_Report/` is unchanged.

## Files

| Path | What it is |
|---|---|
| `poster_v3.pdf` | Print-ready poster: 1 page, MediaBox 4320 × 2592 pt (exactly 60 × 36 in, landscape). 12 fonts, all subset-embedded, no Type 3 fonts |
| `poster_v3.tex` | Editable LaTeX source (pdfLaTeX). The control-loop diagram is drawn in TikZ inside it, so it stays editable |
| `poster_v3_preview.png` / `poster_v3_thumbnail.png` | Previews: 6000 × 3600 and 1200 × 720 px |
| `figures/` | `fig3_v3_forest`, `fig4_v3_compute`, `fig7_v3_h10` (PDF and PNG), drawn at final print size |
| `scripts/make_poster_v3_figures.py` | Redraws the three figures from `source_results/`. It never overwrites, so delete a figure to redraw it |
| `scripts/check_poster_v3_numbers.py` | Checks every number and statistical claim on the poster (last run: `check_poster_v3_numbers.out`, **59 OK, 0 FAIL**) |
| `source_results/` | Read-only copies of the analysis outputs used by the final report |

## Build

```bash
cd ~/Documents/CMU_10703_Final_Project/Poster_v3
latexmk -pdf poster_v3.tex
python3 scripts/check_poster_v3_numbers.py
```

## What changed from poster_final

- **About half the text.** Rendered text, extracted from the PDFs with Ghostscript, falls from 911 words to 453 (−50%), figure labels included. The old Fig 1 text in poster_final is embedded as Type 3 glyphs and may be partly missed by extraction, so the true cut is at least this large.
- **Type is larger, not smaller.**
  - Body text is 40 pt, up from 33; captions are 33 pt, up from 27.
  - Figure text is 30–38 pt.
  - Block titles are 62 pt and the title is 112 pt.
  - Only the small footer is under 30 pt (27 pt).
- **Motivation:** two contrast lines and a large question: "Can we learn *when* to replan?"
- **Method:** a new, larger control-loop diagram drawn in TikZ: Observe → Diffusion policy → 8-action chunk → LinUCB chooses h → Execute first h → replan.
  - The chunk shows the 8 predicted actions, with the executed h (2 in the example) visibly separate from the discarded rest.
  - Stage 7 vs. Stage 8 feedback is shown as two small timelines (the h executed steps vs. a 10-step window) instead of two equations.
  - The poster has no equations at all; the LinUCB rule and both reward definitions remain in the report.
- **Setup:** six one-line facts. Seed ranges, the selection grid, bootstrap and Holm details go into a one-line footer that points to the report.
- **Main results:** this is the largest section, about 35% of the content area.
  - Two finding cards: **+8.4 vs. fixed h = 2** (Holm-adjusted p = 0.006, same compute) and **+3.0 vs. uniform random** (not significant; matched-mix +2.7, also n.s.).
  - A larger forest plot of the 6 registered comparisons. Labels and the CI and Holm p values are 38 pt. Fixed h = 2, the only comparison that survives Holm, is highlighted.
  - The caption states that the random-horizon CIs include 0 and that this is not proof of equivalence.
  - Single-copy rows were removed from the plot; the Robustness block still says results vary across bandit seeds.
- **Return vs. compute:** family means and fixed/heuristic points, all directly labelled, with no legend. The caption is your sentence plus the clarification that the 0.50 budget applied at validation selection while pooled LinUCB measured 0.503 on the test.
- **H = 10:** a grey "Validation only — no held-out test" bar, one simple plot (3 settings, all in the shaded over-budget region), and one message: "No H = 10 configuration satisfied the compute budget."
- **Robustness:** two descriptive points, explicitly labelled correlation only.
- **Takeaways:** three large numbered statements and one limitation line. No statistics are repeated.

## Visual review

The poster was inspected as a whole page and in zoomed crops of every block, and revised twice. Problems fixed:

- band headers in the forest plot crossing the zero line and a confidence interval;
- the matched-mix label in the return-vs-compute plot colliding with the axis and with the 0.50 line;
- column A overflowing by 2.4 in;
- a finding-card heading that wrapped badly;
- the H = 10 label set in light-weight math type inside bold text;
- justified lines with wide word gaps;
- block titles lost after a style change.

Final column bottoms: A 35.32 in, B 35.24 in, C 34.76 in, on a page 36 in tall.

## Scientific integrity

- No experiment was run and no result file was modified.
- LinUCB is reliably better only than fixed h = 2; it is not claimed to beat random horizons.
- Stage 8 is labelled validation-only.
- Unfavourable results (no gain over random, H = 10 over budget, seed variability) remain on the poster.
