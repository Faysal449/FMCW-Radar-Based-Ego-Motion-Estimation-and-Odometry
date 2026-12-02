"""End-to-end demo: scene -> FMCW signal -> range-Doppler/CFAR -> ego-velocity."""

import numpy as np

from radarkit import RadarConfig
from radarkit.ego_velocity import lsq, ransac
from radarkit.fmcw import simulate_beat_signal
from radarkit.processing import detect
from radarkit.scene import make_targets


def main(seed: int = 0) -> None:
    rng = np.random.default_rng(seed)
    cfg = RadarConfig.from_yaml("configs/radar_77ghz_agv.yaml")
    print(cfg.summary())

    ego = (3.0, 0.5)  # true ego velocity [m/s]
    targets = make_targets(cfg, ego, rng=rng)
    cube = simulate_beat_signal(cfg, targets, noise_std=0.1, rng=rng)
    det = detect(cube, cfg)
    az, vr = det[:, 1], det[:, 2]
    print(f"{len(targets)} targets simulated, {len(det)} detections")

    est = ransac(az, vr, rng=rng)
    v_ls = lsq(az, vr)
    print(f"truth  : vx={ego[0]:.2f} vy={ego[1]:.2f}")
    print(f"LSQ    : vx={v_ls[0]:.2f} vy={v_ls[1]:.2f}")
    if est:
        print(f"RANSAC : vx={est.vx:.2f} vy={est.vy:.2f} ({est.inliers.sum()} inliers)")


if __name__ == "__main__":
    main()
