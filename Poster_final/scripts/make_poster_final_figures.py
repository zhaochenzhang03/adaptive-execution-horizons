"""Poster final-version figures (Fig 3 redrawn with ~12-15% larger text; otherwise identical to v2), drawn at their final print size from saved results (read-only).

Figures:
  fig3_v2_test_comparisons     registered held-out comparisons (test_v1/paired_comparisons.csv,
                               test_v1_supplement/paired_pooled_and_per_copy.csv)
  fig4_v2_return_vs_compute    test return vs. calls/step (test_v1_supplement/test_summary_all_methods.csv)
  fig7_v2_h10_validation       Stage 8 H=10 validation grid (stage8_h10/plots/h10_grid_validation.csv,
                               validation_v1_copy/grid_summary.csv)
Every plotted value is read from these files; asserts check them against the registered tables.
No statistic is computed. Output: ../figures/*.pdf|png; refuses to overwrite.

Usage (from Poster_final/scripts):  python make_poster_final_figures.py   (needs pandas, matplotlib)
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "source_results")
OUT = os.path.join(HERE, "..", "figures")
TEST = os.path.join(SRC, "test_v1_copy", "test_v1")
SUPP = os.path.join(SRC, "test_v1_copy", "test_v1_supplement")
VAL = os.path.join(SRC, "validation_v1_copy")
S8 = os.path.join(SRC, "stage8_h10", "plots", "h10_grid_validation.csv")

# Fira Sans, the poster's text face (shipped with TeX Live)
FIRA = "/usr/local/texlive/2023/texmf-dist/fonts/opentype/public/fira"
for f in ("FiraSans-Regular.otf", "FiraSans-Medium.otf", "FiraSans-SemiBold.otf", "FiraSans-Bold.otf",
          "FiraSans-Italic.otf"):
    p = os.path.join(FIRA, f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)

# Same entity colours as the report and poster v1
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, MUTED, GRID = "#1a1a1a", "#52514e", "#8f8d87", "#e6e5e1"
BAND1, BAND2, NOTELIG = "#eaf2fc", "#fdeee7", "#efeeea"
TICK, LABEL, ANNOT = 26, 28, 26          # points, at print size

plt.rcParams.update({
    "font.family": "Fira Sans", "mathtext.fontset": "custom", "mathtext.rm": "Fira Sans",
    "mathtext.it": "Fira Sans:italic", "font.size": ANNOT, "axes.labelsize": LABEL,
    "xtick.labelsize": TICK, "ytick.labelsize": TICK, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 1.6, "xtick.major.width": 1.6,
    "ytick.major.width": 1.6, "xtick.major.size": 8, "ytick.major.size": 8, "axes.spines.top": False,
    "axes.spines.right": False, "pdf.fonttype": 42, "savefig.dpi": 150,
})


def save(fig, name):
    for ext in ("pdf", "png"):
        p = os.path.join(OUT, f"{name}.{ext}")
        if os.path.exists(p):  # never overwrite: delete a figure by hand to redraw it
            print("exists, skipped", name)
            plt.close(fig)
            return
        fig.savefig(p, facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ------------------------------------------------------------------ Fig 3 v2
def fig3():
    reg = pd.read_csv(os.path.join(TEST, "paired_comparisons.csv")).set_index("other")
    p = pd.read_csv(os.path.join(SUPP, "paired_pooled_and_per_copy.csv"))
    pooled = p[p["linucb_view"] == "linucb (pooled)"].set_index("other")
    order = ["fixed_1", "fixed_2", "fixed_3", "heuristic", "uniform_random", "matched_mix"]
    for o in order:  # pooled rows must equal the registered table
        for c in ("mean_diff", "ci95_lo", "ci95_hi", "wilcoxon_p_holm"):
            assert abs(pooled.loc[o, c] - reg.loc[o, c]) < 1e-9, (o, c)
    names = {"fixed_1": "fixed h = 1", "fixed_2": "fixed h = 2", "fixed_3": "fixed h = 3",
             "heuristic": "state heuristic", "uniform_random": "uniform random",
             "matched_mix": "matched-mix random"}
    ys = {"fixed_1": 6, "fixed_2": 5, "fixed_3": 4, "heuristic": 3, "uniform_random": 1, "matched_mix": 0}

    W, H = 19.9, 11.9
    fig = plt.figure(figsize=(W, H))
    L, AW, B, AH = 5.25, 7.95, 2.55, 8.95
    ax = fig.add_axes([L / W, B / H, AW / W, AH / H])
    ax.set_xlim(-9, 21)
    ax.set_ylim(-0.75, 7.55)
    ax.axhspan(2.45, 7.55, color=BAND1, zorder=0, lw=0)
    ax.axhspan(-0.75, 2.05, color=BAND2, zorder=0, lw=0)
    ax.text(-8.6, 7.2, "Finding 1 · vs. fixed schedules", fontsize=29, fontweight="semibold", color=BLUE,
            va="center", zorder=7, bbox=dict(facecolor=BAND1, edgecolor="none", pad=4))
    ax.text(-8.6, 1.72, "Finding 2 · vs. random horizon selection", fontsize=29, fontweight="semibold",
            color="#c4511f", va="center", zorder=7, bbox=dict(facecolor=BAND2, edgecolor="none", pad=4))
    for x in (-5, 5, 10, 15, 20):
        ax.axvline(x, color="white", lw=2.0, zorder=1)
    ax.axvline(0, color=INK2, lw=2.2, zorder=2)
    copies = [("linucb_s0 only", "o"), ("linucb_s1 only", "s"), ("linucb_s2 only", "^")]
    for o in order:
        y = ys[o]
        for j, (view, mk) in enumerate(copies):
            q = p[(p["linucb_view"] == view) & (p["other"] == o)].iloc[0]
            yy = y - 0.17 - 0.14 * j
            ax.plot([q["ci95_lo"], q["ci95_hi"]], [yy, yy], color=MUTED, lw=1.6, alpha=0.8, zorder=3)
            ax.scatter(q["mean_diff"], yy, marker=mk, s=85, color=MUTED, zorder=4, lw=0)
        q = pooled.loc[o]
        ax.plot([q["ci95_lo"], q["ci95_hi"]], [y + 0.16, y + 0.16], color=BLUE, lw=7, solid_capstyle="round",
                zorder=5)
        ax.scatter(q["mean_diff"], y + 0.16, s=420, color=BLUE, edgecolor="white", linewidth=3, zorder=6)
        sig = q["wilcoxon_p_holm"] < 0.05
        kw = dict(fontsize=31, va="center", color=INK if sig else INK2, fontweight="bold" if sig else "normal")
        ax.annotate(f"{q['mean_diff']:+.1f}  [{q['ci95_lo']:.1f}, {q['ci95_hi']:.1f}]".replace("-", "\u2212"), (1.0, y + 0.05),
                    xycoords=("axes fraction", "data"), xytext=(22, 0), textcoords="offset points", **kw)
        ax.annotate(f"{q['wilcoxon_p_holm']:.3f}", (1.0, y + 0.05), xycoords=("axes fraction", "data"),
                    xytext=(372, 0), textcoords="offset points", **kw)
    ax.annotate("Δ return [95% CI]", (1.0, 7.2), xycoords=("axes fraction", "data"), xytext=(22, 0),
                textcoords="offset points", fontsize=28, color=INK2, va="center")
    ax.annotate("Holm p", (1.0, 7.2), xycoords=("axes fraction", "data"), xytext=(372, 0),
                textcoords="offset points", fontsize=28, color=INK2, va="center")
    ax.set_yticks([ys[o] for o in order])
    ax.set_yticklabels([names[o] for o in order], fontsize=31, color=INK)
    ax.tick_params(axis="y", length=0, pad=12)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([-5, 0, 5, 10, 15, 20])
    ax.tick_params(axis="x", labelsize=29)
    ax.set_xlabel("LinUCB return minus comparator (paired by test seed, n = 30)", labelpad=12, fontsize=31)
    handles = [Line2D([0], [0], color=BLUE, lw=7, marker="o", ms=18, mec="white", mew=3,
                      label="3 copies pooled (registered)"),
               Line2D([0], [0], color=MUTED, lw=1.6, marker="o", ms=9, mew=0,
                      label="single copies s0 / s1 / s2 (supplementary)")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False,
               fontsize=28, handlelength=2.2, columnspacing=2.0)
    save(fig, "fig3_final_test_comparisons")


# ------------------------------------------------------------------ Fig 4 v2
def fig4():
    t = pd.read_csv(os.path.join(SUPP, "test_summary_all_methods.csv")).set_index("method")
    ms = pd.read_csv(os.path.join(TEST, "method_summary.csv")).set_index("method")
    for m in t.index:
        if m in ms.index:
            assert abs(t.loc[m, "mean_return"] - ms.loc[m, "mean_return"]) < 1e-9
            assert abs(t.loc[m, "calls_per_step"] - ms.loc[m, "calls_per_step"]) < 1e-9
    W, H = 19.9, 8.4
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([2.3 / W, 1.6 / H, 17.2 / W, 6.6 / H])
    ax.set_xlim(0.30, 1.05)
    ax.set_ylim(-101.0, -86.6)
    ax.grid(True, color=GRID, lw=1.2)
    ax.set_axisbelow(True)
    ax.axvline(0.50, color=INK2, lw=2.0, ls=(0, (5, 4)), zorder=1)
    ax.text(0.505, -87.05, "0.50 = validation selection limit", fontsize=24, color=INK2, va="center")
    fams = [("linucb", "LinUCB (pooled)", BLUE, ["linucb_s0", "linucb_s1", "linucb_s2"]),
            ("uniform_random", "uniform random", ORANGE,
             ["uniform_random_c0", "uniform_random_c1", "uniform_random_c2"]),
            ("matched_mix", "matched-mix random", AQUA, ["matched_mix_c0", "matched_mix_c1", "matched_mix_c2"])]
    for key, lab, col, members in fams:
        m = t.loc[members]
        ax.scatter(m["calls_per_step"], m["mean_return"], s=150, color=col, alpha=0.45, edgecolor="white",
                   lw=1.5, zorder=3)
        f = t.loc[f"[{key}]"]
        ax.scatter(f["calls_per_step"], f["mean_return"], s=1300, marker="*", color=col, edgecolor="white",
                   lw=2.5, zorder=5)
    # direct labels (offsets in points)
    lab = {"[linucb]": ("LinUCB, pooled  −91.0", (-30, 0), "right", BLUE),
           "[uniform_random]": ("uniform random  −93.9", (30, -2), "left", "#c4511f"),
           "[matched_mix]": ("matched-mix  −93.7", (-30, 0), "right", "#138a60")}
    for k, (txt, off, ha, col) in lab.items():
        ax.annotate(txt, (t.loc[k, "calls_per_step"], t.loc[k, "mean_return"]), xytext=off,
                    textcoords="offset points", ha=ha, va="center", fontsize=26, fontweight="semibold",
                    color=col, zorder=6)
    for c, off in (("linucb_s0", (14, 8)), ("linucb_s1", (14, 6)), ("linucb_s2", (14, 0))):
        ax.annotate(c.split("_")[1], (t.loc[c, "calls_per_step"], t.loc[c, "mean_return"]), xytext=off,
                    textcoords="offset points", fontsize=23, color=BLUE, va="center")
    marks = {"fixed_1": ("s", "fixed h=1"), "fixed_2": ("D", "fixed h=2"), "fixed_3": ("^", "fixed h=3"),
             "heuristic": ("v", "heuristic")}
    for m, (mk, txt) in marks.items():
        ax.scatter(t.loc[m, "calls_per_step"], t.loc[m, "mean_return"], marker=mk, s=260, color=MUTED,
                   edgecolor="white", lw=2, zorder=4)
        ha, off = ("right", (-18, 0)) if m == "fixed_1" else ("left", (18, 0))
        ax.annotate(txt, (t.loc[m, "calls_per_step"], t.loc[m, "mean_return"]), xytext=off,
                    textcoords="offset points", ha=ha, va="center", fontsize=24, color=INK2)
    ax.set_xlabel("diffusion-policy calls per environment step (test)")
    ax.set_ylabel("mean test return")
    handles = [Line2D([0], [0], marker="*", color="w", markerfacecolor=INK2, ms=30,
                      label="family pooled (90 episodes)"),
               Line2D([0], [0], marker="o", color="w", markerfacecolor=INK2, alpha=0.5, ms=13,
                      label="single copy / seed (30)")]
    ax.legend(handles=handles, loc="lower right", bbox_to_anchor=(0.97, 0.14), frameon=False, fontsize=23)
    save(fig, "fig4_v2_return_vs_compute")


# ------------------------------------------------------------------ Fig 7 v2
def fig7():
    g = pd.read_csv(S8)
    grid = pd.read_csv(os.path.join(VAL, "grid_summary.csv")).set_index("method")
    sel = grid.loc["linucb_chunk_l0.025_a1_s0"]
    assert abs(sel["mean_return"] - (-88.67219222162093)) < 1e-9
    W, H = 14.5, 8.6
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([2.3 / W, 1.6 / H, 11.9 / W, 6.8 / H])
    ax.set_xlim(0.40, 0.86)
    ax.set_ylim(-109, -79)
    ax.axvspan(0.50, 0.86, color=NOTELIG, zorder=0, lw=0)
    ax.grid(True, color=GRID, lw=1.2)
    ax.set_axisbelow(True)
    ax.axvline(0.50, color=INK2, lw=2.0, ls=(0, (5, 4)), zorder=1)
    ax.text(0.495, -80.8, "eligible\n≤ 0.50", fontsize=23, color=INK2, ha="right", va="top")
    ax.text(0.845, -80.8, "not eligible (> 0.50)", fontsize=23, color=INK2, ha="right", va="top")
    assert len(g) == 3 and not g["meets_cps_limit"].astype(str).str.lower().isin(["true", "1"]).any()
    for _, r in g.iterrows():
        a = r["method"].split("_a")[1].split("_")[0]
        ax.scatter(r["calls_per_step_micro"], r["mean_return"], s=520, marker="D", facecolor="white",
                   edgecolor=INK, lw=3.2, zorder=5)
        left = r["calls_per_step_micro"] > 0.7
        ax.annotate(f"H=10, α={a}", (r["calls_per_step_micro"], r["mean_return"]), xytext=(-26 if left else 24, 0),
                    textcoords="offset points", fontsize=25, va="center", ha="right" if left else "left", color=INK)
    ax.scatter(sel["calls_per_step"], sel["mean_return"], s=480, color=BLUE, edgecolor="white", lw=3, zorder=5)
    ax.annotate("Stage 7\nselected\n(seed 0)", (sel["calls_per_step"], sel["mean_return"]), xytext=(0, -30),
                textcoords="offset points", fontsize=24, color=BLUE, ha="center", va="top")
    ax.set_xticks([0.4, 0.5, 0.6, 0.7, 0.8])
    ax.set_xlabel("calls per step (validation)")
    ax.set_ylabel("mean validation return")
    save(fig, "fig7_v2_h10_validation")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig3()  # final version: only Fig 3 is redrawn; Figs 1, 4, 7 are reused from poster v2
