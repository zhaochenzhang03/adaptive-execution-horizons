"""Load the official frozen Push-T low-dim Diffusion Policy checkpoint.

The checkpoint is the one published with real-stanford/diffusion_policy:
low_dim/pusht/diffusion_policy_cnn/train_0/checkpoints/epoch=0550-test_mean_score=0.969.ckpt
It is loaded exactly as the official eval.py does (workspace.load_payload, EMA weights when
cfg.training.use_ema). The weights are never updated: the policy is put in eval mode and every
parameter has requires_grad=False.
"""
import os
import sys
import pathlib

import dill
import hydra
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
DP_ROOT = ROOT / "third_party" / "diffusion_policy"
if str(DP_ROOT) not in sys.path:
    sys.path.insert(0, str(DP_ROOT))

DEFAULT_CKPT = ROOT / "checkpoints" / "pusht_lowdim_cnn_epoch0550.ckpt"


def load_policy(ckpt_path=DEFAULT_CKPT, device="cpu", num_inference_steps=None):
    payload = torch.load(open(ckpt_path, "rb"), pickle_module=dill, map_location="cpu")
    cfg = payload["cfg"]
    cls = hydra.utils.get_class(cfg._target_)
    workspace = cls(cfg, output_dir=str(ROOT / "scratch_workspace"))
    workspace.load_payload(payload, exclude_keys=None, include_keys=None)
    policy = workspace.model
    if cfg.training.use_ema:
        policy = workspace.ema_model
    policy.to(torch.device(device))
    policy.eval()
    for p in policy.parameters():
        p.requires_grad_(False)
    if num_inference_steps is not None:
        policy.num_inference_steps = int(num_inference_steps)
    return policy, cfg


def policy_fingerprint(policy):
    """Sum of all parameters; used to assert the weights never change."""
    with torch.no_grad():
        return float(sum(p.detach().cpu().double().sum().item() for p in policy.parameters()))
