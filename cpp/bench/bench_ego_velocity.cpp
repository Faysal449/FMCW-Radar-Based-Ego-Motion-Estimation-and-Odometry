// Simple timing benchmark: microseconds per frame for least squares and RANSAC.
#include <chrono>
#include <cmath>
#include <cstdio>
#include <random>
#include <vector>

#include "radarkit/ego_velocity.hpp"

static std::vector<radarkit::Detection> scene(int n, std::mt19937& rng) {
  std::uniform_real_distribution<double> az(-0.96, 0.96), u(-2.0, 2.0);
  std::normal_distribution<double> noise(0.0, 0.1);
  std::vector<radarkit::Detection> d;
  for (int i = 0; i < n; ++i) {
    const double th = az(rng);
    double vr = -(3.0 * std::cos(th) + 0.5 * std::sin(th)) + noise(rng);
    if (i % 5 == 0) vr += u(rng) * std::cos(th) + u(rng) * std::sin(th);  // ~20 % movers
    d.push_back({th, vr});
  }
  return d;
}

template <typename F>
static double time_us(F&& f, int reps) {
  const auto t0 = std::chrono::steady_clock::now();
  for (int i = 0; i < reps; ++i) f();
  const auto t1 = std::chrono::steady_clock::now();
  return std::chrono::duration<double, std::micro>(t1 - t0).count() / reps;
}

int main() {
  std::mt19937 rng(1);
  std::printf("%-12s %-14s %-14s\n", "detections", "LSQ [us]", "RANSAC [us]");
  volatile double sink = 0;  // keep the optimizer from removing the work
  for (int n : {20, 40, 100, 200, 500}) {
    const auto d = scene(n, rng);
    const double t_ls = time_us([&] { sink = sink + radarkit::estimate_least_squares(d)->vx; }, 20000);
    const double t_rs = time_us([&] { sink = sink + radarkit::estimate_ransac(d)->velocity.vx; }, 2000);
    std::printf("%-12d %-14.2f %-14.2f\n", n, t_ls, t_rs);
  }
  return 0;
}
