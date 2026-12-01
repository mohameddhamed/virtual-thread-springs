#!/usr/bin/env python3
"""Analyze Stratum 8 persistence contention k6 streams and HikariCP pool telemetry.

Delegates k6 windowing and nearest-rank HTTP latency percentile calculation to
scripts/recalculate_metrics.py so all thesis tables share one metric contract.
"""
from __future__ import annotations

import statistics
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.recalculate_metrics import parse_k6_file

# Manifest timestamps for the 6 Stratum 8 runs:
RUNS = [
    # Pool 1
    {"pool": 1, "trial": 1, "timestamp": "20261110-160949"},
    {"pool": 1, "trial": 2, "timestamp": "20261110-161109"},
    {"pool": 1, "trial": 3, "timestamp": "20261110-161227"},
    # Pool 10
    {"pool": 10, "trial": 1, "timestamp": "20261110-161344"},
    {"pool": 10, "trial": 2, "timestamp": "20261110-161451"},
    {"pool": 10, "trial": 3, "timestamp": "20261110-161559"},
]


def analyze_k6_json(json_path: str | Path) -> dict:
    """Compute whole-run and hold-window metrics under the unified HTTP nearest-rank contract."""
    metrics = parse_k6_file(Path(json_path))
    return {
        "total_reqs": metrics["full_reqs"],
        "hold_reqs": metrics["steady_reqs"],
        "actual_span_s": metrics["actual_span_s"],
        "whole_tp": metrics["full_throughput"],
        "hold_tp": metrics["steady_throughput"],
        "whole_p50": metrics["full_p50"] or 0.0,
        "whole_p95": metrics["full_p95"] or 0.0,
        "whole_p99": metrics["full_p99"] or 0.0,
        "hold_p50": metrics["steady_p50"] or 0.0,
        "hold_p95": metrics["steady_p95"] or 0.0,
        "hold_p99": metrics["steady_p99"] or 0.0,
        "failures": metrics["failures"],
    }


def analyze_pool_telemetry(csv_path: str | Path) -> dict:
    """Summarize active/pending/timeout counters from Actuator pool telemetry CSV."""
    active_vals: list[float] = []
    pending_vals: list[float] = []
    timeouts: list[float] = []
    unknown_samples = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        _headers = f.readline().strip().split(",")
        for line in f:
            parts = line.strip().split(",")
            if len(parts) < 7:
                continue
            row_unknown = False
            try:
                if parts[1] != "unknown":
                    active_vals.append(float(parts[1]))
                else:
                    row_unknown = True
                if parts[4] != "unknown":
                    pending_vals.append(float(parts[4]))
                else:
                    row_unknown = True
                if parts[6] != "unknown":
                    timeouts.append(float(parts[6]))
                else:
                    row_unknown = True
            except ValueError:
                unknown_samples += 1
                continue
            if row_unknown:
                unknown_samples += 1

    return {
        "mean_active": statistics.mean(active_vals) if active_vals else None,
        "max_active": max(active_vals) if active_vals else None,
        "mean_pending": statistics.mean(pending_vals) if pending_vals else None,
        "peak_pending": max(pending_vals) if pending_vals else None,
        "total_timeouts": max(timeouts) if timeouts else None,
        "unknown_samples": unknown_samples,
    }


def main() -> None:
    results = []
    for run in RUNS:
        ts = run["timestamp"]
        k6_path = REPO_ROOT / f"results/run-50vus-{ts}.json"
        pool_path = REPO_ROOT / f"results/pool-telemetry-{ts}.csv"

        k6_res = analyze_k6_json(k6_path)
        pool_res = analyze_pool_telemetry(pool_path)
        results.append({**run, **k6_res, **pool_res})

    print("=" * 118)
    print("DUAL-WINDOW LATENCY COMPARISON (UNIFIED HTTP_REQ_DURATION NEAREST-RANK):")
    print("=" * 118)
    print(f"{'Condition':<15} | {'Trial':<6} | {'Whole p50':<11} | {'Hold p50':<11} | {'Abs Delta (%)':<13} | {'Whole p95':<11} | {'Hold p95':<11}")
    print("=" * 118)
    for r in results:
        cond = f"pool-{r['pool']}"
        abs_delta = (
            abs(r["whole_p50"] - r["hold_p50"]) / r["whole_p50"] * 100.0
            if r["whole_p50"]
            else 0.0
        )
        print(f"{cond:<15} | {r['trial']:<6} | {r['whole_p50']:<11.2f} | {r['hold_p50']:<11.2f} | {abs_delta:<13.2f} | {r['whole_p95']:<11.2f} | {r['hold_p95']:<11.2f}")
    print("=" * 118)
    print()
    print("=" * 118)
    print("THROUGHPUT AND HIKARICP POOL TELEMETRY SUMMARY:")
    print("=" * 118)
    print(f"{'Condition':<15} | {'Trial':<6} | {'Whole TP':<9} | {'Hold TP':<9} | {'Hold p50':<9} | {'Hold p95':<9} | {'Act/Max':<8} | {'Peak Pend':<9} | {'Timeouts':<8}")
    print("=" * 118)
    for r in results:
        cond = f"pool-{r['pool']}"
        act_str = (
            f"{r['mean_active']:.1f}/{r['max_active']:.0f}"
            if r["mean_active"] is not None and r["max_active"] is not None
            else "N/A"
        )
        pend_str = f"{r['peak_pending']:.0f}" if r["peak_pending"] is not None else "N/A"
        to_str = f"{r['total_timeouts']:.0f}" if r["total_timeouts"] is not None else "N/A"
        print(f"{cond:<15} | {r['trial']:<6} | {r['whole_tp']:<9.2f} | {r['hold_tp']:<9.2f} | {r['hold_p50']:<9.2f} | {r['hold_p95']:<9.2f} | {act_str:<8} | {pend_str:<9} | {to_str:<8}")
    print("=" * 118)


if __name__ == "__main__":
    main()
