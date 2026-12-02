"""Evaluation metrics for velocity and trajectory estimates."""

from __future__ import annotations

import numpy as np


def rmse(est: np.ndarray, gt: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.sum((np.asarray(est) - np.asarray(gt)) ** 2, axis=-1))))


def integrate_velocity(v_xy: np.ndarray, dt: float) -> np.ndarray:
    """Dead-reckon positions from per-frame velocities (world-frame, no yaw), shape (n, 2)."""
    return np.cumsum(np.asarray(v_xy) * dt, axis=0)


def ate_rmse(est_xy: np.ndarray, gt_xy: np.ndarray) -> float:
    """Absolute trajectory error (RMSE of position, no alignment)."""
    return rmse(est_xy, gt_xy)


def rpe_rmse(est_xy: np.ndarray, gt_xy: np.ndarray, delta: int = 1) -> float:
    """Relative pose error (translation) over `delta` frames."""
    d_est = est_xy[delta:] - est_xy[:-delta]
    d_gt = gt_xy[delta:] - gt_xy[:-delta]
    return rmse(d_est, d_gt)
