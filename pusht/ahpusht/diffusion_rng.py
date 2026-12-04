"""Per-episode control of diffusion sampling noise, without touching the official sampler.

DiffusionUnetLowdimPolicy.predict_action draws its noise with torch.randn: once for the initial
trajectory (B, 16, 22) and once per denoising step t > 0 inside diffusers' DDPMScheduler.step (99 more
draws for 100 DDPM steps). seeded_predict() temporarily replaces torch.randn so that, for a batch of B
episodes, row b of every draw comes from torch.Generator(seed_b) on the CPU, in the same order the
official code requests it. Therefore the noise of one policy call depends only on its own seed
(env/noise base seed + that episode's call index), not on which other episodes share the batch, and the
official sampling code path (conditioning, scheduler maths, clipping) runs unchanged.
"""
import contextlib
import numpy as np
import torch

_real_randn = torch.randn


@contextlib.contextmanager
def _per_row_randn(seeds):
    gens = [torch.Generator(device="cpu").manual_seed(int(s)) for s in seeds]
    B = len(seeds)

    def fake_randn(*size, generator=None, dtype=None, device=None, **kw):
        if len(size) == 1 and isinstance(size[0], (tuple, list, torch.Size)):
            size = tuple(size[0])
        if "size" in kw:
            size = tuple(kw.pop("size"))
        size = tuple(int(s) for s in size)
        if size[0] != B:
            raise RuntimeError(f"unexpected randn shape {size} for batch {B}")
        rows = [_real_randn(size[1:], generator=g, dtype=torch.float32) for g in gens]
        out = torch.stack(rows).to(dtype=dtype or torch.float32)
        if device is not None:
            out = out.to(device)
        return out

    torch.randn = fake_randn
    try:
        yield
    finally:
        torch.randn = _real_randn


def seeded_predict(policy, obs, seeds):
    """obs: (B, To, 20) float32 numpy. Returns (action (B,8,2), action_pred (B,16,2)) numpy."""
    dev = policy.device
    with torch.no_grad(), _per_row_randn(seeds):
        out = policy.predict_action({"obs": torch.from_numpy(obs).to(dev)})
    return out["action"].float().cpu().numpy(), out["action_pred"].float().cpu().numpy()
