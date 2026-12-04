"""Statistics, comparison table and figures for the Push-T horizon experiment.

usage: python analyze_pusht.py --episodes A.csv [B.csv ...] --out DIR --label "held-out test"
                               [--decisions-dir D] [--budget 0.5] [--exploratory]

Paired analysis (per env seed): methods with several copies (random RNG seeds, LinUCB bandit seeds,
native noise replicates) are first averaged over copies per seed ("pooled"), then
diff_e = LinUCB_e - baseline_e.
  * 95% CI: paired percentile bootstrap over seeds (20,000 resamples, rng seed 0)
  * test: two-sided paired sign-flip permutation test on the mean difference (200,000 draws, rng 0);
    Wilcoxon signed-rank reported as a secondary check (zero differences dropped)
  * Holm correction over the registered family: fixed1, fixed2, fixed3, uniform, matched.
    native (official Ta=8 execution) is reported descriptively, outside the family.
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FAMILY = {"fixed1": "Fixed h=1", "fixed2": "Fixed h=2", "fixed3": "Fixed h=3",
          "uniform": "Uniform random", "matched": "Matched-mix random"}
LABELS = {**FAMILY, "native": "Native (Ta=8, official)", "linucb": "LinUCB"}
ORDER = ["native", "fixed1", "fixed2", "fixed3", "uniform", "matched", "linucb"]
BLUE, ORANGE, GREY, RED = "#2b6cb0", "#dd6b20", "#718096", "#c53030"


def family_of(c):
    if c.startswith("fixed"):
        return c
    for k in ["native", "uniform", "matched", "linucb"]:
        if c.startswith(k):
            return k
    return c


def bootstrap_ci(d, n=20000, seed=0):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n, len(d)))
    m = d[idx].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def signflip_p(d, n=200000, seed=0):
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(n, len(d)))
    null = np.abs((signs * d).mean(1))
    return float((np.sum(null >= obs - 1e-12) + 1) / (n + 1))


def holm(ps):
    ps = np.asarray(ps, dtype=float)
    order = np.argsort(ps)
    adj = np.empty_like(ps)
    running = 0.0
    m = len(ps)
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * ps[i]))
        adj[i] = running
    return adj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--decisions-dir", default=None)
    ap.add_argument("--budget", type=float, default=0.5)
    ap.add_argument("--exploratory", action="store_true")
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.concat([pd.read_csv(p) for p in args.episodes], ignore_index=True)
    df["family"] = df["controller"].map(family_of)
    fams = [f for f in ORDER if f in set(df["family"])]

    # ---------------- comparison table ----------------
    calls_f1 = None
    rows = []
    for f in fams:
        d = df[df.family == f]
        per_seed = d.groupby("env_seed")["score"].mean()
        tot_calls, tot_steps = d["calls"].sum(), d["steps"].sum()
        nh = d[["n_h1", "n_h2", "n_h3"]].sum()
        mean_h = (nh["n_h1"] + 2 * nh["n_h2"] + 3 * nh["n_h3"]) / nh.sum() if nh.sum() > 0 else \
            (8.0 if f == "native" else np.nan)
        rows.append({
            "family": f, "controller": LABELS.get(f, f), "copies": d["controller"].nunique(),
            "episodes": len(d), "seeds": d["env_seed"].nunique(),
            "mean_score": d["score"].mean(), "std_score": d["score"].std(ddof=1),
            "std_per_seed_pooled": per_seed.std(ddof=1),
            "success_rate": d["success"].mean(), "mean_steps": d["steps"].mean(),
            "calls_per_step": tot_calls / tot_steps, "total_calls": int(tot_calls),
            "calls_per_episode": tot_calls / len(d), "mean_selected_h": mean_h,
            "copy_means": "; ".join(f"{c}={g['score'].mean():.4f}" for c, g in d.groupby("controller"))
            if d["controller"].nunique() > 1 else "",
        })
        if f == "fixed1":
            calls_f1 = tot_calls / len(d)
    tab = pd.DataFrame(rows)
    if calls_f1:
        tab["relative_inference_calls"] = tab["calls_per_episode"] / calls_f1
    tab.to_csv(out / "comparison_table.csv", index=False)

    # ---------------- paired statistics ----------------
    stats_rows = []
    if "linucb" in fams:
        lin = df[df.family == "linucb"].groupby("env_seed")["score"].mean()
        for f in [x for x in ["fixed1", "fixed2", "fixed3", "uniform", "matched", "native"] if x in fams]:
            b = df[df.family == f].groupby("env_seed")["score"].mean()
            common = lin.index.intersection(b.index)
            d = (lin.loc[common] - b.loc[common]).to_numpy()
            lo, hi = bootstrap_ci(d)
            nz = d[np.abs(d) > 1e-12]
            w_p = float(stats.wilcoxon(nz).pvalue) if len(nz) >= 6 else float("nan")
            stats_rows.append({"comparison": f"LinUCB - {LABELS[f]}", "baseline": f, "n_seeds": len(d),
                               "mean_diff": d.mean(), "sd_diff": d.std(ddof=1), "ci_low": lo, "ci_high": hi,
                               "n_nonzero": len(nz), "wins": int((d > 1e-12).sum()),
                               "losses": int((d < -1e-12).sum()),
                               "p_signflip": signflip_p(d), "p_wilcoxon": w_p,
                               "in_holm_family": f in FAMILY})
        st = pd.DataFrame(stats_rows)
        fam_mask = st["in_holm_family"]
        st["p_holm"] = np.nan
        st.loc[fam_mask, "p_holm"] = holm(st.loc[fam_mask, "p_signflip"].to_numpy())
        st["significant_holm_0.05"] = st["p_holm"] < 0.05
        st.to_csv(out / "paired_stats.csv", index=False)
    else:
        st = None

    tag = (" (EXPLORATORY)" if args.exploratory else "") + (f"\n{args.label}" if args.label else "")
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

    # ---------------- Figure 1: score vs compute ----------------
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for _, r in tab.iterrows():
        f = r["family"]
        col = ORANGE if f == "linucb" else (BLUE if f.startswith("fixed") else GREY)
        mk = {"linucb": "*", "uniform": "s", "matched": "D", "native": "^"}.get(f, "o")
        ax.scatter(r["calls_per_step"], r["mean_score"], s=240 if f == "linucb" else 90, color=col,
                   marker=mk, zorder=3, edgecolor="white", linewidth=1.2)
        off, ha = ((-10, -14), "right") if f == "matched" else ((8, 6), "left")
        ax.annotate(r["controller"], (r["calls_per_step"], r["mean_score"]), textcoords="offset points",
                    xytext=off, ha=ha, fontsize=10)
    if args.budget:
        ax.axvline(args.budget, color=RED, ls="--", lw=1.2)
        ax.text(args.budget + 0.01, ax.get_ylim()[0] + 0.002, f"budget {args.budget:.2f} calls/step",
                color=RED, fontsize=9, va="bottom")
    ax.set_xlabel("diffusion-policy calls per environment step")
    ax.set_ylabel("mean Push-T score (max coverage / 0.95)")
    ax.set_title("Push-T: task score vs. inference compute" + tag, fontsize=12)
    ax.set_xlim(0, 1.1)
    fig.tight_layout()
    fig.savefig(out / "fig1_score_vs_compute.png", dpi=200)
    fig.savefig(out / "fig1_score_vs_compute.pdf")
    plt.close(fig)

    # ---------------- Figure 2: paired differences ----------------
    if st is not None and len(st):
        fig, ax = plt.subplots(figsize=(7.2, 0.62 * len(st) + 1.4))
        y = np.arange(len(st))[::-1]
        for yi, (_, r) in zip(y, st.iterrows()):
            fixed = r["baseline"].startswith("fixed") or r["baseline"] == "native"
            col = BLUE if fixed else ORANGE
            sig = bool(r["significant_holm_0.05"]) if r["in_holm_family"] else False
            ax.plot([r["ci_low"], r["ci_high"]], [yi, yi], color=col, lw=2.4)
            ax.scatter(r["mean_diff"], yi, s=70, color=col if sig else "white", edgecolor=col, lw=2, zorder=3)
            ptxt = f"Holm p={r['p_holm']:.3f}" if r["in_holm_family"] else "descriptive"
            ax.text(1.02, yi, f"{r['mean_diff']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]  {ptxt}",
                    transform=ax.get_yaxis_transform(), va="center", fontsize=9)
        ax.axvline(0, color="black", lw=1)
        ax.set_yticks(y)
        ax.set_yticklabels(["vs " + LABELS[b] for b in st["baseline"]])
        ax.set_xlabel("LinUCB − baseline, mean paired score difference (95% bootstrap CI)")
        ax.set_title("LinUCB vs. baselines, paired by env seed" + tag, fontsize=12)
        fig.tight_layout()
        fig.subplots_adjust(right=0.58)
        fig.savefig(out / "fig2_paired_differences.png", dpi=200)
        fig.savefig(out / "fig2_paired_differences.pdf")
        plt.close(fig)

    # ---------------- Figure 3: horizon distribution ----------------
    lin = df[df.family == "linucb"]
    if len(lin):
        fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"width_ratios": [1, 1.5]})
        ax = axes[0]
        copies = sorted(lin["controller"].unique())
        w = 0.8 / max(len(copies), 1)
        for i, c in enumerate(copies):
            nh = lin[lin.controller == c][["n_h1", "n_h2", "n_h3"]].sum().to_numpy(dtype=float)
            ax.bar(np.arange(3) + (i - (len(copies) - 1) / 2) * w, nh / nh.sum(), width=w,
                   label=c.replace("linucb_", "bandit "), color=ORANGE, alpha=0.45 + 0.55 * (i + 1) / len(copies))
        ax.set_xticks(range(3))
        ax.set_xticklabels(["h=1", "h=2", "h=3"])
        ax.set_ylabel("fraction of decisions")
        ax.set_title("LinUCB horizon choices")
        ax.legend(fontsize=9, frameon=False)
        ax = axes[1]
        if args.decisions_dir:
            dd = []
            for p in sorted(pathlib.Path(args.decisions_dir).glob("decisions_linucb_*.npz")):
                z = np.load(p)
                dd.append(pd.DataFrame(z["d"], columns=[str(c) for c in z["columns"]]))
            if dd:
                dec = pd.concat(dd, ignore_index=True)
                feats = ["agent_block_dist", "block_goal_pos_err", "last_reward", "chunk_spread"]
                nice = {"agent_block_dist": "agent–block dist.", "block_goal_pos_err": "block–goal dist.",
                        "last_reward": "current coverage", "chunk_spread": "chunk spread"}
                res = []
                for k, fname in enumerate(feats):
                    q = pd.qcut(dec[fname].rank(method="first"), 4, labels=False)
                    mh = dec.groupby(q)["h"].mean()
                    res.append({"feature": fname, **{f"q{i + 1}_mean_h": float(mh.get(i, np.nan)) for i in range(4)}})
                    ax.plot(range(1, 5), mh.values, marker="o", label=nice[fname])
                pd.DataFrame(res).to_csv(out / "horizon_by_feature_quartile.csv", index=False)
                ax.set_xticks(range(1, 5))
                ax.set_xticklabels(["Q1\n(low)", "Q2", "Q3", "Q4\n(high)"])
                ax.set_ylabel("mean selected h")
                ax.set_title("Mean h by context-feature quartile (correlational)")
                ax.legend(fontsize=9, frameon=False)
        fig.suptitle("Push-T LinUCB horizon selection" + tag, fontsize=12)
        fig.tight_layout()
        fig.savefig(out / "fig3_horizon_distribution.png", dpi=200)
        fig.savefig(out / "fig3_horizon_distribution.pdf")
        plt.close(fig)

    # ---------------- markdown table ----------------
    lines = ["| Controller | Mean Push-T score | Std | Success | Calls/step | Relative inference calls | Mean selected h |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for _, r in tab.iterrows():
        rel = f"{r['relative_inference_calls']:.3f}" if "relative_inference_calls" in tab else ""
        lines.append(f"| {r['controller']} ({r['episodes']} ep.) | {r['mean_score']:.4f} | {r['std_score']:.4f} | "
                     f"{r['success_rate']:.2f} | {r['calls_per_step']:.3f} | {rel} | {r['mean_selected_h']:.2f} |")
    if st is not None and len(st):
        lines += ["", "| Comparison | n | Mean diff | 95% CI | W/L | p (sign-flip) | Holm p | p (Wilcoxon) |",
                  "|---|---:|---:|---|---|---:|---:|---:|"]
        for _, r in st.iterrows():
            hp = f"{r['p_holm']:.3f}" if r["in_holm_family"] else "–"
            lines.append(f"| {r['comparison']} | {r['n_seeds']} | {r['mean_diff']:+.4f} | "
                         f"[{r['ci_low']:+.4f}, {r['ci_high']:+.4f}] | {r['wins']}/{r['losses']} | "
                         f"{r['p_signflip']:.3f} | {hp} | {r['p_wilcoxon']:.3f} |")
    (out / "comparison_table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    json.dump({"episodes": args.episodes, "label": args.label, "exploratory": args.exploratory,
               "budget": args.budget}, open(out / "analysis_config.json", "w"), indent=2)


if __name__ == "__main__":
    main()
