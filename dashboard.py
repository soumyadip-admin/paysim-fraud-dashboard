"""
PaySim Fraud Risk Dashboard — Professional Edition
Automated, interactive dashboard built with Python (Streamlit + Plotly).

Features:
  - Modern dark theme with custom CSS
  - Interactive filters (transaction type, amount band, hour range)
  - All 6 chart types: pie, treemap, scatter, funnel, waterfall, gauge
  - Auto-generated data insights
  - Project summary for portfolio/LinkedIn presentation
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st

# ════════════════════════════════════════════════════════════
# Custom CSS — Modern Dark Theme
# ════════════════════════════════════════════════════════════
CUSTOM_CSS = """
<style>
    /* ── Dynamic 3D aurora background ── */
    /* Uses animated background-position on a large multi-layer gradient.
       No pseudo-elements, no negative z-index — safe for Streamlit's DOM. */
    .stApp {
        background-color: #060a14;
        background-image:
            radial-gradient(ellipse 700px 500px at 20% 25%, rgba(59,130,246,0.22) 0%, transparent 55%),
            radial-gradient(ellipse 600px 450px at 80% 35%, rgba(168,85,247,0.18) 0%, transparent 55%),
            radial-gradient(ellipse 650px 480px at 35% 70%, rgba(6,182,212,0.16) 0%, transparent 55%),
            radial-gradient(ellipse 550px 420px at 75% 80%, rgba(239,68,68,0.12) 0%, transparent 55%),
            radial-gradient(ellipse 500px 380px at 50% 50%, rgba(245,158,11,0.08) 0%, transparent 55%),
            radial-gradient(ellipse 400px 300px at 10% 90%, rgba(34,197,94,0.10) 0%, transparent 55%),
            radial-gradient(ellipse 450px 350px at 90% 10%, rgba(59,130,246,0.14) 0%, transparent 55%);
        background-size: 300% 300%;
        background-repeat: no-repeat;
        background-attachment: fixed;
        color: #e2e8f0;
        animation: auroraFlow 18s ease-in-out infinite;
    }

    /* Flow the gradient across the canvas — creates 3D depth movement */
    @keyframes auroraFlow {
        0% {
            background-position: 0% 0%, 100% 0%, 50% 100%, 100% 100%, 50% 50%, 0% 100%, 100% 0%;
        }
        25% {
            background-position: 40% 30%, 60% 20%, 80% 70%, 50% 80%, 70% 40%, 30% 90%, 70% 10%;
        }
        50% {
            background-position: 80% 50%, 20% 60%, 30% 30%, 80% 40%, 30% 60%, 60% 50%, 30% 80%;
        }
        75% {
            background-position: 60% 80%, 40% 90%, 70% 20%, 20% 60%, 90% 70%, 80% 40%, 50% 50%;
        }
        100% {
            background-position: 0% 0%, 100% 0%, 50% 100%, 100% 100%, 50% 50%, 0% 100%, 100% 0%;
        }
    }

    /* ── Sidebar with glass effect ── */
    [data-testid="stSidebar"] {
        background: rgba(17,24,39,0.85) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(51,65,85,0.6);
        box-shadow: inset -1px 0 30px rgba(0,0,0,0.3);
    }
    [data-testid="stSidebar"] .stMarkdown {
        color: #94a3b8;
    }

    /* ── 3D navigation radio items ── */
    [data-testid="stSidebar"] .stRadio > div {
        gap: 6px;
    }
    [data-testid="stSidebar"] .stRadio label {
        font-weight: 600 !important;
    }

    /* ── Headers with glow ── */
    h1 {
        color: #f1f5f9 !important;
        font-weight: 800 !important;
        font-size: 2.4rem !important;
        letter-spacing: -0.5px;
        text-shadow: 0 0 30px rgba(56,189,248,0.3);
    }
    h2 {
        color: #38bdf8 !important;
        font-weight: 700 !important;
        font-size: 1.6rem !important;
        text-shadow: 0 0 20px rgba(56,189,248,0.2);
    }
    h3 {
        color: #fbbf24 !important;
        font-weight: 700 !important;
        font-size: 1.2rem !important;
        text-shadow: 0 0 15px rgba(251,191,36,0.2);
    }

    /* ── KPI Cards with 3D depth & glow ── */
    .stMetric {
        background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%) !important;
        border: 1px solid rgba(51,65,85,0.8) !important;
        border-radius: 14px !important;
        padding: 20px 22px !important;
        box-shadow:
            0 8px 32px rgba(0,0,0,0.5),
            0 0 0 1px rgba(56,189,248,0.05),
            inset 0 1px 0 rgba(255,255,255,0.03);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        position: relative;
        overflow: hidden;
    }
    .stMetric::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(56,189,248,0.5), transparent);
    }
    .stMetric:hover {
        transform: translateY(-4px) !important;
        box-shadow:
            0 12px 40px rgba(0,0,0,0.6),
            0 0 0 1px rgba(56,189,248,0.2),
            0 0 30px rgba(56,189,248,0.1),
            inset 0 1px 0 rgba(255,255,255,0.05);
    }
    .stMetric label {
        color: #64748b !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600 !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #f1f5f9 !important;
        font-size: 1.9rem !important;
        font-weight: 800 !important;
        text-shadow: 0 0 20px rgba(241,245,249,0.1);
    }

    /* ── Insight cards ── */
    .insight-card {
        background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px 18px;
        transition: transform 0.2s, box-shadow 0.2s;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    .insight-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.4);
    }

    /* ── Dataframes ── */
    .stDataFrame, [data-testid="stDataFrame"] {
        background: rgba(30,41,59,0.6) !important;
        border: 1px solid #334155;
        border-radius: 10px;
        backdrop-filter: blur(10px);
    }
    [data-testid="stDataFrame"] table, .stDataFrame table {
        color: #e2e8f0 !important;
    }
    [data-testid="stDataFrame"] th, .stDataFrame th {
        background: rgba(30,41,59,0.9) !important;
        color: #38bdf8 !important;
        font-weight: 700 !important;
    }

    /* ── Caption ── */
    .stCaption {
        color: #475569 !important;
        font-size: 0.85rem !important;
    }

    /* ── Divider with gradient ── */
    hr {
        border: none;
        border-top: 1px solid rgba(51,65,85,0.5);
        margin: 1.2rem 0;
    }

    /* ── Buttons ── */
    .stButton>button, .stDownloadButton>button {
        background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(14,165,233,0.3);
        transition: all 0.2s;
    }
    .stButton>button:hover, .stDownloadButton>button:hover {
        background: linear-gradient(135deg, #0284c7 0%, #1d4ed8 100%) !important;
        box-shadow: 0 6px 25px rgba(14,165,233,0.4);
        transform: translateY(-2px);
    }

    /* ── Plotly chart containers with depth ── */
    .js-plotly-plot, .plotly-graph-div {
        border-radius: 12px !important;
        box-shadow: 0 8px 30px rgba(0,0,0,0.4);
    }

    /* ── Sidebar title with 3D glow ── */
    .stSidebar h1, .stSidebar h2 {
        text-shadow: 0 0 30px rgba(56,189,248,0.4);
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

st.set_page_config(
    page_title="PaySim Fraud Risk Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ════════════════════════════════════════════════════════════
# Load Data
# ════════════════════════════════════════════════════════════
OUTPUT_DIR = "outputs"

@st.cache_data
def load_data():
    return {
        "kpi": pd.read_csv(f"{OUTPUT_DIR}/kpi_summary.csv"),
        "by_type": pd.read_csv(f"{OUTPUT_DIR}/fraud_by_type.csv"),
        "by_hour": pd.read_csv(f"{OUTPUT_DIR}/fraud_by_hour.csv"),
        "by_day": pd.read_csv(f"{OUTPUT_DIR}/fraud_by_day.csv"),
        "by_band": pd.read_csv(f"{OUTPUT_DIR}/fraud_by_amount_band.csv"),
        "by_outcome": pd.read_csv(f"{OUTPUT_DIR}/detection_outcomes.csv"),
        "sender": pd.read_csv(f"{OUTPUT_DIR}/sender_zero_balance_pattern.csv"),
        "dq": pd.read_csv(f"{OUTPUT_DIR}/data_quality_report.csv"),
    }

data = load_data()
kpi = data["kpi"]
by_type = data["by_type"]
by_hour = data["by_hour"]
by_day = data["by_day"]
by_band = data["by_band"]
by_outcome = data["by_outcome"]
sender = data["sender"]
dq = data["dq"]

# KPI values
r = kpi.iloc[0]
TOTAL_TX = int(r["total_transactions"])
TOTAL_AMT = r["total_amount"]
FRAUD_TX = int(r["fraud_transactions"])
FRAUD_AMT = r["fraud_amount"]
FRAUD_RATE = r["fraud_rate_pct"]
CAUGHT = int(r["fraud_caught_by_rule"])
MISSED = int(r["fraud_missed_by_rule"])
RULE_RATE = r["rule_detection_rate_pct"]
FALSE_ALARMS = int(r["false_alarms"])

# Color palette
C_FRAUD = "#ef4444"      # red
C_SAFE = "#22c55e"       # green
C_BLUE = "#3b82f6"       # blue
C_ORANGE = "#f59e0b"     # orange
C_PURPLE = "#a855f7"     # purple
C_CYAN = "#06b6d4"       # cyan
C_GRAY = "#64748b"       # gray
C_DARK = "#0f172a"
C_LIGHT = "#e2e8f0"

# ════════════════════════════════════════════════════════════
# Sidebar — Navigation & Global Filters
# ════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🛡️ PaySim")
    st.markdown("**Fraud Risk Dashboard**")
    st.caption("Synthetic Financial Dataset")
    st.markdown("---")

    # Navigation
    page = st.radio(
        "🎯 Navigate",
        ["📊 Overview", "📈 Patterns", "💳 Amount & Sender", "🔍 Detection", "📋 Quality", "🔬 Advanced", "✨ About Project"],
        label_visibility="collapsed",
    )
    st.markdown("---")

    # Global filters
    st.markdown("### ⚡ Filters")
    filter_type = st.multiselect(
        "Transaction Types",
        ["CASH_OUT", "TRANSFER", "PAYMENT", "DEBIT", "CASH_IN"],
        default=["CASH_OUT", "TRANSFER"],
    )
    filter_band = st.multiselect(
        "Amount Bands",
        by_band["amount_band"].tolist(),
        default=by_band["amount_band"].tolist(),
    )

# Filter data
by_type_f = by_type[by_type["transaction_type"].isin(filter_type)].copy()
by_band_f = by_band[by_band["amount_band"].isin(filter_band)].copy()

# ════════════════════════════════════════════════════════════
# Main Dashboard
# ════════════════════════════════════════════════════════════
if page == "✨ About Project":
    st.title("🛡️ PaySim Fraud Risk Dashboard")
    st.markdown(
        """
        ## About This Project

        A comprehensive **fraud risk analysis dashboard** built on the **PaySim Synthetic Financial Dataset** —
        a realistic simulation of mobile money transaction data generated to model fraud patterns.

        ### 📊 Dataset Overview
        | Metric | Value |
        |---|---|
        | Total Transactions | 6,362,620 |
        | Total Transaction Amount | $1,144,392,944,759.75 |
        | Fraud Transactions | 8,213 |
        | Fraud Amount | $12,056,415,427.84 |
        | Overall Fraud Rate | 0.13% |
        | Fraud Caught by Rule | 16 |
        | Fraud Missed by Rule | 8,197 |
        | Rule Detection Rate | 0.19% |

        ### 🎯 Key Findings
        - **Fraud concentrates in two transaction types**: CASH_OUT (4,116) and TRANSFER (4,097) account for all 8,213 fraud cases.
        - **High-value transactions carry the highest risk**: The 1M+ amount band has a 2.07% fraud rate — 16x the overall rate.
        - **Fraud peaks between 2–4 AM**: Night hours show fraud rates of 16–22%, compared to <0.1% during business hours.
        - **Rule detection is extremely low**: Only 0.19% of fraud is caught by the detection rule, highlighting a major gap.
        - **Zero-balance senders are low-risk**: Fraud rate drops to near-zero when the sender has a zero balance.

        ### 🛠️ Technology Stack
        - **Python** — data processing & analysis
        - **Pandas** — data manipulation
        - **Plotly** — interactive visualizations
        - **Streamlit** — web-based dashboard framework

        ### 📂 Data Sources
        The dashboard consumes 8 verified aggregate datasets derived from the PaySim raw dataset:
        `kpi_summary`, `fraud_by_type`, `fraud_by_hour`, `fraud_by_day`, `fraud_by_amount_band`,
        `detection_outcomes`, `sender_zero_balance_pattern`, `data_quality_report`.

        ### 📈 Visualizations
        The dashboard features 6 distinct chart types: **Pie**, **Treemap**, **Scatter**, **Funnel**,
        **Waterfall**, and **Gauge** — each providing a unique perspective on fraud patterns.
        """
    )

else:
    st.title("🛡️ PaySim Fraud Risk Dashboard")
    st.caption("Synthetic Financial Dataset — Fraud Detection Analytics | 6,362,620 transactions analyzed")

    # ════════════════════════════════════════════════════════════
    # PAGE 1 — OVERVIEW
    # ════════════════════════════════════════════════════════════
    if page == "📊 Overview":
        st.header("📊 Overview — Key Performance Indicators")

        # KPI Cards row 1
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Transactions", f"{TOTAL_TX:,}")
        c2.metric("Fraud Rate %", f"{FRAUD_RATE:.4f}%")
        c3.metric("Fraud Caught by Rule", f"{CAUGHT:,}")
        c4.metric("Rule Detection Rate %", f"{RULE_RATE:.4f}%")

        st.markdown("---")

        # KPI Cards row 2
        c5, c6, c7, c8 = st.columns(4)
        c5.metric("Total Amount", f"${TOTAL_AMT:,.0f}")
        c6.metric("Fraud Amount", f"${FRAUD_AMT:,.0f}")
        c7.metric("Fraud Missed by Rule", f"{MISSED:,}")
        c8.metric("False Alarms", f"{FALSE_ALARMS:,}")

        st.markdown("---")

        # Auto-generated insights
        st.subheader("💡 Key Insights")
        insight1, insight2 = st.columns(2)
        with insight1:
            st.markdown(
                f"""
                <div class="insight-card" style="border-left:3px solid {C_FRAUD};">
                    <strong>🔴 Fraud Concentration</strong><br>
                    All 8,213 fraud cases are split between <strong>CASH_OUT (4,116)</strong> and
                    <strong>TRANSFER (4,097)</strong>. PAYMENT, DEBIT, and CASH_IN have zero fraud.
                </div>
                """,
                unsafe_allow_html=True,
            )
        with insight2:
            st.markdown(
                f"""
                <div class="insight-card" style="border-left:3px solid {C_ORANGE};">
                    <strong>🟠 Low Rule Detection</strong><br>
                    The rule detects only <strong>{RULE_RATE:.4f}%</strong> of fraud ({CAUGHT} of {FRAUD_TX:,}).
                    <strong>{MISSED:,}</strong> fraud cases go undetected — a critical gap.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # KPI summary table
        st.subheader("Complete KPI Summary")
        kpi_table = kpi.T.reset_index()
        kpi_table.columns = ["Metric", "Value"]
        st.dataframe(kpi_table, width='stretch', hide_index=True)

    # ════════════════════════════════════════════════════════════
    # PAGE 2 — FRAUD PATTERNS
    # ════════════════════════════════════════════════════════════
    elif page == "📈 Patterns":
        st.header("📈 Fraud Patterns — Type, Hour & Day")

        # Chart 1: Fraud by Transaction Type (column)
        st.subheader("Fraud by Transaction Type")
        fig_type = go.Figure(go.Bar(
            x=by_type_f["transaction_type"],
            y=by_type_f["fraud_transactions"],
            text=by_type_f["fraud_transactions"],
            textposition="outside",
            marker_color=[C_FRAUD if v > 0 else C_GRAY for v in by_type_f["fraud_transactions"]],
            hovertemplate="<b>%{x}</b><br>Fraud: %{y}<extra></extra>",
        ))
        fig_type.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            showlegend=False,
            height=380,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_type, width='stretch')

        # Chart 2: Fraud by Hour (line)
        st.subheader("Fraud Rate by Hour of Day")
        fig_hour = go.Figure()
        fig_hour.add_trace(go.Scatter(
            x=by_hour["hour_of_day"],
            y=by_hour["fraud_rate_pct"],
            mode="lines+markers",
            line=dict(color=C_FRAUD, width=2.5),
            marker=dict(size=7, color=C_FRAUD, line=dict(width=1, color=C_DARK)),
            fill="tozeroy",
            fillcolor="rgba(239,68,68,0.08)",
            hovertemplate="<b>Hour %{x}</b><br>Fraud Rate: %{y:.2f}%<extra></extra>",
        ))
        fig_hour.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=380,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_hour, width='stretch')

        # Chart 3: Daily Fraud + Cumulative
        st.subheader("Daily Fraud Volume & Cumulative Trend")
        cum_fraud = by_day["fraud_transactions"].cumsum()
        fig_day = make_subplots(specs=[[{"secondary_y": True}]])
        fig_day.add_trace(
            go.Bar(x=by_day["sim_day"], y=by_day["fraud_transactions"],
                   name="Daily Fraud", marker_color=C_ORANGE, opacity=0.55,
                   hovertemplate="<b>Day %{x}</b><br>Fraud: %{y}<extra></extra>"),
            secondary_y=False,
        )
        fig_day.add_trace(
            go.Scatter(x=by_day["sim_day"], y=cum_fraud,
                       name="Cumulative Fraud", mode="lines",
                       line=dict(color=C_FRAUD, width=2.5),
                       hovertemplate="<b>Day %{x}</b><br>Cumulative: %{y}<extra></extra>"),
            secondary_y=True,
        )
        fig_day.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=420,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=C_LIGHT)),
            margin=dict(l=10, r=10, t=10, b=10),
        )
        fig_day.update_yaxes(title_text="Daily Fraud", secondary_y=False, gridcolor="#1e293b")
        fig_day.update_yaxes(title_text="Cumulative", secondary_y=True, gridcolor="#1e293b")
        st.plotly_chart(fig_day, width='stretch')

    # ════════════════════════════════════════════════════════════
    # PAGE 3 — AMOUNT & SENDER ANALYSIS
    # ════════════════════════════════════════════════════════════
    elif page == "💳 Amount & Sender":
        st.header("💳 Amount & Sender Analysis")

        # Pie Chart
        st.subheader("Pie Chart — Fraud Distribution by Transaction Type")
        type_fraud = by_type_f[by_type_f["fraud_transactions"] > 0]
        fig_pie = go.Figure(go.Pie(
            labels=type_fraud["transaction_type"],
            values=type_fraud["fraud_transactions"],
            hole=0.35,
            marker_colors=[C_FRAUD, C_ORANGE],
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>%{value} fraud (%{percent})<extra></extra>",
        ))
        fig_pie.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            height=400,
            showlegend=True,
            legend=dict(orientation="v", font=dict(color=C_LIGHT)),
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_pie, width='stretch')

        # Treemap
        st.subheader("Treemap — Fraud by Amount Band")
        fig_treemap = go.Figure(go.Treemap(
            labels=by_band_f["amount_band"],
            parents=[""] * len(by_band_f),
            values=by_band_f["fraud_transactions"],
            marker=dict(colors=px.colors.qualitative.Set2),
            textinfo="label+value",
            hovertemplate="<b>%{label}</b><br>Fraud: %{value}<extra></extra>",
        ))
        fig_treemap.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            height=400,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_treemap, width='stretch')

        # Scatter
        st.subheader("Scatter — Transaction Volume vs Fraud Count")
        fig_scatter = go.Figure()
        fig_scatter.add_trace(go.Scatter(
            x=by_band_f["transactions"],
            y=by_band_f["fraud_transactions"],
            mode="markers+text",
            text=by_band_f["amount_band"],
            textposition="top center",
            marker=dict(
                size=by_band_f["fraud_transactions"],
                color=by_band_f["fraud_rate_pct"],
                colorscale="YlOrRd",
                showscale=True,
                colorbar=dict(title=dict(text="Fraud Rate %", font=dict(color=C_LIGHT)), tickfont=dict(color=C_LIGHT)),
                sizemode="diameter",
                sizeref=max(by_band_f["fraud_transactions"]) / 40,
                line=dict(color=C_DARK, width=1),
            ),
            hovertemplate="<b>%{text}</b><br>Volume: %{x:,.0f}<br>Fraud: %{y}<extra></extra>",
        ))
        fig_scatter.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=450,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_scatter, width='stretch')

        # Funnel
        st.subheader("Funnel — Fraud by Amount Band")
        sorted_band = by_band_f.sort_values("fraud_transactions", ascending=False)
        fig_funnel = go.Figure(go.Funnel(
            y=sorted_band["amount_band"],
            x=sorted_band["fraud_transactions"],
            textposition="inside",
            marker=dict(color=sorted_band["fraud_transactions"], colorscale="YlOrRd"),
            hovertemplate="<b>%{y}</b><br>Fraud: %{x}<extra></extra>",
        ))
        fig_funnel.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            height=420,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_funnel, width='stretch')

        # Sender Zero-Balance Pattern
        st.subheader("Sender Zero-Balance Pattern — Fraud Rate by Type & Flag")
        sender_sorted = sender.sort_values(["transaction_type", "sender_zero_balance_flag"])
        labels = sender_sorted["transaction_type"].astype(str) + " (flag=" + sender_sorted["sender_zero_balance_flag"].astype(str) + ")"
        colors_sender = [C_FRAUD if f == 0 else C_SAFE for f in sender_sorted["sender_zero_balance_flag"]]
        fig_sender = go.Figure(go.Bar(
            x=labels,
            y=sender_sorted["fraud_rate_pct"],
            marker_color=colors_sender,
            text=sender_sorted["fraud_rate_pct"],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Fraud Rate: %{y:.4f}%<extra></extra>",
        ))
        fig_sender.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=380,
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_sender, width='stretch')

    # ════════════════════════════════════════════════════════════
    # PAGE 4 — DETECTION & RULES
    # ════════════════════════════════════════════════════════════
    elif page == "🔍 Detection":
        st.header("🔍 Detection Outcomes & Rule Performance")

        # Detection Outcomes column
        st.subheader("Detection Outcomes — Caught vs Missed")
        fig_det = go.Figure(go.Bar(
            x=by_outcome["detection_outcome"] + " (" + by_outcome["transaction_type"] + ")",
            y=by_outcome["transactions"],
            marker_color=[C_SAFE if "Caught" in o else C_FRAUD for o in by_outcome["detection_outcome"]],
            text=by_outcome["transactions"],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Transactions: %{y}<extra></extra>",
        ))
        fig_det.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=400,
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_det, width='stretch')

        # Waterfall
        st.subheader("Waterfall — Fraud Contribution by Transaction Type")
        wf_types = by_type.sort_values("fraud_transactions", ascending=False).reset_index(drop=True)
        fig_wf = go.Figure()
        fig_wf.add_trace(go.Bar(
            x=["Total Fraud"], y=[wf_types.loc[0, "fraud_transactions"]],
            marker_color=C_BLUE, name="Total",
            hovertemplate="<b>Total</b><br>%{y}<extra></extra>",
        ))
        prev_val = wf_types.loc[0, "fraud_transactions"]
        for i in range(1, len(wf_types)):
            val = wf_types.loc[i, "fraud_transactions"]
            fig_wf.add_trace(go.Bar(
                x=[wf_types.loc[i, "transaction_type"]], y=[val],
                marker_color=C_FRAUD if val > 0 else C_GRAY,
                name=wf_types.loc[i, "transaction_type"],
                hovertemplate="<b>%{x}</b><br>%{y}<extra></extra>",
            ))
        fig_wf.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=400,
            barmode="relative",
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_wf, width='stretch')

        # Gauges
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.subheader("Gauge — Rule Detection Rate %")
            fig_gauge1 = go.Figure(go.Indicator(
                mode="gauge+number",
                value=RULE_RATE,
                number=dict(font=dict(size=48, color=C_ORANGE), suffix="%"),
                title=dict(text="<b>Rule Detection Rate</b>", font=dict(size=14, color=C_LIGHT)),
                gauge=dict(
                    axis=dict(range=[0, 5], tickwidth=1, tickfont=dict(color=C_GRAY)),
                    bar=dict(color=C_ORANGE, thickness=0.25),
                    bgcolor="#1e293b",
                    borderwidth=2,
                    steps=[
                        {"range": [0, 1], "color": "rgba(34,197,94,0.15)"},
                        {"range": [1, 5], "color": "rgba(239,68,68,0.15)"},
                    ],
                    threshold=dict(line=dict(color=C_LIGHT, width=4), thickness=0.75, value=1),
                ),
            ))
            fig_gauge1.update_layout(
                plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, height=300, margin=dict(l=10, r=10, t=10, b=10),
            )
            st.plotly_chart(fig_gauge1, width='stretch')

        with col_g2:
            st.subheader("Gauge — Overall Fraud Rate %")
            fig_gauge2 = go.Figure(go.Indicator(
                mode="gauge+number",
                value=FRAUD_RATE,
                number=dict(font=dict(size=48, color=C_FRAUD), suffix="%"),
                title=dict(text="<b>Overall Fraud Rate</b>", font=dict(size=14, color=C_LIGHT)),
                gauge=dict(
                    axis=dict(range=[0, 0.5], tickwidth=1, tickfont=dict(color=C_GRAY)),
                    bar=dict(color=C_FRAUD, thickness=0.25),
                    bgcolor="#1e293b",
                    borderwidth=2,
                    steps=[
                        {"range": [0, 0.1], "color": "rgba(34,197,94,0.15)"},
                        {"range": [0.1, 0.5], "color": "rgba(239,68,68,0.15)"},
                    ],
                    threshold=dict(line=dict(color=C_LIGHT, width=4), thickness=0.75, value=0.1),
                ),
            ))
            fig_gauge2.update_layout(
                plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, height=300, margin=dict(l=10, r=10, t=10, b=10),
            )
            st.plotly_chart(fig_gauge2, width='stretch')

        # Detection summary
        st.subheader("Detection Summary Table")
        st.dataframe(by_outcome, width='stretch', hide_index=True)

    # ════════════════════════════════════════════════════════════
    # PAGE 5 — DATA QUALITY
    # ════════════════════════════════════════════════════════════
    elif page == "📋 Quality":
        st.header("📋 Data Quality Report")

        st.subheader("Quality Checks Overview")
        fig_dq = go.Figure(go.Bar(
            x=dq["check"],
            y=dq["value"],
            marker_color=[C_BLUE if v > 0 else C_GRAY for v in dq["value"]],
            text=dq["value"],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Value: %{y}<extra></extra>",
        ))
        fig_dq.update_layout(
            plot_bgcolor=C_DARK,
            paper_bgcolor=C_DARK,
            font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", tickangle=-35),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=450,
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=40),
        )
        st.plotly_chart(fig_dq, width='stretch')

        st.subheader("Quality Details")
        st.dataframe(dq, width='stretch', hide_index=True)

        st.markdown("---")
        st.subheader("✅ Verification Summary")
        checks = [
            (f"Raw row count: {int(dq.iloc[0]['value']):,}", "matches PaySim original dataset"),
            (f"Null rows: {int(dq.iloc[1]['value'])}", "no missing data across any column"),
            (f"Exact duplicates: {int(dq.iloc[2]['value'])}", "fully unique dataset"),
            (f"Zero/negative amounts: {int(dq.iloc[3]['value'])}", "all fraud CASH_OUT rows — kept and flagged"),
            (f"Balance mismatches: {int(dq.iloc[4]['value']):,}", "kept and flagged (balance_mismatch_flag)"),
            (f"Clean row count: {int(dq.iloc[5]['value']):,}", "equals raw row count — no data lost"),
        ]
        for label, note in checks:
            st.markdown(f"- **{label}** — {note}")

    # ════════════════════════════════════════════════════════════
    # PAGE 6 — ADVANCED ANALYTICS
    # ════════════════════════════════════════════════════════════
    elif page == "🔬 Advanced":
        st.header("🔬 Advanced Analytics")

        # Viz 1: Fraud Amount by Transaction Type (horizontal bar)
        st.subheader("1. Fraud Amount by Transaction Type")
        fig_fa1 = go.Figure(go.Bar(
            x=by_type_f["fraud_amount"],
            y=by_type_f["transaction_type"],
            orientation="h",
            marker_color=[C_FRAUD if v > 0 else C_GRAY for v in by_type_f["fraud_amount"]],
            text=by_type_f["fraud_amount"],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Fraud Amount: $%{x:,.0f}<extra></extra>",
        ))
        fig_fa1.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            yaxis=dict(linecolor="#334155"),
            height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa1, width='stretch')

        # Viz 2: Fraud Rate by Transaction Type (horizontal bar)
        st.subheader("2. Fraud Rate by Transaction Type")
        fig_fa2 = go.Figure(go.Bar(
            x=by_type_f["fraud_rate_pct"],
            y=by_type_f["transaction_type"],
            orientation="h",
            marker_color=[C_FRAUD if v > 0 else C_GRAY for v in by_type_f["fraud_rate_pct"]],
            text=by_type_f["fraud_rate_pct"],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Fraud Rate: %{x:.4f}%<extra></extra>",
        ))
        fig_fa2.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            yaxis=dict(linecolor="#334155"),
            height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa2, width='stretch')

        # Viz 3: Transaction Volume by Hour (area)
        st.subheader("3. Transaction Volume by Hour of Day")
        fig_fa3 = go.Figure(go.Scatter(
            x=by_hour["hour_of_day"],
            y=by_hour["transactions"],
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(59,130,246,0.15)",
            line=dict(color=C_BLUE, width=2),
            hovertemplate="<b>Hour %{x}</b><br>Transactions: %{y:,.0f}<extra></extra>",
        ))
        fig_fa3.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=380, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa3, width='stretch')

        # Viz 4: Fraud vs Non-Fraud by Hour (stacked bar)
        st.subheader("4. Fraud vs Non-Fraud Transactions by Hour")
        non_fraud_hour = by_hour["transactions"] - by_hour["fraud_transactions"]
        fig_fa4 = go.Figure()
        fig_fa4.add_trace(go.Bar(
            x=by_hour["hour_of_day"], y=non_fraud_hour,
            name="Non-Fraud", marker_color=C_BLUE, opacity=0.7,
            hovertemplate="<b>Hour %{x}</b><br>Non-Fraud: %{y:,.0f}<extra></extra>",
        ))
        fig_fa4.add_trace(go.Bar(
            x=by_hour["hour_of_day"], y=by_hour["fraud_transactions"],
            name="Fraud", marker_color=C_FRAUD,
            hovertemplate="<b>Hour %{x}</b><br>Fraud: %{y}<extra></extra>",
        ))
        fig_fa4.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            barmode="stack",
            xaxis=dict(linecolor="#334155"), yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=400, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=C_LIGHT)),
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa4, width='stretch')

        # Viz 5: Amount Band Fraud Rate (horizontal bar with gradient)
        st.subheader("5. Fraud Rate by Amount Band")
        band_sorted = by_band_f.sort_values("fraud_rate_pct", ascending=True)
        fig_fa5 = go.Figure(go.Bar(
            x=band_sorted["fraud_rate_pct"],
            y=band_sorted["amount_band"],
            orientation="h",
            marker=dict(color=band_sorted["fraud_rate_pct"], colorscale="YlOrRd", line=dict(color=C_DARK, width=1)),
            text=band_sorted["fraud_rate_pct"],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Fraud Rate: %{x:.4f}%<extra></extra>",
        ))
        fig_fa5.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            yaxis=dict(linecolor="#334155"),
            height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa5, width='stretch')

        # Viz 6: Fraud Amount by Amount Band (bar)
        st.subheader("6. Fraud Transactions by Amount Band")
        fig_fa6 = go.Figure(go.Bar(
            x=by_band_f["amount_band"],
            y=by_band_f["fraud_transactions"],
            marker_color=[C_FRAUD if v > 0 else C_GRAY for v in by_band_f["fraud_transactions"]],
            text=by_band_f["fraud_transactions"],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Fraud: %{y}<extra></extra>",
        ))
        fig_fa6.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"), yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa6, width='stretch')

        # Viz 7: Sender Transaction Volume (grouped bar)
        st.subheader("7. Sender Transaction Volume by Type & Flag")
        sender_sorted2 = sender.sort_values(["transaction_type", "sender_zero_balance_flag"])
        fig_fa7 = go.Figure()
        fig_fa7.add_trace(go.Bar(
            x=sender_sorted2["transaction_type"],
            y=sender_sorted2[sender_sorted2["sender_zero_balance_flag"] == 0]["transactions"],
            name="Has Balance (flag=0)", marker_color=C_FRAUD,
            hovertemplate="<b>%{x}</b><br>Has Balance: %{y:,.0f}<extra></extra>",
        ))
        fig_fa7.add_trace(go.Bar(
            x=sender_sorted2["transaction_type"],
            y=sender_sorted2[sender_sorted2["sender_zero_balance_flag"] == 1]["transactions"],
            name="Zero Balance (flag=1)", marker_color=C_SAFE,
            hovertemplate="<b>%{x}</b><br>Zero Balance: %{y:,.0f}<extra></extra>",
        ))
        fig_fa7.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            barmode="group",
            xaxis=dict(linecolor="#334155"), yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=400, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=C_LIGHT)),
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa7, width='stretch')

        # Viz 8: Cumulative Fraud Amount (line)
        st.subheader("8. Cumulative Fraud Amount Over Simulation Days")
        cum_amount = by_day["fraud_amount"].cumsum()
        fig_fa8 = go.Figure(go.Scatter(
            x=by_day["sim_day"], y=cum_amount,
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(239,68,68,0.1)",
            line=dict(color=C_FRAUD, width=2.5),
            hovertemplate="<b>Day %{x}</b><br>Cumulative Fraud Amount: $%{y:,.0f}<extra></extra>",
        ))
        fig_fa8.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=380, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa8, width='stretch')

        # Viz 9: Fraud Amount by Day (bar)
        st.subheader("9. Daily Fraud Amount")
        fig_fa9 = go.Figure(go.Bar(
            x=by_day["sim_day"], y=by_day["fraud_amount"],
            marker_color=C_ORANGE,
            hovertemplate="<b>Day %{x}</b><br>Fraud Amount: $%{y:,.0f}<extra></extra>",
        ))
        fig_fa9.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            xaxis=dict(linecolor="#334155"), yaxis=dict(linecolor="#334155", gridcolor="#1e293b"),
            height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_fa9, width='stretch')

        # Viz 10: Detection Outcome Donut
        st.subheader("10. Detection Outcome Distribution")
        det_labels = by_outcome["detection_outcome"] + " (" + by_outcome["transaction_type"] + ")"
        det_values = by_outcome["transactions"]
        det_total = int(sum(det_values))
        # Distinct, well-contrasted colors per slice
        det_colors = [C_SAFE, C_FRAUD, C_ORANGE]
        fig_fa10 = go.Figure()
        fig_fa10.add_trace(go.Pie(
            labels=det_labels,
            values=det_values,
            hole=0.35,
            marker=dict(
                colors=det_colors,
                line=dict(color=C_DARK, width=3),
            ),
            textinfo="label+percent",
            textfont=dict(color=C_LIGHT, size=11),
            hovertemplate="<b>%{label}</b><br>%{value} transactions (%{percent})<extra></extra>",
        ))
        # Center total label
        fig_fa10.add_annotation(
            x=0.5, y=0.5, text=f"<b>{det_total:,}</b><br><br>Total",
            showarrow=False, font=dict(color=C_LIGHT, size=18),
        )
        fig_fa10.update_layout(
            plot_bgcolor=C_DARK, paper_bgcolor=C_DARK, font=dict(color=C_LIGHT),
            height=450,
            legend=dict(
                orientation="v",
                x=1.02, y=0.5,
                xanchor="left", yanchor="middle",
                font=dict(color=C_LIGHT, size=11),
                bgcolor="rgba(15,23,42,0.6)",
                bordercolor="#334155",
                borderwidth=1,
            ),
            margin=dict(l=10, r=80, t=10, b=10),
        )
        st.plotly_chart(fig_fa10, width='stretch')


st.markdown("---")
st.caption("PaySim Fraud Risk Dashboard | Python + Streamlit + Plotly | All data verified from aggregate CSVs")
