"""Page 5: Relational Database Persistence Experiments."""
import sys
from pathlib import Path

# Ensure explorer root is in path
APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.presentation import page_heading
from lib.loaders import load_persistence_experiments
from lib.transformations import (
    PALETTE,
    apply_dark_scientific_layout,
    format_latency_ms,
    format_throughput,
)

page_heading("05", "Database Connection Contention")
st.markdown(
    "Evaluation of relational database access under Virtual Threads. Evaluates causal pool scaling **within "
    "Stratum 8 (active connection holding via `ConnectionCallback`, Java 21.0.12.1, 1-carrier)** while separately "
    "displaying unmatched historical pre-acquisition controls (**Stratum 7 H2** and **Stratum 7 Docker PostgreSQL**)."
)

# 1. Methodological Safeguard Callout
st.markdown(
    """
    <div class="callout-box">
        <b>Methodological Safeguard: Within-Campaign Scaling vs. Unmatched Historical Controls</b><br>
        <b>Historical Controls (Stratum 7 · Pre-Acquisition Delay):</b> Synthetic delay occurred <i>before</i> acquiring a JDBC connection.
        In embedded H2 (4-carrier, Java 21.0.8, active JFR verified 0 qualifying pins &ge; 20 ms) hold throughput was &approx; 123 req/s;
        in Docker PostgreSQL (1-carrier container, no JFR captured) hold throughput was &approx; 121 req/s (hold p50 &approx; 304 ms).<br>
        <b>Primary Campaign (Stratum 8 · Held Connection):</b> In <code>java21-orders-persistence-contention</code> (Java 21.0.12.1, 1-carrier, 50 VUs),
        the JDBC connection is held across the 300 ms delay via <code>ConnectionCallback</code>. Hold-window throughput remained within Little's
        operational bound (<code>X &le; K / E[T<sub>lease</sub>]</code>):
        <b>3.27 req/s (K=1, hold p50 14,898.6 ms)</b> vs. <b>32.60 req/s (K=10, hold p50 1,431.2 ms)</b>.<br>
        Verified active JFR (<code>profile.jfc</code>) recorded <i>0 qualifying pinning events &ge; 20 ms</i> alongside <code>jdk.ThreadPark</code> events
        (unmounting inferred from HikariCP/AQS parking mechanics rather than direct mount/unmount events).
    </div>
    """,
    unsafe_allow_html=True,
)

pers_records = load_persistence_experiments()
df_pers = pd.DataFrame([r.__dict__ for r in pers_records])

# 2. Side-by-Side Visualizations (Throughput and Latency)
st.subheader("Persistence Comparison: Within-Campaign Stratum 8 vs. Historical Stratum 7 Controls")

comp_col1, comp_col2 = st.columns([1, 1])

# Aggregate means per distinct campaign (never conflate H2 and Docker PostgreSQL!)
tp_summary = df_pers.groupby(["treatment", "pool_size"])["hold_tp"].mean().reset_index()
p50_summary = df_pers.groupby(["treatment", "pool_size"])["hold_p50"].mean().reset_index()

with comp_col1:
    fig_tp = go.Figure()

    for label, pattern, color in (
        ("Stratum 7 Ref · Unheld H2", "Unheld H2", PALETTE["accent_amber"]),
        ("Stratum 7 Ref · Unheld Docker PG (no JFR)", "Docker PostgreSQL", PALETTE["text_muted"]),
        ("Stratum 8 · Held Connection (Primary)", "Stratum 8", PALETTE["accent_blue"]),
    ):
        sub = tp_summary[tp_summary["treatment"].str.contains(pattern)]
        fig_tp.add_trace(
            go.Bar(
                name=label,
                x=["Pool 1", "Pool 10"],
                y=sub["hold_tp"],
                marker_color=color,
                text=[f"{v:.2f} req/s" for v in sub["hold_tp"]],
                textposition="auto",
            )
        )

    fig_tp = apply_dark_scientific_layout(fig_tp, title="Hold-window throughput", height=360, hover_value="%{y:,.4f} req/s")
    fig_tp.update_layout(barmode="group", yaxis_title="Throughput (req/s)", xaxis_title="HikariCP Pool Size")
    st.plotly_chart(fig_tp, width="stretch", theme=None)

