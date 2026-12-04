"""Batched, horizon-controlled Push-T rollouts with a frozen diffusion policy.

Each episode ("job") runs its own PushTKeypointsEnv. At every global tick:
  1. every active job whose action queue is empty needs a new plan; all of them are stacked into ONE
     batched policy.predict_action call (one policy call per job, counted per job);
  2. each such job builds its context from information available now (obs history, last observed
     reward, the new action chunk) and its controller picks h;
  3. the first h executable actions are queued; the rest of the chunk is discarded;
  4. every active job executes exactly one queued action (one env step).
When a job's chunk is exhausted (or the episode ends inside it) the realised chunk outcome is sent to
the controller as feedback. The selector never sees anything from after its decision.

Executable actions: with n_obs_steps To=2 and oa_step_convention, DiffusionUnetLowdimPolicy returns
action = action_pred[:, To-1 : To-1+8], i.e. the prediction for the CURRENT step onward; indices 0..To-2
of action_pred belong to the observation window and are never executed (asserted below).

Task score (official): max over the episode of reward_t = clip(coverage_t / 0.95, 0, 1); the episode
ends when coverage > 0.95 (success) or after 300 env steps.
"""
import time
import cv2
import numpy as np
import torch

from . import envs
from .diffusion_rng import seeded_predict

SCORE_SCALE = 100.0  # bandit feedback uses reward in percentage points


def coverage_reward(env):
    """Same formula as PushTEnv.step, computed without stepping (used only for the reset state)."""
    from diffusion_policy.env.pusht.pusht_env import pymunk_to_shapely
    goal_body = env._get_goal_pose_body(env.goal_pose)
    goal_geom = pymunk_to_shapely(goal_body, env.block.shapes)
    block_geom = pymunk_to_shapely(env.block, env.block.shapes)
    cov = goal_geom.intersection(block_geom).area / goal_geom.area
    return float(np.clip(cov / env.success_threshold, 0, 1))


def bandit_feedback(r_start, r_end, n_exec, h, lam):
    """Compute-aware feedback: per-step coverage progress over the executed chunk (pp/step) - lam/h.

    r_* are env rewards (clip(coverage/0.95,0,1)) observed before the chunk and after its last
    executed action. n_exec <= h when the episode ended inside the chunk."""
    progress = SCORE_SCALE * (r_end - r_start) / max(n_exec, 1)
    return progress - lam / h


class Job:
    def __init__(self, spec, controller, render=False):
        self.spec = spec
        self.ctrl = controller
        self.render = render
        self.env = envs.make_env(render_size=256 if render else 96)
        self.env.seed(int(spec["env_seed"]))
        o = self.env.reset()
        self.obs_hist = [o[:envs.OBS_DIM].copy(), o[:envs.OBS_DIM].copy()]
        self.last_reward = coverage_reward(self.env)
        self.rewards = []
        self.queue = []
        self.pending = None
        self.steps = 0
        self.calls = 0
        self.h_counts = {}
        self.feedback = []
        self.decisions = []   # (step, h, x...) for analysis
        self.frames = []
        self.frame_meta = []
        self.done = False
        self.success = False
        if render:
            self._grab_frame(h=None)

    def _grab_frame(self, h):
        # The official renderer scales the action marker with a hard-coded 96 px (action / 512 * 96),
        # which misplaces it at any other render size. Draw the executed action ourselves instead.
        # Rendering only: the env dynamics are unaffected.
        self.env.render_action = False
        img = np.ascontiguousarray(self.env.render(mode="rgb_array"))
        if self.env.latest_action is not None:
            size = img.shape[0]
            c = (np.asarray(self.env.latest_action, dtype=np.float64) / 512 * size).astype(np.int32)
            cv2.drawMarker(img, (int(c[0]), int(c[1])), color=(255, 0, 0), markerType=cv2.MARKER_CROSS,
                           markerSize=int(8 / 96 * size), thickness=max(1, int(1 / 96 * size)))
        self.frames.append(img)
        score = max(self.rewards) if self.rewards else self.last_reward
        self.frame_meta.append({"step": self.steps, "h": h, "calls": self.calls, "score": score,
                                "reward": self.last_reward})

    def result(self):
        s = self.spec
        row = dict(s)
        row.update({
            "score": float(max(self.rewards)) if self.rewards else 0.0,
            "final_reward": float(self.rewards[-1]) if self.rewards else 0.0,
            "success": int(self.success),
            "steps": self.steps,
            "calls": self.calls,
            "calls_per_step": self.calls / max(self.steps, 1),
            "mean_h": float(np.mean([d[1] for d in self.decisions])) if self.decisions else float("nan"),
            "n_h1": self.h_counts.get(1, 0), "n_h2": self.h_counts.get(2, 0),
            "n_h3": self.h_counts.get(3, 0),
            "mean_feedback": float(np.mean(self.feedback)) if self.feedback else float("nan"),
        })
        return row


