"""v0.4: check that the C++ estimator agrees with the Python one.

usage (Linux/macOS):  python scripts/04_compare_cpp.py --exe build/ego_velocity_cli
usage (Windows, MSVC): python scripts\\04_compare_cpp.py --exe build\\Release\\ego_velocity_cli.exe
"""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

from radarkit.ego_velocity import lsq

EGO = np.array([3.0, 0.5])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True, help="path to ego_velocity_cli")
    args = ap.parse_args()

    rng = np.random.default_rng(0)
    n = 60
    az = rng.uniform(-0.96, 0.96, n)
    vr = -(EGO[0] * np.cos(az) + EGO[1] * np.sin(az)) + rng.normal(0, 0.05, n)
    vr[:12] += rng.uniform(1.0, 3.0, 12)  # 20 % moving outliers

    csv = Path("data/sample_detections.csv")
    csv.parent.mkdir(exist_ok=True)
    np.savetxt(csv, np.column_stack([az, vr]), delimiter=",", header="azimuth_rad,radial_velocity", comments="")

    out = subprocess.run([args.exe, str(csv)], capture_output=True, text=True, check=True).stdout
    rows = {line.split(",")[0]: line.split(",")[1:] for line in out.strip().splitlines()}
    cpp_lsq = np.array(rows["lsq"], dtype=float)
    cpp_ransac = np.array(rows["ransac"][:2], dtype=float)
    py_lsq = lsq(az, vr)

    diff = np.linalg.norm(cpp_lsq - py_lsq)
    err_r = np.linalg.norm(cpp_ransac - EGO)
    print(f"Python LSQ : {py_lsq}")
    print(f"C++ LSQ    : {cpp_lsq}   |diff| = {diff:.2e}")
    print(f"C++ RANSAC : {cpp_ransac}   error vs. truth = {err_r:.3f} m/s")
    ok = diff < 1e-6 and err_r < 0.1
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
