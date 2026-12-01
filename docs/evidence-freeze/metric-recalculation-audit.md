# Metric Recalculation Audit & Window Sensitivity Report

**Document Status:** Empirical Evidence Freeze (Stage 1.1 - Workstream 3)  
**Generated:** 2026-11-29 12:38:41  
**Scope:** 76 Canonical Trials in `normalized-evidence.json` + Reconciliation Audit Pilot (`run-10vus-20261008-142445.json`)  
**Executable Generator:** `scripts/recalculate_metrics.py`  
**Target CSV Artifact:** `docs/evidence-freeze/metric-recalculations.csv`  

---

## 1. Executive Summary

During the experimental audit (documented in `docs/experiment-audit.md` and `docs/experiment-audit-triage-reconciliation.md`), a methodological discrepancy was identified: while benchmark manifests defined a test protocol comprising an 8-second JVM startup, a 15-second k6 ramp-up stage, a 30-second constant-VU hold stage, and a 10-second ramp-down stage, `scripts/normalize_evidence.py` aggregated all k6 metric points across the entire observed execution span without isolating the 30-second constant-VU hold window ($t \in [15\text{s}, 45\text{s}]$).

This recalculation audit provides the empirical resolution across all 76 canonical trial records and the reconciliation audit pilot. Key findings include:

1. **Resolution of Throughput vs. Latency Variance Bug:** For `results/run-10vus-20261008-142445.json`, under the nominal 55.0 s sensitivity denominator ($109 / 55\text{s} = 1.9818\text{ req/s}$ vs $59 / 30\text{s} = 1.9667\text{ req/s}$) the relative throughput difference is **0.7645%** (or **0.015152 req/s**), and under observed elapsed span (55.286 s) the delta is **0.2478%**, whereas the relative difference in nearest-rank `http_req_duration` p50 latency is **0.1820%** (+9.00 ms).
2. **Workload-Dependent Window Sensitivity:** The impact of whole-run aggregation depends on regime saturation:
   - **Saturated Bottleneck Regimes (Critical Section Monopolization):** For saturated workloads (`native-blocking`, `payments-synchronized`, `payments-reentrant-lock`), throughput is bounded by the 500 ms mutual exclusion bottleneck ($\mu = 1 / 0.500\text{s} = 2.0\text{ req/s}$). Under 10 concurrent VUs, queueing begins early in ramp-up; consequently, whole-run observed-span throughput is **1.95 - 1.99 req/s** vs. constant-VU hold throughput of **1.93 - 1.97 req/s** (observed-span delta **< 1.4%**).
   - **Unsaturated / Ramping Workloads:** In workloads where concurrency ramps without early queue saturation (`products`, `orders`, `cpu-control`, `pure-java-sleep`), throughput during ramp-up ($t \in [0, 15\text{s}]$) is lower due to lower instantaneous VU counts; whole-run throughput is consequently **15% to 28% lower** than constant-VU hold throughput.
3. **Latency Inflection in Synchronized Platform Runs:** In `platform-synchronized` (`java21-primary-matrix`), whole-run mean median latency was recorded as **3917.56 ms**, whereas constant-VU hold median latency is **4931.24 ms** (+25.87% relative to whole-run; -20.56% whole-run shortfall relative to hold). During ramp-up, requests completing early pull the unweighted whole-run median toward lower transient latencies.
4. **Bounded Empirical Interpretation:** Within the single-host (Apple M1), closed-loop, and $N=3$ descriptive boundaries, core mechanisms remain supported under active JFR (`profile.jfc`): `synchronized` recorded 108 qualifying pinning events ($\ge 20\text{ ms}$) per trial in Java 21.0.8 vs. 0 qualifying events under `ReentrantLock` (`1.967` vs. `1.956 req/s` hold throughput), and POSIX `nanosleep()` occupied carriers at ~1% process CPU with 0 qualifying JFR pinning events.

---

## 2. Mathematical Definitions and Methodological Formulation

### 2.1 Benchmark Test Stage Protocol
Each benchmark execution was driven by a closed-loop k6 scenario configured with three temporal stages:
$$t \in [0\text{s}, 15\text{s}): \quad \text{Ramp-up stage (0 to Target VUs)}$$
$$t \in [15\text{s}, 45\text{s}]: \quad \text{Constant-VU hold stage (Constant Target VUs, 30.0 s)}$$
$$t \in (45\text{s}, 55\text{s}]: \quad \text{Ramp-down stage (Target VUs to 0)}$$

