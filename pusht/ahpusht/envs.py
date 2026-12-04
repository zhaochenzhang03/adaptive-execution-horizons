"""Push-T environment construction and decision-time context features.

The environment is the official low-dim keypoint Push-T env used to evaluate the checkpoint
(PushTKeypointsEnv, legacy=True, keypoint_visible_rate=1.0, agent_keypoints=False, 300-step limit),
built exactly as diffusion_policy/env_runner/pusht_keypoints_runner.py builds it, minus the
video/multistep wrappers: this project re-implements the multi-step execution so that the number of
executed actions per policy call (the execution horizon h) can change at every decision.

Observation returned by the env: 40 numbers = 18 block-keypoint coords + 2 agent coords (the 20-dim
policy observation) followed by a 20-dim visibility mask (all ones at visible rate 1.0).
"""
import os
import numpy as np

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from . import policy_loader  # noqa: F401  (puts the official repo on sys.path)
from diffusion_policy.env.pusht.pusht_keypoints_env import PushTKeypointsEnv  # noqa: E402

OBS_DIM = 20
MAX_STEPS = 300           # official env_runner.max_steps
SUCCESS_THRESHOLD = 0.95  # official PushTEnv.success_threshold (coverage)
GOAL_POSE = np.array([256.0, 256.0, np.pi / 4])  # official PushTEnv.goal_pose (task specification)

_KP_KWARGS = None


def kp_kwargs():
    global _KP_KWARGS
    if _KP_KWARGS is None:
        _KP_KWARGS = PushTKeypointsEnv.genenerate_keypoint_manager_params()
    return _KP_KWARGS


def make_env(render_size=96):
    return PushTKeypointsEnv(
        legacy=True,
        keypoint_visible_rate=1.0,
        agent_keypoints=False,
        render_size=render_size,
        **kp_kwargs(),
    )


def goal_block_keypoints():
    """Block keypoints (9 x 2) at the goal pose, computed from the task specification only."""
    kw = kp_kwargs()
    local = np.asarray(kw["local_keypoint_map"]["block"])  # (9, 2) in the block frame
    th = GOAL_POSE[2]
    R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    return local @ R.T + GOAL_POSE[:2]


_GOAL_KPS = None


def _goal_kps():
    global _GOAL_KPS
    if _GOAL_KPS is None:
        _GOAL_KPS = goal_block_keypoints()
    return _GOAL_KPS


# --------------------------------------------------------------------------------------------
# Context features.  Every input is available at decision time:
#   obs_hist : the two most recent 20-dim policy observations (t-1, t)   [observed]
#   last_reward : the env reward returned by the most recent env step     [observed outcome]
#   action  : the 8 executable actions the policy just predicted          [policy output]
# Fixed scale constants (documented in results/pusht/setup_and_reproducibility.md) map each
# feature to roughly unit range; every feature except the bias is then clipped to [-3, 3].
# --------------------------------------------------------------------------------------------
FEATURE_NAMES = [
    "bias",                 # constant 1
    "agent_x",              # observed: (x - 256) / 256
    "agent_y",              # observed: (y - 256) / 256
    "agent_speed",          # observed history: |p_t - p_{t-1}| / 20 px
    "agent_block_dist",     # engineered from observation: |agent - block keypoint centroid| / 128
    "block_goal_pos_err",   # engineered (obs + task spec): |centroid - goal centroid| / 128
    "block_goal_rot_err",   # engineered (obs + task spec): |angle error| / pi via 2-D Procrustes
    "last_reward",          # observed env reward at t: clip(coverage / 0.95, 0, 1)
    "first_action_offset",  # policy output: |a_0 - agent| / 50 px
    "chunk_spread",         # policy output: mean |a_k - mean(a)| / 50 px over the 8 actions
    "chunk_step",           # policy output: mean |a_{k+1} - a_k| / 20 px
    "chunk_jerk",           # policy output: mean |a_{k+2} - 2 a_{k+1} + a_k| / 10 px
]
CONTEXT_DIM = len(FEATURE_NAMES)
FEATURE_SCALES = {
    "agent_xy_center": 256.0, "agent_xy_scale": 256.0, "agent_speed": 20.0,
    "agent_block_dist": 128.0, "block_goal_pos_err": 128.0, "rot": np.pi,
    "first_action_offset": 50.0, "chunk_spread": 50.0, "chunk_step": 20.0, "chunk_jerk": 10.0,
    "clip": 3.0,
}


def _rotation_error(kps, goal_kps):
    a = kps - kps.mean(0)
    b = goal_kps - goal_kps.mean(0)
    cross = np.sum(b[:, 0] * a[:, 1] - b[:, 1] * a[:, 0])
    dot = np.sum(b[:, 0] * a[:, 0] + b[:, 1] * a[:, 1])
    return abs(np.arctan2(cross, dot))


def context_features(obs_hist, last_reward, action):
    """obs_hist: (2, 20) array; action: (8, 2) executable actions. Returns (CONTEXT_DIM,)."""
    s = FEATURE_SCALES
    cur, prev = obs_hist[-1], obs_hist[-2]
    kps = cur[:18].reshape(9, 2)
    agent = cur[18:20]
    agent_prev = prev[18:20]
    centroid = kps.mean(0)
    gk = _goal_kps()
    a = np.asarray(action, dtype=np.float64)
    d1 = np.diff(a, axis=0)
    d2 = np.diff(a, n=2, axis=0)
    f = np.array([
        1.0,
        (agent[0] - s["agent_xy_center"]) / s["agent_xy_scale"],
        (agent[1] - s["agent_xy_center"]) / s["agent_xy_scale"],
        np.linalg.norm(agent - agent_prev) / s["agent_speed"],
        np.linalg.norm(agent - centroid) / s["agent_block_dist"],
        np.linalg.norm(centroid - gk.mean(0)) / s["block_goal_pos_err"],
        _rotation_error(kps, gk) / s["rot"],
        float(last_reward),
        np.linalg.norm(a[0] - agent) / s["first_action_offset"],
        np.mean(np.linalg.norm(a - a.mean(0), axis=1)) / s["chunk_spread"],
        np.mean(np.linalg.norm(d1, axis=1)) / s["chunk_step"],
        np.mean(np.linalg.norm(d2, axis=1)) / s["chunk_jerk"],
    ])
    f[1:] = np.clip(f[1:], -s["clip"], s["clip"])
    return f
