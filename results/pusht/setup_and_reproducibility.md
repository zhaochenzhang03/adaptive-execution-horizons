# Push-T benchmark: setup and reproducibility

This is an additional experiment for the project *Adaptive Execution Horizons for Diffusion Policies*. The BipedalWalker report, posters and results in this repository were not modified. All Push-T code is in `pusht/` and all Push-T outputs are in `results/pusht/`, on git branch `pusht-benchmark`.

## 1. Existing project: what was reused

- **Original code not available:** the original BipedalWalker implementation (DDIM policy, Disjoint LinUCB, context, rollouts) ran on Colab and is **not on this machine**. Only the report, posters and copies of its result files are in the repository.
- **What was reused:** the method specification from the report, re-implemented for Push-T:
  - Disjoint LinUCB with A = I and b = 0;
  - the UCB rule during training, and greedy frozen selection at evaluation;
  - updating only the selected arm;
  - compute-aware feedback − λ/h;
  - h ∈ {1, 2, 3};
  - calls/step as the compute metric;
  - the 0.50 calls/step validation budget;
  - the same baseline set and the same paired / Holm analysis.
- **Changed for Push-T:** the context features and the per-step "reward" term of the feedback (sections 5 and 6).

## 2. Hardware and software

| Item | Value |
|---|---|
| Machine | Apple M1 Pro (8 CPU cores, 16 GB), macOS 26.5.2. No CUDA |
| Policy device | Apple GPU via PyTorch MPS. One batched 100-step DDPM call costs ≈ 2.8 s at batch 1 and ≈ 0.14 s per sample at batch 128–256 |
| Python env | conda env `pusht_dp`: Python 3.9.23, torch 2.2.2, numpy 1.26.4, scipy 1.11.4 |
| Simulation and other packages | gym 0.21.0, pymunk 6.2.1, shapely 2.0.7, diffusers 0.11.1, hydra-core 1.2.0, dill 0.3.5.1, einops 0.4.1, opencv-python-headless 4.8.1.78, scikit-image 0.21.0, pygame 2.1.2, zarr 2.12.0 |
| Full list | `pip_freeze_pusht_dp.txt` |
| Official code | `real-stanford/diffusion_policy` at commit `5ba07ac6661db573af695b419a7947ecb704690f` (2024-12-24), cloned **unmodified** into `pusht/third_party/diffusion_policy/` (ignored by git) |

**Differences from the official `conda_environment_macos.yaml`:**
- torch 2.2.2 instead of 1.12.1, and shapely 2.0.7 instead of 1.8.4, because the old wheels are not available for arm64 / Python 3.9.
- gym 0.21.0 matches the official version. It is required: with gym 0.26, the repository's `AsyncVectorEnv` fails in the official `eval.py`.

## 3. Checkpoint and configuration

| Item | Value |
|---|---|
| URL | `https://diffusion-policy.cs.columbia.edu/data/experiments/low_dim/pusht/diffusion_policy_cnn/train_0/checkpoints/epoch=0550-test_mean_score=0.969.ckpt` (the example given in the official README; the folder also holds `latest.ckpt`) |
| Local path | `pusht/checkpoints/pusht_lowdim_cnn_epoch0550.ckpt` (1,044,185,793 bytes; ignored by git) |
| SHA-256 | `f804e16575e261fa0b7e981da3f67741fc8517817734320d550e43a4182bf876` |
| Workspace / policy | `TrainDiffusionUnetLowdimWorkspace` / `DiffusionUnetLowdimPolicy`. `ConditionalUnet1D` with 65,245,850 parameters, down_dims 256-512-1024, kernel 5 |
| Weights used | EMA (`cfg.training.use_ema = True`), loaded as in the official `eval.py` |
| Conditioning | Observations are in-painted into the trajectory: `obs_as_global_cond = False`, `obs_as_local_cond = False`, input dim 22 = 2 action + 20 obs |
| Noise scheduler | `DDPMScheduler`: 100 train timesteps, **100 inference steps**, squaredcos_cap_v2, fixed_small variance, clip_sample, epsilon prediction |
| Horizons | Observation horizon **To = 2**. Prediction horizon **16**. Native action horizon **Ta = 8**. n_latency_steps = 0. `oa_step_convention = True`. Past actions not visible |
| Observation | 20 values: 9 block keypoints × (x, y) + agent (x, y) |
| Action | 2-D target position of the agent (PD-controlled at 100 Hz; control at 10 Hz) |
| Env | `PushTKeypointsEnv(legacy = True, keypoint_visible_rate = 1.0, agent_keypoints = False)`, `max_steps = 300` |
| Official test seeds | 4300000–4300049 |

