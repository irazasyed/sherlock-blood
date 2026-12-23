# Benchmarks

This page records the reproducible local benchmark comparing Sherlock Blood with
upstream Python Sherlock. Summary numbers are highlighted in the main
[README](../README.md#benchmarks).

## Environment

| Component | Value |
| --- | --- |
| Machine | Apple M1 (arm64) |
| OS | macOS 27.2.1 (build 26B131) |
| Blood compiler | `0.0.20` (`#9858feae`) |
| Upstream Python | `3.14.10` in a fresh `uv` venv |
| Upstream Sherlock | commit `d8fff1a` (`0.16.2`) |

## What is measured

Both CLIs execute the same work against a local HTTP/1.1 server:

1. **Cold start** — `--version` end-to-end process wall time.
2. **Full scan** — start process, load a synthetic local `--json` manifest of N
   `status_code` sites, send one `HEAD` probe per site, classify responses, and print
   found results.

Both tools use:
- local manifest via `--json`
- `--ignore-exclusions`
- `--no-color`
- `--timeout 10`
- the same username (`benchuser`)

To isolate Sherlock work from internet variance, the remote update check is disabled
for both sides:
- **Blood:** `SHERLOCK_DISABLE_UPDATE_CHECK=1`
- **Upstream:** `tools/upstream_bench.py` replaces only the GitHub release lookup
  response and forwards all other `requests.get` calls unchanged.

Times are wall-clock medians from multiple process runs. Each server response can
include an artificial delay (`--delay-ms`) to exercise concurrency. The server is a
local `ThreadingHTTPServer` with HTTP/1.1 keep-alive and daemon threads.

## Results

Raw JSON: [`benchmarks/100-sites-0ms.json`](../benchmarks/100-sites-0ms.json),
[`benchmarks/100-sites-5ms.json`](../benchmarks/100-sites-5ms.json),
[`benchmarks/500-sites-5ms.json`](../benchmarks/500-sites-5ms.json).

### 100 sites, 0 ms server delay — median of 9 runs

| Metric | Blood | Upstream Python | Speedup |
| --- | ---: | ---: | ---: |
| Cold start (`--version`) | 5.36 ms | 714.70 ms | 133.34x |
| Full scan + print | 21.96 ms | 775.07 ms | 35.29x |

### 100 sites, 5 ms server delay — median of 9 runs

| Metric | Blood | Upstream Python | Speedup |
| --- | ---: | ---: | ---: |
| Cold start (`--version`) | 4.98 ms | 752.06 ms | 151.02x |
| Full scan + print | 31.87 ms | 804.47 ms | 25.24x |

### 500 sites, 5 ms server delay — median of 7 runs

| Metric | Blood | Upstream Python | Speedup |
| --- | ---: | ---: | ---: |
| Cold start (`--version`) | 5.31 ms | 685.47 ms | 129.09x |
| Full scan + print | 97.03 ms | 937.91 ms | 9.67x |

The range in the README cold-start row (`5.0–5.4 ms` vs `685–752 ms`, `129–151x`)
comes from medians across these three runs.

## Why Blood is faster here

- **No interpreter/runtime boot.** Upstream Sherlock imports `pandas`, `openpyxl`,
  `requests`, `requests_futures`, `colorama`, and other modules before doing work,
  costing roughly 0.7 s per process. The native Blood binary starts in ~5 ms.
- **Native JSON parsing.** Both benchmark sides load the same JSON manifest; Blood
  parses it with `std.json` while upstream's import cost still dominates smaller scans.
- **Pooled reactor worker probing.** Blood runs up to 20 scoped worker tasks over the
  pooled `http.Client.Reactor` and streams each completion over a channel; upstream
  uses a thread pool capped at 20 workers. Both benchmarks print claimed results.

## Caveats

- Localhost benchmarks measure process/startup, manifest parsing, scheduling, HTTP
  probing against a local server, classification, and terminal output. Real-world
  scans are dominated by DNS, TLS, remote server latency, rate limits, and WAF
  responses, where both implementations converge.
- Latency figures use one local host rather than hundreds of distinct domains.
- The upstream Python environment includes common upstream dependencies; numbers vary
  with Python version, package versions, CPU, and filesystem cache state.

## Reproduce

```sh
# From the Blood port root, with an upstream Sherlock checkout beside it.
uv venv --python 3.14 .venv-bench
uv pip install --python .venv-bench/bin/python \
  requests requests-futures colorama pandas openpyxl

blood build sherlock.main -o sherlock

SHERLOCK_UPSTREAM=../sherlock \
  .venv-bench/bin/python tools/benchmark.py \
  --upstream-python .venv-bench/bin/python \
  --sites 100 --delay-ms 5 --runs 9

# Save raw JSON:
SHERLOCK_UPSTREAM=../sherlock \
  .venv-bench/bin/python tools/benchmark.py \
  --upstream-python .venv-bench/bin/python \
  --sites 100 --delay-ms 5 --runs 9 --json \
  > benchmarks/100-sites-5ms.json
```

`tools/benchmark.py --help` lists options (`--sites`, `--delay-ms`, `--runs`,
`--warmup`, `--json`, `--blood`, `--upstream-python`, `--upstream`).
