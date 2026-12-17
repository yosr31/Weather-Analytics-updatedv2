# Weather Data Processing & Analytics

A local bilingual dashboard and reproducible Operating Systems multithreading benchmark comparing four implementations of the same weather-data aggregation workload: Java sequential, Java threads, C sequential, and C POSIX Pthreads.

## Requirements
- Python 3.10+ and pip
- Java JDK 17+ (`java`, `javac`)
- GCC with POSIX threads support (`gcc`, `pthread`); Linux is recommended for the Pthreads implementation
- A modern browser

## Quick start (Linux)
```bash
cd Weather-Analytics
chmod +x start.sh
./start.sh
```
Open http://127.0.0.1:8000. The first launch creates a deterministic 20,000-row sample dataset. Java/C executables are compiled automatically when you run a benchmark.

## Windows
The C Pthreads implementation requires a POSIX environment. Use WSL2 (Ubuntu recommended), install `build-essential`, OpenJDK, and Python, then run the Linux instructions from the project directory inside WSL. The Python dashboard can be run from PowerShell with `python -m pip install -r requirements.txt`, then `cd backend` and `python -m uvicorn app:app --host 127.0.0.1 --port 8000`; however, benchmark execution still requires GCC/Pthreads.

## Dataset schema
Required columns: `date`, `temp_c`, `humidity_pct`, `wind_kmh`, `precip_mm`. Optional: `city`. Common aliases are accepted: `temperature`, `humidity`, `wind_speed`, `precipitation`, `datetime`, `location`.

Validation policy:
- Blank numeric values are imputed with the mean of valid values in that column.
- Rows with missing/invalid dates, unparsable numeric values, or values outside bounds are rejected and reported.
- Allowed ranges: temperature -90..65 °C; humidity 0..100%; wind 0..500 km/h; precipitation 0..2000 mm.
- City is optional and defaults to `Unknown`; commas and line breaks are removed from city names in canonical output.
- The normalized `datasets/validated_weather.csv` is the one input passed unchanged to all four programs.

## Benchmark methodology
Each implementation calculates record count, temperature sum/min/max, humidity sum, wind sum, precipitation sum, hot-record count (temperature >= 30 °C), and rainy-record count (precipitation > 0.5 mm). Values are represented as integer thousandths for exact cross-language aggregation. Parallel workers process contiguous, near-equal row ranges into private accumulators; the main thread merges them after workers finish. No shared mutable accumulator is written by workers, so no per-record lock is required.

Execution time is measured using monotonic/nanosecond clocks. Sequential Java and C outputs are compared first; every parallel output is checked against that reference. Parallel configurations are repeated and the arithmetic mean runtime is reported. Speedup = sequential time / parallel time. Efficiency = speedup / thread count × 100%. Amdahl serial fraction is estimated from observed speedup and is therefore an empirical estimate, not a separately instrumented serial fraction.

## API
- `GET /api/status` — current dataset and validation report
- `POST /api/upload` — multipart CSV upload
- `GET /api/preview?limit=10` — canonical preview
- `POST /api/benchmark` — JSON body, e.g. `{"thread_counts":[2,4],"repeats":3}`
- `GET /api/results` — latest benchmark result
- `GET /api/download/canonical` — normalized CSV
- `GET /api/download/results` — JSON results

## Important interpretation notes
- Small inputs may run slower in parallel because thread creation, scheduling, and merging have overhead.
- Runtime depends on the CPU, OS, JVM warm-up, compiler, dataset size, and system load. Do not compare numbers across machines as if they were universal.
- The first benchmark run includes JVM startup and may be affected by warm-up. Repeat runs and report the test environment in the academic report.
- Live weather fetching is intentionally not required or enabled: benchmark input must remain offline, fixed, and reproducible.

## Project structure
See `documentation/` for proposal, architecture, algorithms, methodology, and report template. `tests/` contains validator and integration checks. `results/latest_benchmark.json` is generated only after a real successful benchmark; no performance figures are fabricated.

## Final report
Run `pip install matplotlib reportlab`, then `python3 documentation/generate_report.py` (needs JDK 17+ and gcc). It reruns the benchmarks and writes REPORT.md, REPORT.pdf and graphs.
