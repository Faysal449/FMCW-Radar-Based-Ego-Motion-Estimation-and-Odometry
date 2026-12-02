cmake_minimum_required(VERSION 3.16)
project(radarkit LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
option(RADARKIT_BUILD_TESTS "Build unit tests" ON)

add_library(radarkit cpp/src/ego_velocity.cpp)
target_include_directories(radarkit PUBLIC cpp/include)
target_compile_options(radarkit PRIVATE -Wall -Wextra -Wpedantic)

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
