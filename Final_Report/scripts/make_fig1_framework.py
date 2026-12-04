"""Figure 1: adaptive execution-horizon control loop (schematic, no data).

Writes ../figures/fig1_framework.{pdf,png}; refuses to overwrite.
Reflects the implementation in stage7_evaluator.py, linucb_controller.py and reward_windows.py:
  * one policy call = one DDIM sample of an 8-step chunk (50 denoising iterations inside the call)
  * the chunk is generated BEFORE h is chosen, so chunk features cost no extra call
  * the first h in {1,2,3} actions are executed open-loop, the rest are discarded
  * bandit update only during training; frozen (greedy) at evaluation
  * Stage 7: reward over the h executed steps; Stage 8: overlapping 10-step windows,
    replanning still happens every h steps.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
BLUE, ORANGE, INK, INK2, MUTED, FILL = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#8f8d87", "#f3f2ef"
plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})


def box(ax, x, y, w, h, title, body, fc=FILL, ec=INK2, ls_=1.35):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="top", fontsize=8.6, weight="bold", color=INK)
    ax.text(x + w / 2, y + h - 5.6, body, ha="center", va="top", fontsize=6.9, color=INK2, linespacing=ls_)


def arrow(ax, pts, color=INK2, ls="-", lw=1.1, label=None, lpos=None, lkw=None):
    for (x0, y0), (x1, y1) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x0, x1], [y0, y1], color=color, lw=lw, ls=ls, solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=9, color=color,
                                 lw=lw, ls=ls, shrinkA=0, shrinkB=0))
    if label:
        kw = {"fontsize": 7.0, "color": color}; kw.update(lkw or {}); ax.text(*lpos, label, **kw)


def main():
    fig = plt.figure(figsize=(7.2, 5.0))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 70)
    ax.axis("off")

    # ---------------- row 1: env -> policy -> chunk ----------------
    box(ax, 2, 46, 19, 15, "Environment",
        "BipedalWalker-v3\nobservation $s_t\\in\\mathbb{R}^{24}$\naction $a\\in[-1,1]^4$")
    box(ax, 26, 46, 23, 15, "Diffusion policy $\\pi_\\theta$",
        "frozen DAgger-R2 checkpoint\nDDIM, 50 denoising iters,\nfixed initial noise")
    arrow(ax, [(21, 55.5), (26, 55.5)])
    ax.text(23.5, 56.4, "$s_t$", ha="center", fontsize=7.4, color=INK2)
    ax.text(37.5, 44.6, "1 call = 1 chunk", ha="center", va="top", fontsize=6.8, color=INK2, style="italic")

    # chunk cells
    cx0, cw, cy, ch = 54, 5.2, 50, 6
    ax.text(cx0 + 1.5 * cw + 1.0, 61.0, "action chunk $A_t=(\\hat a_t,\\ldots,\\hat a_{t+7})$  "
            "— prediction horizon $K=8$", ha="left", fontsize=7.2, color=INK)
    for i in range(8):
        if i < 2:
            fc, ec, tc = BLUE, BLUE, "white"
        elif i == 2:
            fc, ec, tc = "#d6e6f8", BLUE, INK2
        else:
            fc, ec, tc = "white", MUTED, MUTED
        ax.add_patch(Rectangle((cx0 + i * cw, cy), cw - 0.5, ch, fc=fc, ec=ec, lw=0.9))
        ax.text(cx0 + i * cw + (cw - 0.5) / 2, cy + ch / 2, f"$\\hat a_{{t+{i}}}$" if i else "$\\hat a_t$",
                ha="center", va="center", fontsize=6.4, color=tc)
    arrow(ax, [(49, 53), (54, 53)])
    # brace-like labels under chunk
    ax.plot([cx0, cx0 + 2 * cw - 0.5], [cy - 1.0, cy - 1.0], color=BLUE, lw=1.6)
    ax.text(cx0 + 4.6, cy - 1.8, "execute\nfirst $h_t$\n(here $h_t{=}2$)", ha="center", va="top",
            fontsize=6.4, color=BLUE, linespacing=1.25)
    ax.plot([cx0 + 3 * cw, cx0 + 8 * cw - 0.5], [cy - 1.0, cy - 1.0], color=MUTED, lw=1.0)
    ax.text(cx0 + 5.5 * cw, cy - 1.8, "never executed; discarded at replanning", ha="center", va="top",
            fontsize=6.6, color=MUTED)

    # ---------------- row 2: features -> LinUCB ----------------
    box(ax, 26, 25, 23, 14, "Context features $x_t$",
        "$x_t\\in\\mathbb{R}^{13}$: bias, 9 state\nfeatures of $s_t$, 3 features of $A_t$\n(spread, jerk, $|\\hat a_t|$)")
    box(ax, 54, 25, 31, 14, "LinUCB horizon controller",
        "$h_t=\\mathrm{argmax}_{h}\\;\\hat\\theta_h^\\top x_t+\\alpha\\sqrt{x_t^\\top A_h^{-1}x_t}$\n"
        "one ridge model per arm $h$\n(evaluation: frozen, $\\alpha$-bonus off)", fc="#eef4fc", ec=BLUE, ls_=1.75)
    arrow(ax, [(11.5, 46), (11.5, 32), (26, 32)], label="$s_t$", lpos=(13, 33.2))
    arrow(ax, [(51.5, 53), (51.5, 36), (49, 36)], label="$A_t$", lpos=(50.9, 42.0), lkw={"ha": "right"})
    arrow(ax, [(49, 32), (54, 32)], label="$x_t$", lpos=(50.3, 33.2))
    arrow(ax, [(cx0 + 2 * cw - 0.25, 39), (cx0 + 2 * cw - 0.25, cy - 1.0)], color=BLUE,
          label="$h_t\\in\\{1,2,3\\}$", lpos=(cx0 + 2 * cw + 0.8, 41.0), lkw={"color": BLUE})

    # ---------------- replanning loop (over the top) ----------------
    arrow(ax, [(cx0 + cw, cy + ch), (cx0 + cw, 66), (11.5, 66), (11.5, 61)], color=BLUE, lw=1.3)
    ax.text(33, 66.8, "execute $\\hat a_t,\\ldots,\\hat a_{t+h_t-1}$ open-loop; environment returns "
            "$s_{t+h_t}$; replan (next policy call)", ha="center", fontsize=7.0, color=BLUE)

    # ---------------- row 3: learning feedback ----------------
    ax.add_patch(FancyBboxPatch((2, 1), 96, 20, boxstyle="round,pad=0,rounding_size=1.2",
                                fc="white", ec=ORANGE, lw=1.0, ls=(0, (4, 2))))
    ax.text(4, 19.4, "Bandit reward $r_t$ (training episodes only; evaluation uses unmodified env return)",
            fontsize=7.6, color=INK, weight="bold", va="top")
    arrow(ax, [(80, 21), (80, 25)], color=ORANGE,
          label="update $(A_{h_t},b_{h_t})$ with $(x_t,r_t)$", lpos=(81, 22.2), lkw={"color": ORANGE})

    # timelines: decisions with horizons 2,1,3,2,2 over env steps
    hs = [2, 1, 3, 2, 2, 1]
    x0, step = 34, 3.5

    def timeline(y, label, sub):
        ax.text(4, y + 1.2, label, fontsize=7.2, color=INK, va="center", weight="bold")
        ax.text(4, y - 1.6, sub, fontsize=6.6, color=INK2, va="center")
        t = 0
        for k, h in enumerate(hs):
            ax.add_patch(Rectangle((x0 + t * step, y - 0.9), h * step - 0.4, 1.8, fc=BLUE if k == 0 else "#d6e6f8",
                                   ec=BLUE, lw=0.6))
            ax.plot([x0 + t * step, x0 + t * step], [y - 1.8, y + 1.8], color=INK2, lw=0.8)
            t += h
        ax.annotate("", xy=(x0 + t * step + 1.5, y), xytext=(x0 + t * step, y),
                    arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.6, mutation_scale=7))
        ax.text(x0 + t * step + 2.3, y, "env step", fontsize=6.3, color=INK2, va="center")
        return t

    yA, yB = 13.0, 5.3
    timeline(yA, "Stage 7: chunk reward", "$r_t=\\bar r^{\\,adj}_{[t,t+h_t)}-\\lambda/h_t$")
    ax.plot([x0, x0 + 2 * step - 0.4], [yA + 2.3, yA + 2.3], color=ORANGE, lw=2.2)
    ax.text(x0 + 2 * step + 0.6, yA + 2.3, "feedback = the $h_t$ executed steps", fontsize=6.4,
            color=ORANGE, va="center")

    timeline(yB, "Stage 8: H=10 delayed window", "$r_t=\\frac{1}{10}\\sum_{k<10} r^{adj}_{t+k}-\\lambda/h_t$")
    # overlapping 10-step windows of the first three decisions
    starts = [0, 2, 3]
    for j, s in enumerate(starts):
        yy = yB + 2.0 + 0.9 * j
        ax.plot([x0 + s * step, x0 + (s + 10) * step - 0.4], [yy, yy], color=ORANGE, lw=1.6 if j == 0 else 1.0,
                alpha=1.0 if j == 0 else 0.55)
    ax.text(x0 + 13 * step + 1.5, yB + 2.6, "overlapping 10-step\nwindows; replanning\nstill every $h_t$ steps",
            fontsize=6.3, color=ORANGE, va="center", ha="left")

    for ext in ("pdf", "png"):
        p = os.path.join(OUT, f"fig1_framework.{ext}")
        if os.path.exists(p):
            sys.exit(f"refusing to overwrite {p}")
        fig.savefig(p, dpi=220, bbox_inches="tight", facecolor="white")
    print("wrote fig1_framework")


if __name__ == "__main__":
    main()