with comp_col2:
    fig_lat = go.Figure()

    for label, pattern, color in (
        ("Stratum 7 Ref · Unheld H2", "Unheld H2", PALETTE["accent_amber"]),
        ("Stratum 7 Ref · Unheld Docker PG (no JFR)", "Docker PostgreSQL", PALETTE["text_muted"]),
        ("Stratum 8 · Held Connection (Primary)", "Stratum 8", PALETTE["accent_blue"]),
    ):
        sub = p50_summary[p50_summary["treatment"].str.contains(pattern)]
        fig_lat.add_trace(
            go.Bar(
                name=label,
                x=["Pool 1", "Pool 10"],
                y=sub["hold_p50"],
                marker_color=color,
                text=[f"{v:.1f} ms" for v in sub["hold_p50"]],
                textposition="auto",
            )
        )

    fig_lat = apply_dark_scientific_layout(fig_lat, title="Hold-window median latency", height=360, hover_value="%{y:,.1f} ms")
    fig_lat.update_layout(barmode="group", yaxis_title="Median Latency (ms)", xaxis_title="HikariCP Pool Size")
    st.plotly_chart(fig_lat, width="stretch", theme=None)

st.markdown("---")

# 3. HikariCP Connection Pool Telemetry (Stratum 8 Deep-Dive)
st.subheader("HikariCP Pool Telemetry Under Active Contention (Stratum 8)")
st.markdown(
    "Real-time pool instrumentation via Spring Boot Actuator sampled at 1-second intervals during Stratum 8 held-connection runs."
)

s8_df = df_pers[df_pers["treatment"].str.contains("Stratum 8")].copy()

kpi_c1, kpi_c2, kpi_c3, kpi_c4 = st.columns(4)
with kpi_c1:
    st.metric("Pool 1 Throughput", "3.27 req/s", help="Operational ceiling: <= 1 conn / 0.300s = 3.33 req/s")
with kpi_c2:
    st.metric("Pool 10 Throughput", "32.60 req/s", help="Operational ceiling: <= 10 conn / 0.300s = 33.33 req/s")
with kpi_c3:
    st.metric("Queue Saturation", "40–49 VUs", help="Peak pending virtual threads in HikariCP ConcurrentBag")
with kpi_c4:
    st.metric("Connection Timeouts", "0", help="Zero connection acquisition timeouts across all trials")

# Table of all persistence trials
st.markdown("### Trial-by-Trial Persistence Ledger")

disp_table = df_pers[[
    "treatment", "pool_size", "trial", "run_id",
    "whole_tp", "hold_tp", "whole_p50", "hold_p50",
    "mean_active", "peak_pending", "jfr_pinning_events", "status",
]].copy()
disp_table["jfr_pinning_events"] = disp_table["jfr_pinning_events"].apply(
    lambda v: "Not collected" if pd.isna(v) else str(int(v))
)

disp_table = disp_table.rename(
    columns={
        "treatment": "Campaign",
        "pool_size": "Pool",
        "trial": "Trial",
        "run_id": "Run ID",
        "whole_tp": "Whole TP",
        "hold_tp": "Hold TP",
        "whole_p50": "Whole p50",
        "hold_p50": "Hold p50",
        "mean_active": "Active Conns",
        "peak_pending": "Peak Queue",
        "jfr_pinning_events": "JFR Pins (>=20ms)",
        "status": "Admission Classification",
    }
)

st.dataframe(disp_table, hide_index=True, width="stretch", column_config={
    "Peak Queue": st.column_config.ProgressColumn(
        "Peak queue (VUs)", min_value=0, max_value=50, format="%.0f", color=PALETTE["accent_amber"],
        help="Peak waiting clients on the 50-VU workload scale",
    ),
    "Whole TP": st.column_config.NumberColumn("Full TP (req/s)", format="%.2f"),
    "Hold TP": st.column_config.NumberColumn("Hold TP (req/s)", format="%.2f"),
    "Whole p50": st.column_config.NumberColumn("Full p50 (ms)", format="%.2f"),
    "Hold p50": st.column_config.NumberColumn("Hold p50 (ms)", format="%.2f"),
})

with st.expander("Migration guidance · Pool sizing"):
    st.markdown(
        """
        <div class="callout-box callout-guidance">
            <b>Engineering Migration Guidance:</b><br>
            Stratum 8's downstream queue transfer under Little's operational capacity bound supports
            <b>Rule 3: Connection Pool Capacity Bounding</b> (<span class="badge badge-primary">CLM-MIG-03</span>).
            Do not scale database connection pools proportionally to virtual thread concurrency; size within database hardware
            capacity and enforce application-level semaphores and workload-aligned timeouts.<br>
            <i>Explore the interactive HikariCP Pool Sizing Calculator with Wooldridge hardware bounds in
            <a href="./migration_guidelines">Page 07 · Migration Guidelines</a>.</i>
        </div>
        """,
        unsafe_allow_html=True,
    )
