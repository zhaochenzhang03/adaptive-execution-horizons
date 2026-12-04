# Stage 8 — H = 10 delayed-reward LinUCB: final report

**Outcome: no H = 10 setting passed the pre-registered compute limit on validation, so no winner was
declared. The protocol therefore ended before copy training and before the held-out test. Test seeds
300–329 were never used. Everything below is validation-only (seeds 150–169) and should be read as
exploratory.**

Run 2026-11-30 22:57 – 23:54 PST (VM clock 2026-12-01 03:57 – 04:54 UTC) on a Colab T4, session
`final-project`. Results are in `results/stage8_h10/` on Drive.

## 1. What was fixed before the run (Phases 0–2)

| Item | Value |
|---|---|
| Diffusion policy | Round 2 checkpoint, not retrained; SHA-256 prefix `136290d5` checked at start and recorded in `experiment_config.json` |
| Action chunk / horizons | 8 / {1, 2, 3} |
| Bandit reward | `Y_t` = mean adjusted env reward over the next H = 10 steps − λ/h. A fall counts −10 instead of −100. Terminal windows are zero-padded to 10; truncated windows use the steps that exist. This is `RewardWindowTracker` from Stage 7, unchanged. |
| λ, α grid | 0.025; α ∈ {0.25, 0.5, 1.0} |
| Seeds | train 100–149, validation 150–169, test 300–329 (unused); grid bandit seed 0, copies 1, 2 |
| Selection rule | eligible if validation calls/step ≤ 0.50; among eligible, best mean validation return; deterministic tie-break. If none eligible: report the Pareto alternatives, declare no winner |
| Evaluation reward | unmodified environment return |

CPU tests: 175/175 passed before the GPU run (165 from Stage 7, 10 new in `tests/test_stage8.py`). The
test that covers the no-eligible path is the one that ran for real.

Integrity on the VM: the precheck passed (checkpoint hash prefix matched, no Stage 8 files existed). `init`
froze `experiment_config.json` with code, checkpoint and Stage 7 reference hashes. No Stage 7 file was
written. Every Stage 8 job refuses training or validation seeds in 200–229 or 300–329.

## 2. Validation grid (Phase 3) — the registered result

Each setting was trained for 50 episodes on seeds 100–149, then frozen and evaluated on validation
seeds 150–169. Calls/step is measured (total diffusion calls ÷ total env steps).

| α | mean return | median | SD | calls/step (micro) | calls/step (macro) | total calls | mean length | survived (time limit) | falls | h=1 / h=2 / h=3 share of calls | Pareto | ≤ 0.50? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.25 | −93.67 | −95.93 | 6.9 | 0.782 | 0.816 | 2 330 | 149 | 0 | 20 | 0.83 / 0.05 / 0.12 | no | **no** |
| 0.5 | −105.32 | −98.25 | 10.6 | 0.539 | 0.528 | 1 171 | 109 | 0 | 20 | 0.51 / 0.12 / 0.37 | yes | **no** |
| 1.0 | −83.09 | −89.65 | 30.3 | 0.591 | 0.653 | 5 780 | 489 | 3 | 17 | 0.38 / 0.55 / 0.07 | yes | **no** |

All 60 validation episodes are included. None was excluded, and none ended out of bounds or in success.

**Selection:** no setting met calls/step ≤ 0.50, so `selection_stage8_NO_ELIGIBLE.json` was written
with the Pareto alternatives (α = 0.5 and α = 1.0) and no winner. `selection_stage8.json` does not exist.
The copy, verify and test jobs all require it, so the run stopped there, as the protocol specifies.

Training (50 episodes each): every setting fell in all 50 training episodes. Mean training returns were
−84.9 (α 0.25), −98.8 (α 0.5) and −86.0 (α 1.0). Training calls/step were 0.58, 0.46 and 0.55. α = 0.5
was under 0.50 during training but rose to 0.54 on validation.

