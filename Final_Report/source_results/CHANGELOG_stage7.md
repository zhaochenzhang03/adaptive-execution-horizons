# Stage 7 code change log

All changes are to Stage 7 files only. No Stage 4–6 file, checkpoint or dataset was modified.

| When (local) | File | Change | Why | Tests |
|---|---|---|---|---|
| 2026-11-27 | `run_stage7.py`, `analysis_stage7.py`, `launch_stage7.py` | `consume_stage7_env()`: read and remove every `STAGE7_*` variable at start of each run | `colab exec --env` values persist in the kernel; a leaked `STAGE7_RESUME=1` changed a later smoke-test call | new test `test_stage7_env_vars_do_not_leak_between_calls`; 161/161 pass |
| 2026-11-27 night | `validation_analysis_stage7.py` (new) | Phase D validation-only analysis: grid table, comparison table, paired tests, Pareto plot, horizon and chunk analyses, long episodes, learned weights; refuses test seeds | Phase D deliverable | `tests/test_validation_analysis.py` (A→B→C→D end-to-end on the fake walker); 163/163 pass |
| 2026-11-27 night | `launch_stage7.py` | `STAGE7_ENTRY=validation` entry point; unknown entries rejected | run Phase D through the launcher | syntax check |
| 2026-11-27 night | `verify_bandit_states_stage7.py` (new) | Phase C check that the 3 selected bandits load, match `selection.json`, and act deterministically when frozen | Phase C step 7 | syntax check (needs real results to run) |
| 2026-11-27 (before Phase A) | `run_stage7.py` | `selection.json` now also stores SHA-256 of the grid group config, the chosen setting config and its `bandit_final.npz`, plus the code hashes, checkpoint name/hash, train and validation seeds | requested integrity record for the selection | `test_select_rule_pareto_and_single_use` extended; 161/161 pass |
| 2026-11-28 (before the held-out test) | `test_report_stage7.py` (new) | Supplementary held-out-test analysis: each LinUCB copy separately, LinUCB vs uniform/matched-mix random at comparable compute, long-episode sensitivity, matched-mix check, test plot. Refuses non-test seeds, incomplete results, changed bandit states, and existing output folders. The registered `analysis_stage7.py` is unchanged | requested per-copy, compute and long-episode analyses | `tests/test_test_report.py` (test-phase end-to-end on the fake walker); 165/165 pass |

## SHA-256 of the current local Stage 7 files (all on Drive as of 2026-11-28)

```
ea7c87aebd52e68a2c4a2fe1f9436a6471b2b3291ae842249ea09eb42ce9f9ec  controllers_stage7.py      (on Drive, unchanged)
b6b395669adf76b3a1eeff7dd4484eff028544f3b2fb76b406c3cfcaf8d05ef3  reward_windows.py          (on Drive, unchanged)
990a33dd8f6e3441aee410522c20e9675972fd76122e727449508468a4dec0cf  stage7_evaluator.py        (on Drive, unchanged)
4018676dac697aebd052c24ff5679d15f569d2d14e15bc231f3a6d3760ac35b5  run_stage7.py              (on Drive)
0c2f5fb966e578461bd81d139b1aaaf362e0163ef1a81e4a32cf50553db9c409  analysis_stage7.py         (on Drive, unchanged)
1825ee9a4996e2ddaa780d4043ef84ba225b8b1573f95e3922df585c0e028d22  validation_analysis_stage7.py (on Drive)
7e437f2f2e0e2194a1dadfbdf407cb575c6d743dbd435b054de941b3e05bc64c  launch_stage7.py           (on Drive)
56a85c712e459191567a6760bf673838a878e9b6f2544fda8f5695a1bb848c7f  verify_bandit_states_stage7.py (on Drive)
8f0b4c3c60a0895aadd53ca3a3f84ea2b966fcf7707de462e5831260ec36080c  test_report_stage7.py      (on Drive)
```
