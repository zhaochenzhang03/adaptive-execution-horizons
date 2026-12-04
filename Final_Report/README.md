# Final report: Adaptive Execution Horizons for Diffusion Policies

This folder is a draft of the 10-703 final report. It was built overnight on 2026-11-30 from saved results only. No experiment was run, and no existing file was modified.

## Contents

| Path | What it is |
|---|---|
| `main.tex`, `main.pdf` | The report: 18 pages (body about 14, references, appendices A–C) |
| `refs.bib` | 21 references, each checked against a primary record (see `references_verification.md`) |
| `figures/fig1_framework.{pdf,png}` | New schematic, drawn by `scripts/make_fig1_framework.py` (no data) |
| `figures/fig2…fig7_*.{pdf,png}` | Byte-identical copies of `../final_report/figures/` (made by `../final_report/make_figures.py`). The originals are untouched. |
| `scripts/verify_numbers.py` | Re-reads the saved CSV/JSON results and checks 292 numbers quoted in the paper. Log: `data/verify_numbers.log` (292 OK, 0 failed). |
| `data/stage3_5_development.csv` | Stage 3–5 numbers for Appendix Table 7, transcribed from the Drive CSVs (Drive was not re-read overnight) |
| `data/latex_build.log`, `data/sha256_deliverables.txt` | Build log and hashes of the deliverables |
| `final_report_review_notes.md` | Prioritised checklist: critical and optional items |

## Build

```
latexmk -pdf main.tex
```

Alternatively, run `pdflatex main`, then `bibtex main`, then `pdflatex main` twice. On Overleaf, upload `main.tex`, `refs.bib` and `figures/` and use pdfLaTeX. Packages: `charter`, `natbib`, `titlesec`, `booktabs`, `enumitem`, `microtype` and `hyperref`, all standard in TeX Live. The build ends with no errors, no undefined references and no overfull boxes. One harmless font-substitution warning remains: bold sans-serif in the evidence-tier tags.

Regenerate Figure 1 with `python scripts/make_fig1_framework.py` (needs matplotlib). It refuses to overwrite, so delete the old outputs first. Check the numbers with `python3 scripts/verify_numbers.py` (standard library only).

## Sources (all read-only)

The paths below are relative to `stage7/`.

| Evidence | Files |
|---|---|
| Stage 7 test (T1/T2) | `test_v1_copy/test_v1/*.csv`, `test_v1_copy/test_v1_supplement/*.csv` |
| Stage 7 validation and selection (T3) | `validation_v1_copy/grid_summary.csv`, `validation_comparison.csv`, `paired_vs_baselines.csv`, `selection.json` |
| Stage 8 (T4, validation only) | `stage8_h10/plots/h10_grid_validation.csv`, `exploratory_paired_h10_settings_vs_stage7.csv`, `stage8_h10/stage8_h10_final_report.md` |
| Method | `../stage6/linucb_controller.py`, `stage7_evaluator.py`, `reward_windows.py`, `controllers_stage7.py`, `run_stage7.py`, `analysis_stage7.py` |
| Development (T4) | midway report, Stage 3–6 results (see `data/stage3_5_development.csv`) |

These are local copies of `results/stage7` and `results/stage8_h10` on Google Drive.

## Full SHA-256 hashes (from `selection.json`)

```
checkpoint diffusion_policy_dagger_round2.pt  136290d5323f102b9fbe83330140fe7755cd7bfb71aca2eae40e0b251e580257
controllers.py          9cf74ad78b6a50dcc6cd1e58ef098768996706f7fb6f41e833d52a464c04c6d7
controllers_stage7.py   ea7c87aebd52e68a2c4a2fe1f9436a6471b2b3291ae842249ea09eb42ce9f9ec
diffusion_model.py      70303b19d3bb43b57848a9d41807c63eea68f24a05c0823f7fc6ddbd5e816825
diffusion_policy_v2.py  3e12ea7c1ac213c2489edf5f4c6ff0ed536e076c6f62289af122f6e8fbce032b
linucb_controller.py    fb7f9bd658189ffc7e67e100f2c9ca8f4b39683a4127a94ac66d96f2163addf7
reward_windows.py       b6b395669adf76b3a1eeff7dd4484eff028544f3b2fb76b406c3cfcaf8d05ef3
run_stage7.py           4018676dac697aebd052c24ff5679d15f569d2d14e15bc231f3a6d3760ac35b5
stage7_evaluator.py     990a33dd8f6e3441aee410522c20e9675972fd76122e727449508468a4dec0cf
chosen bandit_final.npz 8ce340a4e9ab9a8580fd8f5caa7077cdd1458c21462b69d56cc72449a3954ae2
```

Seeds: train 100–149, validation 150–169, Stage 7 test 200–229 (used once), Stage 8 reserved test 300–329 (never used).
