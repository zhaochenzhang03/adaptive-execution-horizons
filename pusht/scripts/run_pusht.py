"""Push-T adaptive-execution-horizon experiments (smoke / pilot / final).

Sub-commands
  eval   --out DIR --seeds A:B --controllers fixed1,fixed2,... [--model-dir D --lam L] [--probs p1,p2,p3]
  train  --out DIR --seeds A:B --alpha a --lam l --bandit-seed s [--stream-limit k]

Every eval group writes DIR/episodes.csv (one row per episode, appended as episodes finish, so a rerun
skips finished keys) and DIR/decisions_<controller>.npz (every decision: step, h, context x).
The frozen-policy fingerprint is checked before and after every run.

Diffusion sampling noise: episode with env seed e uses noise seed e*1000 + k for its k-th policy call,
for EVERY controller (common random numbers). Controllers therefore differ only in which h they pick.
A separate "native_n{r}" controller (official Ta=8 execution) uses base e*1000 + 500000*r to measure
how much the score moves with the sampling noise alone.
"""
import argparse
import csv
import json
import os
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("WANDB_MODE", "disabled")

from ahpusht.policy_loader import load_policy, policy_fingerprint, DEFAULT_CKPT  # noqa: E402
from ahpusht import envs  # noqa: E402
from ahpusht.rollout import run_jobs  # noqa: E402
from ahpusht.controllers import Fixed, RandomMix, LinUCBController, ARMS  # noqa: E402
from ahpusht.linucb import DisjointLinUCB  # noqa: E402

FIELDS = ["key", "group", "controller", "copy", "env_seed", "noise_seed_base", "stream", "score",
          "final_reward", "success", "steps", "calls", "calls_per_step", "mean_h", "n_h1", "n_h2",
          "n_h3", "mean_feedback"]


def parse_seeds(s):
    a, b = s.split(":")
    return list(range(int(a), int(b)))


def noise_base(env_seed, rep=0):
    return int(env_seed) * 1000 + 500000 * int(rep)


def controller_factory(name, args):
    """name like fixed1, fixed2, fixed3, native, native_n1, uniform_c0, matched_c1, linucb_s2"""
    if name.startswith("fixed"):
        return lambda spec: Fixed(int(name[5:]))
    if name.startswith("native"):
        return lambda spec: Fixed(8)
    if name.startswith("uniform_c"):
        c = int(name.split("_c")[1])
        return lambda spec: RandomMix(c, spec["env_seed"])
    if name.startswith("matched_c"):
        c = int(name.split("_c")[1])
        probs = [float(p) for p in args.probs.split(",")]
        return lambda spec: RandomMix(100 + c, spec["env_seed"], probs=probs)
    if name.startswith("linucb_s"):
        s = int(name.split("_s")[1])
        model = DisjointLinUCB.load(os.path.join(args.model_dir, f"bandit_s{s}.npz")).freeze()
        return lambda spec: LinUCBController(model, args.lam, train=False)
    raise ValueError(name)


def append_rows(path, rows):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        for r in rows:
            w.writerow(r)


def done_keys(path):
    if not path.exists():
        return set()
    with open(path) as f:
        return {r["key"] for r in csv.DictReader(f)}


def cmd_eval(args, policy):
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = parse_seeds(args.seeds)
    ep_csv = out / "episodes.csv"
    finished = done_keys(ep_csv)
    specs, factories = [], {}
    for name in args.controllers.split(","):
        factories[name] = controller_factory(name, args)
        copy = int(name.split("_")[-1][1:]) if ("_c" in name or "_s" in name or "_n" in name) else 0
        rep = copy if name.startswith("native_n") else 0
        for e in seeds:
            key = f"{name}|{e}"
            if key in finished:
                continue
            specs.append({"key": key, "group": out.name, "controller": name, "copy": copy,
                          "env_seed": e, "noise_seed_base": noise_base(e, rep), "stream": name})
    print(f"[eval] {out}: {len(specs)} episodes to run ({len(finished)} already done)", flush=True)
    if not specs:
        return
    dec = {}

    def on_finish(job):
        append_rows(ep_csv, [job.result()])
        dec.setdefault(job.spec["controller"], []).extend(
            [(job.spec["env_seed"],) + d for d in job.decisions])

    run_jobs(policy, specs, lambda s: factories[s["controller"]](s), on_finish=on_finish,
             max_batch=args.max_batch, log=lambda m: print(m, flush=True))
    for name, rows in dec.items():
        p = out / f"decisions_{name}.npz"
        arr = np.array(rows, dtype=np.float64)
        if p.exists():
            arr = np.concatenate([np.load(p)["d"], arr])
        np.savez_compressed(p, d=arr, columns=np.array(["env_seed", "step", "h"] + envs.FEATURE_NAMES))


