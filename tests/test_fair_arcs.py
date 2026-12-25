"""scripts/fair_arcs.py's quick forms give the plain ones' results to the bit
(the Bold Italic's outlines rest on the solve: a last digit off can end it
elsewhere)."""

import fair_arcs
import numpy as np
import pytest


def arc(seed):
    """an arch between two stems: line, two curves, line, jogged at random"""
    rng = np.random.default_rng(seed)
    pts = np.array([[0, 0], [0, 300], [0, 410], [70, 480], [160, 480], [250, 480], [310, 410], [310, 300], [310, 0]], float)
    pts[2:7] += rng.uniform(-9, 9, (5, 2))
    pts[2, 0], pts[6, 0], pts[3, 1], pts[5, 1] = 0, 310, pts[4, 1], pts[4, 1]
    run = [pts[0:2], pts[1:5], pts[4:8], pts[7:9]]
    a = fair_arcs.Arc(run, False, [0, -1, 1, 0], np.array([0.0, 1.0]), held=[False] * 4)
    a.assign(a.build(np.zeros(len(a.slots))))
    return a, rng


@pytest.mark.parametrize("seed", range(6))
def test_residual_rows_are_residuals(seed):
    a, rng = arc(seed)
    assert {what for _i, what in a.slots} >= {"t", "la", "lb"}
    Z = rng.uniform(-0.05, 0.05, (2 * len(a.slots), len(a.slots)))
    plain = np.array([a.residuals(z) for z in Z])
    assert np.isfinite(plain).all()
    assert (a.residual_rows(Z) == plain).all()


@pytest.mark.parametrize("seed", range(3))
def test_distances_are_norms(seed):
    rng = np.random.default_rng(seed)
    p, q = rng.uniform(-900, 900, (230, 2)), rng.uniform(-900, 900, (310, 2))
    assert (np.sqrt(fair_arcs.squares(p, q)) == np.linalg.norm(p[:, None] - q[None], axis=2)).all()
    # apart: each point of one run to the other's polyline
    a = [rng.uniform(0, 500, (4, 2)), rng.uniform(0, 500, (2, 2))]
    b = [s + rng.uniform(-5, 5, s.shape) for s in a]

    def plain(a, b):
        def pts(segs, n):
            t = np.linspace(0, 1, n)
            return np.concatenate([fair_arcs.bez(s, t) if len(s) == 4 else s[0] + t[:, None] * (s[1] - s[0]) for s in segs])

        def far(p, q):
            e, w = q[1:] - q[:-1], p[:, None] - q[None, :-1]
            t = np.clip(np.sum(w * e[None], axis=2) / np.maximum(np.sum(e * e, axis=1), 1e-12)[None], 0, 1)
            return np.linalg.norm(w - t[..., None] * e[None], axis=2).min(axis=1).max()

        return max(far(pts(a, 60), pts(b, 300)), far(pts(b, 60), pts(a, 300)))

    assert fair_arcs.apart(a, b) == plain(a, b)
