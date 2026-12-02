# Build and test the C++ core. For an arm64 (Jetson-like) check on an x86 machine:
#   docker buildx build --platform linux/arm64 -t radarkit-arm64 .
FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake git ca-certificates unzip \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
COPY . .
RUN cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
    && cmake --build build -j \
    && ctest --test-dir build --output-on-failure
