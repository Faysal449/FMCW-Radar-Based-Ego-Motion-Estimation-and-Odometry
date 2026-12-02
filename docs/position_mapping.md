# How this repo maps to radar-related roles

| Role type | What to point at | CV / cover-letter keywords |
|---|---|---|
| Radar signal processing / DSP | `fmcw.py`, `processing.py`, v0.1-v0.2 | FMCW, range-Doppler, CFAR, DOA, FFT, noise modelling |
| Simulation, SIL/HIL, sensor models | Config-driven simulator, noise models, v0.8 adapter, your dSPACE AURELION and ASM training | Sensor simulation, scenario-based testing, OpenSCENARIO, SIL/HIL |
| Perception and tracking | v0.7 clustering and tracker | DBSCAN, Kalman filter, data association |
| Odometry, localization, fusion | `ego_velocity.py`, v0.3, v0.5, v0.8 | Radar odometry, ego-motion, RANSAC, EKF, ATE/RPE |
| Embedded / real-time C++ / ROS2 | `cpp/`, `ros2/`, Docker arm64, v0.4, v0.6 | C++17, CMake, ROS2, real-time, profiling |
| Validation and test engineering | Tests, CI, metrics, parameter sweeps | pytest, GoogleTest, CI, reproducibility, KPIs |

## Tailoring tips
- Link the repo plus one sentence of real results; do not claim hardware work you have not done.
- Reorder README highlights per application (put the relevant row first).
- Keep an `applications/` note outside the repo for role-specific wording.