**Frozen policy:**
- `eval()` mode and `requires_grad = False` for every parameter.
- A fingerprint (sum of all parameters) is checked before and after every run. It never changed: 40158.326115.
- No retraining.

## 4. Verification of the official evaluation (`official_eval/`)

The official `eval.py` was run unmodified (`-d mps`), with gym 0.21.0:

- **Log:** `official_eval/run_mps/eval_log.json`.
- **Results:**
  - `test/mean_score` = **0.9516** (50 official test seeds; 30 of 50 reached max reward 1.0);
  - `train/mean_score` = 0.9928 (6 seeds).
  - The checkpoint file name reports 0.969 from training-time evaluation. The difference is consistent with different diffusion sampling noise (seeds are not fixed in the official runner) and different hardware.
- **What this confirms:**
  - the environment and checkpoint load;
  - actions have shape (B, 8, 2);
  - the policy reaches a high, non-trivial score without retraining.

**Rendering:** the official runner wrote 4 test and 2 train videos to `official_eval/run_mps/media/` (ignored by git because of their size). The project's renderer is in `pusht/scripts/make_video.py`.

**Score definitions (from `pusht_env.py` and `pusht_keypoints_runner.py`):**
- Reward per step r_t = clip(coverage_t / 0.95, 0, 1), where coverage is the overlap area of block and goal divided by the goal area.
- The episode ends when coverage > 0.95, or after 300 steps.
- **Task score** = max over t of r_t (the official metric).
- **Success** = coverage > 0.95 at some step. This is a clear threshold defined in the implementation, so it is reported as the secondary metric. Success implies a score of 1.0; a score of 1.0 alone does not always mean success.

## 5. Horizon-controlled execution (`pusht/ahpusht/rollout.py`)

At each decision, for one episode:
1. Build the observation history the checkpoint expects (the last To = 2 observations; at reset, the first observation is repeated, as in the official `MultiStepWrapper`).
2. Make **one** call to `policy.predict_action`. This returns `action_pred` (16 steps) and `action = action_pred[:, 1:9]`.
3. Execute only `action`. It starts at index To − 1 = 1, the current step; index 0 belongs to the observation window and is never executed. This is asserted at every call.
4. The controller sees the context (current and previous observation, the last observed env reward, and the 8 executable actions) and returns h.
5. The first h actions are executed open-loop, one env step each. The rest are discarded.
6. Re-observe and call the policy again.

**Other details:**
- **Batching:** policy calls are batched across all active episodes. The **calls counted are policy calls per episode**, not denoising iterations and not predicted actions.
- **Check of the counts:** fixed h = 1 makes exactly one call per step; fixed h = 2 makes ⌈steps / 2⌉; native makes ⌈steps / 8⌉ (smoke test, `smoke_test/stageA/episodes.csv`).
- **Ending inside a chunk:** if the episode ends inside a chunk, the remaining actions are discarded, as in the official wrapper.

**Diffusion sampling randomness:**
- The DDPM sampler is stochastic (101 Gaussian draws per call).
- `ahpusht/diffusion_rng.py` makes row b of every draw come from its own CPU generator, seeded with `env_seed · 1000 + k` for that episode's k-th call. The official sampler code is unchanged.
- Results: the same seed gives identical actions on reruns. The same seed alone or in a batch differs by at most 3e-5 (float rounding on MPS).
- All controllers share these seeds (**common random numbers**): on a given env seed, the first chunk is identical for every controller. Trajectories diverge once the controllers execute different actions.
- Consequence: the spread between copies of a random or LinUCB controller reflects the controller's randomness, not resampled diffusion noise. How much the diffusion noise alone moves the score is visible from native execution under the official runner (unseeded noise, 0.9516) versus this project's seeded runs on the same seeds.