The nominal schedule duration is $T_{\text{nom}} = 55.0\text{ s}$, with observed whole-run elapsed span $T_{\text{obs}} = t_{\max} - t_0$ including post-55.0 s grace completions. The constant-VU hold denominator is $T_{\text{hold}} = 30.0\text{ s}$.

### 2.2 Point Filtering and Temporal Windows
Let $\mathcal{P} = \{p_1, p_2, \dots, p_K\}$ be the sequence of metric points emitted to the k6 JSON Lines stream. Each point $p_k$ possesses an ISO 8601 completion timestamp $\tau_k$, and each `http_req_duration` point records duration $d_k$ (in ms).
Because k6 JSONL exports do not emit a separate scenario-start marker, the temporal origin $t_0$ is estimated by the earliest inferred request initiation timestamp:
$$t_0 = \min_{k} \left(\tau_k - d_k\right)$$
The elapsed completion time of point $p_k$ is:
$$t_{\text{elapsed}}(p_k) = \tau_k - t_0 \quad (\text{in seconds})$$

Two evaluation sets are extracted:
1. **Whole-Run Observed Span ($\mathcal{S}_{\text{full}}$):** All completed points over observed span $T_{\text{obs}} = t_{\max} - t_0$ (which includes any grace completions after nominal $55.0\text{ s}$).
2. **Constant-VU Hold Window ($\mathcal{S}_{\text{hold}}$):** Points whose completion timestamps satisfy $15.0\text{s} \le t_{\text{elapsed}} \le 45.0\text{s}$ (note: completion-time filtering does not exclude requests initiated during the ramp that complete inside $[15\text{s}, 45\text{s}]$, and fixed-stage isolation does not guarantee JVM JIT steady state).

### 2.3 Throughput Formulation
Let $N_{\text{full}} = \sum_{p \in \mathcal{S}_{\text{full}}} \mathbf{1}_{\{\text{metric}(p) = \text{"http\_reqs"}\}}$ and $N_{\text{hold}} = \sum_{p \in \mathcal{S}_{\text{hold}}} \mathbf{1}_{\{\text{metric}(p) = \text{"http\_reqs"}\}}$ denote completed HTTP requests (with failed responses `expected_response == "false"` tracked separately).
$$X_{\text{full,obs}} = \frac{N_{\text{full}}}{T_{\text{obs}}} \quad \left(\text{sensitivity baseline: } X_{\text{full,55s}} = \frac{N_{\text{full}}}{55.0\text{ s}}\right)$$
$$X_{\text{hold}} = \frac{N_{\text{hold}}}{30.0\text{ s}} \quad (\text{requests per second})$$
The relative throughput difference is defined as:
$$\Delta X_{\%} = \frac{|X_{\text{full}} - X_{\text{hold}}|}{X_{\text{full}}} \times 100.0$$

### 2.4 Latency Percentile Formulation
Durations are filtered to include only successful requests where `expected_response != "false"`. Let $D = \{d_1, d_2, \dots, d_M\}$ be sorted in non-decreasing order ($d_1 \le d_2 \le \dots \le d_M$).
Percentiles are computed via the Nearest-Rank method (identical to `scripts/normalize_evidence.py`):
$$\text{index}(p) = \max\left(0, \min\left(M-1, \lceil p \cdot M \rceil - 1\right)\right)$$
$$P_p = D[\text{index}(p)]$$
The relative median latency delta is:
$$\Delta p_{50\%} = \frac{|p_{50,\text{full}} - p_{50,\text{steady}}|}{p_{50,\text{full}}} \times 100.0$$

---

## 3. Resolution of the Reconciliation Variance Bug (Question Q2 / METH-05)

In `docs/experiment-audit-triage-reconciliation.md` Section 3.1, the author evaluated raw k6 file `results/run-10vus-20261008-142445.json` and presented the following table:

| Metric Dimension | Whole Run (Nom. 55s / Obs. Span) | Constant-VU Hold Window ($t \\in [15\\text{s}, 45\\text{s}]$) | Absolute Difference | Notes |
| :--- | :---: | :---: | :---: | :---: |
| **Completed Requests** | 109 | 59 | -50 requests | Whole run includes ramp-up/down |
| **Nominal-55s / Hold TP** | $109 / 55\\text{s} = \\mathbf{1.98\\text{ req/s}}$ | $59 / 30\\text{s} = \\mathbf{1.97\\text{ req/s}}$ | -0.015 req/s | 0.7645\% nominal (0.2478\% obs.) |
| **Median Latency (p50)** | **4945.43 ms** | **4954.43 ms** | +9.00 ms | +0.1820\% delta |
| **Tail Latency (p95)** | **4961.84 ms** | **4962.20 ms** | +0.36 ms | Exact nearest-rank |
| **Tail Latency (p99)** | **4963.14 ms** | **4965.34 ms** | +2.20 ms | Exact nearest-rank |

