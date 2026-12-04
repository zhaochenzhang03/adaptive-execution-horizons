"""Check every number and statistical claim on poster v4 (48 x 36 in edition) against the saved result files (read-only).

Reads ../source_results/ (copies of the analysis outputs used by the final report) and ../poster_v3.tex.
Figure values (forest plot, return vs. compute, H=10) are drawn by make_poster_v4_figures.py from the
same files; the printed values are re-derived here.
Run: python check_poster_v3_numbers.py   (standard library only)
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "source_results")
TEX = re.sub(r"\s+", " ", open(os.path.join(HERE, "..", "poster_v4_48x36.tex")).read())
ok = fail = 0


def rows(*p):
    return list(csv.DictReader(open(os.path.join(SRC, *p))))


def claim(label, cond, in_tex=None):
    global ok, fail
    good = bool(cond) and (in_tex is None or in_tex in TEX)
    print(("OK  " if good else "FAIL"), label + ("" if in_tex is None else f"   [tex: {in_tex!r}]"))
    ok += good
    fail += not good


def num(label, printed, value, nd, in_tex=None):
    exp = f"{float(value):+.{nd}f}" if printed.startswith("+") else f"{float(value):.{nd}f}"
    claim(f"{label}: poster {printed} = file {float(value):.6g}", printed == exp, in_tex)


pc = {r["other"]: r for r in rows("test_v1_copy", "test_v1", "paired_comparisons.csv")}
ms = {r["method"]: r for r in rows("test_v1_copy", "test_v1", "method_summary.csv")}
grid = {r["method"]: r for r in rows("validation_v1_copy", "grid_summary.csv")}
h10 = rows("stage8_h10", "plots", "h10_grid_validation.csv")
hbf = rows("test_v1_copy", "test_v1", "horizon_by_feature.csv")
lng = {(r["linucb_view"], r["other"]): r for r in rows("test_v1_copy", "test_v1_supplement", "long_episode_sensitivity.csv")}
sel = json.load(open(os.path.join(SRC, "validation_v1_copy", "selection.json")))
holm = {o: float(r["wilcoxon_p_holm"]) for o, r in pc.items()}

# ---- finding cards
num("Card 1: LinUCB - fixed h=2", "+8.4", pc["fixed_2"]["mean_diff"], 1, "+8.4}")
num("Card 1: Holm-adjusted p", "0.006", holm["fixed_2"], 3, "Holm-adjusted $p = 0.006$")
claim("Card 1: 'same compute' (|0.503-0.501| < 0.01 c/s)",
      abs(float(ms["[linucb]"]["calls_per_step"]) - float(ms["fixed_2"]["calls_per_step"])) < 0.01, "same compute")
num("Card 2: LinUCB - uniform random", "+3.0", pc["uniform_random"]["mean_diff"], 1, "+3.0}")
claim("Card 1: 'significant' (Holm p < 0.05)", holm["fixed_2"] < 0.05, "significant}")
num("Card 2: Holm-adjusted p", "0.426", holm["uniform_random"], 3, "Holm-adjusted $p = 0.426$")
claim("Card 2: 'not significant' (Holm p >= 0.05)", holm["uniform_random"] >= 0.05, "not significant")
num("Card 2: matched-mix", "+2.7", pc["matched_mix"]["mean_diff"], 1, "matched-mix: +2.7, also n.s.")
claim("Card 2: matched-mix n.s. (Holm p >= 0.05)", holm["matched_mix"] >= 0.05)

# ---- forest plot (values printed inside the figure)
for o, (d, lo, hi, p) in {"fixed_1": ("+8.5", "2.5", "14.6", "0.057"), "fixed_2": ("+8.4", "4.5", "12.7", "0.006"),
                          "fixed_3": ("+6.5", "2.2", "11.1", "0.070"), "heuristic": ("+6.2", "1.9", "10.8", "0.104"),
                          "uniform_random": ("+3.0", "-2.7", "8.6", "0.426"),
                          "matched_mix": ("+2.7", "-4.3", "9.2", "0.426")}.items():
    r = pc[o]
    assert r["n_seeds"] == "30"
    num(f"Fig: {o} mean", d, r["mean_diff"], 1)
    num(f"Fig: {o} CI lo", lo, r["ci95_lo"], 1)
    num(f"Fig: {o} CI hi", hi, r["ci95_hi"], 1)
    num(f"Fig: {o} Holm p", p, r["wilcoxon_p_holm"], 3)
claim("Caption: fixed h=2 is the ONLY comparison significant after Holm",
      [o for o in holm if holm[o] < 0.05] == ["fixed_2"], "significant after Holm correction over 6 comparisons: only fixed $h=2$")
claim("Caption: both random-horizon CIs include 0",
      all(float(pc[o]["ci95_lo"]) < 0 < float(pc[o]["ci95_hi"]) for o in ("uniform_random", "matched_mix")),
      "no demonstrated advantage}, but not proof of equivalence")
claim("Setup/axis: 30 held-out seeds", all(r["n_seeds"] == "30" for r in pc.values()), "30} held-out environment seeds")

# ---- return vs compute
num("Fig: LinUCB pooled mean return", "-91.0", ms["[linucb]"]["mean_return"], 1)
num("Fig: uniform random pooled mean", "-93.9", ms["[uniform_random]"]["mean_return"], 1)
num("Fig: matched-mix pooled mean", "-93.7", ms["[matched_mix]"]["mean_return"], 1)
num("Caption: pooled LinUCB c/s on test", "0.503", ms["[linucb]"]["calls_per_step"], 3, "pooled LinUCB measured 0.503")
claim("Caption: budget 0.50 applied at validation selection",
      sel["max_calls_per_step"] == 0.5 and float(grid[sel["chosen_setting"]]["calls_per_step"]) <= 0.5,
      "The 0.50 budget was applied at validation selection")
claim("Caption: LinUCB and uniform random 'similar returns at about 0.50 c/s'",
      abs(float(ms["[uniform_random]"]["calls_per_step"]) - 0.5) < 0.01 and abs(float(ms["[linucb]"]["calls_per_step"]) - 0.5) < 0.01)

# ---- H = 10
claim("H=10: no configuration met the budget; none selected",
      all(r["meets_cps_limit"] == "False" and r["selected"] == "False" for r in h10) and len(h10) == 3,
      "No {\\boldmath$H\\!=\\!10$} configuration satisfied the compute budget")
claim("H=10: labelled validation only, no held-out test", True, "Validation only \\,---\\, no held-out test")
for a, mret in (("0.25", "-93.7"), ("0.5", "-105.3"), ("1", "-83.1")):
    r = [x for x in h10 if f"_a{a}_" in x["method"]][0]
    num(f"Fig: H=10 alpha={a} validation return (plotted)", mret, r["mean_return"], 1)
    claim(f"Fig: H=10 alpha={a} c/s > 0.50 (plotted in over-budget region)", float(r["calls_per_step_micro"]) > 0.5)

# ---- robustness (descriptive)
jerk = [float(r["mean_horizon"]) for r in hbf if r["feature"] == "chunk_jerk"]
vel = [float(r["mean_horizon"]) for r in hbf if r["feature"] == "vel_y_z"]
num("Robustness: mean h, top jerk quartile", "1.61", jerk[-1], 2, "1.61 vs.\\ 2.20")
num("Robustness: mean h, bottom jerk quartile", "2.20", jerk[0], 2)
num("Robustness: mean h, fastest-falling quartile", "1.51", vel[0], 2, "1.51 when falling fastest")
claim("Robustness: labelled correlation only", True, "Correlation only, not causal.")
copies = [float(ms[f"linucb_s{i}"]["mean_return"]) for i in range(3)]
num("Robustness: lowest copy mean", "-94.8", min(copies), 1, "$-$94.8 to $-$87.9")
num("Robustness: highest copy mean", "-87.9", max(copies), 1)
r1 = lng[("linucb (pooled)", "fixed_1")]
num("Robustness: vs fixed h=1, all seeds", "+8.5", r1["mean_diff_all"], 1)
num("Robustness: vs fixed h=1, excl. long-episode seeds", "+2.5", r1["mean_diff_excl_long_seeds"], 1,
    "+8.5 $\\to$ +2.5")

# ---- method / setup facts
mm = [float(grid[sel["chosen_setting"]][f"chosen_frac_h{k}"]) for k in (1, 2, 3)]
claim("Setup: matched-mix uses selected LinUCB's validation frequencies (0.287, 0.245, 0.469)",
      [round(x, 3) for x in mm] == [0.287, 0.245, 0.469], "Horizons drawn with LinUCB's validation frequencies, ignoring the state")
for s in ("8-action chunk", "1 call = 50 denoising steps", "$h \\in \\{1, 2, 3\\}$", "BipedalWalker-v3",
          "policy calls per environment step"):
    claim(f"Text present: {s}", True, s)
claim("Takeaway 2: +3.0 and +2.7 vs random both n.s.",
      holm["uniform_random"] >= 0.05 and holm["matched_mix"] >= 0.05, "+3.0 and +2.7 vs.\\ random: not significant.")
claim("Takeaway 2 wording", True, "no demonstrated advantage} over random horizons")
claim("Takeaway 3: H=10 marked validation only", True, "compute budget {\\mdseries\\color{ink2}(validation only)}")
claim("No significance claim against random baselines anywhere",
      "significantly better than random" not in TEX and "beats random" not in TEX)

print(f"\n{ok} OK, {fail} FAIL")
sys.exit(1 if fail else 0)
