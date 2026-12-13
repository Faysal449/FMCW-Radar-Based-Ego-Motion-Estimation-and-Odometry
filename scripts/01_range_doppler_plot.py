"""v0.1: simulate three targets, compute the range-Doppler map and save a plot."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from radarkit import RadarConfig
from radarkit.fmcw import Target, simulate_beat_signal
from radarkit.processing import range_axis, range_doppler, velocity_axis

cfg = RadarConfig.from_yaml("configs/radar_77ghz_agv.yaml")
print(cfg.summary())

targets = [
    Target(range_m=8.0, radial_velocity=-3.0, azimuth=np.deg2rad(-15)),
    Target(range_m=15.0, radial_velocity=1.5, azimuth=np.deg2rad(10)),
    Target(range_m=25.0, radial_velocity=0.0, azimuth=np.deg2rad(30)),
]
cube = simulate_beat_signal(cfg, targets, noise_std=0.1, rng=np.random.default_rng(0))
rd = range_doppler(cube, cfg)
power_db = 10 * np.log10(np.sum(np.abs(rd) ** 2, axis=0) + 1e-12)

r_ax, v_ax = range_axis(cfg), velocity_axis(cfg)
plt.figure(figsize=(8, 5))
plt.pcolormesh(r_ax, v_ax, power_db, shading="auto", vmin=power_db.max() - 60)
plt.colorbar(label="Power [dB]")
for t in targets:
    plt.plot(t.range_m, t.radial_velocity, "rx", markersize=10)
plt.xlabel("Range [m]")
plt.ylabel("Radial velocity [m/s]")
plt.title("Range-Doppler map (red x = true targets)")
plt.tight_layout()

out = Path("docs/results/range_doppler.png")
out.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(out, dpi=150)
print(f"saved {out}")
