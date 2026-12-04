# Stage 8 (H = 10) code change log

No Stage 4–7 file, checkpoint, dataset, selection or registered analysis is modified. Stage 8 adds new
files only and writes only under `results/stage8_h10/`.

| When (local) | File | Change | Why | Tests |
|---|---|---|---|---|
| 2026-11-29 | `run_stage8.py` (new) | Stage 8 runner wrapping the unchanged `run_stage7.py`: frozen `experiment_config.json` (protocol + SHA-256 of code, checkpoint and the Stage 7 reference files); jobs `init`, `grid`, `select`, `copies`, `verify`, `test`; training/validation refuse seeds 200–229 and 300–329; test accepts exactly 300–329 and needs selection + verified states; test evaluates 3 H10 copies, 3 Stage 7 chunk copies, uniform random, matched mix from H10 validation, matched mix from the Stage 7 selection, fixed 1/2/3, heuristic | Stage 8 protocol | `tests/test_stage8.py` |
| 2026-11-29 | `launch_stage8.py` (new) | Launcher for `colab exec`; `STAGE8_ENTRY=analysis` runs the analysis | run Drive copy of the code | — |
| 2026-11-29 | `analysis_stage8.py` (new) | Validation analysis (grid, copies, window bookkeeping, comparison with Stage 7 validation results read-only) and test analysis (pre-registered 7 comparisons with Holm, exploratory per-copy, chunk replication, long-episode and leave-one-out sensitivity, compute, horizon patterns, plots) | Stage 8 deliverables | `test_analysis_validation_and_test` |
| 2026-11-29 | `tests/test_stage8.py` (new) | 10 tests: full fake pipeline, test guards, seed guards, protocol values, code/Stage 7 change refusal, grid and test interrupt/resume equal uninterrupted, no-eligible path, env-var consumption, analysis | Phase 1 | 175/175 pass (165 Stage 7 + 10 Stage 8) |

Known limitation of the reused H=10 reward (unchanged from Stage 7, documented in `reward_windows.py`):
overlapping windows, delayed feedback, credit shared with later decisions, truncated-window averaging,
zero-padding after terminal states.

## Run outcome and post-selection addition (2026-11-30)

| When (local) | File | Change | Why | Tests |
|---|---|---|---|---|
| 2026-11-30 23:58 | `no_winner_validation_stage8.py` (new) | Exploratory validation-only analysis for the pre-registered no-eligible outcome; reuses `analysis_stage8` functions; writes only `results/stage8_h10/analysis/validation_no_winner/`; refuses if a selection exists or the folder is non-empty | Selection found no setting with calls/step ≤ 0.50, so the registered validation analysis (which needs `selection_stage8.json`) cannot run | run on the real grid results; no registered file changed |