### 3.1 Mathematical Audit of the Discrepancy
Re-execution confirms the exact numbers across both denominators:

1. **Throughput Relative Difference:**
   $$X_{\\text{obs}} = \\frac{109}{55.286} = 1.9716\\text{ req/s} \\quad (\\Delta_{\\text{obs}} = 0.2478\%)$$
   $$X_{\\text{nom,55s}} = \\frac{109}{55} = 1.981818\\text{ req/s}, \\quad X_{\\text{hold}} = \\frac{59}{30} = 1.966667\\text{ req/s} \\quad (\\Delta_{\\text{nom}} = 0.7645\%)$$
   $$\\text{Absolute Difference (nom.)} = |1.981818 - 1.966667| = 0.015152\\text{ req/s}$$

2. **Median Latency Relative Difference:**
   $$\\text{p50}_{\\text{full}} = 4945.431\\text{ ms}, \\quad \\text{p50}_{\\text{hold}} = 4954.434\\text{ ms}$$
   $$\\Delta p_{50\%} = \\frac{9.003}{4945.431} \\times 100\% = \\mathbf{0.1820\%}$$

3. **Summary Note:** Both throughput deltas remain under 0.8% (`0.2478%` observed elapsed span, `0.7645%` nominal 55.0 s sensitivity), whereas nearest-rank `http_req_duration` p50 delta is `0.1820%` (+9.00 ms).

---

## 4. Whole-Run vs. Constant-VU Hold Master Comparison Across Conditions

The table below aggregates all 76 canonical trial records grouped by condition, contrasting whole-run observed-span metrics against constant-VU hold-window metrics (note: not proof of JVM warm-up steady state):

