"""Poster v4, 48 x 36 in edition: the same three figures redrawn at the narrower column widths (same data, same type sizes).

Poster v4 figures (targeted revision of v3), drawn at final print size from saved results (read-only).

  fig3_v4_forest      registered held-out comparisons, pooled LinUCB (test_v1/paired_comparisons.csv)
  fig4_v4_compute     test return vs. calls/step, family means + fixed/heuristic (test_v1/method_summary.csv)
  fig7_v4_h10         Stage 8 H=10 validation grid (stage8_h10/plots/h10_grid_validation.csv)
Changes from v3: fixed-schedule vs. random-horizon rows are coloured differently (blue / orange) and only the
comparison significant after Holm has a filled marker; all text is 2-4 pt larger.
Every plotted value is read from these files. No statistic is computed. Output: ../figures/*.pdf|png;
never overwrites.  Usage (from Poster_v4/scripts): python make_poster_v4_figures.py   (needs pandas, matplotlib)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "source_results")
OUT = os.path.join(HERE, "..", "figures")
TEST = os.path.join(SRC, "test_v1_copy", "test_v1")
S8 = os.path.join(SRC, "stage8_h10", "plots", "h10_grid_validation.csv")

FIRA = "/usr/local/texlive/2023/texmf-dist/fonts/opentype/public/fira"
for f in ("FiraSans-Regular.otf", "FiraSans-Medium.otf", "FiraSans-SemiBold.otf", "FiraSans-Bold.otf",
          "FiraSans-Italic.otf"):
    p = os.path.join(FIRA, f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)

BLUE, ORANGE, ORANGEDK, GREEN = "#2a78d6", "#eb6834", "#c4511f", "#138a60"
INK, INK2, MUTED, GRID = "#1a1a1a", "#52514e", "#8f8d87", "#e6e5e1"
BAND1, BAND2, NOTELIG, SIG = "#eaf2fc", "#fdeee7", "#efeeea", "#fff3c4"
TICK, LABEL, ANNOT = 35, 37, 35          # points, at print size (v3: 32, 34, 32)

plt.rcParams.update({
    "font.family": "Fira Sans", "mathtext.fontset": "custom", "mathtext.rm": "Fira Sans",
    "mathtext.it": "Fira Sans:italic", "font.size": ANNOT, "axes.labelsize": LABEL,
    "xtick.labelsize": TICK, "ytick.labelsize": TICK, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 2.4, "xtick.major.width": 2.4,
    "ytick.major.width": 2.4, "xtick.major.size": 11, "ytick.major.size": 11, "axes.spines.top": False,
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
    rand = {"uniform_random", "matched_mix"}
    ys = {"fixed_1": 5.6, "fixed_2": 4.6, "fixed_3": 3.6, "heuristic": 2.6, "uniform_random": 0.6,
          "matched_mix": -0.4}
    W, H = 17.6, 10.4
    fig = plt.figure(figsize=(W, H))
    L, AW, B, AH = 5.1, 6.2, 1.85, 8.35
    ax = fig.add_axes([L / W, B / H, AW / W, AH / H])
    ax.set_xlim(-8, 21)
    ax.set_ylim(-1.05, 6.8)
    ax.axhspan(2.0, 6.8, color=BAND1, zorder=0, lw=0)
    ax.axhspan(-1.05, 1.7, color=BAND2, zorder=0, lw=0)
    ax.text(-7.6, 6.33, "vs. fixed schedules", fontsize=34, fontweight="semibold", color=BLUE, va="center",
            zorder=7, bbox=dict(facecolor=BAND1, edgecolor="none", pad=5))
    ax.text(-7.6, 1.3, "vs. random horizons", fontsize=34, fontweight="semibold", color=ORANGEDK,
            va="center", zorder=7, bbox=dict(facecolor=BAND2, edgecolor="none", pad=5))
    for x in (-5, 5, 10, 15, 20):
        ax.axvline(x, color="white", lw=2.6, zorder=1)
    ax.axvline(0, color=INK, lw=3.2, zorder=2)
    for o in order:
        q, y = reg.loc[o], ys[o]
        sig = q["wilcoxon_p_holm"] < 0.05
        col = ORANGEDK if o in rand else BLUE
        ax.plot([q["ci95_lo"], q["ci95_hi"]], [y, y], color=col, lw=11, solid_capstyle="round", zorder=5)
        # filled marker only where the comparison is significant after Holm
        ax.scatter(q["mean_diff"], y, s=1000, color=col if sig else "white", edgecolor=col,
                   linewidth=6, zorder=6)
        kw = dict(fontsize=36, va="center", color=INK if sig else INK2, fontweight="bold" if sig else "normal")
        ax.annotate(f"{m(q['mean_diff'], '+.1f')}  [{m(q['ci95_lo'], '.1f')}, {m(q['ci95_hi'], '.1f')}]",
                    (1.0, y), xycoords=("axes fraction", "data"), xytext=(26, 0), textcoords="offset points", **kw)
        ax.annotate(f"{q['wilcoxon_p_holm']:.3f}", (1.0, y), xycoords=("axes fraction", "data"),
                    xytext=(345, 0), textcoords="offset points", **kw)
        if sig:
            ax.add_patch(plt.Rectangle((1.0, y - 0.42), 1.0, 0.84, transform=ax.get_yaxis_transform(),
                                       facecolor=SIG, edgecolor="none", zorder=0, clip_on=False))
    for txt, off in (("Δ return [95% CI]", 26), ("Holm p", 345)):
        ax.annotate(txt, (1.0, 6.33), xycoords=("axes fraction", "data"), xytext=(off, 0),
                    textcoords="offset points", fontsize=34, color=INK2, va="center")
    ax.set_yticks([ys[o] for o in order])
    ax.set_yticklabels([names[o] for o in order], fontsize=36, color=INK)
    for o, t in zip(order, ax.get_yticklabels()):
        if reg.loc[o, "wilcoxon_p_holm"] < 0.05:
            t.set_fontweight("bold")
    ax.tick_params(axis="y", length=0, pad=16)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([-5, 0, 5, 10, 15, 20])
    ax.set_xticklabels([m(v, "d") for v in (-5, 0, 5, 10, 15, 20)])
    ax.set_xlabel("LinUCB return minus comparator (30 held-out seeds)", labelpad=10, x=0.62)
    save(fig, "fig3_v4_forest_48")


# ------------------------------------------------------------------ return vs compute
def fig4():
    ms = pd.read_csv(os.path.join(TEST, "method_summary.csv")).set_index("method")
    W, H = 17.6, 7.8
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([2.7 / W, 1.65 / H, 14.6 / W, 5.9 / H])
    ax.set_xlim(0.20, 1.05)
    ax.set_ylim(-101.2, -88.6)
    ax.grid(True, color=GRID, lw=1.5)
    ax.set_axisbelow(True)
    ax.axvline(0.50, color=INK2, lw=2.8, ls=(0, (6, 5)), zorder=1)
    ax.text(0.508, -89.25, "0.50 budget (validation selection)", fontsize=33, color=INK2, va="center")
    fams = [("[linucb]", "LinUCB  " + m(ms.loc["[linucb]", "mean_return"], ".1f"), BLUE, (-36, 0), "right"),
            ("[uniform_random]", "uniform random  " + m(ms.loc["[uniform_random]", "mean_return"], ".1f"),
             ORANGEDK, (36, -10), "left"),
            ("[matched_mix]", "matched-mix  " + m(ms.loc["[matched_mix]", "mean_return"], ".1f"), GREEN,
             (40, -62), "right")]
    for k, txt, col, off, ha in fams:
        x, y = ms.loc[k, "calls_per_step"], ms.loc[k, "mean_return"]
        ax.scatter(x, y, s=2800, marker="*", color=col, edgecolor="white", lw=3, zorder=5)
        ax.annotate(txt, (x, y), xytext=off, textcoords="offset points", ha=ha, va="center", fontsize=36,
                    fontweight="semibold", color=col, zorder=6)
    marks = {"fixed_1": ("s", "fixed h=1", "right"), "fixed_2": ("D", "fixed h=2", "left"),
             "fixed_3": ("^", "fixed h=3", "left"), "heuristic": ("v", "heuristic", "left")}
    for k, (mk, txt, ha) in marks.items():
        x, y = ms.loc[k, "calls_per_step"], ms.loc[k, "mean_return"]
        ax.scatter(x, y, marker=mk, s=700, color=MUTED, edgecolor="white", lw=2.5, zorder=4)
        ax.annotate(txt, (x, y), xytext=(-28 if ha == "right" else 28, 0), textcoords="offset points", ha=ha,
                    va="center", fontsize=33, color=INK2)
    ax.set_xticks([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    ax.set_yticks([-100, -96, -92])
    ax.set_yticklabels([m(v, "d") for v in (-100, -96, -92)])
    ax.set_xlabel("policy calls per environment step (held-out test)")
    ax.set_ylabel("mean test return")
    save(fig, "fig4_v4_compute_48")


# ------------------------------------------------------------------ H=10
def fig7():
    g = pd.read_csv(S8)
    assert len(g) == 3 and not g["meets_cps_limit"].astype(str).str.lower().isin(["true", "1"]).any()
    W, H = 12.0, 5.9
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([2.45 / W, 1.6 / H, 9.3 / W, 4.1 / H])
    ax.set_xlim(0.42, 0.86)
    ax.set_ylim(-111, -77)
    ax.axvspan(0.50, 0.86, color=NOTELIG, zorder=0, lw=0)
    ax.grid(True, color=GRID, lw=1.5)
    ax.set_axisbelow(True)
    ax.axvline(0.50, color=INK, lw=3.4, ls=(0, (6, 5)), zorder=1)
    ax.text(0.495, -78.5, "within\nbudget", fontsize=33, color=INK2, ha="right", va="top", linespacing=1.1)
    ax.text(0.85, -78.5, "over budget\n(> 0.50 calls/step)", fontsize=31, color=INK2, ha="right", va="top", linespacing=1.1)
    for _, r in g.iterrows():
        a = r["method"].split("_a")[1].split("_")[0]
        x, y = r["calls_per_step_micro"], r["mean_return"]
        ax.scatter(x, y, s=1150, marker="D", facecolor="white", edgecolor=INK, lw=4.5, zorder=5)
        left = x > 0.7
        ax.annotate(f"α = {a}", (x, y), xytext=(-36 if left else 36, 0), textcoords="offset points",
                    fontsize=36, va="center", ha="right" if left else "left", color=INK)
    ax.set_xticks([0.5, 0.6, 0.7, 0.8])
    ax.set_yticks([-105, -95, -85])
    ax.set_yticklabels([m(v, "d") for v in (-105, -95, -85)])
    ax.set_xlabel("policy calls per step (validation)")
    ax.set_ylabel("mean return")
    save(fig, "fig7_v4_h10_48")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (fig3, fig4, fig7):
        f()
