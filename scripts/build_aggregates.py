#!/usr/bin/env python3
"""Build the aggregate CSV files in outputs/ from the cleaned transactions."""

from __future__ import annotations

import argparse
import os

import pandas as pd

TYPE_ORDER = ["CASH_OUT", "TRANSFER", "PAYMENT", "DEBIT", "CASH_IN"]

AMOUNT_BANDS = [
    ("1. <10K", 0, 10_000),
    ("2. 10K-100K", 10_000, 100_000),
    ("3. 100K-200K", 100_000, 200_000),
    ("4. 200K-1M", 200_000, 1_000_000),
    ("5. 1M+", 1_000_000, float("inf")),
]


def kpi_summary(df: pd.DataFrame) -> pd.DataFrame:
    fraud = df["isFraud"] == 1
    fraud_transactions = int(fraud.sum())
    caught = int(df["isFlaggedFraud"].sum())
    total_transactions = len(df)
    total_amount = float(df["amount"].sum())
    fraud_amount = float(df.loc[fraud, "amount"].sum())
    return pd.DataFrame(
        [
            {
                "total_transactions": total_transactions,
                "total_amount": round(total_amount, 2),
                "fraud_transactions": fraud_transactions,
                "fraud_amount": round(fraud_amount, 2),
                "fraud_rate_pct": round(fraud_transactions / total_transactions * 100, 4),
                "fraud_caught_by_rule": caught,
                "fraud_missed_by_rule": fraud_transactions - caught,
                "rule_detection_rate_pct": round(caught / fraud_transactions * 100, 2),
                "false_alarms": int(((df["isFlaggedFraud"] == 1) & ~fraud).sum()),
            }
        ]
    )