def cmd_train(args, policy):
    """--configs 'alpha:lam:seed;...' trains several independent bandits concurrently (one stream
    each, sharing policy batches). Bandit (alpha, lam, s) is saved to OUT/a{alpha}_l{lam}/bandit_s{s}.npz.
    Within a stream at most --stream-limit episodes run at once; their decisions use the model as
    updated so far (feedback is applied as soon as each executed chunk ends)."""
    root = pathlib.Path(args.out)
    seeds = parse_seeds(args.seeds)
    cfgs = []
    for c in args.configs.split(";"):
        a, l, s = c.split(":")
        cfgs.append((float(a), float(l), int(s)))
    models, specs, rows, outs = {}, [], {}, {}
    for (a, l, s) in cfgs:
        out = root / f"a{a:g}_l{l:g}"
        out.mkdir(parents=True, exist_ok=True)
        mpath = out / f"bandit_s{s}.npz"
        if mpath.exists():
            print(f"[train] {mpath} exists, skipping", flush=True)
            continue
        name = f"a{a:g}_l{l:g}_s{s}"
        models[name] = (DisjointLinUCB(ARMS, envs.CONTEXT_DIM, alpha=a), l)
        outs[name] = (out, s, a, l)
        rows[name] = []
        # bandit seed s: its own order of the training seeds and its own noise stream
        order = np.random.default_rng(s).permutation(seeds)
        outs[name] = outs[name] + ([int(e) for e in order],)
        specs += [{"key": f"train_{name}|{e}", "group": out.name, "controller": f"linucb_train_{name}",
                   "copy": s, "env_seed": int(e),
                   "noise_seed_base": noise_base(e, 0) + 77 * (s + 1), "stream": name} for e in order]
    if not specs:
        return
    # every stream starts at once: run_jobs admits up to stream_limit active jobs per stream

    def on_finish(job):
        r = job.result()
        m = models[job.spec["stream"]][0]
        r["n_updates_total"] = int(m.n_updates.sum())
        rows[job.spec["stream"]].append(r)

    def make(spec):
        m, lam = models[spec["stream"]]
        return LinUCBController(m, lam, train=True)

    run_jobs(policy, specs, make, stream_limit=args.stream_limit, on_finish=on_finish,
             max_batch=args.max_batch, log=lambda msg: print(msg, flush=True))
    for name, (m, lam) in models.items():
        out, s, a, l, order = outs[name]
        m.save(out / f"bandit_s{s}.npz")
        with open(out / f"train_log_s{s}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS + ["n_updates_total"], extrasaction="ignore")
            w.writeheader()
            w.writerows(rows[name])
        json.dump({"alpha": a, "lam": l, "bandit_seed": s, "train_seeds_in_order": order,
                   "stream_limit": args.stream_limit, "n_updates": m.n_updates.tolist(),
                   "feedback": "100*(r_end-r_start)/n_exec - lam/h  (pp of coverage-reward per step)"},
                  open(out / f"train_config_s{s}.json", "w"), indent=2)
        print(f"[train] saved {out}/bandit_s{s}.npz; updates per arm {m.n_updates.tolist()}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["eval", "train"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--controllers", default="")
    ap.add_argument("--model-dir", default=None)
    ap.add_argument("--lam", type=float, default=0.0)
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--probs", default=None)
    ap.add_argument("--configs", default="1:0:0")
    ap.add_argument("--stream-limit", type=int, default=8)
    ap.add_argument("--max-batch", type=int, default=256)
    ap.add_argument("--device", default="mps")
    args = ap.parse_args()
    t0 = time.time()
    policy, cfg = load_policy(DEFAULT_CKPT, device=args.device)
    fp = policy_fingerprint(policy)
    {"eval": cmd_eval, "train": cmd_train}[args.cmd](args, policy)
    assert policy_fingerprint(policy) == fp, "policy weights changed!"
    print(f"[done] {args.cmd} {args.out} in {time.time() - t0:.0f}s; policy fingerprint unchanged "
          f"({fp:.6f})", flush=True)


if __name__ == "__main__":
    main()
