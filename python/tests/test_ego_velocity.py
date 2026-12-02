import numpy as np

from radarkit.ego_velocity import lsq, ransac


def _scene(n=60, n_out=15, seed=0):
    rng = np.random.default_rng(seed)
    az = rng.uniform(-1.0, 1.0, n)
    v = np.array([3.0, 0.5])
    vr = -(v[0] * np.cos(az) + v[1] * np.sin(az))
    vr[:n_out] += rng.uniform(1.0, 3.0, n_out)  # moving outliers
    return az, vr, v


def test_lsq_exact_without_outliers():
    az, vr, v = _scene(n_out=0)
    assert np.allclose(lsq(az, vr), v, atol=1e-9)


def test_ransac_beats_lsq_with_outliers():
    az, vr, v = _scene()
    est = ransac(az, vr, rng=np.random.default_rng(1))
    assert est is not None
    err_r = np.hypot(est.vx - v[0], est.vy - v[1])
    err_l = np.linalg.norm(lsq(az, vr) - v)
    assert err_r < 0.05 and err_r < err_l
