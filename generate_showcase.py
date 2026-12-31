"""
Generate high-quality showcase images of the dashboard for LinkedIn/Drive.
Uses matplotlib with a professional dark theme — no browser needed.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

OUTPUT_DIR = "outputs"
IMG_DIR = "showcase_images"
os.makedirs(IMG_DIR, exist_ok=True)

# Colors
C_FRAUD = "#ef4444"
C_SAFE = "#22c55e"
C_BLUE = "#3b82f6"
C_ORANGE = "#f59e0b"
C_PURPLE = "#a855f7"
C_CYAN = "#06b6d4"
C_GRAY = "#64748b"
C_DARK = "#0f172a"
C_DARK2 = "#1e293b"
C_LIGHT = "#e2e8f0"
C_TEXT = "#f1f5f9"

# Dark theme
plt.style.use("dark_background")
plt.rcParams.update({
    "figure.facecolor": C_DARK,
    "axes.facecolor": C_DARK,
    "axes.edgecolor": "#334155",
    "axes.labelcolor": C_LIGHT,
    "axes.titlecolor": C_LIGHT,
    "axes.titleweight": "bold",
    "axes.grid": True,
    "grid.color": "#1e293b",
    "grid.linewidth": 0.5,
    "xtick.color": C_LIGHT,
    "ytick.color": C_LIGHT,
    "text.color": C_LIGHT,
    "legend.facecolor": C_DARK2,
    "legend.edgecolor": "#334155",
    "legend.labelcolor": C_LIGHT,
    "font.size": 11,
    "figure.dpi": 150,
})

# Load data
kpi = pd.read_csv(f"{OUTPUT_DIR}/kpi_summary.csv")
by_type = pd.read_csv(f"{OUTPUT_DIR}/fraud_by_type.csv")
by_hour = pd.read_csv(f"{OUTPUT_DIR}/fraud_by_hour.csv")
by_day = pd.read_csv(f"{OUTPUT_DIR}/fraud_by_day.csv")
by_band = pd.read_csv(f"{OUTPUT_DIR}/fraud_by_amount_band.csv")
by_outcome = pd.read_csv(f"{OUTPUT_DIR}/detection_outcomes.csv")
sender = pd.read_csv(f"{OUTPUT_DIR}/sender_zero_balance_pattern.csv")

r = kpi.iloc[0]
TOTAL_TX = int(r["total_transactions"])
FRAUD_TX = int(r["fraud_transactions"])
FRAUD_RATE = r["fraud_rate_pct"]
CAUGHT = int(r["fraud_caught_by_rule"])
RULE_RATE = r["rule_detection_rate_pct"]


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#334155")
    ax.spines["bottom"].set_color("#334155")


# ── 1. Overview KPI Showcase ──
fig, axes = plt.subplots(2, 2, figsize=(14, 7))
fig.patch.set_facecolor(C_DARK)
kpi_data = [
    ("Total Transactions", f"{TOTAL_TX:,}", C_BLUE),
    ("Fraud Rate %", f"{FRAUD_RATE:.4f}%", C_FRAUD),
    ("Fraud Caught by Rule", f"{CAUGHT:,}", C_SAFE),
    ("Rule Detection Rate %", f"{RULE_RATE:.4f}%", C_ORANGE),
]
for i, (label, value, color) in enumerate(kpi_data):
    ax = axes[i // 2][i % 2]
    ax.set_facecolor(C_DARK2)
    ax.text(0.5, 0.65, value, ha="center", va="center", fontsize=32, fontweight="bold", color=color, transform=ax.transAxes)
    ax.text(0.5, 0.3, label, ha="center", va="center", fontsize=14, color=C_LIGHT, transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.axhline(y=0.5, color="#334155", linewidth=2)

fig.suptitle("PaySim Fraud Risk Dashboard — KPI Overview", fontsize=20, fontweight="bold", color=C_TEXT, y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f"{IMG_DIR}/01_kpi_overview.png", dpi=150, facecolor=C_DARK, bbox_inches="tight")
plt.close()
print("Saved: 01_kpi_overview.png")


# ── 2. Fraud Patterns Showcase ──
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.patch.set_facecolor(C_DARK)

# 2a: Fraud by Type
ax = axes[0][0]
types = by_type[by_type["fraud_transactions"] > 0]
colors_a = [C_FRAUD if v > 0 else C_GRAY for v in types["fraud_transactions"]]
bars = ax.bar(types["transaction_type"], types["fraud_transactions"], color=colors_a, edgecolor=C_DARK, linewidth=0.5)
ax.set_title("Fraud by Transaction Type", fontsize=13, fontweight="bold")
ax.set_ylabel("Fraud Transactions")
style_ax(ax)
for bar, val in zip(bars, types["fraud_transactions"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20, f"{val:,}", ha="center", va="bottom", fontsize=9, color=C_LIGHT)

# 2b: Fraud Rate by Hour
ax = axes[0][1]
ax.plot(by_hour["hour_of_day"], by_hour["fraud_rate_pct"], color=C_FRAUD, marker="o", markersize=4, linewidth=2)
ax.fill_between(by_hour["hour_of_day"], by_hour["fraud_rate_pct"], alpha=0.15, color=C_FRAUD)
ax.set_title("Fraud Rate by Hour of Day", fontsize=13, fontweight="bold")
ax.set_xlabel("Hour")
ax.set_ylabel("Fraud Rate %")
style_ax(ax)
ax.set_xticks(range(0, 24, 2))

# 2c: Daily Fraud + Cumulative
ax1 = axes[1][0]
ax2 = ax1.twinx()
ax1.bar(by_day["sim_day"], by_day["fraud_transactions"], color=C_ORANGE, alpha=0.7, label="Daily Fraud")
ax2.plot(by_day["sim_day"], by_day["fraud_transactions"].cumsum(), color=C_FRAUD, linewidth=2, label="Cumulative")
ax1.set_title("Daily Fraud & Cumulative Trend", fontsize=13, fontweight="bold")
ax1.set_xlabel("Simulation Day")
ax1.set_ylabel("Daily Fraud Count", color=C_ORANGE)
ax2.set_ylabel("Cumulative Fraud", color=C_FRAUD)
ax2.tick_params(axis="y", labelcolor=C_FRAUD)
ax1.tick_params(axis="y", labelcolor=C_ORANGE)
style_ax(ax1)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_color("#334155")
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

# 2d: Transaction Volume by Hour
ax = axes[1][1]
ax.fill_between(by_hour["hour_of_day"], by_hour["transactions"], alpha=0.2, color=C_BLUE)
ax.plot(by_hour["hour_of_day"], by_hour["transactions"], color=C_BLUE, linewidth=2)
ax.set_title("Transaction Volume by Hour", fontsize=13, fontweight="bold")
ax.set_xlabel("Hour")
ax.set_ylabel("Transactions")
style_ax(ax)
ax.set_xticks(range(0, 24, 2))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"{x/1e6:.1f}M"))

fig.suptitle("Fraud Patterns — Type, Hour & Day", fontsize=20, fontweight="bold", color=C_TEXT, y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f"{IMG_DIR}/02_fraud_patterns.png", dpi=150, facecolor=C_DARK, bbox_inches="tight")
plt.close()
print("Saved: 02_fraud_patterns.png")


# ── 3. Amount & Sender Showcase ──
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.patch.set_facecolor(C_DARK)

# 3a: Pie
ax = axes[0][0]
type_fraud = by_type[by_type["fraud_transactions"] > 0]
colors_pie = [C_FRAUD, C_ORANGE, C_PURPLE, C_CYAN, C_BLUE]
wedges, texts, autotexts = ax.pie(
    type_fraud["fraud_transactions"],
    labels=type_fraud["transaction_type"],
    colors=colors_pie[:len(type_fraud)],
    autopct="%1.1f%%",
    startangle=90,
    textprops={"color": C_LIGHT, "fontsize": 10},
    pctdistance=0.75,
    wedgeprops={"edgecolor": C_DARK, "linewidth": 2},
)
for t in autotexts:
    t.set_color("white")
    t.set_fontweight("bold")
ax.set_title("Pie — Fraud by Type", fontsize=13, fontweight="bold")

# 3b: Scatter
ax = axes[0][1]
scatter = ax.scatter(by_band["transactions"], by_band["fraud_transactions"],
                     c=by_band["fraud_rate_pct"], cmap="YlOrRd", s=200, edgecolors=C_DARK, linewidth=1)
plt.colorbar(scatter, ax=ax, label="Fraud Rate %")
for _, row in by_band.iterrows():
    ax.annotate(row["amount_band"], (row["transactions"], row["fraud_transactions"]),
                textcoords="offset points", xytext=(5, 5), fontsize=8, color=C_LIGHT)
ax.set_title("Scatter — Volume vs Fraud by Band", fontsize=13, fontweight="bold")
ax.set_xlabel("Transactions")
ax.set_ylabel("Fraud Transactions")
style_ax(ax)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"{x/1e6:.1f}M"))

# 3c: Funnel (horizontal bar)
ax = axes[1][0]
sorted_band = by_band.sort_values("fraud_transactions", ascending=True)
bars = ax.barh(sorted_band["amount_band"], sorted_band["fraud_transactions"],
               color=[C_FRAUD if v > 0 else C_GRAY for v in sorted_band["fraud_transactions"]],
               edgecolor=C_DARK, linewidth=0.5)
for bar, val in zip(bars, sorted_band["fraud_transactions"]):
    ax.text(bar.get_width() + 20, bar.get_y() + bar.get_height()/2, f"{val:,}", va="center", fontsize=9, color=C_LIGHT)
ax.set_title("Fraud by Amount Band (Funnel)", fontsize=13, fontweight="bold")
ax.set_xlabel("Fraud Transactions")
style_ax(ax)

# 3d: Sender Zero-Balance Rate
ax = axes[1][1]
sender_sorted = sender.sort_values(["transaction_type", "sender_zero_balance_flag"])
labels_s = sender_sorted["transaction_type"].astype(str) + "\n(flag=" + sender_sorted["sender_zero_balance_flag"].astype(str) + ")"
colors_s = [C_FRAUD if f == 0 else C_SAFE for f in sender_sorted["sender_zero_balance_flag"]]
bars = ax.bar(range(len(sender_sorted)), sender_sorted["fraud_rate_pct"], color=colors_s, edgecolor=C_DARK, linewidth=0.5)
ax.set_xticks(range(len(sender_sorted)))
ax.set_xticklabels(labels_s, fontsize=8, rotation=0)
for bar, val in zip(bars, sender_sorted["fraud_rate_pct"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, f"{val:.3f}%", ha="center", va="bottom", fontsize=8, color=C_LIGHT)
ax.set_title("Sender Zero-Balance Fraud Rate", fontsize=13, fontweight="bold")
ax.set_ylabel("Fraud Rate %")
style_ax(ax)

fig.suptitle("Amount & Sender Analysis", fontsize=20, fontweight="bold", color=C_TEXT, y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f"{IMG_DIR}/03_amount_sender.png", dpi=150, facecolor=C_DARK, bbox_inches="tight")
plt.close()
print("Saved: 03_amount_sender.png")


# ── 4. Detection & Rules Showcase ──
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.patch.set_facecolor(C_DARK)

# 4a: Detection Outcomes
ax = axes[0][0]
labels = by_outcome["detection_outcome"] + " (" + by_outcome["transaction_type"] + ")"
colors_d = [C_SAFE if "Caught" in o else C_FRAUD for o in by_outcome["detection_outcome"]]
bars = ax.bar(labels, by_outcome["transactions"], color=colors_d, edgecolor=C_DARK, linewidth=0.5)
ax.set_title("Detection Outcomes by Type", fontsize=13, fontweight="bold")
ax.set_ylabel("Transactions")
style_ax(ax)
plt.setp(ax.get_xticklabels(), rotation=30, ha="right", fontsize=9)
for bar, val in zip(bars, by_outcome["transactions"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50, f"{val:,}", ha="center", va="bottom", fontsize=8, color=C_LIGHT)

# 4b: Fraud by Type (waterfall style)
ax = axes[0][1]
wf_types = by_type.sort_values("fraud_transactions", ascending=False)
x = range(len(wf_types))
bars = ax.bar(x, wf_types["fraud_transactions"],
              color=[C_BLUE if i == 0 else (C_FRAUD if v > 0 else C_GRAY) for i, v in enumerate(wf_types["fraud_transactions"])],
              edgecolor=C_DARK, linewidth=0.5)
ax.set_xticks(list(x))
ax.set_xticklabels(wf_types["transaction_type"], rotation=30, ha="right", fontsize=9)
ax.set_title("Fraud Distribution by Type", fontsize=13, fontweight="bold")
ax.set_ylabel("Fraud Transactions")
style_ax(ax)
for bar, val in zip(bars, wf_types["fraud_transactions"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20, f"{val:,}", ha="center", va="bottom", fontsize=8, color=C_LIGHT)

# 4c: Gauge 1 — Rule Detection Rate
ax = axes[1][0]
ax.set_facecolor(C_DARK2)
ax.set_xlim(0, 10)
ax.set_ylim(0, 1.5)
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_visible(False)
# Arc
angle = np.linspace(np.pi * 0.1, np.pi * 0.9, 100)
radius = 0.9
ax.plot(5 + radius * np.cos(angle), 0.5 + radius * np.sin(angle) * 0.5, color="#334155", linewidth=12)
# Value arc
val_angle = np.linspace(np.pi * 0.1, np.pi * 0.1 + (np.pi * 0.8) * (RULE_RATE / 5.0), 100)
ax.plot(5 + radius * np.cos(val_angle), 0.5 + radius * np.sin(val_angle) * 0.5, color=C_ORANGE, linewidth=12)
ax.text(5, 0.4, f"{RULE_RATE:.4f}%", ha="center", va="center", fontsize=28, fontweight="bold", color=C_ORANGE)
ax.text(5, 0.18, "Rule Detection Rate", ha="center", va="center", fontsize=12, color=C_LIGHT)
ax.set_title("Rule Detection Performance", fontsize=13, fontweight="bold")

# 4d: Gauge 2 — Overall Fraud Rate
ax = axes[1][1]
ax.set_facecolor(C_DARK2)
ax.set_xlim(0, 10)
ax.set_ylim(0, 1.5)
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_visible(False)
ax.plot(5 + radius * np.cos(angle), 0.5 + radius * np.sin(angle) * 0.5, color="#334155", linewidth=12)
val_angle2 = np.linspace(np.pi * 0.1, np.pi * 0.1 + (np.pi * 0.8) * (FRAUD_RATE / 0.5), 100)
ax.plot(5 + radius * np.cos(val_angle2), 0.5 + radius * np.sin(val_angle2) * 0.5, color=C_FRAUD, linewidth=12)
ax.text(5, 0.4, f"{FRAUD_RATE:.4f}%", ha="center", va="center", fontsize=28, fontweight="bold", color=C_FRAUD)
ax.text(5, 0.18, "Overall Fraud Rate", ha="center", va="center", fontsize=12, color=C_LIGHT)
ax.set_title("Overall Fraud Prevalence", fontsize=13, fontweight="bold")

fig.suptitle("Detection Outcomes & Rule Performance", fontsize=20, fontweight="bold", color=C_TEXT, y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f"{IMG_DIR}/04_detection_rules.png", dpi=150, facecolor=C_DARK, bbox_inches="tight")
plt.close()
print("Saved: 04_detection_rules.png")


# ── 5. Advanced Analytics Showcase ──
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.patch.set_facecolor(C_DARK)

# 5a: Fraud Amount by Type (horizontal)
ax = axes[0][0]
sorted_amt = by_type.sort_values("fraud_amount", ascending=True)
bars = ax.barh(sorted_amt["transaction_type"], sorted_amt["fraud_amount"],
               color=[C_FRAUD if v > 0 else C_GRAY for v in sorted_amt["fraud_amount"]],
               edgecolor=C_DARK, linewidth=0.5)
for bar, val in zip(bars, sorted_amt["fraud_amount"]):
    ax.text(bar.get_width() + sorted_amt["fraud_amount"].max() * 0.01, bar.get_y() + bar.get_height()/2,
            f"${val:,.0f}", va="center", fontsize=9, color=C_LIGHT)
ax.set_title("Fraud Amount by Transaction Type", fontsize=13, fontweight="bold")
ax.set_xlabel("Fraud Amount ($)")
style_ax(ax)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"${x/1e9:.1f}B"))

# 5b: Fraud Rate by Type (horizontal)
ax = axes[0][1]
sorted_rate = by_type.sort_values("fraud_rate_pct", ascending=True)
bars = ax.barh(sorted_rate["transaction_type"], sorted_rate["fraud_rate_pct"],
               color=[C_FRAUD if v > 0 else C_GRAY for v in sorted_rate["fraud_rate_pct"]],
               edgecolor=C_DARK, linewidth=0.5)
for bar, val in zip(bars, sorted_rate["fraud_rate_pct"]):
    ax.text(bar.get_width() + sorted_rate["fraud_rate_pct"].max() * 0.02, bar.get_y() + bar.get_height()/2,
            f"{val:.4f}%", va="center", fontsize=9, color=C_LIGHT)
ax.set_title("Fraud Rate by Transaction Type", fontsize=13, fontweight="bold")
ax.set_xlabel("Fraud Rate %")
style_ax(ax)

# 5c: Cumulative Fraud Amount
ax = axes[1][0]
cum_amt = by_day["fraud_amount"].cumsum()
ax.fill_between(by_day["sim_day"], cum_amt, alpha=0.15, color=C_FRAUD)
ax.plot(by_day["sim_day"], cum_amt, color=C_FRAUD, linewidth=2)
ax.set_title("Cumulative Fraud Amount Over Time", fontsize=13, fontweight="bold")
ax.set_xlabel("Simulation Day")
ax.set_ylabel("Cumulative Fraud Amount ($)")
style_ax(ax)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"${x/1e9:.1f}B"))

# 5d: Detection Outcome Donut
ax = axes[1][1]
labels_d = by_outcome["detection_outcome"] + " (" + by_outcome["transaction_type"] + ")"
colors_donut = [C_SAFE, C_FRAUD, C_ORANGE, C_PURPLE, C_CYAN]
wedges, texts, autotexts = ax.pie(
    by_outcome["transactions"],
    labels=labels_d,
    colors=colors_donut[:len(by_outcome)],
    autopct="%1.1f%%",
    startangle=90,
    textprops={"color": C_LIGHT, "fontsize": 9},
    pctdistance=0.78,
    wedgeprops=dict(width=0.4, edgecolor=C_DARK, linewidth=2),
)
for t in autotexts:
    t.set_color("white")
    t.set_fontweight("bold")
    t.set_fontsize(9)
ax.set_title("Detection Outcome Distribution", fontsize=13, fontweight="bold")

fig.suptitle("Advanced Analytics", fontsize=20, fontweight="bold", color=C_TEXT, y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f"{IMG_DIR}/05_advanced_analytics.png", dpi=150, facecolor=C_DARK, bbox_inches="tight")
plt.close()
print("Saved: 05_advanced_analytics.png")


# ── 6. Hero Dashboard Banner ──
fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor(C_DARK)
fig.text(0.5, 0.82, "PaySim Fraud Risk Dashboard", fontsize=36, fontweight="bold", color=C_TEXT, ha="center")
fig.text(0.5, 0.72, "Interactive Analytics · 23 Visualizations · 6.3M+ Transactions", fontsize=16, color=C_GRAY, ha="center")

# Bottom stats row
stats = [
    (f"{TOTAL_TX:,}", "Total Transactions", C_BLUE),
    (f"{FRAUD_TX:,}", "Fraud Transactions", C_FRAUD),
    (f"{FRAUD_RATE:.4f}%", "Fraud Rate", C_FRAUD),
    (f"{CAUGHT:,}", "Rule Caught", C_SAFE),
    (f"{RULE_RATE:.4f}%", "Rule Detection Rate", C_ORANGE),
]
for i, (val, label, color) in enumerate(stats):
    x = 0.1 + i * 0.2
    fig.add_artist(plt.Line2D([x, x], [0.55, 0.55], transform=fig.transFigure, color=color, linewidth=3))
    fig.text(x, 0.45, val, fontsize=28, fontweight="bold", color=color, ha="center", va="center")
    fig.text(x, 0.35, label, fontsize=12, color=C_LIGHT, ha="center", va="center")

fig.text(0.5, 0.2, "Built with Python · Streamlit · Plotly · Pandas", fontsize=14, color=C_GRAY, ha="center")
fig.savefig(f"{IMG_DIR}/00_hero_banner.png", dpi=150, facecolor=C_DARK, bbox_inches="tight")
plt.close()
print("Saved: 00_hero_banner.png")

print("\n✅ All 6 showcase images generated successfully!")
print(f"Location: {IMG_DIR}/")
for f in sorted(os.listdir(IMG_DIR)):
    size = os.path.getsize(os.path.join(IMG_DIR, f))
    print(f"  {f} — {size/1024:.0f} KB")
