#include "radarkit/ego_velocity.hpp"

#include <cmath>
#include <random>

namespace radarkit {

namespace {

std::optional<Velocity2D> solve_masked(const std::vector<Detection>& d,
                                       const std::vector<bool>* mask) {
  double scc = 0, scs = 0, sss = 0, bc = 0, bs = 0;
  std::size_t n = 0;
  for (std::size_t i = 0; i < d.size(); ++i) {
    if (mask && !(*mask)[i]) continue;
    const double c = std::cos(d[i].azimuth), s = std::sin(d[i].azimuth);
    const double y = -d[i].radial_velocity;
    scc += c * c;
    scs += c * s;
    sss += s * s;
    bc += c * y;
    bs += s * y;
    ++n;
  }
  if (n < 2) return std::nullopt;
  const double det = scc * sss - scs * scs;
  if (std::abs(det) < 1e-9) return std::nullopt;
  return Velocity2D{(bc * sss - bs * scs) / det, (scc * bs - scs * bc) / det};
}

}  // namespace

std::optional<Velocity2D> estimate_least_squares(const std::vector<Detection>& detections) {
  return solve_masked(detections, nullptr);
}

std::optional<RansacResult> estimate_ransac(const std::vector<Detection>& detections,
                                            const RansacParams& p) {
  const std::size_t n = detections.size();
  if (n < p.min_inliers || n < 2) return std::nullopt;

  std::mt19937 rng(p.seed);
  std::uniform_int_distribution<std::size_t> pick(0, n - 1);
  std::vector<bool> best(n, false);
  std::size_t best_count = 0;

  for (int it = 0; it < p.iterations; ++it) {
    const std::size_t i = pick(rng), j = pick(rng);
    if (i == j) continue;
    const double c1 = std::cos(detections[i].azimuth), s1 = std::sin(detections[i].azimuth);
    const double c2 = std::cos(detections[j].azimuth), s2 = std::sin(detections[j].azimuth);
    const double det = c1 * s2 - c2 * s1;
    if (std::abs(det) < 1e-3) continue;
    const double y1 = -detections[i].radial_velocity, y2 = -detections[j].radial_velocity;
    const double vx = (y1 * s2 - y2 * s1) / det;
    const double vy = (c1 * y2 - c2 * y1) / det;

    std::vector<bool> inl(n, false);
    std::size_t count = 0;
    for (std::size_t k = 0; k < n; ++k) {
      const double res = std::cos(detections[k].azimuth) * vx +
                         std::sin(detections[k].azimuth) * vy + detections[k].radial_velocity;
      if (std::abs(res) < p.inlier_threshold) {
        inl[k] = true;
        ++count;
      }
    }
    if (count > best_count) {
      best_count = count;
      best = std::move(inl);
    }
  }
  if (best_count < p.min_inliers) return std::nullopt;
  const auto v = solve_masked(detections, &best);
  if (!v) return std::nullopt;
  return RansacResult{*v, best};
}

}  // namespace radarkit
