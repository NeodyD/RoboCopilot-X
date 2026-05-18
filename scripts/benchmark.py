"""Reproduce the benchmarks reported in README.md.

Each scenario sends a single prompt to the local backend and measures
wall-clock latency end-to-end. Run a local backend first:

    docker compose up backend

Usage:
    python scripts/benchmark.py --runs 3
"""
from __future__ import annotations

import argparse
import statistics
import sys
import time
from typing import Any

import httpx

SCENARIOS: list[tuple[str, str, str]] = [
    ("ros2_node",   "Subscriber for sensor_msgs/LaserScan on /scan that logs the closest range.", "LaserScan subscriber pkg"),
    ("moveit2",     "Pick-and-place for panda_arm at (0.4,0,0.20) → (0.4,-0.2,0.20).",           "MoveIt2 pick-and-place"),
    ("nav2_bt",     "Patrol BT visiting 4 rooms with recovery.",                                  "Nav2 patrol BT"),
    ("urdf",        "URDF of a 2-link planar arm, both revolute around Z.",                      "2-link URDF"),
]


def run(client: httpx.Client, endpoint: str, prompt: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    r = client.post(f"/api/v1/generate/{endpoint}", json={"prompt": prompt}, timeout=120)
    r.raise_for_status()
    elapsed = (time.perf_counter() - t0) * 1000
    body = r.json()
    return {"elapsed_ms": elapsed, "artifacts": len(body.get("artifacts", []))}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://localhost:8000")
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()

    print(f"{'Scenario':<32} {'mean ms':>10} {'p50 ms':>10} {'p95 ms':>10} {'#files':>8}")
    print("-" * 74)
    with httpx.Client(base_url=args.base) as client:
        for endpoint, prompt, label in SCENARIOS:
            samples = [run(client, endpoint, prompt) for _ in range(args.runs)]
            ms = [s["elapsed_ms"] for s in samples]
            print(
                f"{label:<32} {statistics.mean(ms):>10.1f} "
                f"{statistics.median(ms):>10.1f} "
                f"{(max(ms) if len(ms) < 20 else statistics.quantiles(ms, n=20)[-1]):>10.1f} "
                f"{samples[0]['artifacts']:>8d}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())