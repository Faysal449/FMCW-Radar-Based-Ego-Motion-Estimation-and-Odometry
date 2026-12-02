# FMCW-Radar-Based-Ego-Motion-Estimation-and-Odometry

FMCW radar simulation, Doppler processing and radar-based ego-motion (odometry) estimation,
with a Python prototype, a tested C++17 core and a path to ROS2 and embedded targets.

> **Scope (honest status):** developed and validated in simulation and on public radar datasets.
> Hardware evaluation is a planned step, not a claim.

## What it covers

| Area | Where |
|---|---|
| FMCW signal model, range-Doppler map, CFAR, azimuth estimation | `python/radarkit/` |
| Ego-velocity from Doppler (least squares + RANSAC) | `python/radarkit/ego_velocity.py`, `cpp/` |
| Evaluation (RMSE, ATE, RPE), parameter sweeps | `python/radarkit/metrics.py`, `scripts/` |
| Real-time C++ core, unit tests, benchmarks | `cpp/`, `CMakeLists.txt` |
| ROS2 node and bag replay | `ros2/` |
| Reproducibility: CI, Docker, arm64 build check | `.github/`, `Dockerfile` |

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
make setup        # install package + dev tools
make test         # Python tests
make cpp          # build and test the C++ core
make demo         # end-to-end simulation demo
```

## Repository layout

```
FMCW-Radar-Based-Ego-Motion-Estimation-and-Odometry/
├── README.md
├── LICENSE
├── pyproject.toml            # Python package + tool config
├── CMakeLists.txt            # C++ core + tests
├── Makefile                  # common commands
├── Dockerfile                # reproducible build, arm64 check
├── .github/workflows/ci.yml  # lint + tests on every push
├── configs/                  # radar parameter files (YAML)
├── python/
│   ├── radarkit/             # simulator, processing, odometry, metrics
│   └── tests/
├── cpp/
│   ├── include/radarkit/     # public headers
│   ├── src/
│   └── tests/                # GoogleTest
├── ros2/                     # ROS2 wrapper package (v0.6)
├── scripts/                  # runnable experiments and sweeps
├── notebooks/                # exploration only; results go to docs/results
├── docs/
│   ├── roadmap.md            # milestones, tags, definition of done
│   ├── theory.md             # equations and conventions
│   ├── position_mapping.md   # how this repo maps to radar job types
│   └── results/              # plots and tables used in the README
└── data/                     # local datasets, git-ignored
```

## Conventions

- Sensor frame: x forward, y left. Azimuth positive towards +y.
- Radial velocity > 0 means the target is receding.
- Static-scene model: `v_r = -(vx·cosθ + vy·sinθ)`.
- Radar parameters live in `configs/`; no magic numbers in code.

## Git workflow

- `main` always passes CI. Work on branches: `feat/<topic>`, `fix/<topic>`, `docs/<topic>`.
- Commit messages: `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`, `refactor: ...`, `ci: ...`.
- One tagged release per roadmap milestone (`v0.1.0` ... `v0.8.0`).
- Track work with GitHub Issues and Milestones that mirror `docs/roadmap.md`.
- Never commit datasets or rosbags (`data/` is ignored); document download steps instead.

## Results

_Add plots and a table here as milestones are completed (RMSE vs. noise, vs. outlier ratio, runtime per frame)._

| Experiment | Metric | Result |
|---|---|---|
| Simulation, 25 static + 3 moving targets | ego-velocity RMSE | _fill in_ |
| Public dataset sequence | ATE / RPE | _fill in_ |
| C++ runtime per frame | ms (x86 / arm64 emulated) | _fill in_ |

## License

MIT
