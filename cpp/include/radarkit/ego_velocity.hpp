#pragma once
#include <cstddef>
#include <optional>
#include <vector>

namespace radarkit {

/// One radar detection. Azimuth in rad (x forward, y left), radial velocity in m/s (> 0 = receding).
struct Detection {
  double azimuth;
  double radial_velocity;
};

struct Velocity2D {
  double vx;
  double vy;
};

struct RansacParams {
  double inlier_threshold = 0.2;  // m/s
  int iterations = 100;
  unsigned seed = 42;
  std::size_t min_inliers = 3;
};

struct RansacResult {
  Velocity2D velocity;
  std::vector<bool> inliers;
};

/// Static-scene model: v_r = -(vx*cos(theta) + vy*sin(theta)).
/// Plain least squares; returns nullopt if the geometry is degenerate.
std::optional<Velocity2D> estimate_least_squares(const std::vector<Detection>& detections);

/// RANSAC (2-point minimal set) + least-squares refit on inliers.
std::optional<RansacResult> estimate_ransac(const std::vector<Detection>& detections,
                                            const RansacParams& params = {});

}  // namespace radarkit
