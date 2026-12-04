# Push-T benchmark: summary

This is an add-on to *Adaptive Execution Horizons for Diffusion Policies*. The BipedalWalker results, report and posters were not touched. Setup details are in `setup_and_reproducibility.md`. The pre-registered protocol is `final/PROTOCOL.md`, and the λ selection is `final/selection.json`.

**Status:** all stages completed. The final results below come from completed evaluations on all 50 held-out official test seeds. Nothing is preliminary except the pilot, which is labelled as exploratory.

## 1. What was run

| Stage | What | Seeds | Episodes | Output |
|---|---|---|---|---|
| Official check | Unmodified `eval.py`, pretrained checkpoint | 50 test + 6 train | 56 | `official_eval/` |
| A. Smoke | native, fixed 1/2/3, uniform; call counts checked | 0–3 | 20 | `smoke_test/` |
| B. Pilot (exploratory) | Baselines plus LinUCB with λ ∈ {0, 0.5} | train 600–619, eval 500–509 | 130 | `pilot/` |
| C. Grid training | LinUCB with α = 1, λ ∈ {0.25, 0.5, 1.0}, bandit seed 0 | 1000–1029 | 90 | `final/models/` |
| C. Validation | Greedy, frozen bandits | 2000–2024 | 75 + 50 | `final/validation/` |
| C. Selected-λ training | Bandit seeds 1 and 2 with λ = 1.0 | 1000–1029 | 60 | `final/models/a1_l1/` |
| C. Held-out test | 13 controller instances (see section 3) | 4300000–4300049 | 650 | `final/test/` |

- The policy-weight fingerprint (40158.326115) was identical before and after every run.
- Total policy calls in the final test: 70,114.
- Wall-clock: about 5 h for stage C on an Apple M1 Pro (MPS), with jobs overlapping.

## 2. Selection on validation

Validation seeds: 2000–2024, bandit seed 0.

| λ | Score | Success | Calls/step | h counts (1/2/3) |
|---|---|---|---|---|
| 0.25 | 0.857 | 0.52 | 0.395 | 178 / 733 / 1463 |
| 0.5 | 0.880 | 0.44 | 0.369 | 1 / 635 / 1649 |
| **1.0 (selected)** | **0.886** | 0.36 | 0.357 | 0 / 424 / 1828 |

- **Rule:** highest score with calls/step ≤ 0.50. All three λ values qualified.
- **Caution:** the score differences are small for 25 seeds.
- **Selected-λ bandits on validation:**

  | Bandit | Validation score | Calls/step |
  |---|---|---|
  | s0 | 0.886 | 0.357 |
  | s1 | 0.877 | 0.363 |
  | s2 | 0.928 | 0.373 |

- **Matched-mix probabilities** (pooled validation h frequencies of the three bandits): P(h = 1, 2, 3) = (0.000, 0.248, 0.752).

## 3. Held-out test results (50 official test seeds)

**Comparison table** (`final/analysis/comparison_table.md`):

| Controller | Mean score | Std | Success | Calls/step | Relative inference calls | Mean selected h |
|---|---:|---:|---:|---:|---:|---:|
| Native Ta = 8 (official execution) | 0.9107 | 0.2627 | 0.60 | 0.127 | 0.115 | 8.00 |
| Fixed h = 1 | 0.8428 | 0.3175 | 0.36 | 1.000 | 1.000 | 1.00 |
| Fixed h = 2 | 0.8755 | 0.2875 | 0.38 | 0.500 | 0.496 | 2.00 |
| Fixed h = 3 | 0.8522 | 0.3208 | 0.40 | 0.334 | 0.314 | 3.00 |
| Uniform random (3 RNG copies, 150 ep.) | 0.8670 | 0.2885 | 0.41 | 0.502 | 0.480 | 2.00 |
| Matched-mix random (3 copies, 150 ep.) | 0.8653 | 0.3035 | 0.41 | 0.365 | 0.346 | 2.75 |
| **LinUCB, λ = 1 (3 bandit seeds, 150 ep.)** | **0.8593** | 0.3123 | 0.45 | 0.370 | 0.341 | 2.72 |

