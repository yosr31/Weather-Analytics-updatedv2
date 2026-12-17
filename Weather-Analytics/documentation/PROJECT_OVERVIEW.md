# Project Overview

The system has a browser-based frontend, a Python FastAPI orchestration/validation backend, and four independent command-line compute engines. A CSV is normalized once to `datasets/validated_weather.csv`. All engines consume that same file. The benchmark runner compiles programs, executes sequential baselines, tests configured thread counts, compares exact aggregate outputs, calculates performance metrics, and persists `results/latest_benchmark.json`.

The workload returns count, temperature sum/min/max, humidity sum, wind sum, precipitation sum, hot-record count (>=30 °C), and rainy-record count (>0.5 mm). Numeric inputs are rounded to thousandths and accumulated as 64-bit integers to avoid floating-point reduction-order differences.
