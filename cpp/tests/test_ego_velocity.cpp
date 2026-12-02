#include <gtest/gtest.h>

#include <cmath>
#include <random>

#include "radarkit/ego_velocity.hpp"

using radarkit::Detection;

static std::vector<Detection> make_scene(double vx, double vy, int n, int n_outliers) {
  std::mt19937 rng(0);
  std::uniform_real_distribution<double> az(-1.0, 1.0), out(1.0, 3.0);
  std::vector<Detection> d;
  for (int i = 0; i < n; ++i) {
    const double th = az(rng);
    double vr = -(vx * std::cos(th) + vy * std::sin(th));
    if (i < n_outliers) vr += out(rng);
    d.push_back({th, vr});
  }
  return d;
}

TEST(EgoVelocity, LeastSquaresExactWithoutOutliers) {
  const auto d = make_scene(3.0, 0.5, 50, 0);
  const auto v = radarkit::estimate_least_squares(d);
  ASSERT_TRUE(v.has_value());
  EXPECT_NEAR(v->vx, 3.0, 1e-9);
  EXPECT_NEAR(v->vy, 0.5, 1e-9);
}

TEST(EgoVelocity, RansacRejectsOutliers) {
  const auto d = make_scene(3.0, 0.5, 60, 15);
  const auto r = radarkit::estimate_ransac(d);
  ASSERT_TRUE(r.has_value());
  EXPECT_NEAR(r->velocity.vx, 3.0, 0.05);
  EXPECT_NEAR(r->velocity.vy, 0.5, 0.05);
}

TEST(EgoVelocity, TooFewDetectionsReturnsNullopt) {
  EXPECT_FALSE(radarkit::estimate_least_squares({{0.1, 1.0}}).has_value());
}