**Column definitions:**
- **Score:** official Push-T score, the max over the episode of clip(coverage / 0.95, 0, 1).
- **Success:** coverage > 0.95 at some step.
- **Relative inference calls:** total policy calls ÷ fixed h = 1 total calls.

**Per copy:**
- LinUCB s0 / s1 / s2: 0.845 / 0.853 / 0.880.
- Uniform c0 / c1 / c2: 0.862 / 0.888 / 0.851.
- Matched c0 / c1 / c2: 0.847 / 0.869 / 0.880.

The spread between copies (about 0.03) is as large as most of the between-controller differences.

**Paired comparisons** (`final/analysis/paired_stats.csv`):
- LinUCB is pooled over its 3 copies for each seed; the same is done for the random baselines.
- CI: paired bootstrap 95 %. p: two-sided sign-flip permutation test.
- Holm correction is over the 5 registered comparisons. Native is descriptive only.

| LinUCB − baseline | Mean diff | 95 % CI | Wins / losses | p | Holm p |
|---|---:|---|---|---:|---:|
| Fixed h = 1 | +0.016 | [−0.070, +0.103] | 26 / 18 | 0.72 | 1.00 |
| Fixed h = 2 | −0.016 | [−0.055, +0.014] | 20 / 23 | 0.41 | 1.00 |
| Fixed h = 3 | +0.007 | [−0.007, +0.025] | 21 / 18 | 0.45 | 1.00 |
| Uniform random | −0.008 | [−0.037, +0.021] | 23 / 20 | 0.60 | 1.00 |
| Matched-mix random | −0.006 | [−0.033, +0.016] | 22 / 23 | 0.62 | 1.00 |
| Native Ta = 8 (descriptive) | −0.051 | [−0.134, +0.025] | 11 / 34 | 0.22 | – |

- Wilcoxon was the secondary test. It agrees for every registered comparison (all p ≥ 0.33).
- Against native, Wilcoxon gives p = 0.002 (LinUCB loses on 34 of 45 non-tied seeds), while the mean-based sign-flip test gives p = 0.22. This comparison was not registered as a test.

**Figures** (also in `figures/`):
- `fig1_score_vs_compute.png/pdf`
- `fig2_paired_differences.png/pdf`
- `fig3_horizon_distribution.png/pdf`

## 4. Answers to the interpretation questions

1. **Does LinUCB outperform fixed-horizon controllers?**
   No.
   - Its mean score (0.859) is above fixed h = 1 (0.843) and fixed h = 3 (0.852) but below fixed h = 2 (0.876).
   - No difference is significant.
   - Its one clear advantage over fixed h = 2 is compute: 0.370 vs 0.500 calls/step (26 % fewer). Its score is close to fixed h = 3, which uses 0.334.

2. **Does it outperform uniform and matched-mix random selection?**
   **No. LinUCB did not outperform random selection.**
   - It scored 0.008 below uniform random and 0.006 below matched-mix random.
   - Matched-mix uses the same h proportions without looking at the context, and is just as good. So in this experiment, the context did not help.

3. **Are any improvements statistically significant?**
   No.
   - Every registered comparison has Holm p = 1.00, and every 95 % CI contains zero.
   - The CIs are a few hundredths wide. They exclude large effects (for example, an advantage over uniform larger than +0.021) but do not establish equivalence.

4. **How much inference compute is used?**
   - LinUCB: 0.370 policy calls per env step (each call is one 100-step DDPM sampling of the 16-step trajectory). That is 34 % of per-step replanning (fixed h = 1) and 74 % of fixed h = 2.
   - The official execution of all 8 predicted actions uses 0.127 calls/step, about one third of LinUCB, and scores higher.
   - With one call at about 2.8 s at batch size 1 on this machine, compute matters in practice.

5. **Does the best horizon vary meaningfully by state?**
   Only weakly, and the evidence is correlational.
   - The bandits learned context-dependent weights. At test time they chose h = 3 in 72 % of decisions, h = 2 in 28 %, and h = 1 never.
   - The mean chosen h drops from about 2.85 to 2.29 in the quartile where the block is farthest from the goal. It also drops when the predicted chunk is most spread out (2.43) and when current coverage is lowest (2.34) (Fig. 3).
   - However, these state-dependent choices produced no score gain over context-free random mixing with the same proportions. So there is no evidence that the state-dependent choice of h matters for the outcome.

