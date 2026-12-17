# System Architecture

```text
Browser (HTML/CSS/JS; Arabic/English; dark/light)
                | HTTP / JSON / CSV upload
                v
       Python FastAPI backend
       |              |                 |
       |          Validator          Benchmark runner
       |              |                 |
       |      validated_weather.csv    | compile + execute
       |                                v
       |        Java sequential / Java threads
       |        C sequential / C POSIX Pthreads
       |                                |
       +---- preview / results / charts / downloads
                                        v
                             results/latest_benchmark.json
```

The Python backend handles file upload, validation, normalization, process orchestration, and result persistence. Computation itself is performed by Java and C programs. The UI does not fabricate chart data; it plots the JSON returned by actual executions.
