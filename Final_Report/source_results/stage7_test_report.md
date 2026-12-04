# Stage 7 held-out test report (seeds 200–229)

Run on 2026-11-28 on a Colab T4, after your approval. This is the first and only time these seeds were used.
Nothing was tuned on them: λ = 0.025, α = 1.0, the three LinUCB copies and the matched-mix
proportions all come from `A_grid/selection.json` and `C_retrain/`, which were fixed before the test.

## Bottom line

- **LinUCB beats the fixed horizons and the tilt heuristic, modestly.** Pooled over its 3 copies, it
  scores +6 to +8.5 return points per episode better than each of them. All four 95% intervals exclude zero, and the result holds when
  seeds with unusually long episodes are removed, except against fixed_1. After Holm correction over the
  six registered comparisons, only the difference against fixed_2 is significant on the Wilcoxon test (p = 0.006).
- **LinUCB does not detectably beat random horizon choice at comparable compute.** Against uniform random
  (same compute, 0.503 calls/step) it scores +3.0 [−2.7, +8.6]. Against matched-mix random (same validation horizon mix) it scores
  +2.7 [−4.3, +9.2]. Holm p = 0.43 for both.
- **The three LinUCB copies behave differently.** Copy s0 (the selected one) is clearly better than the fixed controllers,
  s1 is noisy, and s2 is indistinguishable from random.
- **No method finished the course.** 387 of 390 episodes ended in a fall or out of bounds. Three random-controller
  episodes reached the 1600-step time limit; none of them were LinUCB.

Interpretation: on this policy, **varying the execution horizon helps compared with any fixed horizon, but the
data do not show that choosing it from the state adds anything beyond the right random mix.** An advantage
over random larger than about 9 points per episode is ruled out by the upper bound of the confidence interval. A smaller one can't be excluded with 30 seeds.

## 1. What ran

| Item | Value |
|---|---|
| Group | `results/stage7/D_test/` (new; resumable, with per-episode commits) |
| Methods | fixed_1, fixed_2, fixed_3, heuristic, uniform random × controller seeds 0–2, matched-mix random × 0–2, LinUCB × bandit seeds 0–2 (frozen) |
| Episodes | 13 × 30 = **390**, all present exactly once; 0 errors; 1 h 20 min |
| Integrity checks | All 9 Stage 7 code files match the local hashes. Checkpoint `136290d5…` unchanged. `selection.json` identical to the post-Phase-C copy. The 3 `bandit_final.npz` hashes match the run config. The test matched mix equals `selection.json` |
| Analyses | Registered: `analysis/test_v1/` (unchanged `analysis_stage7.py`). Supplement: `analysis/test_v1_supplement/` (new `test_report_stage7.py`: per-copy, long-episode and compute analyses) |
| Compute | 1.7 units for this session (71.33 → 69.65); about 6.3 units across today's whole Stage 7 run |

## 2. Results per method

"Survived" means the episode reached the 1600-step time limit without falling. No episode succeeded (reached the end of the course).
A long episode is one with ≥ 400 steps or survival.

