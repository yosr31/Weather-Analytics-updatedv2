# Performance Measurement Report (Complete After Running on Your Machine)

## Test environment
- CPU model / physical and logical cores:
- Operating system and version:
- Java version:
- GCC version and optimization flags:
- Dataset filename and valid row count:
- Thread counts and repetitions:

## Measurements
Use `results/latest_benchmark.json`. The dashboard reports arithmetic mean parallel runtime over the selected repetitions. Sequential baselines are measured once per benchmark invocation.

| Language | Mode | Threads | Runtime (ms) | Speedup | Efficiency |
|---|---|---:|---:|---:|---:|
| Java | Sequential | 1 | measured | 1.000 | — |
| Java | Parallel | configured | measured | measured | measured |
| C | Sequential | 1 | measured | 1.000 | — |
| C | Pthreads | configured | measured | measured | measured |

## Formulas
Speedup: S = T_sequential / T_parallel.

Parallel efficiency: E = S / N × 100%.

Amdahl's Law: S(N) = 1 / (f + (1-f)/N), where f is the serial fraction. Rearranged estimate: f = (1/S - 1/N) / (1 - 1/N).

## Correctness and discussion
Record whether all nine aggregate values matched exactly. Explain overhead, scaling trends, language/runtime differences, and any anomalous measurements. Do not claim a speedup if measured parallel runtime is slower.

## Conclusion
Complete this section only after collecting real results. The repository deliberately contains no invented benchmark timings.
