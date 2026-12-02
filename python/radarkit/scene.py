"""Synthetic scenes: static points seen by a moving sensor plus moving outliers."""

from __future__ import annotations

import numpy as np

from .config import RadarConfig
from .fmcw import Target


def make_targets(
    cfg: RadarConfig,
    ego_v: tuple[float, float],
    n_static: int = 25,
    n_moving: int = 3,
    rng: np.random.Generator | None = None,
) -> list[Target]:
    rng = rng or np.random.default_rng()
    vx, vy = ego_v
    targets: list[Target] = []
    for i in range(n_static + n_moving):
        r = rng.uniform(3.0, 0.9 * cfg.max_range)
        th = rng.uniform(-np.deg2rad(55), np.deg2rad(55))
        v_r = -(vx * np.cos(th) + vy * np.sin(th))
        if i >= n_static:  # moving object: add its own radial velocity
            u = rng.uniform(-2.0, 2.0, size=2)
            v_r += u[0] * np.cos(th) + u[1] * np.sin(th)
        if abs(v_r) > 0.9 * cfg.max_velocity:
            continue
        targets.append(Target(r, float(v_r), float(th), amplitude=1.0))
    return targets
