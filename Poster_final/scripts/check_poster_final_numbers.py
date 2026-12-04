"""Check every result number printed on the final poster against the saved result files.

Reads only ../source_results/ (copies of the analysis outputs) and ../poster_final.tex.
For text claims, the exact string must also appear in poster_v2.tex.
Figure labels (Figs 3, 4, 7) are drawn by make_poster_v2_figures.py from the same
CSVs; their printed values are re-derived here as well.
Run:  python check_poster_v2_numbers.py
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "source_results")
TEX = open(os.path.join(HERE, "..", "poster_final.tex")).read()
TEXN = re.sub(r"\s+", " ", TEX)


def rows(rel):
    with open(os.path.join(SRC, rel)) as f:
        return list(csv.DictReader(f))


paired = {r["other"]: r for r in rows("test_v1_copy/test_v1/paired_comparisons.csv")}
summ = {r["method"]: r for r in rows("test_v1_copy/test_v1/method_summary.csv")}
longs = {(r["linucb_view"], r["other"]): r for r in rows("test_v1_copy/test_v1_supplement/long_episode_sensitivity.csv")}
hbf = rows("test_v1_copy/test_v1/horizon_by_feature.csv")
grid = {r["method"]: r for r in rows("validation_v1_copy/grid_summary.csv")}
h10 = rows("stage8_h10/plots/h10_grid_validation.csv")
sel = json.load(open(os.path.join(SRC, "validation_v1_copy/selection.json")))

ok = fail = 0


def check(label, printed, value, nd, in_tex=None):
    """printed: the string shown on the poster; value: the file value; nd: decimals."""
    global ok, fail
    exp = f"{float(value):+.{nd}f}" if printed.startswith("+") else f"{float(value):.{nd}f}"
    exp = exp.replace("-", "-")
    good = printed.replace("−", "-") == exp
    if good and in_tex is not None:
        good = in_tex in TEXN
    print(f"{'OK  ' if good else 'FAIL'} {label:55s} poster={printed:>8s} file={float(value):.6g}"
          + ("" if in_tex is None else f"   [tex: {in_tex!r}]"))
    ok += good
    fail += not good


def holm(o):
    return float(paired[o]["wilcoxon_p_holm"])


# --- Section 4 / Fig 3: registered test comparisons (pooled, n=30)
names = {"fixed_1": "fixed h=1", "fixed_2": "fixed h=2", "fixed_3": "fixed h=3", "heuristic": "heuristic",
         "uniform_random": "uniform", "matched_mix": "matched-mix"}
fig3 = {"fixed_1": ("+8.5", "2.5", "14.6", "0.057"), "fixed_2": ("+8.4", "4.5", "12.7", "0.006"),
        "fixed_3": ("+6.5", "2.2", "11.1", "0.070"), "heuristic": ("+6.2", "1.9", "10.8", "0.104"),
        "uniform_random": ("+3.0", "-2.7", "8.6", "0.426"), "matched_mix": ("+2.7", "-4.3", "9.2", "0.426")}
for o, (d, lo, hi, p) in fig3.items():
    r = paired[o]
    assert int(r["n_seeds"]) == 30
    check(f"Fig3 {names[o]} mean diff", d, r["mean_diff"], 1)
    check(f"Fig3 {names[o]} CI lo", lo, r["ci95_lo"], 1)
    check(f"Fig3 {names[o]} CI hi", hi, r["ci95_hi"], 1)
    check(f"Fig3 {names[o]} Holm p", p, r["wilcoxon_p_holm"], 3)

# Finding cards (text)
check("Finding 1: +8.4 vs fixed h=2", "+8.4", paired["fixed_2"]["mean_diff"], 1, "+8.4}")
check("Finding 1: CI lo", "4.5", paired["fixed_2"]["ci95_lo"], 1, "CI $[4.5, 12.7]$")
check("Finding 1: CI hi", "12.7", paired["fixed_2"]["ci95_hi"], 1)
check("Finding 1: Holm p", "0.006", holm("fixed_2"), 3, "Holm $p=0.006$")
check("Finding 1: LinUCB pooled c/s (test)", "0.503", summ["[linucb]"]["calls_per_step"], 3, "0.503 vs.\\ 0.501")
check("Finding 1: fixed h=2 c/s (test)", "0.501", summ["fixed_2"]["calls_per_step"], 3)
others = [float(paired[o]["mean_diff"]) for o in ("fixed_1", "fixed_3", "heuristic")]
check("Finding 1: others min diff", "+6.2", min(others), 1, "$+6.2$ to $+8.5$")
check("Finding 1: others max diff", "+8.5", max(others), 1)
check("Finding 1: others min Holm p", "0.057", min(holm(o) for o in ("fixed_1", "fixed_3", "heuristic")), 3,
      "Holm $p\\ge0.057$")
check("Finding 2: +3.0 vs uniform", "+3.0", paired["uniform_random"]["mean_diff"], 1, "+3.0, +2.7")
check("Finding 2: +2.7 vs matched-mix", "+2.7", paired["matched_mix"]["mean_diff"], 1)
check("Finding 2: uniform CI lo", "-2.7", paired["uniform_random"]["ci95_lo"], 1, "uniform $[-2.7, 8.6]$")
check("Finding 2: uniform CI hi", "8.6", paired["uniform_random"]["ci95_hi"], 1)
check("Finding 2: matched-mix CI lo", "-4.3", paired["matched_mix"]["ci95_lo"], 1, "matched-mix $[-4.3, 9.2]$")
check("Finding 2: matched-mix CI hi", "9.2", paired["matched_mix"]["ci95_hi"], 1)
check("Finding 2: Holm p (both)", "0.43", holm("uniform_random"), 2, "Holm $p=0.43$")
check("Finding 2: Holm p matched-mix", "0.43", holm("matched_mix"), 2)
# "CIs also allow gains near 9": upper bounds 8.6 and 9.2
check("Finding 2: 'gains near 9' (mean of CI uppers)", "8.9",
      (float(paired["uniform_random"]["ci95_hi"]) + float(paired["matched_mix"]["ci95_hi"])) / 2, 1)

# --- Section 3: selection on validation
chosen = grid["linucb_chunk_l0.025_a1_s0"]
assert chosen["selected"] == "True" and sel["chosen_setting"] == "linucb_chunk_l0.025_a1_s0"
assert sel["chosen_params"]["cost_lambda"] == 0.025 and sel["chosen_params"]["alpha"] == 1.0
check("Protocol: selected setting validation c/s", "0.461", chosen["calls_per_step"], 3, "(0.461 \\cs)")
# The selected setting has the best mean return among eligible (<= 0.50) settings
elig = [r for r in grid.values() if float(r["calls_per_step"]) <= 0.50]
best = max(elig, key=lambda r: float(r["mean_return"]))
assert best["method"] == chosen["method"], best["method"]
print("OK   Protocol: selected = best mean validation return among c/s <= 0.50")
ok += 1

# --- Section 5 / Fig 4: family means and copies on test
check("Fig4 LinUCB pooled mean", "-91.0", summ["[linucb]"]["mean_return"], 1)
check("Fig4 uniform random pooled mean", "-93.9", summ["[uniform_random]"]["mean_return"], 1)
check("Fig4 matched-mix pooled mean", "-93.7", summ["[matched_mix]"]["mean_return"], 1)
check("Fig4/caption: pooled c/s 0.503", "0.503", summ["[linucb]"]["calls_per_step"], 3,
      "pooled LinUCB used 0.503")
check("Caption: selected val c/s 0.461", "0.461", chosen["calls_per_step"], 3, "(0.461). On the")
check("Caption: half the calls of h=1 (ratio)", "0.50",
      float(summ["[linucb]"]["calls_per_step"]) / float(summ["fixed_1"]["calls_per_step"]), 2)

# --- Section 7: robustness
L1 = longs[("linucb (pooled)", "fixed_1")]
L2 = longs[("linucb (pooled)", "fixed_2")]
assert L1["n_seeds_with_long_episode"] == "12"
check("Robust: excl. long, vs fixed h=1", "+2.5", L1["mean_diff_excl_long_seeds"], 1)
check("Robust: excl. long, CI lo", "-4.2", L1["ci95_lo_excl_long"], 1)
check("Robust: excl. long, CI hi", "9.3", L1["ci95_hi_excl_long"], 1)
check("Robust: excl. long, vs fixed h=2", "+7.9", L2["mean_diff_excl_long_seeds"], 1)
for s in ("12 seeds", "+2.5", "-4.2, 9.3", "+7.9"):
    assert s in TEXN, s
jerk = [r for r in hbf if r["feature"] == "chunk_jerk"]
check("Robust: mean h, highest-jerk bin", "1.61", jerk[-1]["mean_horizon"], 2, "1.61 vs.\\ 2.20")
check("Robust: mean h, lowest-jerk bin", "2.20", jerk[0]["mean_horizon"], 2)
vel = [r for r in hbf if r["feature"] == "vel_y_z"]
check("Robust: mean h, fastest-falling bin", "1.51", vel[0]["mean_horizon"], 2, "(1.51)")

# --- Section 6 / Fig 7: H=10, validation only
byA = {}
for r in h10:
    a = re.search(r"_a([0-9.]+)_", r["method"]).group(1)
    byA[a] = r
    assert r["meets_cps_limit"] == "False" and r["selected"] == "False", r["method"]
print("OK   H10: no setting meets the 0.50 limit; none selected")
ok += 1
check("Fig7 alpha=0.25 mean return", "-93.7", byA["0.25"]["mean_return"], 1)
check("Fig7 alpha=0.5 mean return", "-105.3", byA["0.5"]["mean_return"], 1)
check("Fig7 alpha=1 mean return", "-83.1", byA["1"]["mean_return"], 1)
cps = [float(r["calls_per_step_micro"]) for r in h10]
check("H10 box: min c/s", "0.54", min(cps), 2, "0.54--0.78")
check("H10 box: max c/s", "0.78", max(cps), 2)
check("Fig7 Stage 7 selected point", "-88.7", chosen["mean_return"], 1)
assert "300--329" in TEXN
print("OK   H10 box: reserved seeds 300-329 stated as unused")
ok += 1

# --- Final version additions: matched-mix definition and equations
mm = [float(chosen[k]) for k in ("chosen_frac_h1", "chosen_frac_h2", "chosen_frac_h3")]
check("Matched-mix P(h=1) = selected bandit's validation freq", "0.287", mm[0], 3)
check("Matched-mix P(h=2)", "0.245", mm[1], 3)
check("Matched-mix P(h=3)", "0.469", mm[2], 3)
for needle in ("samples horizons using validation-derived LinUCB frequencies, without conditioning on state",
               "h_t=\\arg\\max_h\\ \\hat\\theta_h^{\\top}x_t+\\alpha\\sqrt{x_t^{\\top}A_h^{-1}x_t}",
               "y_t=\\tfrac{1}{n_t}\\sum_{k<n_t}\\tilde r_{t+k}-\\lambda/h_t",
               "y_t=\\tfrac{1}{10}\\sum_{k<10}\\tilde r_{t+k}-\\lambda/h_t", "a fall counts $-10$"):
    good = needle.replace("\\\\", "\\") in TEXN
    print(("OK  " if good else "FAIL"), "text/equation present:", needle[:70])
    ok += good; fail += not good

print(f"\n{ok} OK, {fail} FAIL")
sys.exit(1 if fail else 0)
