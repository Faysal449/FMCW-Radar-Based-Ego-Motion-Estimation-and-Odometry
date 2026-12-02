.PHONY: setup test lint cpp demo

setup:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check python scripts

cpp:
	cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
	cmake --build build -j
	ctest --test-dir build --output-on-failure

demo:
	python scripts/run_sim_demo.py
