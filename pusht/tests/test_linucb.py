"""Numerical unit tests for DisjointLinUCB (run: python -m pytest -q pusht/tests or python this file)."""
import sys, pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from ahpusht.linucb import DisjointLinUCB  # noqa: E402


def test_initial_state_and_ucb():
    m = DisjointLinUCB([1, 2, 3], 3, alpha=2.0)
    x = np.array([1.0, 2.0, 0.0])
    assert np.allclose(m.A[0], np.eye(3)) and np.allclose(m.b, 0)
    # theta = 0, bonus = alpha * ||x|| for all arms -> tie -> first arm
    assert np.allclose(m.scores(x), 2.0 * np.sqrt(5.0))
    assert m.select(x) == 1
    assert np.allclose(m.scores(x, explore=False), 0.0)


def test_update_only_selected_arm_and_closed_form():
    m = DisjointLinUCB([1, 2, 3], 2, alpha=0.0)
    x1, y1 = np.array([1.0, 0.0]), 3.0
    x2, y2 = np.array([1.0, 1.0]), -1.0
    m.update(2, x1, y1)
    m.update(2, x2, y2)
    A = np.eye(2) + np.outer(x1, x1) + np.outer(x2, x2)
    b = y1 * x1 + y2 * x2
    assert np.allclose(m.A[1], A) and np.allclose(m.b[1], b)
    assert np.allclose(m.A[0], np.eye(2)) and np.allclose(m.A[2], np.eye(2))
    assert np.allclose(m.b[0], 0) and np.allclose(m.b[2], 0)
    theta = np.linalg.solve(A, b)
    assert np.allclose(m.theta()[1], theta)
    xq = np.array([0.5, 2.0])
    assert np.isclose(m.scores(xq, explore=False)[1], theta @ xq)
    m2 = DisjointLinUCB([1, 2, 3], 2, alpha=1.5)
    m2.A, m2.b = m.A.copy(), m.b.copy()
    assert np.isclose(m2.scores(xq)[1], theta @ xq + 1.5 * np.sqrt(xq @ np.linalg.solve(A, xq)))


def test_learns_best_arm_and_freeze():
    rng = np.random.default_rng(0)
    m = DisjointLinUCB([1, 2, 3], 2, alpha=1.0)
    true = {1: np.array([0.0, 1.0]), 2: np.array([0.5, 0.0]), 3: np.array([0.0, -1.0])}
    for _ in range(2000):
        x = np.array([1.0, rng.uniform(-1, 1)])
        h = m.select(x)
        m.update(h, x, true[h] @ x + 0.1 * rng.standard_normal())
    assert m.select(np.array([1.0, 0.9]), explore=False) == 1
    assert m.select(np.array([1.0, -0.9]), explore=False) == 3
    assert m.select(np.array([1.0, 0.0]), explore=False) == 2
    m.freeze()
    try:
        m.update(1, np.ones(2), 1.0)
        raise AssertionError("frozen model accepted an update")
    except RuntimeError:
        pass


def test_save_load_roundtrip(tmp_path=None):
    import tempfile, os
    m = DisjointLinUCB([1, 2, 3], 3, alpha=0.7)
    m.update(3, np.array([1.0, 2.0, 3.0]), 0.5)
    d = tempfile.mkdtemp()
    p = os.path.join(d, "m.npz")
    m.save(p)
    m2 = DisjointLinUCB.load(p)
    assert np.allclose(m.A, m2.A) and np.allclose(m.b, m2.b) and m2.alpha == 0.7 and m2.arms == [1, 2, 3]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
