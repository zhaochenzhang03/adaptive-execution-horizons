"""Horizon controllers. All share the same frozen policy and execution wrapper (rollout.run_jobs).

select(x, job) -> h uses only the decision-time context x (and, for random controllers, a per-episode
RNG seeded from (controller seed, env seed) so pairs across methods are reproducible and independent of
batching). feedback(...) is called once the chosen chunk has been executed; only a training LinUCB
uses it to update.
"""
import numpy as np

from .rollout import bandit_feedback

ARMS = (1, 2, 3)


class Fixed:
    def __init__(self, h):
        self.h = int(h)

    def select(self, x, job):
        return self.h

    def feedback(self, h, x, r0, r1, n):
        return None


class RandomMix:
    """Uniform random (probs=None) or matched-mix random (probs from LinUCB *validation* frequencies)."""

    def __init__(self, ctrl_seed, env_seed, probs=None, arms=ARMS):
        self.arms = list(arms)
        self.p = None if probs is None else np.asarray(probs, dtype=np.float64) / np.sum(probs)
        self.rng = np.random.default_rng([int(ctrl_seed), int(env_seed), 7919])

    def select(self, x, job):
        return int(self.rng.choice(self.arms, p=self.p))

    def feedback(self, h, x, r0, r1, n):
        return None


class LinUCBController:
    """Training: UCB selection + update of the selected arm. Eval: greedy on frozen model."""

    def __init__(self, model, lam, train):
        self.model = model
        self.lam = float(lam)
        self.train = bool(train)

    def select(self, x, job):
        return int(self.model.select(x, explore=self.train))

    def feedback(self, h, x, r0, r1, n):
        y = bandit_feedback(r0, r1, n, h, self.lam)
        if self.train:
            self.model.update(h, x, y)
        return y