| Method | Mean return | Median | Std | Survived | Mean / median length | Total calls | Calls/step | Long episodes |
|---|---|---|---|---|---|---|---|---|
| fixed_1 | −99.50 | −86.95 | 15.58 | 0/30 | 124.9 / 135 | 3,746 | 1.000 | 0 |
| fixed_2 | −99.41 | −97.34 | 4.78 | 0/30 | 194.9 / 135.5 | 2,931 | 0.501 | 2 |
| fixed_3 | −97.50 | −97.48 | 0.40 | 0/30 | 102.0 / 104 | 1,031 | 0.337 | 0 |
| heuristic | −97.20 | −97.33 | 0.64 | 0/30 | 92.0 / 90.5 | 1,565 | 0.567 | 0 |
| uniform random c0 / c1 / c2 | −93.77 / −96.32 / −91.71 | | | 0 / 0 / 2 | 133.7 / 133.3 / 238.4 | | 0.508 / 0.502 / 0.500 | 0 / 0 / 3 |
| **[uniform random], 90 episodes** | **−93.93** | −96.76 | 16.32 | 2/90 | 168.5 / 119.5 | 7,622 | **0.503** | 3 |
| matched mix c0 / c1 / c2 | −88.59 / −96.39 / −96.11 | | | 0 / 0 / 1 | 165.2 / 138.8 / 186.4 | | 0.464 / 0.456 / 0.457 | 1 / 1 / 2 |
| **[matched mix], 90 episodes** | **−93.70** | −96.96 | 17.26 | 1/90 | 163.5 / 111 | 6,758 | **0.459** | 4 |
| LinUCB s0 (selected) | −87.91 | −94.50 | 17.70 | 0/30 | 140.8 / 129.5 | 1,852 | 0.438 | 2 |
| LinUCB s1 | −90.20 | −87.64 | 26.62 | 0/30 | 253.7 / 191 | 3,920 | 0.515 | 4 |
| LinUCB s2 | −94.80 | −95.93 | 11.74 | 0/30 | 147.7 / 123.5 | 2,408 | 0.543 | 1 |
| **[LinUCB], 90 episodes** | **−90.97** | **−94.50** | 19.65 | 0/90 | 180.7 / 146 | 8,180 | **0.503** | 7 |

![Return vs compute](analysis/test_v1_supplement/test_return_vs_compute.png)
In the plot, orange is LinUCB, blue uniform random and green matched-mix random. Stars are the 3-copy means; dots are single copies.

## 3. Pre-registered comparison (LinUCB pooled, paired by seed, n = 30)

Copies are averaged per env seed before pairing. The CI is a 10,000-sample bootstrap of the mean paired difference.
p is the Wilcoxon signed-rank test, Holm-corrected over the 6 comparisons.

| LinUCB minus | Mean diff | 95% CI | Median diff | Wins/30 | Raw p | Holm p |
|---|---|---|---|---|---|---|
| fixed_1 | +8.53 | [+2.54, +14.58] | +10.80 | 19 | 0.011 | 0.057 |
| fixed_2 | +8.44 | [+4.50, +12.73] | +5.11 | 22 | 0.001 | **0.006** |
| fixed_3 | +6.53 | [+2.19, +11.07] | +4.49 | 20 | 0.017 | 0.070 |
| heuristic | +6.23 | [+1.93, +10.80] | +3.41 | 19 | 0.035 | 0.104 |
| uniform random | +2.96 | [−2.72, +8.64] | +5.61 | 17 | 0.339 | 0.426 |
| matched mix | +2.73 | [−4.32, +9.20] | +3.48 | 20 | 0.213 | 0.426 |

Survival (McNemar on time-limit survival): p = 1.0 for every comparison. Too few survivals to test.

## 4. Each LinUCB copy on its own

Same test as §3, with only that copy as LinUCB. Holm-corrected within each copy.

| Copy | vs fixed_1 | vs fixed_2 | vs fixed_3 | vs heuristic | vs uniform | vs matched mix |
|---|---|---|---|---|---|---|
| **s0** (selected) | +11.6 [4.9, 18.9] p=.019 | +11.5 [6.3, 18.0] p<.001 | +9.6 [4.2, 16.4] p<.001 | +9.3 [3.8, 16.2] p<.001 | +6.0 [−0.7, 14.0] p=.35 | +5.8 [−2.1, 14.5] p=.35 |
| s1 | +9.3 [−0.1, 19.1] p=.38 | +9.2 [0.5, 18.6] p=.38 | +7.3 [−1.7, 17.1] p=.66 | +7.0 [−1.9, 16.8] p=.66 | +3.7 [−5.8, 13.9] p=1 | +3.5 [−7.1, 14.5] p=1 |
| s2 | +4.7 [−2.2, 12.2] p=1 | +4.6 [1.0, 9.4] p=.031 | +2.7 [−1.1, 7.1] p=.028 | +2.4 [−1.4, 6.9] p=.079 | −0.9 [−6.2, 4.7] p=1 | −1.1 [−7.2, 4.8] p=1 |