def run_jobs(policy, job_specs, make_controller, stream_limit=None, max_batch=256,
             torch_seed=0, on_finish=None, log=print, render_keys=()):
    """Run all job specs to completion. make_controller(spec) -> controller.

    stream_limit: max concurrently active jobs per spec['stream'] (None = all at once). Jobs of a
    stream start in list order; used so that a training bandit sees episodes in sequence-ish waves.
    """
    torch.manual_seed(torch_seed)
    pending = list(job_specs)
    active = []
    t0 = time.time()
    n_done = 0
    total_calls = 0

    def start_jobs():
        counts = {}
        for j in active:
            counts[j.spec.get("stream")] = counts.get(j.spec.get("stream"), 0) + 1
        keep = []
        for s in pending:
            st = s.get("stream")
            if stream_limit is None or counts.get(st, 0) < stream_limit:
                ctrl = make_controller(s)
                active.append(Job(s, ctrl, render=(s.get("key") in render_keys)))
                counts[st] = counts.get(st, 0) + 1
            else:
                keep.append(s)
        pending[:] = keep

    start_jobs()
    tick = 0
    while active:
        need = [j for j in active if not j.queue]
        for i in range(0, len(need), max_batch):
            grp = need[i:i + max_batch]
            obs = np.stack([np.stack(j.obs_hist) for j in grp]).astype(np.float32)
            seeds = [j.spec["noise_seed_base"] + j.calls for j in grp]
            act, act_pred = seeded_predict(policy, obs, seeds)
            assert np.allclose(act, act_pred[:, 1:9]), "executable window must be action_pred[:,1:9]"
            for j, a in zip(grp, act):
                x = envs.context_features(np.stack(j.obs_hist), j.last_reward, a)
                h = int(j.ctrl.select(x, j))
                j.calls += 1
                total_calls += 1
                j.h_counts[h] = j.h_counts.get(h, 0) + 1
                j.queue = [a[k].astype(np.float64) for k in range(min(h, len(a)))]
                j.pending = (h, x, j.last_reward, j.steps)
                j.decisions.append((j.steps, h) + tuple(float(v) for v in x))
        finished = []
        for j in active:
            a = j.queue.pop(0)
            o, r, done, info = j.env.step(a)
            j.steps += 1
            j.rewards.append(float(r))
            j.last_reward = float(r)
            j.obs_hist = [j.obs_hist[-1], o[:envs.OBS_DIM].copy()]
            if done:
                j.success = True
            if j.steps >= envs.MAX_STEPS:
                done = True
            if j.render:
                j._grab_frame(h=j.pending[0])
            if done or not j.queue:
                h, x, r0, s0 = j.pending
                n_exec = j.steps - s0
                y = j.ctrl.feedback(h, x, r0, j.last_reward, n_exec)
                if y is not None:
                    j.feedback.append(y)
                j.pending = None
            if done:
                j.queue = []  # remaining actions of the chunk are discarded
                j.done = True
                finished.append(j)
        for j in finished:
            active.remove(j)
            n_done += 1
            if on_finish is not None:
                on_finish(j)
        if finished and pending:
            start_jobs()
        tick += 1
        if tick % 50 == 0:
            log(f"  tick {tick}: active {len(active)}, pending {len(pending)}, done {n_done}, "
                f"calls {total_calls}, {time.time() - t0:.0f}s")
    return total_calls
