"""Simple FMCW beat-signal simulator (point targets, complex baseband).

Convention: radial velocity > 0 means the target is RECEDING (range increases).
Azimuth is measured from the sensor x-axis (boresight), positive towards +y.
Simplifications: no range migration, no range-Doppler coupling, ideal antennas.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import C, RadarConfig


@dataclass
class Target:
    range_m: float
    radial_velocity: float
    azimuth: float
    amplitude: float = 1.0


def simulate_beat_signal(
    cfg: RadarConfig,
    targets: list[Target],
    noise_std: float = 0.05,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Return data cube of shape (n_rx, n_chirps, n_samples), complex."""
    rng = rng or np.random.default_rng()
    t = np.arange(cfg.n_samples) / cfg.fs  # fast time
    m = np.arange(cfg.n_chirps) * cfg.chirp_time  # slow time
    k = np.arange(cfg.n_rx)

    cube = np.zeros((cfg.n_rx, cfg.n_chirps, cfg.n_samples), dtype=complex)
    for tg in targets:
        f_beat = 2 * cfg.slope * tg.range_m / C
        f_dopp = 2 * tg.radial_velocity / cfg.wavelength
        phase = 2 * np.pi * (
            f_beat * t[None, None, :]
            + f_dopp * m[None, :, None]
            + 0.5 * k[:, None, None] * np.sin(tg.azimuth)  # lambda/2 spacing
        )
        cube += tg.amplitude * np.exp(1j * phase)

    noise = rng.normal(size=cube.shape) + 1j * rng.normal(size=cube.shape)
    return cube + noise_std / np.sqrt(2) * noise