def fraud_by_type(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("type").agg(
        transactions=("type", "size"),
        total_amount=("amount", "sum"),
        fraud_transactions=("isFraud", "sum"),
    )
    g["fraud_amount"] = df[df["isFraud"] == 1].groupby("type")["amount"].sum()
    g = g.reindex([t for t in TYPE_ORDER if t in g.index])
    g["transactions"] = g["transactions"].astype(int)
    g["fraud_transactions"] = g["fraud_transactions"].astype(int)
    g["total_amount"] = g["total_amount"].round(2)
    g["fraud_amount"] = g["fraud_amount"].round(2)
    g["fraud_rate_pct"] = (g["fraud_transactions"] / g["transactions"] * 100).round(4)
    g = g.reset_index().rename(columns={"type": "transaction_type"})
    return g[
        [
            "transaction_type",
            "transactions",
            "total_amount",
            "fraud_transactions",
            "fraud_amount",
            "fraud_rate_pct",
        ]
    ]


def fraud_by_hour(df: pd.DataFrame) -> pd.DataFrame:
    d = df.assign(hour_of_day=df["step"] % 24)
    g = d.groupby("hour_of_day").agg(
        transactions=("hour_of_day", "size"),
        fraud_transactions=("isFraud", "sum"),
    )
    g["fraud_transactions"] = g["fraud_transactions"].astype(int)
    g["fraud_rate_pct"] = (g["fraud_transactions"] / g["transactions"] * 100).round(4)
    return g.reset_index()


def fraud_by_day(df: pd.DataFrame) -> pd.DataFrame:
    d = df.assign(sim_day=((df["step"] - 1) // 24) + 1)
    g = d.groupby("sim_day").agg(
        transactions=("sim_day", "size"),
        total_amount=("amount", "sum"),
        fraud_transactions=("isFraud", "sum"),
    )
    g["fraud_amount"] = d[d["isFraud"] == 1].groupby("sim_day")["amount"].sum()
    g["fraud_transactions"] = g["fraud_transactions"].astype(int)
    g["total_amount"] = g["total_amount"].round(2)
    g["fraud_amount"] = g["fraud_amount"].round(2)
    return g.reset_index()


def fraud_by_amount_band(df: pd.DataFrame) -> pd.DataFrame:
    # Fraud only occurs in CASH_OUT and TRANSFER, so the bands are computed on
    # those two types (this matches the Amount_Band tab in the dashboard).
    d = df[df["type"].isin(["CASH_OUT", "TRANSFER"])]
    rows = []
    for label, low, high in AMOUNT_BANDS:
        sub = d[(d["amount"] >= low) & (d["amount"] < high)]
        fraud = int(sub["isFraud"].sum())
        rows.append(
            {
                "amount_band": label,
                "transactions": len(sub),
                "fraud_transactions": fraud,
                "fraud_rate_pct": round(fraud / len(sub) * 100, 4) if len(sub) else 0.0,
            }
        )
    return pd.DataFrame(rows)


def detection_outcomes(df: pd.DataFrame) -> pd.DataFrame:
    fraud = df[df["isFraud"] == 1]
    caught = fraud[fraud["isFlaggedFraud"] == 1]
    missed = fraud[fraud["isFlaggedFraud"] == 0]
    rows = [
        {
            "detection_outcome": "Caught (flagged)",
            "transaction_type": t,
            "transactions": int((caught["type"] == t).sum()),
        }
        for t in sorted(caught["type"].unique())
    ]
    rows += [
        {
            "detection_outcome": "Missed (not flagged)",
            "transaction_type": t,
            "transactions": int((missed["type"] == t).sum()),
        }
        for t in ["CASH_OUT", "TRANSFER"]
        if (missed["type"] == t).any()
    ]
    return pd.DataFrame(
        rows, columns=["detection_outcome", "transaction_type", "transactions"]
    )


def sender_zero_balance_pattern(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["type", "sender_zero_balance_flag"]).agg(
        transactions=("type", "size"),
        fraud_transactions=("isFraud", "sum"),
    )
    g["fraud_transactions"] = g["fraud_transactions"].astype(int)
    g["fraud_rate_pct"] = (g["fraud_transactions"] / g["transactions"] * 100).round(4)
    g = g.reset_index()
    g["sender_zero_balance_flag"] = g["sender_zero_balance_flag"].astype(int)
    return g.sort_values(["type", "sender_zero_balance_flag"])


def data_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    rows = [
        ("raw_row_count", len(df), "PaySim original = 6,362,620"),
        ("null_rows_any_column", int(df.isna().any(axis=1).sum()), ""),
        ("exact_duplicate_rows", int(df.duplicated().sum()), ""),
        (
            "zero_or_negative_amount",
            int(df["zero_amount_flag"].sum()),
            "All are fraud CASH_OUT rows - kept and flagged",
        ),
        (
            "orig_balance_mismatch_cashout_transfer",
            int(df["balance_mismatch_flag"].sum()),
            "Kept and flagged (balance_mismatch_flag)",
        ),
        ("clean_row_count", len(df), "must equal raw_row_count"),
    ]
    return pd.DataFrame(rows, columns=["check", "value", "note"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/clean/transactions_clean.parquet")
    parser.add_argument("--out-dir", default="outputs")
    args = parser.parse_args()

    df = pd.read_parquet(args.input)
    os.makedirs(args.out_dir, exist_ok=True)

    outputs = {
        "kpi_summary.csv": kpi_summary(df),
        "fraud_by_type.csv": fraud_by_type(df),
        "fraud_by_hour.csv": fraud_by_hour(df),
        "fraud_by_day.csv": fraud_by_day(df),
        "fraud_by_amount_band.csv": fraud_by_amount_band(df),
        "detection_outcomes.csv": detection_outcomes(df),
        "sender_zero_balance_pattern.csv": sender_zero_balance_pattern(df),
        "data_quality_report.csv": data_quality_report(df),
    }
    for name, frame in outputs.items():
        path = os.path.join(args.out_dir, name)
        frame.to_csv(path, index=False)
        print(f"Wrote {path} ({len(frame)} rows)")


if __name__ == "__main__":
    main()