## 6. Context features (12 dimensions, `pusht/ahpusht/envs.py`)

Everything is computed from information available at decision time. No simulator state beyond the policy observation and the env reward is used.

**Observed directly:**

| Feature | Formula / scaling |
|---|---|
| bias | 1 |
| agent_x | (x − 256) / 256 |
| agent_y | (y − 256) / 256 |
| agent_speed | ‖p_t − p_{t−1}‖ / 20 px (from the 2-step observation history) |
| last_reward | env reward of the last step, clip(coverage / 0.95, 0, 1). It is an observed outcome; at reset it is computed with the same formula without stepping |

**Engineered from the observation and the task specification:**

| Feature | Formula / scaling |
|---|---|
| agent_block_dist | ‖agent − block-keypoint centroid‖ / 128 px |
| block_goal_pos_err | ‖centroid − goal-keypoint centroid‖ / 128 px |
| block_goal_rot_err | \|angle\| of the 2-D Procrustes rotation between current and goal keypoints / π |

The goal pose (256, 256, π/4) is the fixed task specification in the env. The goal keypoints were verified: a block placed at the goal gives reward 1.0 and keypoint error 0.

**From the policy's predicted chunk (the 8 executable actions):**

| Feature | Formula / scaling |
|---|---|
| first_action_offset | ‖a_0 − agent‖ / 50 px |
| chunk_spread | mean ‖a_k − mean(a)‖ / 50 px |
| chunk_step | mean ‖a_{k+1} − a_k‖ / 20 px |
| chunk_jerk | mean ‖a_{k+2} − 2a_{k+1} + a_k‖ / 10 px |

**Normalization:** fixed scale constants (listed above and in `FEATURE_SCALES`), chosen from the arena size and typical motion. They are not fitted to data. Every feature except the bias is then clipped to [−3, 3].

The BipedalWalker 13-dimensional context (hull angle, contacts, lidar) is not applicable to Push-T and was not used.

## 7. Bandit feedback (reward shaping, used only for bandit training)

**Push-T reward semantics:**
- The reward is dense: every step reports clip(coverage / 0.95, 0, 1).
- It measures the *level* of task completion, not progress, so its average over a chunk mainly reflects where the episode already is.
- The BipedalWalker fall-penalty adjustment does not apply.

**Feedback after a chunk:**

y = 100 · (r_end − r_start) / n_exec − λ / h

- r_start is the reward observed before the chunk, and r_end the reward after its last executed action.
- n_exec is the number of steps executed (n_exec < h only when the episode ends inside the chunk).
- The units are percentage points of coverage-reward progress per step, minus a compute charge per step of λ / h (one policy call is spread over h steps).

**Limitations:**
- One-chunk progress is a myopic, noisy signal for a long-horizon pushing task: pushes that reposition the agent first show no immediate progress.
- The feedback is a shaped training signal. It is **not** the task score, which is always reported separately (max reward over the episode).
- λ values are not comparable to BipedalWalker λ values, because the reward units differ.

**Batched training:**
- Up to 10 training episodes per bandit run at once.
- Each decision uses the model as updated so far, and feedback is applied as soon as each chunk ends.
- This is mild delayed feedback compared with a strictly sequential bandit.

## 8. Reproducing

Run from the repository root (environment `pusht_dp`, with the checkpoint downloaded as above):

```bash
python pusht/tests/test_linucb.py
python pusht/scripts/run_pusht.py eval --out results/pusht/smoke_test/stageA --seeds 0:4 --controllers native,fixed1,fixed2,fixed3,uniform_c0
python pusht/scripts/run_pusht.py train --out results/pusht/final/models --seeds 1000:1030 --configs "1:0.25:0;1:0.5:0;1:1:0" --stream-limit 10
python pusht/scripts/run_pusht.py eval --out results/pusht/final/validation/a1_l0.5 --seeds 2000:2025 --controllers linucb_s0 --model-dir results/pusht/final/models/a1_l0.5 --lam 0.5
python pusht/scripts/analyze_pusht.py --episodes results/pusht/final/test/episodes.csv --out results/pusht/final/analysis
```

The exact commands of every stage are listed in `summary.md`.
