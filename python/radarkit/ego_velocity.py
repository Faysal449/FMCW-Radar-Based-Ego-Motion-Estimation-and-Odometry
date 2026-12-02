"""Ego-velocity estimation from radar Doppler (radial velocity) detections.

Static-scene model (sensor frame, x forward, y left), radial velocity > 0 = receding:
    v_r = -(vx * cos(theta) + vy * sin(theta))
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class EgoEstimate:
    vx: float
    vy: float
    inliers: np.ndarray  # boolean mask


def _design(azimuth: np.ndarray) -> np.ndarray:
    return np.column_stack([np.cos(azimuth), np.sin(azimuth)])


def lsq(azimuth: np.ndarray, v_r: np.ndarray) -> np.ndarray:
    """Plain least squares, returns [vx, vy]. Sensitive to moving targets."""
    x, *_ = np.linalg.lstsq(_design(azimuth), -v_r, rcond=None)
    return x


def ransac(
    azimuth: np.ndarray,
    v_r: np.ndarray,
    threshold: float = 0.2,
    n_iter: int = 100,
    rng: np.random.Generator | None = None,
) -> EgoEstimate | None:
    """RANSAC (2-point minimal set) followed by a least-squares refit on the inliers."""
    rng = rng or np.random.default_rng()
    n = len(azimuth)
    if n < 3:
        return None
    A = _design(azimuth)
    best = None
    for _ in range(n_iter):
        i, j = rng.choice(n, size=2, replace=False)
        sub = A[[i, j]]
        if abs(np.linalg.det(sub)) < 1e-3:  # near-parallel directions
            continue
        x = np.linalg.solve(sub, -v_r[[i, j]])
        inl = np.abs(A @ x + v_r) < threshold
        if best is None or inl.sum() > best.sum():
            best = inl
    if best is None or best.sum() < 3:
        return None
    x = lsq(azimuth[best], v_r[best])
    return EgoEstimate(float(x[0]), float(x[1]), best)
