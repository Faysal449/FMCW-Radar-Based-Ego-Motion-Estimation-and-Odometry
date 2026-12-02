import numpy as np

from radarkit import RadarConfig
from radarkit.fmcw import Target, simulate_beat_signal
from radarkit.processing import detect


def test_single_target_recovered_within_resolution():
    cfg = RadarConfig()
    tg = Target(range_m=12.0, radial_velocity=-3.0, azimuth=np.deg2rad(20))
    cube = simulate_beat_signal(cfg, [tg], noise_std=0.05, rng=np.random.default_rng(0))
    det = detect(cube, cfg)
    assert len(det) >= 1
    r, az, v, _ = det[np.argmax(det[:, 3])]
    assert abs(r - 12.0) < cfg.range_resolution
    assert abs(v + 3.0) < cfg.velocity_resolution
    assert abs(az - np.deg2rad(20)) < np.deg2rad(5)
