# Push-T final experiment: protocol (written before any final-stage run)

Written 2026-12-04, after the smoke test and pilot (`../pilot/`, exploratory) and before any training,
validation or test run of the final stage. Nothing below is changed after test results exist; any
deviation is logged at the end of this file with a reason.

## Fixed components
- Frozen policy: official low-dim Push-T Diffusion Policy CNN checkpoint `epoch=0550-test_mean_score=0.969.ckpt`
  (sha256 `f804e165…bf876`), EMA weights, DDPM with 100 inference steps, To = 2, prediction horizon 16, native Ta = 8.
- Env: official `PushTKeypointsEnv` (legacy = True, keypoint visible rate 1.0), 300-step limit, success = coverage > 0.95.
- Task score (primary metric): official max over the episode of clip(coverage / 0.95, 0, 1). Success rate is secondary.
- Arms: h ∈ {1, 2, 3}. The first h of the 8 executable actions are run; the rest are discarded.
- Context: 12 dimensions (`pusht/ahpusht/envs.py`, `FEATURE_NAMES`).
- Bandit feedback (reward shaping, used ONLY for bandit training):
  y = 100 · (r_end − r_start) / n_exec − λ / h.
  - r is the env reward, i.e. clip(coverage / 0.95, 0, 1).
  - n_exec is the number of steps actually executed (fewer than h only if the episode ends inside the chunk).
- Diffusion noise: common random numbers. The k-th call of the episode with env seed e uses noise seed e·1000 + k, for every controller.

## Seeds (disjoint)
| Use | Env seeds |
|---|---|
| Smoke test / pilot (exploratory, done) | 0–3, 500–509 (eval), 600–619 (pilot bandit training) |
| Bandit training | 1000–1029 (30 episodes per bandit, each bandit in its own seeded order) |
| Validation (selection, matched-mix proportions) | 2000–2024 (25 seeds) |
| Held-out test | 4300000–4300049 (the 50 official test seeds of this checkpoint's config) |

## Selection (validation only)
- **Grid:** α = 1 (the BipedalWalker selection; no α sweep, to save compute), λ ∈ {0.25, 0.5, 1.0}.
  - λ = 0 is excluded because in the pilot it used 0.71 calls/step, over budget.
- **Grid runs:** one bandit (seed 0) per λ is trained on the training seeds, then evaluated greedily (frozen) on the validation seeds.
- **Compute budget:** 0.50 policy calls per env step. This keeps the BipedalWalker rule, so fixed h = 2 (≈0.50) is the matched-compute fixed baseline.
  - Note: the official native execution (Ta = 8) uses only ≈0.13 calls/step, cheaper than every h ∈ {1, 2, 3} controller. It is reported as a reference, not as the budget.
- **Rule:** choose the λ with the highest mean validation score among those with validation calls/step ≤ 0.50. Ties (equal to 4 decimals) go to the lower calls/step.
- **After selection:**
  - bandit seeds 1 and 2 are trained with the selected (α, λ) and evaluated on validation;
  - the matched-mix proportions are the pooled validation horizon frequencies of the 3 bandits.

## Held-out test
- **Controllers:** run on all 50 test seeds:
  - fixed h = 1, 2, 3;
  - native Ta = 8;
  - uniform random (RNG copies c0–c2);
  - matched-mix random (c0–c2);
  - LinUCB (bandit seeds s0–s2, frozen, greedy).
- **Ordering:** baselines that do not depend on the LinUCB selection may run concurrently with training and validation. Their results are not read until the selection above is recorded in `selection.json`.
- **Analysis:** `pusht/scripts/analyze_pusht.py`.
  - Per-seed pooling over copies.
  - Paired bootstrap 95% CI (20,000 resamples).
  - Two-sided paired sign-flip permutation test, with Wilcoxon as a secondary check.
  - Holm correction over {fixed1, fixed2, fixed3, uniform, matched}. Native is descriptive only.

## Deviations
- None in seeds, selection rule, controllers or statistics.
- Process note: the test baselines finished while the bandits were training. Their results were read only after `selection.json` was written.
- After the test analysis, only figure cosmetics changed: two-line titles and one label offset in `analyze_pusht.py`. No numbers or tests changed.
