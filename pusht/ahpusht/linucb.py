"""Disjoint LinUCB (Li et al., 2010), one ridge-regression model per horizon arm.

Re-implemented for Push-T from the method specification of the BipedalWalker project (the original
implementation lives in the Colab project and is not on this machine):
    A_h = I, b_h = 0, theta_h = A_h^{-1} b_h
    train:  h_t = argmax_h  theta_h^T x + alpha * sqrt(x^T A_h^{-1} x)
    update (selected arm only): A_h += x x^T,  b_h += y x
    eval:   greedy argmax_h theta_h^T x, no bonus, no updates.
Ties are broken deterministically toward the first arm in ARMS order (np.argmax).
"""
import numpy as np


class DisjointLinUCB:
    def __init__(self, arms, dim, alpha=1.0):
        self.arms = list(arms)
        self.dim = int(dim)
        self.alpha = float(alpha)
        self.A = np.stack([np.eye(dim) for _ in self.arms])
        self.b = np.zeros((len(self.arms), dim))
        self.frozen = False
        self.n_updates = np.zeros(len(self.arms), dtype=np.int64)

    def theta(self):
        return np.stack([np.linalg.solve(self.A[i], self.b[i]) for i in range(len(self.arms))])

    def scores(self, x, explore=True):
        x = np.asarray(x, dtype=np.float64)
        out = np.empty(len(self.arms))
        for i in range(len(self.arms)):
            Ainv_x = np.linalg.solve(self.A[i], x)
            mean = float(np.dot(Ainv_x, self.b[i]))  # theta^T x, theta = A^{-1} b (A symmetric)
            bonus = self.alpha * float(np.sqrt(max(np.dot(x, Ainv_x), 0.0))) if explore else 0.0
            out[i] = mean + bonus
        return out

    def select(self, x, explore=True):
        return self.arms[int(np.argmax(self.scores(x, explore=explore)))]

    def update(self, arm, x, y):
        if self.frozen:
            raise RuntimeError("LinUCB model is frozen (evaluation mode); updates are not allowed")
        i = self.arms.index(arm)
        x = np.asarray(x, dtype=np.float64)
        self.A[i] += np.outer(x, x)
        self.b[i] += float(y) * x
        self.n_updates[i] += 1

    def freeze(self):
        self.frozen = True
        return self

    def state_dict(self):
        return {"arms": np.array(self.arms), "dim": self.dim, "alpha": self.alpha,
                "A": self.A.copy(), "b": self.b.copy(), "n_updates": self.n_updates.copy()}

    @classmethod
    def from_state_dict(cls, d):
        m = cls([int(a) for a in d["arms"]], int(d["dim"]), float(d["alpha"]))
        m.A = np.array(d["A"], dtype=np.float64)
        m.b = np.array(d["b"], dtype=np.float64)
        m.n_updates = np.array(d["n_updates"], dtype=np.int64)
        return m

    def save(self, path):
        np.savez(path, **self.state_dict())

    @classmethod
    def load(cls, path):
        return cls.from_state_dict(dict(np.load(path)))