Reward bookkeeping: every decision was rewarded exactly once. Windows ended as either full (10 steps) or
fall; there were no truncated windows. Mean window length was 9.3–9.8 steps.

## 3. Exploratory comparison with Stage 7 on the same validation seeds

Stage 7 validation results are read-only: the chosen chunk LinUCB setting plus its two retrained copies,
and the validation baselines. The code, checkpoint and seeds are the same. Paired by environment seed
(n = 20), bootstrap 95% CIs, Wilcoxon p **uncorrected** (exploratory). Δ = H=10 setting − comparator.

| H=10 setting | vs | Δ mean return [95% CI] | wins/losses | Wilcoxon p | Δ calls/step |
|---|---|---|---|---|---|
| α 1.0 | chunk LinUCB (3 copies, mean) | +4.0 [−11.7, 21.0] | 10/10 | 0.81 | +0.14 |
| α 1.0 | uniform random (3 seeds, mean) | +9.2 [−3.2, 23.4] | 12/8 | 0.31 | +0.15 |
| α 1.0 | fixed 2 | +15.3 [2.5, 29.2] | 14/6 | 0.048 | +0.15 |
| α 1.0 | heuristic | +14.3 [2.2, 27.8] | 17/3 | 0.019 | +0.09 |
| α 0.5 | chunk LinUCB | −18.2 [−26.8, −10.7] | 4/16 | 0.0003 | +0.02 |
| α 0.5 | uniform random | −13.1 [−19.5, −7.3] | 3/17 | 0.0001 | +0.02 |
| α 0.25 | chunk LinUCB | −6.5 [−13.1, −1.0] | 8/12 | 0.15 | +0.31 |
| α 0.25 | uniform random | −1.4 [−6.1, 3.6] | 10/10 | 0.65 | +0.31 |

The full table, with all comparators plus leave-one-out, trimmed, winsorized and long-episode sensitivity,
is in `analysis/validation_no_winner/exploratory_paired_h10_settings_vs_stage7.csv`.

Caveats on α = 1.0:

- Its advantage over fixed 2, fixed 3 and the heuristic comes with more diffusion calls per step
  (+0.09 to +0.32). It uses fewer calls only against fixed 1.
- Its 3 survivals (time-limit episodes) drive the SD of 30. Excluding the 12 seeds where any controller
  had a long episode leaves 8 seeds. On those, its difference against every comparator has a CI that
  includes 0.
- Its difference against chunk LinUCB and against uniform random is not distinguishable from zero at
  any level of analysis.

Stage 7 chunk copies on validation varied by 11.8 return between copies (−80.4 to −92.3). The mean
within-seed SD across copies was 23.7. A single H=10 copy per setting therefore cannot be ranked
reliably against them.

## 4. Horizon patterns (exploratory, single bandit seed per setting)

- **α = 0.25** chose h = 1 for 83% of calls. It is almost a fixed-1 controller, hence 0.78 calls/step.
- **α = 0.5** chose longer horizons when the hull angle was large (mean h 2.2 in the top two
  angle quartiles vs 1.5 in the bottom two). In the 5 decisions before a fall it chose *shorter*
  horizons (mean 1.55 vs 1.89 elsewhere).
- **α = 0.25 and 1.0** chose *longer* horizons right before falls (mean h 2.23 and 2.47, vs 1.24 and 1.68
  elsewhere). That is the opposite of the "re-plan more often when in danger" intuition. It is a
  correlation in the 5 decisions before a fall, not a causal finding.
- The leg-contact features fell into one bin, so no contact-dependent pattern can be read from these
  tables.

Tables: `h10_horizon_by_feature.csv`, `h10_pre_fall.csv`.

## 5. Interpretation (Phase 7)

1. **Did H = 10 delayed reward produce an eligible controller?** No. All three α values exceeded 0.50
   calls/step on validation (0.54–0.78).