6. **Does the stronger manipulation policy change the BipedalWalker interpretation?**
   It supports the narrower reading in the report.
   - **Original result:** on BipedalWalker, LinUCB beat fixed h = 2 at the same compute (+8.4 return, Holm p = 0.006) but not random selection.
   - **Push-T:**
     - Even the fixed-schedule advantage disappears: LinUCB vs fixed h = 2 is −0.016 [−0.055, +0.014].
     - With a strong policy whose open-loop chunks are reliable, replanning more often than the native 8 steps reduces the score. Native 0.911 vs fixed h = 1 0.843.
     - So the useful range of horizons for this policy is long, not 1–3.
   - **Explanation:** the BipedalWalker gain against fixed schedules may come from that weak policy (it fell in nearly every episode) benefiting from varied replanning. Push-T does not show it.
   - **Conclusion:** neither benchmark shows that the bandit learns *when* to replan better than chance.

7. **What limitations remain?**
   - **Scale:** 50 test seeds, 30 training episodes per bandit, 25 validation seeds, one α, three λ values. The grid used one bandit seed per λ. The validation score differences between λ values (0.857–0.886) are within noise.
   - **Arm set:** h ∈ {1, 2, 3} was kept for comparability with BipedalWalker. The pilot and test show that the relevant range for this checkpoint is longer (up to 8). LinUCB was not tested with longer arms.
   - **Myopic feedback:** the bandit feedback is one-chunk coverage progress, a myopic signal for a long-horizon pushing task. With λ = 1 the compute charge dominates, pushing the bandit towards h = 3.
   - **Common random numbers:**
     - Diffusion noise uses common random numbers (seeded per env seed and call). This makes the comparisons paired and low-variance, but every result is conditional on one noise realisation per seed.
     - Native under the official unseeded runner scored 0.952; this project's seeded native scored 0.911 on the same 50 seeds. The gap (about 0.04) is as large as the between-controller differences, which shows the sampling-noise variance.
   - **Gap to the reported score:** the official checkpoint name reports 0.969; the official `eval.py` reproduction here gave 0.952 (MPS, torch 2.2.2 instead of 1.12.1, shapely 2.0.7 instead of 1.8.4).
   - **Batched training:** bandit training ran up to 10 episodes in parallel per bandit, which is mild delayed feedback.
   - **Low-dim only:** only the low-dim keypoint variant was evaluated. The image-based Push-T was not run.

## 5. Demo videos (`videos/`)

- **Seed rule (fixed before rendering):** the first three official test seeds, 4300000, 4300001 and 4300002. They were not chosen by outcome.
- **Layout:** each video shows, left to right, Fixed h = 2, Uniform random (copy c0) and LinUCB (bandit s0), on the same seed with the same diffusion noise.
- **Overlay:**
  - the red cross is the executed action (official renderer);
  - h of the chunk being executed;
  - policy calls so far;
  - running task score.
- **Rerun check:** each `.txt` next to a video compares the rerun score with the evaluation CSV.

See section 6 for the measured rerun scores.

## 6. Video rerun check

Each video re-executes its episodes from scratch. The rerun scores **match the evaluation CSV exactly** for all 9 episodes.

| Seed | Fixed h = 2 | Uniform c0 | LinUCB s0 |
|---|---|---|---|
| 4300000 | 1.000 (220 steps, 110 calls) | 1.000 (300 steps, 155 calls) | 0.934 (300 steps, 110 calls) |
| 4300001 | 0.946 (300 steps, 150 calls) | 0.995 (300 steps, 148 calls) | 0.957 (300 steps, 125 calls) |
| 4300002 | 0.955 (300 steps, 150 calls) | 0.967 (300 steps, 150 calls) | 1.000 (81 steps, 28 calls) |

