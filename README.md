# 🛡️ PaySim Fraud Risk Dashboard

A comprehensive, interactive fraud risk analysis dashboard built on the **PaySim Synthetic Financial Dataset** — a realistic simulation of mobile money transaction data for fraud detection research.

## 📊 Project Overview

This project analyzes **6,362,620** simulated financial transactions to identify fraud patterns across transaction types, time periods, amount bands, and sender behaviors. The dashboard features 6 distinct visualization types and provides actionable insights into fraud concentration, detection gaps, and risk factors.

## 📈 Key Findings

| Insight | Detail |
|---|---|
| **Fraud Concentration** | All 8,213 fraud cases are split between CASH_OUT (4,116) and TRANSFER (4,097). PAYMENT, DEBIT, and CASH_IN have zero fraud. |
| **High-Value Risk** | The 1M+ amount band carries a 2.07% fraud rate — 16x the overall rate of 0.13%. |
| **Nighttime Peak** | Fraud rates peak between 2–4 AM at 16–22%, compared to <0.1% during business hours. |
| **Low Detection** | The detection rule catches only 0.19% of fraud (16 of 8,213 cases). |
| **Zero-Balance Safety** | Fraud rate drops to near-zero when the sender has a zero balance. |

## 🛠️ Technology Stack

- **Python** — data processing & analysis
- **Pandas** — data manipulation
- **Plotly** — interactive visualizations
- **Streamlit** — web-based dashboard framework

## 🚀 Quick Start

```bash
# Install dependencies
pip install streamlit plotly pandas

# Run the dashboard
streamlit run dashboard.py
```

Then open **http://localhost:8501** in your browser.

## 📂 Project Structure

```
paysim-fraud-dashboard/
├── dashboard.py              # Main dashboard application
├── outputs/                  # Verified aggregate CSV datasets
│   ├── kpi_summary.csv
│   ├── fraud_by_type.csv
│   ├── fraud_by_hour.csv
│   ├── fraud_by_day.csv
│   ├── fraud_by_amount_band.csv
│   ├── detection_outcomes.csv
│   ├── sender_zero_balance_pattern.csv
│   └── data_quality_report.csv
├── powerbi/                  # Power BI build artifacts (measures, queries, guide)
│   ├── measures.dax
│   ├── queries.m
│   └── AUTO_PILOT_BUILD_GUIDE.md
└── README.md
```

## 📊 Dashboard Pages

1. **Overview** — KPI cards, key insights, and complete summary
2. **Patterns** — Fraud by type, hour, and day trends
3. **Amount & Sender** — Pie, treemap, scatter, funnel, and sender analysis
4. **Detection** — Outcomes, waterfall, and gauge charts
5. **Data Quality** — Quality checks and verification summary
6. **About Project** — Project description for portfolio/LinkedIn

## 🎨 Visualizations

The dashboard features 6 distinct chart types:
- **Pie Chart** — Fraud distribution by transaction type
- **Treemap** — Fraud by amount band
- **Scatter** — Transaction volume vs fraud count
- **Funnel** — Fraud by amount band (sorted)
- **Waterfall** — Fraud contribution by transaction type
- **Gauge** — Rule detection rate & overall fraud rate

## 📊 Dataset Summary

| Metric | Value |
|---|---|
| Total Transactions | 6,362,620 |
| Total Amount | $1,144,392,944,759.75 |
| Fraud Transactions | 8,213 |
| Fraud Amount | $12,056,415,427.84 |
| Overall Fraud Rate | 0.13% |
| Fraud Caught by Rule | 16 |
| Fraud Missed by Rule | 8,197 |
| Rule Detection Rate | 0.19% |
| False Alarms | 0 |

## 📄 License

This project is part of the PaySim Fraud Detection portfolio.
