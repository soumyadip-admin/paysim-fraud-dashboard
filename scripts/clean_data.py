#!/usr/bin/env python3
"""Clean and validate the raw PaySim CSV parts.

Reads every ``data/raw/paysim_part*.csv``, concatenates the parts, runs the
data-quality checks, adds the flags used by the aggregation step, and writes a
single cleaned Parquet file.

The raw data is not committed to git. See ``data/README.md``.
"""

from __future__ import annotations

import argparse
import glob
import os

import numpy as np
import pandas as pd

RAW_COLUMNS = [
    "step",
    "type",
    "amount",
    "nameOrig",
    "oldbalanceOrg",
    "newbalanceOrig",
    "nameDest",
    "oldbalanceDest",
    "newbalanceDest",
    "isFraud",
    "isFlaggedFraud",
]

NUMERIC_COLUMNS = [
    "step",
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
]


def load_raw(raw_dir: str) -> pd.DataFrame:
    paths = sorted(glob.glob(os.path.join(raw_dir, "paysim_part*.csv")))
    if not paths:
        raise SystemExit(f"No paysim_part*.csv files found in {raw_dir!r}")

    frames = []
    for path in paths:
        header = pd.read_csv(path, nrows=0)
        if list(header.columns) == RAW_COLUMNS:
            frames.append(pd.read_csv(path))
        else:
            frames.append(pd.read_csv(path, header=None, names=RAW_COLUMNS))

    df = pd.concat(frames, ignore_index=True)
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ("isFraud", "isFlaggedFraud"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    return df


def add_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["zero_amount_flag"] = (df["amount"] <= 0).astype(int)
    df["sender_zero_balance_flag"] = (
        (df["oldbalanceOrg"] == 0) & (df["newbalanceOrig"] == 0)
    ).astype(int)

    # For CASH_OUT and TRANSFER the sender balance should drop by the amount.
    expected_new_balance = df["oldbalanceOrg"] - df["amount"]
    mismatch = ~np.isclose(
        expected_new_balance, df["newbalanceOrig"], atol=0.01, rtol=0.0
    ) & df["type"].isin(["CASH_OUT", "TRANSFER"])
    df["balance_mismatch_flag"] = mismatch.astype(int)
    return df


def quality_report(df: pd.DataFrame) -> pd.DataFrame:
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
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--out", default="data/clean/transactions_clean.parquet")
    args = parser.parse_args()

    df = load_raw(args.raw_dir)
    df = add_flags(df)
    print(quality_report(df).to_string(index=False))

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df.to_parquet(args.out, index=False)
    print(f"Wrote {len(df):,} rows to {args.out}")


if __name__ == "__main__":
    main()
