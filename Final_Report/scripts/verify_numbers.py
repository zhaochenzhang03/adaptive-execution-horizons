"""Re-read the saved Stage 7/8 analysis outputs (read-only) and check every number quoted in main.tex.

Usage (from final_report_draft/):  python scripts/verify_numbers.py > data/verify_numbers.log
Only the standard library is used. Exits non-zero if any check fails.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S7 = os.environ.get("STAGE7_ROOT") or (os.path.join(HERE, "..", "source_results") if os.path.isdir(os.path.join(HERE, "..", "source_results")) else os.path.normpath(os.path.join(HERE, "..", "..")))
T1 = os.path.join(S7, "test_v1_copy", "test_v1")
T2 = os.path.join(S7, "test_v1_copy", "test_v1_supplement")
V = os.path.join(S7, "validation_v1_copy")
S8 = os.path.join(S7, "stage8_h10", "plots")

n_ok = n_bad = 0


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def check(label, value, quoted, nd):
    """value: number from file; quoted: number as written in the paper, rounded to nd decimals."""
    global n_ok, n_bad
    ok = abs(round(float(value), nd) - quoted) < 0.5 * 10 ** (-nd) + 1e-9
    n_ok += ok
    n_bad += not ok
    print(f"{'OK ' if ok else 'BAD'} {label:60s} file={float(value):.6g} paper={quoted}")


def by(rs, key, val):
    return next(r for r in rs if r[key] == val)


# ---------------- Table 4: registered comparisons ----------------
pc = rows(os.path.join(T1, "paired_comparisons.csv"))
paper = {  # other: mean, lo, hi, median, wins, p, holm
    "fixed_1": (8.53, 2.54, 14.58, 10.80, 19, 0.011, 0.057),
    "fixed_2": (8.44, 4.50, 12.73, 5.11, 22, 0.001, 0.006),
    "fixed_3": (6.53, 2.19, 11.07, 4.49, 20, 0.017, 0.070),
    "heuristic": (6.23, 1.92, 10.80, 3.41, 19, 0.035, 0.104),
    "uniform_random": (2.96, -2.72, 8.64, 5.60, 17, 0.339, 0.426),
    "matched_mix": (2.73, -4.32, 9.20, 3.48, 20, 0.213, 0.426),
}
for o, (m, lo, hi, md, w, p, ph) in paper.items():
    r = by(pc, "other", o)
    check(f"T4 {o} mean", r["mean_diff"], m, 2)
    check(f"T4 {o} ci lo", r["ci95_lo"], lo, 2)
    check(f"T4 {o} ci hi", r["ci95_hi"], hi, 2)
    check(f"T4 {o} median", r["median_diff"], md, 2)
    check(f"T4 {o} wins", r["wins"], w, 0)
    check(f"T4 {o} wilcoxon p", r["wilcoxon_p"], p, 3)
    check(f"T4 {o} holm p", r["wilcoxon_p_holm"], ph, 3)
    check(f"T4 {o} McNemar survival p", r["survival_p"], 1.0, 1)
    assert float(r["loo_min_mean_diff"]) > 0 and float(r["trimmed10_mean_diff"]) > 0 and float(r["winsorized_mean_diff"]) > 0

# ---------------- Table 5: per-method summary ----------------
ms = rows(os.path.join(T1, "method_summary.csv"))
paper5 = {  # method: episodes, mean, median, sd, steps, cps
    "fixed_1": (30, -99.50, -86.95, 15.58, 124.9, 1.000),
    "fixed_2": (30, -99.41, -97.34, 4.78, 194.9, 0.501),
    "fixed_3": (30, -97.50, -97.48, 0.40, 102.0, 0.337),
    "heuristic": (30, -97.20, -97.33, 0.64, 92.0, 0.567),
    "[uniform_random]": (90, -93.93, -96.76, 16.32, 168.5, 0.503),
    "[matched_mix]": (90, -93.70, -96.95, 17.26, 163.5, 0.459),
    "[linucb]": (90, -90.97, -94.50, 19.65, 180.7, 0.503),
    "linucb_s0": (30, -87.91, -94.50, 17.70, 140.8, 0.438),
    "linucb_s1": (30, -90.20, -87.64, 26.62, 253.7, 0.515),
    "linucb_s2": (30, -94.80, -95.93, 11.74, 147.7, 0.543),
}
for mth, (n, m, md, sd, st, cps) in paper5.items():
    r = by(ms, "Method" if "Method" in ms[0] else "method", mth)
    check(f"T5 {mth} episodes", r["episodes"], n, 0)
    check(f"T5 {mth} mean", r["mean_return"], m, 2)
    check(f"T5 {mth} median", r["median_return"], md, 2)
    check(f"T5 {mth} sd", r["std_return"], sd, 2)
    check(f"T5 {mth} mean steps", r["mean_steps"], st, 1)
    check(f"T5 {mth} calls/step", r["calls_per_step"], cps, 3)
surv = {"[linucb]": 0, "[uniform_random]": 2, "[matched_mix]": 1, "fixed_1": 0, "fixed_2": 0, "fixed_3": 0, "heuristic": 0}
for mth, k in surv.items():
    check(f"T5 {mth} survived (time limit)", by(ms, "method", mth)["n_time_limit"], k, 0)
for mth in ("linucb_s2", "uniform_random_c2", "matched_mix_c2"):
    check(f"T5 {mth} out of bounds", by(ms, "method", mth)["n_out_of_bounds"], 1, 0)
check("T5 linucb total calls (decisions)", by(ms, "method", "[linucb]")["total_calls"], 8180, 0)
lin = float(by(ms, "method", "[linucb]")["calls_per_step"])
check("text: % more calls than fixed_3", 100 * (lin / float(by(ms, "method", "fixed_3")["calls_per_step"]) - 1), 49, 0)
check("text: % fewer calls than heuristic", 100 * (1 - lin / float(by(ms, "method", "heuristic")["calls_per_step"])), 11, 0)
check("text: denoiser evals per step", 50 * lin, 25, 0)
for o, q in {"fixed_1": -0.497, "fixed_2": 0.002, "fixed_3": 0.166, "heuristic": -0.064,
             "[uniform_random]": 0.000, "[matched_mix]": 0.044}.items():
    check(f"T4 delta c/s vs {o}", lin - float(by(ms, "method", o)["calls_per_step"]), q, 3)

# ---------------- Supplement: long episodes, per copy, horizons ----------------
le = rows(os.path.join(T2, "long_episode_sensitivity.csv"))
paper8 = {"fixed_1": (2.54, -4.19, 9.33), "fixed_2": (7.88, 3.33, 12.58), "fixed_3": (6.71, 1.69, 11.82),
          "heuristic": (6.51, 1.50, 11.58), "uniform_random": (4.19, -1.84, 10.03), "matched_mix": (5.15, -0.17, 10.51)}
for o, (m, lo, hi) in paper8.items():
    r = next(x for x in le if x["linucb_view"] == "linucb (pooled)" and x["other"] == o)
    check(f"T8 {o} mean excl long", r["mean_diff_excl_long_seeds"], m, 2)
    check(f"T8 {o} lo", r["ci95_lo_excl_long"], lo, 2)
    check(f"T8 {o} hi", r["ci95_hi_excl_long"], hi, 2)
    check(f"T8 {o} n long seeds", r["n_seeds_with_long_episode"], 12, 0)
check("text top3 share uniform", by(pc, "other", "uniform_random")["top3_share_of_total_diff"], 1.08, 2)
check("text top3 share matched", by(pc, "other", "matched_mix")["top3_share_of_total_diff"], 1.15, 2)
shares = [float(by(pc, "other", o)["top3_share_of_total_diff"]) for o in ("fixed_1", "fixed_2", "fixed_3", "heuristic")]
check("text top3 share fixed min %", 100 * min(shares), 35, 0)
check("text top3 share fixed max %", 100 * max(shares), 46, 0)

cm = rows(os.path.join(T2, "linucb_vs_random_compute_matched.csv"))
paper9 = {("linucb (pooled)", "uniform_random"): (2.96, -2.72, 8.64, 17, -0.000, -0.015, 0.014),
          ("linucb (pooled)", "matched_mix"): (2.73, -4.32, 9.20, 20, 0.044, 0.031, 0.057),
          ("linucb_s0 only", "uniform_random"): (6.02, -0.71, 14.01, 15, -0.095, -0.117, -0.070),
          ("linucb_s0 only", "matched_mix"): (5.79, -2.13, 14.48, 17, -0.050, -0.072, -0.027),
          ("linucb_s1 only", "uniform_random"): (3.74, -5.80, 13.89, 16, 0.015, -0.011, 0.040),
          ("linucb_s1 only", "matched_mix"): (3.50, -7.14, 14.45, 16, 0.059, 0.035, 0.083),
          ("linucb_s2 only", "uniform_random"): (-0.87, -6.24, 4.73, 14, 0.061, 0.042, 0.079),
          ("linucb_s2 only", "matched_mix"): (-1.10, -7.22, 4.79, 17, 0.106, 0.086, 0.124)}
for (v, o), (m, lo, hi, w, c, clo, chi) in paper9.items():
    r = next(x for x in cm if x["linucb_view"] == v and x["other"] == o)
    for col, q, nd in (("mean_return_diff", m, 2), ("return_diff_ci95_lo", lo, 2), ("return_diff_ci95_hi", hi, 2),
                       ("wins", w, 0), ("mean_paired_cps_diff", c, 3), ("cps_diff_ci95_lo", clo, 3),
                       ("cps_diff_ci95_hi", chi, 3)):
        check(f"T9 {v} vs {o} {col}", r[col], q, nd)

hm = rows(os.path.join(T2, "horizon_mix_check.csv"))
print("horizon_mix_check.csv columns:", list(hm[0].keys()))
for r in hm:
    print("   ", {k: r[k] for k in list(r)[:6]})

hf = rows(os.path.join(T1, "horizon_by_feature.csv"))
fb = lambda f: [float(r["mean_horizon"]) for r in hf if r["feature"] == f]
check("text jerk top quartile", fb("chunk_jerk")[-1], 1.61, 2)
check("text jerk bottom quartile", fb("chunk_jerk")[0], 2.20, 2)
check("text vel_y bottom quartile", fb("vel_y_z")[0], 1.51, 2)
check("text |ang vel| top quartile", fb("abs_hull_ang_vel_z")[-1], 1.76, 2)
pf = rows(os.path.join(T1, "pre_fall_horizons.csv"))
check("text pre-fall mean", by(pf, "pre_fall", "True")["mean"], 1.84, 2)
check("text pre-fall n", by(pf, "pre_fall", "True")["count"], 450, 0)
check("text other mean", by(pf, "pre_fall", "False")["mean"], 2.00, 2)
check("text other n", by(pf, "pre_fall", "False")["count"], 7730, 0)
ha = json.load(open(os.path.join(T1, "heuristic_agreement.json")))
check("text heuristic agreement %", 100 * ha["agreement"], 46, 0)
lw = rows(os.path.join(T1, "linucb_weights.csv"))
print("linucb_weights.csv columns:", list(lw[0].keys())[:8], "... (chunk_jerk/h3 checked by hand: +3.56, -2.25, -2.19)")

# ---------------- Validation (Table 3, text) ----------------
g = rows(os.path.join(V, "grid_summary.csv"))
paper3 = {"0_0.25": (-102.56, -118.11, 0.773), "0_0.5": (-98.68, -97.40, 0.420), "0_1": (-86.57, -96.15, 0.502),
          "0.025_0.25": (-89.93, -96.36, 0.559), "0.025_0.5": (-85.28, -86.42, 0.524), "0.025_1": (-88.67, -98.44, 0.461),
          "0.05_0.25": (-96.96, -97.01, 0.468), "0.05_0.5": (-97.83, -97.04, 0.478), "0.05_1": (-96.64, -96.73, 0.497),
          "0.1_0.25": (-96.76, -96.73, 0.595), "0.1_0.5": (-95.55, -96.98, 0.449), "0.1_1": (-97.14, -97.10, 0.406)}
for k, (m, md, c) in paper3.items():
    lam, a = k.split("_")
    r = by(g, "method", f"linucb_chunk_l{lam}_a{a}_s0")
    check(f"T3 l={lam} a={a} mean", r["mean_return"], m, 2)
    check(f"T3 l={lam} a={a} median", r["median_return"], md, 2)
    check(f"T3 l={lam} a={a} c/s", r["calls_per_step"], c, 3)
elig = [r for r in g if float(r["calls_per_step"]) <= 0.5]
check("T3 number eligible", len(elig), 7, 0)
best = max(elig, key=lambda r: float(r["mean_return"]))
print("    selected by rule from grid:", best["method"])
assert best["method"] == "linucb_chunk_l0.025_a1_s0"
assert sum(float(r["mean_return"]) >= float(best["mean_return"]) - 1.0 for r in elig) == 1
sel = json.load(open(os.path.join(V, "selection.json")))
assert sel["chosen_setting"] == "linucb_chunk_l0.025_a1_s0" and sel["max_calls_per_step"] == 0.5
for h, q in (("1", 0.287), ("2", 0.245), ("3", 0.469)):
    check(f"matched mix P(h={h})", sel["matched_mix"][h], q, 3)
vc = rows(os.path.join(V, "validation_comparison.csv"))
tot = {r["method"]: r for r in vc}
for mth, m in (("linucb_s1", -80.43), ("linucb_s2", -92.27), ("[linucb]", -87.12), ("[uniform_random]", -92.27)):
    check(f"val {mth} mean", tot[mth]["mean_return"], m, 2)
for mth, c in (("linucb_s1", 0.523), ("linucb_s2", 0.518), ("[linucb]", 0.509), ("[uniform_random]", 0.505)):
    r = tot[mth]
    cps = float(r["calls_per_step"]) if "calls_per_step" in r else float(r["total_calls"]) / (float(r["mean_steps"]) * float(r["episodes"]))
    check(f"val {mth} c/s", cps, c, 3)
pv = rows(os.path.join(V, "paired_vs_baselines.csv"))
check("val vs uniform mean", by(pv, "other", "uniform_random")["mean_diff"], 5.2, 1)
check("val vs uniform lo", by(pv, "other", "uniform_random")["ci95_lo"], -2.7, 1)
check("val vs uniform hi", by(pv, "other", "uniform_random")["ci95_hi"], 13.3, 1)
vf = [float(by(pv, "other", o)["mean_diff"]) for o in ("fixed_1", "fixed_2", "fixed_3", "heuristic")]
check("val vs fixed min", min(vf), 10.3, 1)
check("val vs fixed max", max(vf), 17.5, 1)

# ---------------- Stage 8 (Table 6, text) ----------------
h = rows(os.path.join(S8, "h10_grid_validation.csv"))
print("h10_grid_validation.csv columns:", list(h[0].keys()))
paper6 = {"0.25": (-93.67, -95.93, 6.92, 0.782, 0.816), "0.5": (-105.32, -98.25, 10.57, 0.539, 0.528),
          "1": (-83.09, -89.65, 30.26, 0.591, 0.653)}
seen = set()
for r in h:
    a = next((k for k in paper6 if r["method"].endswith(f"_a{k}") or r["method"].endswith(f"_a{k}_s0")), None)
    if a is None:
        continue
    m, md, sd, cmi, cma = paper6[a]
    num = {k: v for k, v in r.items()}
    for col, q, nd in (("mean_return", m, 2), ("median_return", md, 2), ("std_return", sd, 2)):
        if col in num:
            check(f"T6 a={a} {col}", num[col], q, nd)
    for col in num:
        if "micro" in col:
            check(f"T6 a={a} {col}", num[col], cmi, 3)
        if "macro" in col:
            check(f"T6 a={a} {col}", num[col], cma, 3)
    check(f"T6 a={a} survived", num["survived"], {"0.25": 0, "0.5": 0, "1": 3}[a], 0)
    seen.add(a)
assert seen == set(paper6), seen
ep = rows(os.path.join(S8, "exploratory_paired_h10_settings_vs_stage7.csv"))
print("exploratory_paired columns:", list(ep[0].keys())[:12])

print(f"\n{n_ok} checks OK, {n_bad} failed")
sys.exit(1 if n_bad else 0)