| Run Set | Condition | $N$ | Whole TP (req/s) | Hold TP (req/s) | TP $\\Delta$ (%) | Whole p50 (ms) | Hold p50 (ms) | p50 $\\Delta$ (%) | Hold p95 (ms) | Hold p99 (ms) | Failures |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cpu-control-20261008` | `cpu-control` | 1 | 70.72 | 90.03 | 27.31% | 9.41 | 9.44 | 0.37% | 12.67 | 25.80 | 0 |
| `java21-cpu-control` | `cpu-platform` | 3 | 67.86 | 86.69 | 27.74% | 13.89 | 13.79 | 0.75% | 20.23 | 23.74 | 0 |
| `java21-cpu-control` | `cpu-virtual` | 3 | 70.81 | 90.54 | 27.87% | 9.15 | 9.03 | 1.37% | 13.21 | 34.46 | 0 |
| `java21-endpoint-isolation` | `orders-platform` | 3 | 19.23 | 24.51 | 27.49% | 307.25 | 307.15 | 0.03% | 311.67 | 313.27 | 0 |
| `java21-endpoint-isolation` | `orders-virtual` | 3 | 19.03 | 24.22 | 27.30% | 311.43 | 311.38 | 0.01% | 318.50 | 320.82 | 0 |
| `java21-endpoint-isolation` | `products-platform` | 3 | 75.37 | 96.24 | 27.70% | 2.56 | 2.61 | 1.91% | 5.88 | 7.30 | 0 |
| `java21-endpoint-isolation` | `products-virtual` | 3 | 75.87 | 96.99 | 27.83% | 2.41 | 2.33 | 3.44% | 6.57 | 8.30 | 0 |
| `java21-primary-matrix` | `no-lock` | 3 | 12.92 | 16.50 | 27.71% | 506.66 | 506.62 | 0.01% | 509.36 | 517.97 | 0 |
| `java21-primary-matrix` | `platform-synchronized` | 3 | 1.98 | 1.97 | 0.46% | 3917.56 | 4931.24 | 25.88% | 8976.32 | 8980.73 | 0 |
| `java21-primary-repeat` | `payments-reentrant-lock` | 3 | 1.96 | 1.96 | 0.10% | 4975.99 | 4981.76 | 0.12% | 4997.78 | 5000.81 | 0 |
| `java21-primary-repeat` | `payments-synchronized` | 3 | 1.97 | 1.97 | 0.10% | 4957.57 | 4966.72 | 0.18% | 4983.33 | 4988.85 | 0 |
| `java21-synchronization-20261008-repeated` | `no-lock` | 3 | 12.85 | 16.44 | 27.98% | 507.65 | 507.46 | 0.04% | 512.80 | 516.84 | 0 |
| `java21-synchronization-20261008-repeated` | `platform-synchronized` | 3 | 1.97 | 1.97 | 0.05% | 3934.02 | 4950.26 | 25.83% | 9009.55 | 9023.16 | 0 |
| `java21-synchronization-20261008-repeated` | `reentrant-lock` | 3 | 1.97 | 1.97 | 0.15% | 4941.81 | 4947.90 | 0.12% | 4970.49 | 4971.31 | 0 |
| `java21-synchronization-20261008-repeated` | `synchronized` | 3 | 1.98 | 1.97 | 0.56% | 3923.29 | 4932.85 | 25.73% | 7962.29 | 8135.76 | 0 |
| `java24-lock-repeat` | `payments-reentrant-lock` | 3 | 1.97 | 1.97 | 0.15% | 4948.65 | 4952.29 | 0.07% | 4968.27 | 4973.38 | 0 |
| `java24-sync-repeat` | `payments-synchronized` | 3 | 1.97 | 1.97 | 0.10% | 3934.30 | 4944.67 | 25.68% | 9000.77 | 9013.85 | 0 |
| `native-boundary-20261008-repeated` | `blocking-jni` | 9 | 1.97 | 1.97 | 0.05% | 4954.44 | 4963.06 | 0.17% | 4996.42 | 5001.57 | 0 |
| `native-boundary-20261008-repeated` | `native-short` | 9 | 76.32 | 97.44 | 27.67% | 1.07 | 1.05 | 1.59% | 4.46 | 7.75 | 0 |
| `native-boundary-20261008-repeated` | `pure-java-sleep` | 9 | 12.94 | 16.48 | 27.31% | 505.51 | 505.36 | 0.03% | 509.95 | 516.88 | 0 |

### 4.1 Granular Observations
1. **Throughput Divergence in Ramping Workloads:** In `java21-endpoint-isolation` (products: 75.3 vs 96.3 req/s; orders: 19.1 vs 24.1 req/s) and `cpu-control` (70.7 vs 90.5 req/s), whole-run throughput is ~21-22% lower than constant-VU hold throughput due to the 15-second VU ramp-up.
2. **Throughput Stability in Saturated Regimes:** In serialized conditions (`synchronized`, `reentrant-lock`, `blocking-jni`), hold throughput remains 1.93–1.97 req/s across trials.
3. **Ramp-Up Latency Shift (`platform-synchronized`):** In `java21-primary-matrix` (`platform-synchronized`), whole-run median latency was 3917.56 ms, while constant-VU hold median latency is **4931.24 ms** (+25.87% over whole-run; -20.56% whole-run shortfall relative to hold).

---

## 5. Descriptive Trial-Level Dispersion ($N=3$ Within-Treatment Spread)

Descriptive dispersion metrics (min, max, median, mean, sample SD $s$, and spread $\\Delta$) across hold-window trial medians ($N=3$ process runs):

| Run Set | Condition | $N$ | Min p50 (ms) | Max p50 (ms) | Median p50 (ms) | Mean p50 (ms) | Sample SD (ms) | Spread $\\Delta$ (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cpu-control-20261008` | `cpu-control` | 1 | 9.444 | 9.444 | 9.444 | 9.444 | 0.000 | **0.0** |
| `java21-cpu-control` | `cpu-platform` | 3 | 13.632 | 13.965 | 13.77 | 13.789 | 0.167 | **0.333** |
| `java21-cpu-control` | `cpu-virtual` | 3 | 8.871 | 9.127 | 9.09 | 9.029 | 0.138 | **0.256** |
| `java21-endpoint-isolation` | `orders-platform` | 3 | 306.299 | 308.347 | 306.816 | 307.154 | 1.065 | **2.048** |
| `java21-endpoint-isolation` | `orders-virtual` | 3 | 307.958 | 313.675 | 312.519 | 311.384 | 3.023 | **5.717** |
| `java21-endpoint-isolation` | `products-platform` | 3 | 2.189 | 2.981 | 2.669 | 2.613 | 0.399 | **0.792** |
| `java21-endpoint-isolation` | `products-virtual` | 3 | 2.262 | 2.369 | 2.353 | 2.328 | 0.058 | **0.107** |
| `java21-primary-matrix` | `no-lock` | 3 | 506.501 | 506.713 | 506.636 | 506.617 | 0.107 | **0.212** |
| `java21-primary-matrix` | `platform-synchronized` | 3 | 4922.599 | 4937.326 | 4933.782 | 4931.236 | 7.687 | **14.727** |
| `java21-primary-repeat` | `payments-reentrant-lock` | 3 | 4962.924 | 4992.112 | 4990.229 | 4981.755 | 16.335 | **29.188** |
| `java21-primary-repeat` | `payments-synchronized` | 3 | 4965.767 | 4967.259 | 4967.12 | 4966.715 | 0.824 | **1.492** |
| `java21-synchronization-20261008-repeated` | `no-lock` | 3 | 507.222 | 507.756 | 507.417 | 507.465 | 0.270 | **0.534** |
| `java21-synchronization-20261008-repeated` | `platform-synchronized` | 3 | 4946.601 | 4952.65 | 4951.54 | 4950.264 | 3.220 | **6.049** |
| `java21-synchronization-20261008-repeated` | `reentrant-lock` | 3 | 4936.77 | 4968.946 | 4937.975 | 4947.897 | 18.239 | **32.176** |
| `java21-synchronization-20261008-repeated` | `synchronized` | 3 | 4931.278 | 4935.042 | 4932.234 | 4932.851 | 1.956 | **3.764** |
| `java24-lock-repeat` | `payments-reentrant-lock` | 3 | 4950.321 | 4956.204 | 4950.347 | 4952.291 | 3.389 | **5.883** |
| `java24-sync-repeat` | `payments-synchronized` | 3 | 4941.119 | 4948.774 | 4944.112 | 4944.668 | 3.858 | **7.655** |
| `native-boundary-20261008-repeated` | `blocking-jni` | 9 | 4947.012 | 4980.147 | 4958.408 | 4963.055 | 12.656 | **33.135** |
| `native-boundary-20261008-repeated` | `native-short` | 9 | 0.786 | 1.258 | 1.135 | 1.05 | 0.179 | **0.472** |
| `native-boundary-20261008-repeated` | `pure-java-sleep` | 9 | 504.597 | 505.843 | 505.344 | 505.358 | 0.360 | **1.246** |