- On these three seeds each controller wins once. That is consistent with the null result on all 50 seeds.
- These scores are higher than the test means (about 0.86), because these three seeds happen to be easier. They are not typical.
- **Rendering fix:** the official renderer places the action cross with a hard-coded 96 px scale. At the 256 px video size the cross was therefore misplaced, so `rollout.py` draws the executed action at the correct scale. This affects rendering only; the dynamics are unchanged, and the scores match.

## 7. Exact commands

All commands run from the repository root with the conda env `pusht_dp` and `WANDB_MODE=disabled`. Logs are in `final/logs/` and `pilot/*.log`.

**Official check:**
```bash
cd pusht/third_party/diffusion_policy && python eval.py --checkpoint ../../checkpoints/pusht_lowdim_cnn_epoch0550.ckpt -o ../../../results/pusht/official_eval/run_mps -d mps
```

**Unit tests:**
```bash
python pusht/tests/test_linucb.py
```

**A. Smoke:**
```bash
python pusht/scripts/run_pusht.py eval --out results/pusht/smoke_test/stageA --seeds 0:4 --controllers native,fixed1,fixed2,fixed3,uniform_c0
```

**B. Pilot (exploratory):**
```bash
python pusht/scripts/run_pusht.py eval --out results/pusht/pilot/eval_baselines --seeds 500:510 --controllers native,fixed1,fixed2,fixed3,uniform_c0
python pusht/scripts/run_pusht.py train --out results/pusht/pilot/train --seeds 600:620 --configs "1:0:0;1:0.5:0"
python pusht/scripts/run_pusht.py eval --out results/pusht/pilot/eval_linucb_l0 --seeds 500:510 --controllers linucb_s0 --model-dir results/pusht/pilot/train/a1_l0 --lam 0
python pusht/scripts/run_pusht.py eval --out results/pusht/pilot/eval_linucb_l0.5 --seeds 500:510 --controllers linucb_s0 --model-dir results/pusht/pilot/train/a1_l0.5 --lam 0.5
```

**C. Final, test baselines** (run blind, read only after `selection.json`):
```bash
python pusht/scripts/run_pusht.py eval --out results/pusht/final/test --seeds 4300000:4300050 --controllers native,fixed1,fixed2,fixed3,uniform_c0,uniform_c1,uniform_c2
```

**C. Final, grid training and validation:**
```bash
python pusht/scripts/run_pusht.py train --out results/pusht/final/models --seeds 1000:1030 --configs "1:0.25:0;1:0.5:0;1:1:0" --stream-limit 10
for L in 0.25 0.5 1; do python pusht/scripts/run_pusht.py eval --out results/pusht/final/validation/a1_l$L --seeds 2000:2025 --controllers linucb_s0 --model-dir results/pusht/final/models/a1_l$L --lam $L; done
```

**C. Final, after selection (λ = 1):** bandits s1 and s2, their validation, matched-mix proportions and the test runs.
```bash
bash results/pusht/final/run_after_selection.sh
```

**Analysis:**
```bash
python pusht/scripts/analyze_pusht.py --episodes results/pusht/final/test/episodes.csv --out results/pusht/final/analysis --label "Push-T held-out test (50 official test seeds)" --decisions-dir results/pusht/final/test
```

**Videos:**
```bash
for s in 4300000 4300001 4300002; do python pusht/scripts/make_video.py --seed $s --controllers fixed2,uniform_c0,linucb_s0 --model-dir results/pusht/final/models/a1_l1 --lam 1 --episodes results/pusht/final/test/episodes.csv --out results/pusht/videos/pusht_seed${s}_fixed2_uniform_linucb.mp4; done
```

## 8. Pilot (exploratory, not used for claims)

Seeds 500–509. The pilot showed that shorter h tends to hurt with this checkpoint. Native scored 0.998; fixed h = 1, 2, 3 scored 0.916, 0.922, 0.985; uniform scored 0.991.

| Pilot LinUCB | Score | Calls/step |
|---|---|---|
| λ = 0 | 0.923 | 0.744 |
| λ = 0.5 | 0.970 | 0.372 |

These results motivated excluding λ = 0 (over budget) from the final grid. Details are in `pilot/analysis_lambda*/`.
