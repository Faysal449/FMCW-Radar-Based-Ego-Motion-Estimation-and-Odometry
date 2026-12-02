"""Range-Doppler processing, CA-CFAR detection and azimuth estimation."""

from __future__ import annotations

import numpy as np
from scipy import ndimage

from .config import RadarConfig


def range_doppler(cube: np.ndarray, cfg: RadarConfig) -> np.ndarray:
    """Windowed 2D FFT. Output shape (n_rx, n_doppler, n_range_bins)."""
    win_r = np.hanning(cfg.n_samples)
    win_d = np.hanning(cfg.n_chirps)
    x = cube * win_r[None, None, :] * win_d[None, :, None]
    r = np.fft.fft(x, axis=2)[:, :, : cfg.n_samples // 2]
    return np.fft.fftshift(np.fft.fft(r, axis=1), axes=1)


def range_axis(cfg: RadarConfig) -> np.ndarray:
    return np.arange(cfg.n_samples // 2) * cfg.range_resolution


def velocity_axis(cfg: RadarConfig) -> np.ndarray:
    f = np.fft.fftshift(np.fft.fftfreq(cfg.n_chirps, cfg.chirp_time))
    return f * cfg.wavelength / 2


def cfar_2d(power: np.ndarray, guard: int = 2, train: int = 8, pfa: float = 1e-6) -> np.ndarray:
    """Cell-averaging CFAR on a 2D power map; returns boolean detection mask (local maxima)."""
    size = 2 * (guard + train) + 1
    kernel = np.ones((size, size))
    g = 2 * guard + 1
    c0 = train
    kernel[c0 : c0 + g, c0 : c0 + g] = 0.0
    n_train = kernel.sum()
    noise = ndimage.convolve(power, kernel / n_train, mode="nearest")
    alpha = n_train * (pfa ** (-1.0 / n_train) - 1.0)
    peaks = power == ndimage.maximum_filter(power, size=3)
    return (power > alpha * noise) & peaks


def estimate_azimuth(snapshot: np.ndarray, n_fft: int = 64) -> float:
    """Azimuth [rad] from one complex snapshot across RX antennas (lambda/2 spacing)."""
    spec = np.abs(np.fft.fftshift(np.fft.fft(snapshot * np.hanning(len(snapshot) + 2)[1:-1], n=n_fft)))
    f = np.fft.fftshift(np.fft.fftfreq(n_fft))[np.argmax(spec)]
    return float(np.arcsin(np.clip(2 * f, -1, 1)))


def detect(cube: np.ndarray, cfg: RadarConfig, **cfar_kwargs) -> np.ndarray:
    """Full chain. Returns array (n, 4): range [m], azimuth [rad], radial velocity [m/s], power."""
    rd = range_doppler(cube, cfg)
    power = np.sum(np.abs(rd) ** 2, axis=0)
    mask = cfar_2d(power, **cfar_kwargs)
    ds, rs = np.nonzero(mask)
    r_ax, v_ax = range_axis(cfg), velocity_axis(cfg)
    out = [
        (r_ax[ri], estimate_azimuth(rd[:, di, ri]), v_ax[di], power[di, ri])
        for di, ri in zip(ds, rs)
    ]
    return np.array(out).reshape(-1, 4)
