"""Render side-by-side Push-T rollouts of several controllers on the same env seed.

The episodes are re-executed with exactly the settings of the evaluation run (same env seed, same
per-call diffusion noise seeds, same frozen policy/controller), and the re-run score is compared with
the score recorded in the evaluation CSV. Frames show the ACTUAL executed action (red cross, drawn by
the official renderer), plus an overlay with the horizon h of the chunk being executed, policy calls
so far, and the running task score (max reward so far).

usage: python make_video.py --seed 4300000 --controllers fixed2,uniform_c0,linucb_s0
           --model-dir results/pusht/final/models/SELECTED --lam L --probs p1,p2,p3
           --episodes results/pusht/final/test/episodes.csv --out results/pusht/videos/x.mp4
"""
import argparse
import os
import pathlib
import sys

import cv2
import imageio
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("WANDB_MODE", "disabled")

from ahpusht.policy_loader import load_policy, policy_fingerprint  # noqa: E402
from ahpusht.rollout import run_jobs  # noqa: E402
from run_pusht import controller_factory, noise_base  # noqa: E402

NICE = {"fixed1": "Fixed h=1", "fixed2": "Fixed h=2", "fixed3": "Fixed h=3", "native": "Native Ta=8"}


def nice(c):
    if c in NICE:
        return NICE[c]
    if c.startswith("uniform"):
        return "Uniform random"
    if c.startswith("matched"):
        return "Matched-mix random"
    if c.startswith("linucb"):
        return "LinUCB (adaptive)"
    return c


def overlay(img, title, meta, final=False):
    img = np.ascontiguousarray(img.copy())
    pad = np.full((64, img.shape[1], 3), 255, np.uint8)
    img = np.concatenate([pad, img], 0)
    cv2.putText(img, title, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 1, cv2.LINE_AA)
    h = "-" if meta["h"] is None else str(meta["h"])
    cv2.putText(img, f"step {meta['step']:3d}  h={h}  calls {meta['calls']}", (6, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (60, 60, 60), 1, cv2.LINE_AA)
    col = (0, 140, 0) if meta["score"] >= 1.0 else (40, 40, 40)
    cv2.putText(img, f"score {meta['score']:.3f}" + ("  DONE" if final else ""), (6, 58),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--controllers", required=True)
    ap.add_argument("--model-dir", default=None)
    ap.add_argument("--lam", type=float, default=0.0)
    ap.add_argument("--probs", default=None)
    ap.add_argument("--episodes", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="mps")
    args = ap.parse_args()
    policy, _ = load_policy(device=args.device)
    fp = policy_fingerprint(policy)
    names = args.controllers.split(",")
    facs = {n: controller_factory(n, args) for n in names}
    specs = [{"key": f"{n}|{args.seed}", "group": "video", "controller": n, "copy": 0,
              "env_seed": args.seed, "noise_seed_base": noise_base(args.seed, 0), "stream": n} for n in names]
    jobs = {}
    run_jobs(policy, specs, lambda s: facs[s["controller"]](s), on_finish=lambda j: jobs.__setitem__(
        j.spec["controller"], j), render_keys={s["key"] for s in specs}, log=lambda m: None)
    assert policy_fingerprint(policy) == fp
    ref = pd.read_csv(args.episodes) if args.episodes else None
    report = []
    for n in names:
        j = jobs[n]
        r = j.result()
        rec = None
        if ref is not None:
            m = ref[(ref.controller == n) & (ref.env_seed == args.seed)]
            rec = float(m["score"].iloc[0]) if len(m) else None
        report.append(f"{n}: rerun score {r['score']:.4f}, steps {r['steps']}, calls {r['calls']}"
                      + (f"; evaluation CSV score {rec:.4f}" if rec is not None else ""))
    T = max(len(jobs[n].frames) for n in names)
    frames = []
    for t in range(T):
        tiles = []
        for n in names:
            j = jobs[n]
            k = min(t, len(j.frames) - 1)
            tiles.append(overlay(j.frames[k], nice(n), j.frame_meta[k], final=(t >= len(j.frames) - 1)))
            tiles.append(np.full((tiles[-1].shape[0], 6, 3), 255, np.uint8))
        frames.append(np.concatenate(tiles[:-1], 1))
    frames += [frames[-1]] * 15  # hold the last frame for 1.5 s
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    imageio.mimsave(args.out, frames, fps=10, macro_block_size=1)
    pathlib.Path(args.out).with_suffix(".txt").write_text(
        f"env seed {args.seed}; 10 fps = real time (control rate 10 Hz)\n" + "\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
