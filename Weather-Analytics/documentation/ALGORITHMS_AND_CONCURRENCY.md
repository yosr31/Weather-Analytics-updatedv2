# Algorithms, Work Distribution & Synchronization

## Processing algorithm
For every valid record: parse the four numeric fields; convert each to integer thousandths; increment record count; add values to sums; update temperature minimum/maximum; increment hot count if temperature >= 30 °C; increment rainy count if precipitation > 0.5 mm.

## Sequential versions
A single thread reads and processes every record in file order. This is the baseline for the corresponding language.

## Parallel workload distribution
For N rows and T workers, chunk size is ceil(N/T). Worker i processes the half-open range [i*chunk, min((i+1)*chunk,N)). The final worker may receive fewer rows. Empty ranges are valid.

## Shared data and synchronization
Input rows are immutable after loading. Each worker writes only to its own private `Stats` accumulator. Java retrieves task results using `Future.get`; C waits with `pthread_join`. The main thread merges private accumulators after completion. This avoids data races and per-record mutex overhead. Thread creation/join and result merging remain part of the timed parallel operation.

## Correctness
The sequential Java output is compared to sequential C. Every parallel output is then compared field-by-field to the sequential reference. Integer thousandths and 64-bit integer sums make aggregate comparisons exact for supported dataset sizes.
