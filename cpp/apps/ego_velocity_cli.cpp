// Reads detections from a CSV file (azimuth_rad,radial_velocity_mps per line; header allowed)
// and prints the ego-velocity estimates.
//   usage: ego_velocity_cli detections.csv
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#include "radarkit/ego_velocity.hpp"

int main(int argc, char** argv) {
  if (argc != 2) {
    std::cerr << "usage: " << argv[0] << " detections.csv\n";
    return 2;
  }
  std::ifstream in(argv[1]);
  if (!in) {
    std::cerr << "cannot open " << argv[1] << "\n";
    return 2;
  }
  std::vector<radarkit::Detection> det;
  std::string line;
  while (std::getline(in, line)) {
    std::istringstream ss(line);
    std::string a, b;
    if (!std::getline(ss, a, ',') || !std::getline(ss, b, ',')) continue;
    char *ea = nullptr, *eb = nullptr;
    const double az = std::strtod(a.c_str(), &ea);
    const double vr = std::strtod(b.c_str(), &eb);
    if (ea == a.c_str() || eb == b.c_str()) continue;  // header or bad line
    det.push_back({az, vr});
  }

  const auto ls = radarkit::estimate_least_squares(det);
  const auto rs = radarkit::estimate_ransac(det);
  std::printf("detections,%zu\n", det.size());
  if (ls) std::printf("lsq,%.9f,%.9f\n", ls->vx, ls->vy);
  if (rs) {
    std::size_t n = 0;
    for (bool b : rs->inliers) n += b ? 1 : 0;
    std::printf("ransac,%.9f,%.9f,%zu\n", rs->velocity.vx, rs->velocity.vy, n);
  }
  return (ls && rs) ? 0 : 1;
}