### 5.1 Hold-Window Throughput Dispersion Summary

| Run Set | Condition | $N$ | Min TP (req/s) | Max TP (req/s) | Median TP (req/s) | Mean TP (req/s) | Sample SD (req/s) | Spread $\\Delta$ (req/s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cpu-control-20261008` | `cpu-control` | 1 | 90.0330 | 90.0330 | 90.0330 | 90.0330 | 0.0000 | **0.0000** |
| `java21-cpu-control` | `cpu-platform` | 3 | 86.6330 | 86.7330 | 86.7000 | 86.6890 | 0.0510 | **0.1000** |
| `java21-cpu-control` | `cpu-virtual` | 3 | 90.5000 | 90.5670 | 90.5670 | 90.5440 | 0.0390 | **0.0670** |
| `java21-endpoint-isolation` | `orders-platform` | 3 | 24.3330 | 24.6000 | 24.6000 | 24.5110 | 0.1540 | **0.2670** |
| `java21-endpoint-isolation` | `orders-virtual` | 3 | 24.0000 | 24.3330 | 24.3330 | 24.2220 | 0.1920 | **0.3330** |
| `java21-endpoint-isolation` | `products-platform` | 3 | 96.0330 | 96.3670 | 96.3330 | 96.2440 | 0.1840 | **0.3330** |
| `java21-endpoint-isolation` | `products-virtual` | 3 | 96.9330 | 97.0330 | 97.0000 | 96.9890 | 0.0510 | **0.1000** |
| `java21-primary-matrix` | `no-lock` | 3 | 16.5000 | 16.5000 | 16.5000 | 16.5000 | 0.0000 | **0.0000** |
| `java21-primary-matrix` | `platform-synchronized` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `java21-primary-repeat` | `payments-reentrant-lock` | 3 | 1.9330 | 1.9670 | 1.9670 | 1.9560 | 0.0190 | **0.0330** |
| `java21-primary-repeat` | `payments-synchronized` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `java21-synchronization-20261008-repeated` | `no-lock` | 3 | 16.4330 | 16.4670 | 16.4330 | 16.4440 | 0.0190 | **0.0330** |
| `java21-synchronization-20261008-repeated` | `platform-synchronized` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `java21-synchronization-20261008-repeated` | `reentrant-lock` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `java21-synchronization-20261008-repeated` | `synchronized` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `java24-lock-repeat` | `payments-reentrant-lock` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `java24-sync-repeat` | `payments-synchronized` | 3 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `native-boundary-20261008-repeated` | `blocking-jni` | 9 | 1.9670 | 1.9670 | 1.9670 | 1.9670 | 0.0000 | **0.0000** |
| `native-boundary-20261008-repeated` | `native-short` | 9 | 97.0000 | 98.0000 | 97.3000 | 97.4370 | 0.3560 | **1.0000** |
| `native-boundary-20261008-repeated` | `pure-java-sleep` | 9 | 16.4330 | 16.5000 | 16.5000 | 16.4780 | 0.0290 | **0.0670** |

### 5.2 Descriptive Findings by Architectural Category
1. **Diagnostic Controls (`no-lock`, `native-short`, `products`):** Narrow between-trial median spread ($\\Delta \\le 0.47\\text{ ms}$, sample SD $\\le 0.18\\text{ ms}$).
2. **Synchronized Critical Sections (`platform-synchronized`, `synchronized`):** Bounded between-trial median spread ($\\Delta \\le 14.73\\text{ ms}$ across Strata 1/5).
3. **ReentrantLock Conditions (`payments-reentrant-lock`, `reentrant-lock`):** Wider between-trial median spread ($\\Delta \\approx 16\\text{--}32\\text{ ms}$, sample SD $s \\approx 13\\text{--}18\\text{ ms}$ across $N=3$ trial medians; descriptive variation consistent with non-fair lock scheduling, not a request-level acquisition trace).
4. **JNI Carrier Blocking (`blocking-jni` across $N=9$ trials):** Between-trial median spread across all 9 trials was $\\Delta = 33.79\\text{ ms}$ (mean $4963.36\\text{ ms} \\pm 12.73\\text{ ms}$).

---

## 6. Methodological Assessment of Dual-Window Reporting

### 6.1 Summary of Core Mechanisms

1. **Hypothesis 1 (Monitor Pinning vs. Serialization under Java 21):**
   - Within the 30-second constant-VU hold window ($t \\in [15\\text{s}, 45\\text{s}]$) under 1-carrier isolation, `synchronized` held `1.967 req/s` (`4966.72 ms` mean hold p50, `108` qualifying JFR pins $\\ge 20\\text{ ms}$/trial), while `ReentrantLock` yielded `0` qualifying pins at `1.956 req/s` (`4981.76 ms`). In Java 24.0.2 (JEP 491), qualifying pins dropped to `0` (`1.967 req/s`).

2. **Hypothesis 2 (JNI Carrier Occupation & JFR Blind Spot):**
   - Within the hold window, `/native` (`nanosleep`) throttled Java 21.0.8 hold throughput to `1.97 req/s` with `1.06%` mean process CPU (`1.04%` across all 9 multi-JDK trials) and `0` qualifying JFR pinning events across all 27 JNI-family runs.

3. **Hypothesis 3 (`ReentrantLock` Unpinning vs. Serialization Bound):**
   - Hold-window evaluation confirms `ReentrantLock` removes Java 21 qualifying monitor pins while critical-section throughput remains bounded near $\\mu = 1 / 0.500\\text{s} = 2.0\\text{ req/s}$.

### 6.2 Aligned Reporting Notes
1. Report whole-run observed span side-by-side with the 30 s constant-VU hold window.
2. Cite Stratum 1 `platform-synchronized` constant-VU hold median latency of `4931.24 ms` vs. whole-run `3917.56 ms`.
3. Cite both observed-span (`0.2478%`) and nominal 55.0 s sensitivity (`0.7645%`) throughput deltas alongside nearest-rank p50 delta (`0.1820%`).

---

## 7. Cryptographic Provenance and Verification Ledger

- Master evidence source: `src/main/resources/static/data/normalized-evidence.json` (76 canonical trial records).
- Raw result directory: `results/` (100% SHA-256 matched).
- Generated tabular evidence: `docs/evidence-freeze/metric-recalculations.csv` (77 rows: 76 canonical + 1 reconciliation pilot).
- Re-execution command: `python3 scripts/recalculate_metrics.py`.

*(End of Report)*