- Every copy has a positive mean difference against every fixed controller and the heuristic. Only s0's differences are consistently significant.
- s0's median difference against uniform random is −0.2, so its mean advantage over random comes from a few seeds.
- s1 has the highest median return (−87.6) but also the largest spread, and its intervals are wide.
- The copies' horizon mixes on the test differ a lot: s0 is h1/h2/h3 = 22/27/51%, s1 is 31/44/25%, s2 is 38/41/22%.
  The weights they learned differ too (`test_v1/linucb_weights.csv`). The bandit setting is not
  stable across training seeds, so any claim should be about the pooled family rather than any one copy.

## 5. Comparable compute: LinUCB vs uniform and matched-mix random

Calls/step difference: paired per seed, LinUCB minus random, mean with 95% CI.

| LinUCB | vs | LinUCB calls/step | Random calls/step | Calls/step diff [CI] | Return diff [CI] | Wins |
|---|---|---|---|---|---|---|
| pooled | uniform | 0.503 | 0.503 | −0.000 [−0.015, +0.014] | +2.96 [−2.72, +8.64] | 17/30 |
| pooled | matched mix | 0.503 | 0.459 | +0.044 [+0.031, +0.057] | +2.73 [−4.32, +9.20] | 20/30 |
| s0 | uniform | 0.438 | 0.503 | −0.095 [−0.117, −0.070] | +6.02 [−0.71, +14.01] | 15/30 |
| s0 | matched mix | 0.438 | 0.459 | −0.050 [−0.072, −0.027] | +5.79 [−2.13, +14.48] | 17/30 |
| s1 | uniform | 0.515 | 0.503 | +0.015 [−0.011, +0.040] | +3.74 [−5.80, +13.89] | 16/30 |
| s1 | matched mix | 0.515 | 0.459 | +0.059 [+0.035, +0.083] | +3.50 [−7.14, +14.45] | 16/30 |
| s2 | uniform | 0.543 | 0.503 | +0.061 [+0.042, +0.079] | −0.87 [−6.24, +4.73] | 14/30 |
| s2 | matched mix | 0.543 | 0.459 | +0.106 [+0.086, +0.124] | −1.10 [−7.22, +4.79] | 17/30 |

- **Uniform random is the exact compute match for the pooled LinUCB family** (0.503 vs 0.503).
  At equal compute, LinUCB is not better by a detectable margin.
- **Matched-mix random uses about 9% fewer calls than pooled LinUCB.** The mix came from s0's validation
  decisions, as registered, and s1 and s2 use more short horizons on the test. Even with that extra compute, pooled LinUCB
  is not detectably better. The fairest single comparison is **s0 vs matched mix**, since s0 is the copy the mix came from. There
  s0 uses *less* compute (0.438 vs 0.459) and scores +5.8, but the CI includes 0 [−2.1, +14.5] and it wins 17 of 30.
- Matched-mix random reproduced its target: realized h1/h2/h3 was 28–30% / 23–24% / 46–48%, against
  the target of 28.7 / 24.5 / 46.9% (`horizon_mix_check.csv`).
- Matched-mix and uniform random are nearly identical in return (−93.7 vs −93.9). Which random mix is used doesn't
  seem to matter; that the horizon varies seems to be what helps.

## 6. Sensitivity to unusually long episodes

Seeds with at least one long episode (≥ 400 steps or survival) from any method: **12 of 30**
(201, 202, 205, 207, 210, 211, 212, 215, 218, 220, 227, 229). In the table below, every method loses these seeds together, so the remaining 18 stay paired.

| LinUCB pooled minus | All 30 seeds | Excluding the 12 seeds [CI] | Median, excluding | Trimmed 10% | Leave-one-out min | Top-3 seeds' share |
|---|---|---|---|---|---|---|
| fixed_1 | +8.53 | +2.54 [−4.19, +9.33] | +1.47 | +8.30 | +7.20 | 43% |
| fixed_2 | +8.44 | +7.88 [+3.33, +12.58] | +5.11 | +7.78 | +7.56 | 35% |
| fixed_3 | +6.53 | +6.71 [+1.69, +11.82] | +6.72 | +6.09 | +5.74 | 44% |
| heuristic | +6.23 | +6.51 [+1.50, +11.58] | +6.38 | +5.69 | +5.42 | 46% |
| uniform random | +2.96 | +4.19 [−1.84, +10.04] | +6.35 | +2.69 | +1.82 | **108%** |
| matched mix | +2.73 | +5.15 [−0.17, +10.51] | +4.01 | +4.10 | +1.56 | **115%** |

