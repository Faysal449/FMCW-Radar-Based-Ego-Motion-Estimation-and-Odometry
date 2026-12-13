"""v0.2: how well do CA-CFAR detections match the true targets?

For each noise level, simulate random scenes, run the full chain (beat signal, range-Doppler,
CFAR, azimuth) and match detections to the true targets.
Reported: detection rate, false alarms per scene, RMS error in range, velocity and azimuth.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from radarkit import RadarConfig
from radarkit.fmcw import Target, simulate_beat_signal
from radarkit.processing import detect

N_SCENES = 20
N_TARGETS = 10
NOISE_LEVELS = [0.1, 1.0, 4.0, 10.0, 20.0, 40.0]


def random_targets(cfg, rng):
    return [
        Target(
            range_m=float(rng.uniform(3.0, 0.9 * cfg.max_range)),
            radial_velocity=float(rng.uniform(-8.0, 8.0)),
            azimuth=float(rng.uniform(-np.deg2rad(55), np.deg2rad(55))),
        )
        for _ in range(N_TARGETS)
    ]


def match(targets, det, gate_r, gate_v):
    """Greedy nearest-neighbour matching in (range, velocity). Returns errors and counts."""
    used = set()
    err_r, err_v, err_az = [], [], []
    hits = 0
    for t in targets:
        best, best_d = None, 1e9
        for i, d in enumerate(det):
            if i in used:
                continue
            dr, dv = d[0] - t.range_m, d[2] - t.radial_velocity
            if abs(dr) < gate_r and abs(dv) < gate_v:
                dist = (dr / gate_r) ** 2 + (dv / gate_v) ** 2
                if dist < best_d:
                    best, best_d = i, dist
        if best is not None:
            used.add(best)
            hits += 1
            err_r.append(det[best][0] - t.range_m)
            err_v.append(det[best][2] - t.radial_velocity)
            err_az.append(np.rad2deg(det[best][1] - t.azimuth))
    return hits, len(det) - len(used), err_r, err_v, err_az


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else float("nan")


def main():
    cfg = RadarConfig.from_yaml("configs/radar_77ghz_agv.yaml")
    print(cfg.summary())
    gate_r, gate_v = 3 * cfg.range_resolution, 2 * cfg.velocity_resolution
    rows = []
    for sigma in NOISE_LEVELS:
        rng = np.random.default_rng(0)
        hits = fa = total = 0
        er, ev, ea = [], [], []
        for _ in range(N_SCENES):
            targets = random_targets(cfg, rng)
            cube = simulate_beat_signal(cfg, targets, noise_std=sigma, rng=rng)
            det = detect(cube, cfg)
            h, f, r, v, a = match(targets, det, gate_r, gate_v)
            hits += h
            fa += f
            total += len(targets)
            er += r
            ev += v
            ea += a
        rows.append((sigma, hits / total, fa / N_SCENES, rms(er), rms(ev), rms(ea)))

    print("noise | det.rate | false alarms/scene | RMS range [m] | RMS vel [m/s] | RMS azimuth [deg]")
    for s, dr, fa, r, v, a in rows:
        print(f"{s:5.1f} | {100 * dr:7.1f}% | {fa:18.2f} | {r:13.3f} | {v:13.3f} | {a:17.2f}")

    out = Path("docs/results")
    out.mkdir(parents=True, exist_ok=True)
    s = [r[0] for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    ax[0].semilogx(s, [100 * r[1] for r in rows], "o-")
    ax[0].set_xlabel("Noise standard deviation (target amplitude = 1)")
    ax[0].set_ylabel("Detection rate [%]")
    ax[0].set_ylim(0, 105)
    ax[0].grid(alpha=0.3)
    ax[1].semilogx(s, [r[2] for r in rows], "s-", color="tab:red")
    ax[1].set_xlabel("Noise standard deviation (target amplitude = 1)")
    ax[1].set_ylabel("False alarms per scene")
    ax[1].grid(alpha=0.3)
    fig.suptitle(f"CA-CFAR performance ({N_TARGETS} targets per scene, {N_SCENES} scenes)")
    fig.tight_layout()
    fig.savefig(out / "detection_accuracy.png", dpi=150)
    print("saved docs/results/detection_accuracy.png")


if __name__ == "__main__":
    main()
