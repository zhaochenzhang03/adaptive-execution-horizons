"""Poster v3 (visual redesign) figures, drawn at final print size from saved results (read-only).

  fig3_v3_forest      registered held-out comparisons, pooled LinUCB only (test_v1/paired_comparisons.csv)
  fig4_v3_compute     test return vs. calls/step, family means + fixed/heuristic (test_v1/method_summary.csv)
  fig7_v3_h10         Stage 8 H=10 validation grid (stage8_h10/plots/h10_grid_validation.csv)
Every plotted value is read from these files; asserts tie them to the registered tables.
No statistic is computed. Output: ../figures/*.pdf|png; never overwrites.
Usage (from Poster_v3/scripts): python make_poster_v3_figures.py   (needs pandas, matplotlib)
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
TICK, LABEL, ANNOT = 32, 34, 32          # points, at print size

plt.rcParams.update({
    "font.family": "Fira Sans", "mathtext.fontset": "custom", "mathtext.rm": "Fira Sans",
    "mathtext.it": "Fira Sans:italic", "font.size": ANNOT, "axes.labelsize": LABEL,
    "xtick.labelsize": TICK, "ytick.labelsize": TICK, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 2.2, "xtick.major.width": 2.2,
    "ytick.major.width": 2.2, "xtick.major.size": 10, "ytick.major.size": 10, "axes.spines.top": False,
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



MINUS = "−"


def m(x, fmt):
    return format(x, fmt).replace("-", MINUS)


# ------------------------------------------------------------------ forest
def fig3():
    reg = pd.read_csv(os.path.join(TEST, "paired_comparisons.csv")).set_index("other")
    order = ["fixed_1", "fixed_2", "fixed_3", "heuristic", "uniform_random", "matched_mix"]
    assert list(reg["n_seeds"].unique()) == [30]
    names = {"fixed_1": "fixed h = 1", "fixed_2": "fixed h = 2", "fixed_3": "fixed h = 3",
             "heuristic": "state heuristic", "uniform_random": "uniform random",
             "matched_mix": "matched-mix random"}
    ys = {"fixed_1": 5.6, "fixed_2": 4.6, "fixed_3": 3.6, "heuristic": 2.6, "uniform_random": 0.7,
          "matched_mix": -0.3}
    W, H = 21.7, 10.6
    fig = plt.figure(figsize=(W, H))
    L, AW, B, AH = 5.55, 8.7, 1.75, 8.65
    ax = fig.add_axes([L / W, B / H, AW / W, AH / H])
    ax.set_xlim(-8, 21)
    ax.set_ylim(-0.95, 6.75)
    ax.axhspan(2.05, 6.75, color=BAND1, zorder=0, lw=0)
    ax.axhspan(-0.95, 1.75, color=BAND2, zorder=0, lw=0)
    ax.text(-7.6, 6.32, "vs. fixed schedules", fontsize=32, fontweight="semibold", color=BLUE, va="center", zorder=7,
            bbox=dict(facecolor=BAND1, edgecolor="none", pad=5))
    ax.text(-7.6, 1.38, "vs. random horizons", fontsize=32, fontweight="semibold", color="#c4511f",
            va="center", zorder=7, bbox=dict(facecolor=BAND2, edgecolor="none", pad=5))
    for x in (-5, 5, 10, 15, 20):
        ax.axvline(x, color="white", lw=2.6, zorder=1)
    ax.axvline(0, color=INK, lw=3, zorder=2)
    for o in order:
        q, y = reg.loc[o], ys[o]
        sig = q["wilcoxon_p_holm"] < 0.05
        ax.plot([q["ci95_lo"], q["ci95_hi"]], [y, y], color=BLUE, lw=11, solid_capstyle="round", zorder=5)
        ax.scatter(q["mean_diff"], y, s=900, color=BLUE, edgecolor="white", linewidth=4, zorder=6)
        kw = dict(fontsize=38, va="center", color=INK if sig else INK2, fontweight="bold" if sig else "normal")
        ax.annotate(f"{m(q['mean_diff'], '+.1f')}  [{m(q['ci95_lo'], '.1f')}, {m(q['ci95_hi'], '.1f')}]",
                    (1.0, y), xycoords=("axes fraction", "data"), xytext=(26, 0), textcoords="offset points", **kw)
        ax.annotate(f"{q['wilcoxon_p_holm']:.3f}", (1.0, y), xycoords=("axes fraction", "data"),
                    xytext=(400, 0), textcoords="offset points", **kw)
        if sig:
            ax.add_patch(plt.Rectangle((1.0, y - 0.42), 0.97, 0.84, transform=ax.get_yaxis_transform(),
                                       facecolor="#fff3c4", edgecolor="none", zorder=0, clip_on=False))
    for txt, off in (("Δ return [95% CI]", 26), ("Holm p", 400)):
        ax.annotate(txt, (1.0, 6.32), xycoords=("axes fraction", "data"), xytext=(off, 0),
                    textcoords="offset points", fontsize=32, color=INK2, va="center")
    ax.set_yticks([ys[o] for o in order])
    ax.set_yticklabels([names[o] for o in order], fontsize=38, color=INK)
    for o, t in zip(order, ax.get_yticklabels()):
        if reg.loc[o, "wilcoxon_p_holm"] < 0.05:
            t.set_fontweight("bold")
    ax.tick_params(axis="y", length=0, pad=16)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([-5, 0, 5, 10, 15, 20])
    ax.set_xlabel("LinUCB return minus comparator  (30 held-out seeds)", labelpad=10)
    save(fig, "fig3_v3_forest")


# ------------------------------------------------------------------ return vs compute
def fig4():
    ms = pd.read_csv(os.path.join(TEST, "method_summary.csv")).set_index("method")
    W, H = 21.7, 8.0
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([2.55 / W, 1.55 / H, 18.75 / W, 6.25 / H])
    ax.set_xlim(0.30, 1.05)
    ax.set_ylim(-101.2, -88.8)
    ax.grid(True, color=GRID, lw=1.5)
    ax.set_axisbelow(True)
    ax.axvline(0.50, color=INK2, lw=2.6, ls=(0, (6, 5)), zorder=1)
    ax.text(0.508, -89.4, "0.50 budget (validation selection)", fontsize=30, color=INK2, va="center")
    fams = [("[linucb]", "LinUCB  " + m(ms.loc["[linucb]", "mean_return"], ".1f"), BLUE, (-34, 0), "right"),
            ("[uniform_random]", "uniform random  " + m(ms.loc["[uniform_random]", "mean_return"], ".1f"),
             "#c4511f", (34, -10), "left"),
            ("[matched_mix]", "matched-mix  " + m(ms.loc["[matched_mix]", "mean_return"], ".1f"), "#138a60",
             (40, -58), "right")]
    for k, txt, col, off, ha in fams:
        x, y = ms.loc[k, "calls_per_step"], ms.loc[k, "mean_return"]
        ax.scatter(x, y, s=2600, marker="*", color=col, edgecolor="white", lw=3, zorder=5)
        ax.annotate(txt, (x, y), xytext=off, textcoords="offset points", ha=ha, va="center", fontsize=34,
                    fontweight="semibold", color=col, zorder=6)
    marks = {"fixed_1": ("s", "fixed h=1", "right"), "fixed_2": ("D", "fixed h=2", "left"),
             "fixed_3": ("^", "fixed h=3", "left"), "heuristic": ("v", "heuristic", "left")}
    for k, (mk, txt, ha) in marks.items():
        x, y = ms.loc[k, "calls_per_step"], ms.loc[k, "mean_return"]
        ax.scatter(x, y, marker=mk, s=650, color=MUTED, edgecolor="white", lw=2.5, zorder=4)
        ax.annotate(txt, (x, y), xytext=(-26 if ha == "right" else 26, 0), textcoords="offset points", ha=ha,
                    va="center", fontsize=30, color=INK2)
    ax.set_xticks([0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    ax.set_xlabel("policy calls per environment step (held-out test)")
    ax.set_ylabel("mean test return")
    save(fig, "fig4_v3_compute")


# ------------------------------------------------------------------ H=10
def fig7():
    g = pd.read_csv(S8)
    assert len(g) == 3 and not g["meets_cps_limit"].astype(str).str.lower().isin(["true", "1"]).any()
    W, H = 15.7, 7.0
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([2.45 / W, 1.55 / H, 12.85 / W, 5.25 / H])
    ax.set_xlim(0.40, 0.86)
    ax.set_ylim(-110, -78)
    ax.axvspan(0.50, 0.86, color=NOTELIG, zorder=0, lw=0)
    ax.grid(True, color=GRID, lw=1.5)
    ax.set_axisbelow(True)
    ax.axvline(0.50, color=INK2, lw=2.6, ls=(0, (6, 5)), zorder=1)
    ax.text(0.49, -80, "within\nbudget", fontsize=30, color=INK2, ha="right", va="top")
    ax.text(0.85, -80, "over budget (> 0.50)", fontsize=30, color=INK2, ha="right", va="top")
    for _, r in g.iterrows():
        a = r["method"].split("_a")[1].split("_")[0]
        x, y = r["calls_per_step_micro"], r["mean_return"]
        ax.scatter(x, y, s=900, marker="D", facecolor="white", edgecolor=INK, lw=4, zorder=5)
        left = x > 0.7
        ax.annotate(f"α = {a}", (x, y), xytext=(-34 if left else 34, 0), textcoords="offset points",
                    fontsize=32, va="center", ha="right" if left else "left", color=INK)
    ax.set_xticks([0.4, 0.5, 0.6, 0.7, 0.8])
    ax.set_yticks([-105, -95, -85])
    ax.set_xlabel("policy calls per step (validation)")
    ax.set_ylabel("mean return")
    save(fig, "fig7_v3_h10")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (fig3, fig4, fig7):
        f()
