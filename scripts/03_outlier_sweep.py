"""v0.3: ego-velocity error of least squares vs. RANSAC.

Sweep 1: share of moving (outlier) targets, 0 ... 60 %
Sweep 2: Doppler measurement noise
Detections are generated directly (fast Monte Carlo); the full signal chain is in run_sim_demo.py.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from radarkit.ego_velocity import lsq, ransac

EGO = np.array([3.0, 0.5])  # true ego velocity [m/s]
N_DET = 40
SIGMA_AZ = np.deg2rad(1.5)  # azimuth noise
TRIALS = 300


def make_detections(rng, outlier_frac, sigma_v):
    az = rng.uniform(-np.deg2rad(55), np.deg2rad(55), N_DET)
    vr = -(EGO[0] * np.cos(az) + EGO[1] * np.sin(az))
    n_out = round(outlier_frac * N_DET)
    if n_out:
        u = rng.uniform(-2.0, 2.0, size=(n_out, 2))  # world velocity of moving objects
        vr[:n_out] += u[:, 0] * np.cos(az[:n_out]) + u[:, 1] * np.sin(az[:n_out])
    vr = vr + rng.normal(0, sigma_v, N_DET)
    az_meas = az + rng.normal(0, SIGMA_AZ, N_DET)
    return az_meas, vr


def _rmse(e):
    return float(np.sqrt(np.mean(np.square(e))))


def run(outlier_frac, sigma_v, seed=0):
    rng = np.random.default_rng(seed)
    err_l, err_r = [], []
    for _ in range(TRIALS):
        az, vr = make_detections(rng, outlier_frac, sigma_v)
        err_l.append(np.linalg.norm(lsq(az, vr) - EGO))
        est = ransac(az, vr, threshold=max(0.2, 3 * sigma_v), rng=rng)
        if est is not None:
            err_r.append(np.hypot(est.vx - EGO[0], est.vy - EGO[1]))
    return _rmse(err_l), _rmse(err_r)


def main():
    out = Path("docs/results")
    out.mkdir(parents=True, exist_ok=True)

    fracs = np.arange(0.0, 0.61, 0.1)
    res = np.array([run(f, sigma_v=0.1) for f in fracs])
    print("outlier share | RMSE LSQ | RMSE RANSAC  [m/s]")
    for f, (a, b) in zip(fracs, res):
        print(f"{100 * f:12.0f} % | {a:8.3f} | {b:8.3f}")

    plt.figure(figsize=(6.5, 4))
    plt.plot(100 * fracs, res[:, 0], "o-", label="Least squares")
    plt.plot(100 * fracs, res[:, 1], "s-", label="RANSAC + refit")
    plt.xlabel("Moving (outlier) targets [%]")
    plt.ylabel("Ego-velocity RMSE [m/s]")
    plt.title(f"Outlier robustness ({N_DET} detections, noise 0.1 m/s)")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / "sweep_outliers.png", dpi=150)

    sigmas = np.array([0.02, 0.05, 0.1, 0.2, 0.3])
    res2 = np.array([run(0.2, s) for s in sigmas])
    plt.figure(figsize=(6.5, 4))
    plt.plot(sigmas, res2[:, 0], "o-", label="Least squares")
    plt.plot(sigmas, res2[:, 1], "s-", label="RANSAC + refit")
    plt.xlabel("Doppler noise sigma [m/s]")
    plt.ylabel("Ego-velocity RMSE [m/s]")
    plt.title(f"Noise sensitivity (20 % outliers, {N_DET} detections)")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / "sweep_noise.png", dpi=150)
    print("saved docs/results/sweep_outliers.png and sweep_noise.png")


if __name__ == "__main__":
    main()