2. **Is H = 10 better than chunk reward (Stage 7)?** Not established. The only near-competitive setting
   (α 1.0) was not distinguishable from chunk LinUCB on validation (+4.0, CI −11.7 to 21.0). It also used
   more compute, and it is not eligible.
3. **Does H = 10 beat random horizon selection at comparable compute?** No evidence. α 1.0 vs uniform
   random: +9.2, CI includes 0, with 15% more calls. α 0.5, the setting closest to the compute limit, was
   clearly *worse* than random (−13.1, CI −19.5 to −7.3).
4. **Did the bandit learn state-dependent horizons?** The chosen horizons vary with state features, but
   that does not show the dependence helps. No setting beat random selection. The pre-fall pattern
   differs in sign between α values.
5. **Effect of α:** non-monotone. α 0.25 collapsed to mostly h = 1. α 0.5 used the least compute but
   returned the worst. α 1.0 returned the best but its variance is driven by 3 survivals. With one bandit
   seed per α, setting effects cannot be separated from seed effects (Stage 7 copies of one setting differed
   by 11.8).
6. **Compute–return trade-off:** no H=10 setting is on the validation Pareto front once Stage 7 chunk
   LinUCB is included. The Stage 7 chunk copies sit above all H=10 points at similar or lower calls/step.
7. **Held-out (test) conclusions:** none. The test was not run, by protocol.
8. **Robustness:** the exploratory paired differences that favour α 1.0 vanish when seeds with long
   episodes are excluded.
9. **What does the delayed reward change mechanically?** Every decision was rewarded exactly once, and
   windows were nearly always full (mean 9.3–9.8 steps). So the reward signal is well-formed. The
   resulting policies just spent more compute and did not improve return.
10. **Bottom line:** under the pre-registered rule, Stage 8 gives a **null result**. The H = 10
    delayed-reward variant does not produce a compute-eligible LinUCB horizon controller on validation.
    It gives no evidence of improvement over the Stage 7 chunk reward or over random horizon selection.
    The Stage 7 conclusion stands: LinUCB beat fixed horizons but not random horizon selection at
    comparable compute.

### Pre-registered vs exploratory

- **Pre-registered:** the grid itself, the selection rule and its outcome (§2).
- **Not reached:** the pre-registered test analysis (7 Holm-corrected comparisons against the H10 copies).
- **Exploratory (§3–4):** everything else. It is uncorrected and validation-only, and must not be used
  to pick a setting retroactively. Relaxing the 0.50 limit after seeing these numbers would be post-hoc
  tuning.

## 6. Compute

| | Units |
|---|---|
| Balance before Stage 8 | 69.55 |
| Spent on three failed Drive-mount attempts (VM idle while waiting for consent) | ≈ 1.97 |
| Grid + selection + analysis run | ≈ 1.15 |
| Balance after stop | see `morning_summary.md` |

Well within the 10-unit / 5-T4-hour budget. The grid took 56 minutes of T4 time.

## 7. Files (Drive, `results/stage8_h10/`)

- `experiment_config.json` — frozen protocol and hashes
- `A_h10_grid/` — per-setting `train_episodes.csv`, `eval_episodes.csv`, decisions, `bandit_final.npz`,
  `validation_grid_summary.csv` (raw per-episode data)
- `selection_stage8_NO_ELIGIBLE.json` — the registered selection outcome
- `analysis/validation_no_winner/` — exploratory tables, `h10_grid_pareto.png`,
  `validation_return_vs_compute.png` (legend outside the axes), `manifest.json` with SHA-256 of each file
- `stage8_h10_final_report.md`, `morning_summary.md`, `run_log.txt`, `CHANGELOG_stage8.md`

Code on Drive: `run_stage8.py`, `launch_stage8.py`, `analysis_stage8.py` (pre-registered).
`no_winner_validation_stage8.py` was written after the no-eligible outcome to produce the exploratory
validation tables. It reuses `analysis_stage8` functions and changes no registered file.
