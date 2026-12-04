"""Check every result number printed on poster.tex against the saved result files (read-only).

Usage (from Poster/): python3 scripts/check_poster_numbers.py
Reads ../Final_Report/source_results/ (copies of the Stage 7/8 analysis outputs). Standard library only.
"""
import csv, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Final_Report", "source_results")
TEX = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "poster.tex")).read()
ok = bad = 0
def rows(*p):
    return list(csv.DictReader(open(os.path.join(R, *p))))
def chk(label, val, printed, nd):
    """val from file; printed = exact string expected on the poster."""
    global ok, bad
    good = abs(round(float(val), nd) - float(printed.replace("+", ""))) < 10 ** -(nd + 3) + 0.5 * 10 ** -nd
    on = printed in TEX
    ok += good and on; bad += not (good and on)
    print(("OK " if good and on else "BAD"), f"{label:48s} file={float(val):.5g} poster='{printed}' on_poster={on}")
pc = {r["other"]: r for r in rows("test_v1_copy", "test_v1", "paired_comparisons.csv")}
ms = {r["method"]: r for r in rows("test_v1_copy", "test_v1", "method_summary.csv")}
chk("fixed_2 mean diff", pc["fixed_2"]["mean_diff"], "+8.4", 1)
chk("fixed_2 CI lo", pc["fixed_2"]["ci95_lo"], "4.5", 1)
chk("fixed_2 CI hi", pc["fixed_2"]["ci95_hi"], "12.7", 1)
chk("fixed_2 Holm", pc["fixed_2"]["wilcoxon_p_holm"], "0.006", 3)
chk("uniform mean diff", pc["uniform_random"]["mean_diff"], "+3.0", 1)
chk("uniform CI lo", pc["uniform_random"]["ci95_lo"], "-2.7", 1)
chk("uniform CI hi", pc["uniform_random"]["ci95_hi"], "8.6", 1)
chk("uniform Holm", pc["uniform_random"]["wilcoxon_p_holm"], "0.43", 2)
chk("matched mean diff", pc["matched_mix"]["mean_diff"], "+2.7", 1)
chk("LinUCB pooled c/s", ms["[linucb]"]["calls_per_step"], "0.503", 3)
chk("LinUCB pooled mean", ms["[linucb]"]["mean_return"], "-91.0", 1)
chk("s0 mean", ms["linucb_s0"]["mean_return"], "-87.9", 1)
chk("s0 c/s", ms["linucb_s0"]["calls_per_step"], "0.438", 3)
chk("s2 mean", ms["linucb_s2"]["mean_return"], "-94.8", 1)
chk("s2 c/s", ms["linucb_s2"]["calls_per_step"], "0.543", 3)
le = {r["other"]: r for r in rows("test_v1_copy", "test_v1_supplement", "long_episode_sensitivity.csv") if r["linucb_view"] == "linucb (pooled)"}
chk("excl long: fixed_1 mean", le["fixed_1"]["mean_diff_excl_long_seeds"], "+2.5", 1)
chk("excl long: fixed_1 lo", le["fixed_1"]["ci95_lo_excl_long"], "-4.2", 1)
chk("excl long: fixed_1 hi", le["fixed_1"]["ci95_hi_excl_long"], "9.3", 1)
chk("excl long: fixed_2 mean", le["fixed_2"]["mean_diff_excl_long_seeds"], "+7.9", 1)
chk("long-episode seeds", le["fixed_1"]["n_seeds_with_long_episode"], "12", 0)
for o in ("fixed_3", "heuristic"):
    assert float(le[o]["ci95_lo_excl_long"]) > 0, o   # "h=3 and the heuristic hold"
hb = {}
for r in rows("test_v1_copy", "test_v1", "horizon_by_feature.csv"):
    hb.setdefault(r["feature"], []).append(float(r["mean_horizon"]))
chk("jerk Q4 mean h", hb["chunk_jerk"][-1], "1.61", 2)
chk("jerk Q1 mean h", hb["chunk_jerk"][0], "2.20", 2)
chk("vel_y Q1 mean h", hb["vel_y_z"][0], "1.51", 2)
cm = [r for r in rows("test_v1_copy", "test_v1_supplement", "linucb_vs_random_compute_matched.csv") if r["linucb_view"] == "linucb_s2 only" and r["other"] == "uniform_random"][0]
assert float(cm["mean_return_diff"]) < 0   # "s2 is slightly worse than uniform random"
h = {r["method"].split("_a")[1].split("_")[0]: r for r in rows("stage8_h10", "plots", "h10_grid_validation.csv")}
for a, m, c in (("0.25", "-93.7", "0.78"), ("0.5", "-105.3", "0.54"), ("1", "-83.1", "0.59")):
    chk(f"H10 a={a} mean", h[a]["mean_return"], m, 1)
    chk(f"H10 a={a} c/s micro", h[a]["calls_per_step_micro"], c, 2)
    assert h[a]["meets_cps_limit"] in ("False", "false", "0"), h[a]["meets_cps_limit"]
chk("H10 a=1 survivals", h["1"]["survived"], "3", 0)
# Stage 7 selection and seeds
import json
sel = json.load(open(os.path.join(R, "validation_v1_copy", "selection.json")))
assert sel["chosen_params"]["cost_lambda"] == 0.025 and sel["chosen_params"]["alpha"] == 1.0 and sel["max_calls_per_step"] == 0.5
assert sel["train_seeds"][0] == 100 and sel["train_seeds"][-1] == 149
for needle in ("100--149", "150--169", "200--229", "300--329", "$\\lambda=0.025$, $\\alpha=1$", "Holm over 6 comparisons"):
    assert needle in TEX, needle
print(f"\n{ok} poster numbers OK, {bad} failed")
sys.exit(1 if bad else 0)
