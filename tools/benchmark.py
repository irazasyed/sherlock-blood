#!/usr/bin/env python3
"""Deterministic local benchmark: Blood port vs upstream Python Sherlock.

Measures two things on the same machine and local manifest:
  1. Cold-start latency (`--version`).
  2. End-to-end scan of N synthetic sites served by a local HTTP/1.1 server
     with an optional artificial per-request delay.

Both CLIs skip the remote update check (Blood via SHERLOCK_DISABLE_UPDATE_CHECK=1,
upstream via tools/upstream_bench.py) and use a local manifest with
--ignore-exclusions, so only process startup, manifest loading, probing,
classification and terminal output are timed.

Example:
    uv venv --python 3.14 .venv-bench
    uv pip install --python .venv-bench/bin/python requests requests-futures colorama pandas openpyxl
    SHERLOCK_UPSTREAM=../sherlock .venv-bench/bin/python tools/benchmark.py \
        --upstream-python .venv-bench/bin/python --sites 100 --delay-ms 5
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class BenchHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 10

    def log_message(self, *args) -> None:  # silence request logging
        pass

    def _respond(self) -> None:
        time.sleep(self.server.delay_s)  # type: ignore[attr-defined]
        self.server.hits += 1  # type: ignore[attr-defined]
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    do_HEAD = _respond
    do_GET = _respond


class BenchServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 256


def start_server(delay_ms: float) -> tuple[BenchServer, int]:
    server = BenchServer(("127.0.0.1", 0), BenchHandler)
    server.delay_s = delay_ms / 1000.0  # type: ignore[attr-defined]
    server.hits = 0  # type: ignore[attr-defined]
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
    return server, server.server_address[1]


def make_manifest(path: Path, port: int, count: int) -> None:
    data = {
        f"Bench {i:03d}": {
            "url": f"http://127.0.0.1:{port}/site/{i}/{{}}",
            "urlMain": f"http://127.0.0.1:{port}/",
            "username_claimed": "benchuser",
            "errorType": "status_code",
        }
        for i in range(1, count + 1)
    }
    path.write_text(json.dumps(data), encoding="utf-8")


def run_once(cmd: list[str], env: dict[str, str]) -> float:
    start = time.perf_counter()
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
    elapsed = time.perf_counter() - start
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stdout}\n{proc.stderr}")
    return elapsed


def summarize(samples: list[float]) -> dict[str, float]:
    return {
        "median_ms": round(statistics.median(samples) * 1000.0, 2),
        "mean_ms": round(statistics.mean(samples) * 1000.0, 2),
        "min_ms": round(min(samples) * 1000.0, 2),
        "max_ms": round(max(samples) * 1000.0, 2),
        "runs": len(samples),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--blood", default=str(ROOT / "sherlock"), help="Blood binary path")
    parser.add_argument("--upstream-python", default=sys.executable, help="Python interpreter with upstream deps")
    parser.add_argument("--upstream", default=os.environ.get("SHERLOCK_UPSTREAM", ""), help="upstream repo path")
    parser.add_argument("--sites", type=int, default=100)
    parser.add_argument("--delay-ms", type=float, default=5.0)
    parser.add_argument("--runs", type=int, default=7)
    parser.add_argument("--warmup", type=int, default=2)
    parser.add_argument("--json", action="store_true", help="print JSON results")
    args = parser.parse_args()

    if not args.upstream:
        parser.error("--upstream or SHERLOCK_UPSTREAM is required")
    if not Path(args.blood).is_file():
        parser.error(f"Blood binary not found: {args.blood}")

    env = os.environ.copy()
    env["SHERLOCK_DISABLE_UPDATE_CHECK"] = "1"
    env["SHERLOCK_UPSTREAM"] = str(Path(args.upstream).resolve())
    wrapper = str(ROOT / "tools" / "upstream_bench.py")
    upstream_base = [args.upstream_python, wrapper]
    blood_base = [args.blood]

    with tempfile.TemporaryDirectory(prefix="sherlock-bench-") as tmp:
        manifest = Path(tmp) / "manifest.json"
        server, port = start_server(args.delay_ms)
        try:
            make_manifest(manifest, port, args.sites)
            scan_args = [
                "--json", str(manifest),
                "--ignore-exclusions",
                "--no-color",
                "--timeout", "10",
                "benchuser",
            ]
            blood_scan = blood_base + scan_args
            upstream_scan = upstream_base + scan_args

            # Sanity check output and request count.
            server.hits = 0
            run_once(blood_scan, env)
            if server.hits != args.sites:
                raise RuntimeError(f"Blood made {server.hits} requests, expected {args.sites}")
            server.hits = 0
            run_once(upstream_scan, env)
            if server.hits != args.sites:
                raise RuntimeError(f"Upstream made {server.hits} requests, expected {args.sites}")

            results: dict[str, object] = {
                "environment": {
                    "platform": sys.platform,
                    "python": sys.version.split()[0],
                    "sites": args.sites,
                    "delay_ms": args.delay_ms,
                    "runs": args.runs,
                },
                "version": {},
                "scan": {},
            }

            for label, cmd in (
                ("blood", blood_base + ["--version"]),
                ("upstream", upstream_base + ["--version"]),
            ):
                for _ in range(args.warmup):
                    run_once(cmd, env)
                samples = [run_once(cmd, env) for _ in range(args.runs)]
                results["version"][label] = summarize(samples)  # type: ignore[index]

            for label, cmd in (("blood", blood_scan), ("upstream", upstream_scan)):
                for _ in range(args.warmup):
                    run_once(cmd, env)
                samples = [run_once(cmd, env) for _ in range(args.runs)]
                results["scan"][label] = summarize(samples)  # type: ignore[index]

            v_b = results["version"]["blood"]["median_ms"]  # type: ignore[index]
            v_u = results["version"]["upstream"]["median_ms"]  # type: ignore[index]
            s_b = results["scan"]["blood"]["median_ms"]  # type: ignore[index]
            s_u = results["scan"]["upstream"]["median_ms"]  # type: ignore[index]
            results["summary"] = {
                "version_speedup": round(v_u / v_b, 2),
                "scan_speedup_total": round(s_u / s_b, 2),
            }

            if args.json:
                print(json.dumps(results, indent=2))
            else:
                print(f"Benchmark: {args.sites} local sites, {args.delay_ms:g} ms server delay, median of {args.runs} runs")
                print(f"Cold start (--version): Blood {v_b:.2f} ms | Python {v_u:.2f} ms | {v_u / v_b:.1f}x faster")
                print(f"Full scan + print:      Blood {s_b:.2f} ms | Python {s_u:.2f} ms | {s_u / s_b:.1f}x faster")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
