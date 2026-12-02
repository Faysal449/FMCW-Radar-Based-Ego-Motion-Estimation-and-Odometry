# Roadmap

Core track (v0.1-v0.5) gives a complete radar odometry project. Extension track (v0.6-v0.8)
makes the repo relevant for simulation, perception, embedded and V&V roles.
Time estimates assume about 10 h/week.

| Tag | Goal | Deliverables | Definition of done | Time |
|---|---|---|---|---|
| **v0.1** | FMCW simulator + range-Doppler | `fmcw.py`, `processing.py`, notebook with RD map | Single and multi-target range/velocity recovered within resolution; test passes | wk 1 |
| **v0.2** | Detection + angle | CFAR, azimuth estimation, detection list | Detections match ground truth; plots in `docs/results/` | wk 2 |
| **v0.3** | Ego-velocity estimator | LSQ + RANSAC, metrics, sweep script | RMSE vs. noise and vs. outlier ratio plotted and in README | wk 3 |
| **v0.4** | C++ core | `cpp/` library, GoogleTest, CI, benchmark | Python and C++ agree (< 1e-6 without RANSAC); runtime per frame reported | wk 4 |
| **v0.5** | Real-data evaluation | Dataset loader, ATE/RPE vs. reference odometry | One public sequence evaluated; limitations written down | wk 5-6 |
| **v0.6** | ROS2 + embedded readiness | `ros2/` node, bag replay, Docker arm64 build | Real-time factor and CPU load reported | wk 7 |
| **v0.7** | Perception and tracking | DBSCAN clustering of moving points, constant-velocity Kalman tracker | Tracks of simulated moving objects with association metrics | wk 8 |
| **v0.8** | Fusion + simulator adapter + report | Radar-IMU EKF, scenario/config interface (CARLA radar or OpenSCENARIO export), 6-8 page report | Fused vs. radar-only error compared; short report in `docs/` | wk 9-10 |

## Per-milestone checklist
- [ ] Issue + branch created
- [ ] Code with tests (pytest or GoogleTest)
- [ ] CI green
- [ ] Plot or table added to `docs/results/` and README
- [ ] Release tagged, short release note

## Public datasets to evaluate (check format and license first)
- View-of-Delft, ColoRadar, RADIal, and similar sets with radial velocity per detection.
- Pick one with a reference trajectory (GNSS/IMU or LiDAR odometry).

## Ideas for stretch goals
- Angle estimation beyond FFT (MUSIC, beamforming).
- Doppler ambiguity resolution (staggered chirps).
- Micro-Doppler signatures (pedestrian vs. vehicle).
- CARLA or OpenSCENARIO scenario generation for automated test sweeps.
