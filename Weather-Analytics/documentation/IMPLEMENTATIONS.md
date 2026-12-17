# Implementation Notes

## Java sequential
`java/sequential/WeatherSequential.java` streams the canonical CSV and accumulates the nine metrics on one thread. Timing uses `System.nanoTime()`.

## Java multithreaded
`java/multithreaded/WeatherParallel.java` reads rows, partitions them into contiguous chunks, submits `Callable` workers to a fixed `ExecutorService`, waits for each `Future`, and merges private result arrays. Timing uses `System.nanoTime()`.

## C sequential
`c/sequential/weather_sequential.c` reads the canonical CSV and updates a local `Stats` structure. Timing uses `clock_gettime(CLOCK_MONOTONIC)`.

## C/Pthreads
`c/pthreads/weather_pthreads.c` loads immutable row strings, creates POSIX worker threads, gives each worker a disjoint range and private `Stats`, joins all workers, and merges results. Timing uses the monotonic clock. Build with `gcc -pthread`.

## Validation backend
`backend/data_validator.py` recognizes supported column aliases, rejects invalid records, mean-imputes missing numeric cells, and writes the one canonical CSV. `backend/benchmark_runner.py` compiles all programs, executes them, verifies results, and computes speedup, efficiency, and an empirical Amdahl serial-fraction estimate.