- **The advantage over fixed_2, fixed_3 and the heuristic is not caused by long episodes.** It is the same size
  on the 18 ordinary seeds. LinUCB's typical episode simply ends with a slightly better return: median −94.5 vs about −97.3. It also lasts longer
  (median 146 steps vs 90–136).
- **The advantage over fixed_1 depends on long episodes**, falling to +2.5 with a CI that includes 0.
- **Against random**, the three best seeds account for more than 100% of the mean difference. On the
  ordinary seeds LinUCB's edge is slightly larger (+4 to +5) but still not significant; the matched-mix CI only just reaches 0 (−0.17).
  This is suggestive at best. It is a secondary analysis that was not pre-registered.
- Per-copy versions of this table are in `analysis/test_v1_supplement/long_episode_sensitivity.csv`.

## 7. State-dependent horizon choice on the test (8,180 LinUCB decisions)

These patterns repeat the validation findings almost exactly:

- **Fast downward vertical velocity → short horizon:** mean horizon 1.51 (72% h1) in the lowest vel_y quartile vs 2.07–2.21 elsewhere.
- **Jerky or spread-out planned chunk → short horizon:** the top chunk-jerk quartile gives 1.62 (65% h1) vs 2.20; the top chunk-spread quartile gives 1.76 vs 2.21.
- **Fast rotation → short horizon:** the top |angular velocity| quartile gives 1.76 vs 2.01–2.13.
- **Hull tilt does not matter:** 1.96–2.06 across quartiles.
- **Last 5 decisions before a fall:** 1.84 vs 2.00 otherwise.
- **Agreement with the tilt heuristic:** 46%.

So the bandit does respond to the state in a consistent way, shortening the horizon when the walker or its plan
looks unstable. That behaviour just doesn't translate into a detectable return gain over random mixing.
These are associations along the bandit's own trajectories, not causal effects.

## 8. Validation vs. test

| LinUCB pooled minus | Validation (20 seeds) | Test (30 seeds) |
|---|---|---|
| fixed_1 | +17.5 | +8.5 |
| fixed_2 | +11.3 | +8.4 |
| fixed_3 | +10.4 | +6.5 |
| heuristic | +10.3 | +6.2 |
| uniform random | +5.2 | +3.0 |

All effects shrank on the test, as expected after selecting on the validation seeds. Their direction did not change.

## 9. Limitations

1. 30 seeds give limited power. Differences of about 3 points against random cannot be detected; differences above about 9 are ruled out.
2. The matched mix represents copy s0 only. s1 and s2 use more compute than the matched-mix baseline.
3. Every episode ends in a fall or at the time limit, so "survival" is rare and success never happens. Return differences
   mostly reflect how far and how cleanly the walker gets before falling.
4. One diffusion checkpoint, one environment and one bandit design. The copies' instability suggests the
   LinUCB features or the reward is noisy.
5. §6 and the per-copy tests in §4 are supplementary, not pre-registered. Only §3 is the registered analysis.

## 10. Files (`results/stage7/`)

| Path | Contents |
|---|---|
| `D_test/` | 390 test episodes, per-decision logs, `config.json` (selection hash, matched mix, state hashes), `GROUP_DONE.json` |
| `analysis/test_v1/` | Registered analysis: `method_summary.csv`, `paired_comparisons.csv`, `horizon_by_feature.csv`, `pre_fall_horizons.csv`, `heuristic_agreement.json`, `linucb_weights.csv` |
| `analysis/test_v1_supplement/` | `test_summary_all_methods.csv`, `paired_pooled_and_per_copy.csv`, `linucb_vs_random_compute_matched.csv`, `long_episode_sensitivity.csv`, `long_episodes.csv`, `horizon_mix_check.csv`, `per_seed_returns.csv`, `per_seed_steps.csv`, `test_return_vs_compute.png`, `manifest.json` |
| `stage7_test_report.md` | This report |

Not run: the H = 10 experiment (`docs/PHASE_E_H10_PLAN.md`), waiting for your approval.
