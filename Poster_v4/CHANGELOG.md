# Poster v4: changes from v3

This is a targeted revision of `../Poster_v3/`, not a redesign. The three-column layout, title banner, palette, author, affiliation, title and references are unchanged. `Poster_v3/` and every earlier folder are untouched.

V4 was built by editing the v3 source (`poster_v4.tex` started as a copy of `poster_v3.tex`) and the v3 figure script (now `scripts/make_poster_v4_figures.py`). No experiment was run and no result file was changed.

## 1. Scientific messaging

- **Finding card 1 (+8.4 vs. fixed h = 2):** adds the word **significant** in blue. The rest is unchanged: Holm-adjusted p = 0.006, same compute.
- **Finding card 2 (+3.0 vs. uniform random):**
  - Now shows its Holm-adjusted p = 0.426 (previously only "not significant").
  - **not significant** is in bold orange.
  - The solid orange-filled box is replaced by a white box with a dashed orange border, so a non-significant result no longer looks as established as the significant one.
  - matched-mix +2.7, also n.s., is kept.
- **Forest-plot caption:** now says the only comparison significant after Holm correction is fixed h = 2, and that the random-horizon intervals include 0: "no demonstrated advantage, but not proof of equivalence".

## 2. Robustness (T2)

The two bullets became two side-by-side cards. Each has a heading, one large number and a short caption. Every number is from the saved results and is already in the written report:

| Card | Large number | Caption | Source |
|---|---|---|---|
| Varies across bandit seeds | −94.8 to −87.9 | LinUCB mean return of the 3 copies. Without long-episode seeds, the gain vs. fixed h = 1 drops from +8.5 to +2.5 | `method_summary.csv`, `long_episode_sensitivity.csv` (report Table 8) |
| Shorter h when unstable | 1.61 vs. 2.20 | mean h, jerkiest vs. smoothest 25% of chunks; 1.51 when falling fastest | `horizon_by_feature.csv` (report §5) |

The second card ends with **Correlation only, not causal.** in red.

## 3. Readability and typography

- **Forest plot:**
  - Band headers: 32 → 36 pt.
  - Column headers: 32 → 34 pt.
  - Ticks and axis label: 32/34 → 35/37 pt.
  - Uses proper minus signs.
  - The CI and Holm-p text stays at 38 pt.
- **Return vs. compute:**
  - Family labels: 34 → 36 pt.
  - Fixed and heuristic labels: 30 → 33 pt.
  - Budget label: 30 → 33 pt.
  - Ticks and axis labels: 32/34 → 35/37 pt.
  - Larger markers.
  - Fewer y ticks (−100, −96, −92) so the axis is less dense.
- **H = 10 plot:**
  - Labels: 32 → 36 pt.
  - Axis text: 35/37 pt.
  - Larger markers and a heavier budget line.
- **Footer:** 27 → 30 pt, so no text on the poster is now below 30 pt.
- **Spacing:** the gap between blocks went from 0.55 in to 0.45 in, to make room for the larger text.
- **Method diagram:** unchanged. A "context: state + chunk features" label was tried; it collided with "discarded", so the v3 diagram was kept.

## 4. T1 results section

- **Fixed vs. random comparisons:** the fixed-schedule rows are blue and the random-horizon rows are orange. These match the two finding cards and the existing band shading.
- **Marker fill shows significance:** only the significant comparison (fixed h = 2) has a filled marker. The other five are hollow.
  - The fixed h = 2 row keeps its yellow highlight and bold text.
  - Non-significant rows are no longer drawn with the same solid marker as the significant one.
- **Unchanged:** all six comparisons, every mean, 95% CI and Holm-adjusted p.

## 5. T4 delayed feedback (validation only)

- **Plot size:** the plot is wider and less empty. The x-axis now runs from 0.42 instead of 0.40, and the markers and labels are larger.
- **Over-budget label:** now reads "over budget (> 0.50 calls/step)", in the empty lower-right corner.
- **Budget line:** drawn darker.
- **Kept:** the grey "Validation only — no held-out test" bar, the 0.50 threshold and the "No H = 10 configuration satisfied the compute budget." line.

## 6. Takeaways

- **The three statements:** the same three conclusions, keeping the v3 wording.
- **Takeaway 2:**
  - Now sits in an orange-outlined panel, with "no demonstrated advantage" in orange.
  - Adds one supporting line: "+3.0 and +2.7 vs. random: not significant."
- **Takeaway 3:** now ends with "(validation only)".
- **Limitation line:** unchanged.

## Checks

- **Page:** 1 page, MediaBox 4320 × 2592 pt (60 × 36 in).
- **Fonts:** Fira Sans only, all embedded, no Type 3.
- **Column bottoms:** A 35.12 in, B 35.33 in, C 35.22 in. All are within the 0.6 in bottom margin.
- **Number checker:** `scripts/check_poster_v4_numbers.py` reports **68 OK, 0 FAIL** (the v3 checker had 59). It now also verifies the Holm p in card 2, the robustness numbers, and the wording of takeaways 2 and 3.
- **Visual review:** the full page plus zoomed crops of columns B and C. Three draft renders were fixed:
  - the diagram label collision;
  - a clipped y-axis label in the return-vs-compute plot;
  - column C overflowing by 3 in, which pushed the footer off the page, and the "over budget" label touching "α = 1".
- **Log:** two overfull-box warnings of at most 12 pt at the column ends. Both were already in v3 and are not visible on the page.
- **Text:** 473 words in total (v3: 453). The extra words are the robustness numbers and the significance labels.
