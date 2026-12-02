cmake_minimum_required(VERSION 3.16)
project(radarkit LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release)
endif()
option(RADARKIT_BUILD_TESTS "Build unit tests" ON)

add_library(radarkit cpp/src/ego_velocity.cpp)
target_include_directories(radarkit PUBLIC cpp/include)
if(NOT MSVC)
  target_compile_options(radarkit PRIVATE -Wall -Wextra -Wpedantic)
endif()

add_executable(ego_velocity_cli cpp/apps/ego_velocity_cli.cpp)
target_link_libraries(ego_velocity_cli PRIVATE radarkit)

add_executable(bench_ego_velocity cpp/bench/bench_ego_velocity.cpp)
target_link_libraries(bench_ego_velocity PRIVATE radarkit)

if(RADARKIT_BUILD_TESTS)
  include(FetchContent)
  FetchContent_Declare(googletest
    URL https://github.com/google/googletest/archive/refs/tags/v1.14.0.zip)
  set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
  FetchContent_MakeAvailable(googletest)
  enable_testing()
  add_executable(test_ego_velocity cpp/tests/test_ego_velocity.cpp)
  target_link_libraries(test_ego_velocity PRIVATE radarkit GTest::gtest_main)
  include(GoogleTest)
  gtest_discover_tests(test_ego_velocity)
endif()
