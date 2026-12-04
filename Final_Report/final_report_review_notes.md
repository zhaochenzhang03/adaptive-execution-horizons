# Final report review notes (prioritised)

Draft: `main.pdf`, 18 pages, built 2026-11-30. Number check: `scripts/verify_numbers.py` reports 292/292 OK.

## Critical: check before submitting

1. **Course format requirements.** No 10-703 final-report instructions were found locally. Page limit, template, required sections and anonymity are therefore **unverified**. If there is a page limit (for example 8 pages plus references), move Table 5 rows s0–s2, Figs 5–6 and Section 6's compute-matched paragraph to the appendix. The body currently runs from page 1 to page 15.
2. **Author block.** The name is taken from the midway report. Add your Andrew ID, any teammates and the course or team number if required.
3. **Raw episode files were not re-verified.** Every number comes from the saved analysis CSVs (local copies of the Drive results). Drive was not reachable overnight. If you want end-to-end certainty, re-run `analysis_stage7.py` on Drive, read-only, and diff its output against `test_v1_copy/`.
4. **Appendix A numbers** (Stage 3–5, data sizes, validation loss 0.0174, Stage 6 pilot) were transcribed from the midway report and earlier Drive reads. Spot-check them against the Drive CSVs.
5. **Midway-report citation of Chi et al. lists R. Tedrake.** The RSS 2023 record does not. The final `refs.bib` follows the RSS record. Make sure no other document still uses the old author list.
6. **Read the framing in the Abstract and Conclusion.** The paper says the bandit was reliably better only than fixed h=2, showed no reliable advantage over random selection (not equivalence), and that Stage 8 has no test. Confirm that you agree with this wording. It must not be strengthened.

## Important, but not blocking

7. **The pooled bandit's compute is just above the limit:** 0.509 on validation and 0.503 on test. The selection used copy s0 (0.461). The paper states this and keeps the registered procedure.
8. **Fixed h=2 shows 0.501 calls per step (micro),** not 0.50, because the last chunk of an episode is cut short. This is explained in Section 3.2.
9. **The Stage 6 pilot used validation seeds 150–159** before the Stage 7 protocol was fixed. This is disclosed in the Limitations and in Appendix A.
10. **Wall-clock time was not measured.** Cost is calls per step, and 1 call = 50 DDIM iterations. This is stated in Sections 3.1 and 8.
11. **One LinUCB episode (copy s2) ended out of bounds,** not in a fall. One uniform-random and one matched-mix episode did the same. This is in the Table 5 caption.
12. **Fig. 4:** one uniform-random point (c0) is hidden behind its family star. This is stated in the caption.
13. **Heuristic agreement of 46%** comes from `heuristic_agreement.json`, which also reports `n_clipped = 28`. I did not interpret that field.

## Optional polish

14. Figs. 2, 4 and 7 have small fonts at 0.82 linewidth. Consider full width if space allows.
15. Fig. 1 uses DejaVu Sans while the text uses Charter. The style is consistent across Figs. 1–7, but you may prefer a matching serif font.
16. The evidence-tier tags trigger a harmless font-substitution warning (bold sans → medium sans).
17. You could add a short "Contributions" or "Acknowledgements" section if the course asks for one.
18. Section 7's explanation of why α = 0.25 prefers h = 1 is a plausible reading, not a tested claim. It is worded as such.

## Resolved during drafting

- Fig. 1 was drawn and fixed three times: label collisions, the A_t arrow route, the argmax subscript and formula line spacing. It distinguishes the prediction horizon (8), the execution horizon (1–3) and the feedback horizon (chunk vs. H = 10), and it shows overlapping windows without implying 10 executed actions.
- Equations were checked against the code: features (`linucb_controller.features`), LinUCB score and update, the chunk reward, the window reward with D = H or n, and the micro calls/step.
- The pre-fall analysis is defined as the last 5 decisions of falling episodes (`analysis_stage7.pre_fall_horizons`). The text was corrected to say so.
- A Table 8 CI bound was corrected from 10.04 to 10.03 (file value 10.0348). The earlier summary had rounded it wrongly.
- A wrong hash prefix for `linucb_controller.py` was fixed in Appendix C.
- Overfull boxes and hyperref PDF-string warnings were removed.

## Not done (by design)

- No GPU runs and no new experiments. Checkpoints, raw results, `selection.json` and the earlier reports and figures were not modified.
- Stage 8 is not presented as tested. Test seeds 300–329 were never used.
