"""Radar configuration and derived performance figures."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

C = 299_792_458.0  # speed of light [m/s]


@dataclass(frozen=True)
class RadarConfig:
    fc: float = 77e9
    bandwidth: float = 1e9
    chirp_time: float = 50e-6
    n_samples: int = 512
    n_chirps: int = 128
    n_rx: int = 4

    @classmethod
    def from_yaml(cls, path: str | Path) -> RadarConfig:
        with open(path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        ints = {"n_samples", "n_chirps", "n_rx"}
        return cls(**{k: int(v) if k in ints else float(v) for k, v in raw.items()})

    @property
    def wavelength(self) -> float:
        return C / self.fc

    @property
    def slope(self) -> float:
        """Chirp slope S = B / Tc [Hz/s]."""
        return self.bandwidth / self.chirp_time

    @property
    def fs(self) -> float:
        """ADC sampling rate [Hz]."""
        return self.n_samples / self.chirp_time

    @property
    def range_resolution(self) -> float:
        return C / (2 * self.bandwidth)

    @property
    def max_range(self) -> float:
        """Max range using the first half of the range FFT [m]."""
        return (self.fs / 2) * C / (2 * self.slope)

    @property
    def max_velocity(self) -> float:
        """Max unambiguous radial speed +/- [m/s]."""
        return self.wavelength / (4 * self.chirp_time)

    @property
    def velocity_resolution(self) -> float:
        return self.wavelength / (2 * self.n_chirps * self.chirp_time)

    def summary(self) -> str:
        return (
            f"fc={self.fc / 1e9:.1f} GHz | range res={self.range_resolution:.3f} m | "
            f"max range={self.max_range:.1f} m | v res={self.velocity_resolution:.3f} m/s | "
            f"v max=+/-{self.max_velocity:.1f} m/s"
        )
