# Theory cheat sheet

## FMCW basics
- Chirp slope: `S = B / Tc`
- Beat frequency: `f_b = 2·S·R / c`  ->  `R = c·f_b / (2·S)`
- Range resolution: `ΔR = c / (2B)`
- Max range (complex sampling, half FFT): `R_max = (fs/2)·c / (2S)`

## Doppler
- Doppler frequency: `f_d = 2·v / λ` (v > 0 receding)
- Phase change between chirps: `Δφ = 4π·v·Tc / λ`
- Velocity resolution: `Δv = λ / (2·N_chirps·Tc)`
- Max unambiguous speed: `v_max = λ / (4·Tc)`

## Angle (uniform linear array, spacing d = λ/2)
- Phase step per antenna: `ψ = 2π·d·sinθ / λ = π·sinθ`
- Estimate by FFT across antennas; `sinθ = 2·f` (f in cycles per antenna).

## Detection
- CA-CFAR: threshold = `α · mean(training cells)`, `α = N(Pfa^(-1/N) - 1)`.

## Radar odometry
- Static point at azimuth θ, sensor velocity `(vx, vy)` in sensor frame:
  `v_r = -(vx·cosθ + vy·sinθ)`
- Stack N detections: `A·v = -v_r`, with rows `[cosθ_i, sinθ_i]` -> least squares.
- Moving targets violate the model -> RANSAC (2-point samples), then refit on inliers.
- With one radar, yaw rate is not observable from a static scene alone;
  use two radars at known mounting poses or an IMU.

## Metrics
- Velocity RMSE: `sqrt(mean(||v_est - v_gt||²))`
- ATE: RMSE of position error after dead reckoning.
- RPE: RMSE of the position change over a fixed frame gap.
