# Weather Analytics: Sequential vs Multithreaded, Java and C

## Methodology

Each program parses the same CSV and computes count, sums, minimum, maximum, hot and rainy counts using integers scaled by 1000. Rows are split into contiguous ranges, one per thread. Each thread writes only its private accumulator; the main thread merges them after joining, so no locks are needed. Times are medians of 5 runs, measured inside each program (JVM startup excluded, file reading included). The parallel versions load all rows into memory first, while the sequential versions stream them, so their memory behaviour differs.

## Test environment

Linux-6.18.44-fc-v2771-x86_64-with-glibc2.39; logical CPUs: 1; openjdk 21.0.13.1 2026-11-17; gcc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0 (-O2).

Limitation: only one logical CPU was available, so threads could not run in parallel. These timings show threading overhead, not multicore scaling. Rerun this script on a multicore computer before submitting.

## Results: 20,000 rows

|Language|Threads|Time (ms)|Speedup|Efficiency|Amdahl limit|
|---|---|---|---|---|---|
|Java|seq|145.73|1.00|-|-|
|C|seq|7.41|1.00|-|-|
|Java|2|139.49|1.04|52%|1.44|
|C|2|8.88|0.83|42%|1.75|
|Java|4|146.49|0.99|25%|1.86|
|C|4|8.78|0.84|21%|2.79|
|Java|8|163.14|0.89|11%|2.17|
|C|8|8.89|0.83|10%|3.98|

![20,000 rows](graph_validated_weather.png)

Measured serial (file reading) fraction f: Java 0.38, C 0.14. Limit S(n) = 1 / (f + (1 - f) / n). It assumes n available cores and ignores thread overhead; merging is counted as parallel, which is slightly optimistic.

Correctness: PASS (all Java and C outputs identical). Best measured speedup: 1.04 (Java, 2 threads).

## Results: 500,000 rows (sample repeated 25 times)

|Language|Threads|Time (ms)|Speedup|Efficiency|Amdahl limit|
|---|---|---|---|---|---|
|Java|seq|476.78|1.00|-|-|
|C|seq|174.55|1.00|-|-|
|Java|2|619.54|0.77|38%|1.35|
|C|2|203.27|0.86|43%|1.72|
|Java|4|651.64|0.73|18%|1.63|
|C|4|211.39|0.83|21%|2.68|
|Java|8|666.01|0.72|9%|1.82|
|C|8|210.53|0.83|10%|3.73|

![500,000 rows (sample repeated 25 times)](graph_large.png)

Measured serial (file reading) fraction f: Java 0.49, C 0.16. Limit S(n) = 1 / (f + (1 - f) / n). It assumes n available cores and ignores thread overhead; merging is counted as parallel, which is slightly optimistic.

Correctness: PASS (all Java and C outputs identical). Best measured speedup: 0.86 (C, 2 threads).

## Conclusions

All implementations agree. Reading the file is serial and limits the achievable speedup, so parallel reading or parsing in chunks is the next improvement. Judge scaling only from runs on a machine with at least as many cores as threads.
