# Power BI Build Guide: PaySim Fraud Risk Dashboard

This guide shows how to build the report in Power BI Desktop (version 2.161.x or
later). It uses the CSV files in `outputs/`, which are small enough to load
directly.

> Note: this version of the guide is aligned with the aggregate CSVs shipped in
> `outputs/`. Earlier drafts also referenced a receiver-type table and a top-20
> receiver table; those are not part of this snapshot.

## 1. Data sources

| File | Use |
|---|---|
| `outputs/kpi_summary.csv` | KPI cards |
| `outputs/fraud_by_type.csv` | Fraud rate by transaction type |
| `outputs/fraud_by_hour.csv` | Hour-of-day pattern |
| `outputs/fraud_by_day.csv` | Fraud per simulated day |
| `outputs/fraud_by_amount_band.csv` | Amount bands |
| `outputs/detection_outcomes.csv` | Rule (isFlaggedFraud) caught vs missed |
| `outputs/sender_zero_balance_pattern.csv` | Sender-balance-zero pattern |
| `outputs/data_quality_report.csv` | Data quality card / table |

Optional: to use the full 6.36M-row fact table, load
`data/clean/transactions_clean.parquet`. This works in Power BI, but use the
**Import** mode and expect a large model. The aggregate CSVs are enough for this
report.

**Get data:** Home > Get data > Text/CSV, pick each file, then Transform data >
Close & Apply. Set the column types in Power Query:

- `transactions`, `fraud_transactions`, `total_amount`, `fraud_amount`: Whole
  number or Decimal.
- `fraud_rate_pct`: Decimal number.
- `hour_of_day`, `sim_day`: Whole number.

## 2. Data model

PaySim data is one table of transactions with no dimension tables, so the
aggregate CSVs stay independent. Do not create relationships between them.

Create a **Measures** table (Enter data > name it `_Measures` > Load), then add
the DAX below to it.

## 3. DAX measures

```DAX
Total Transactions = SUM ( kpi_summary[total_transactions] )

Fraud Transactions = SUM ( kpi_summary[fraud_transactions] )

Fraud Rate % =
DIVIDE ( [Fraud Transactions], [Total Transactions] ) * 100

Fraud Amount = SUM ( kpi_summary[fraud_amount] )

Fraud Amount Share % =
DIVIDE ( [Fraud Amount], SUM ( kpi_summary[total_amount] ) ) * 100

Rule Catch Rate % =
DIVIDE (
    CALCULATE ( SUM ( detection_outcomes[transactions] ), detection_outcomes[detection_outcome] = "Caught (flagged)" ),
    [Fraud Transactions]
) * 100

Rule Missed Transactions =
CALCULATE ( SUM ( detection_outcomes[transactions] ), detection_outcomes[detection_outcome] <> "Caught (flagged)" )

Fraud Rate (Type) =
DIVIDE ( SUM ( fraud_by_type[fraud_transactions] ), SUM ( fraud_by_type[transactions] ) ) * 100
```

Check the column names against the CSV headers after loading. If a column is
named differently, rename it in Power Query so the DAX matches.

## 4. Report pages

### Page 1: Executive Overview

- **Cards (top row):** Total Transactions, Fraud Transactions, Fraud Rate %,
  Fraud Amount, Rule Catch Rate %.
- **Clustered column chart:** Axis = `transaction_type`, Values = `Fraud Rate
  (Type)`. Title: "Fraud rate by transaction type". Insight: only TRANSFER and
  CASH_OUT carry fraud.
- **Donut chart:** Legend = `transaction_type`, Values = `fraud_transactions`.
  Title: "Share of fraud by type".
- **Slicer:** `transaction_type` (dropdown).

### Page 2: Time Patterns

- **Line chart:** Axis = `hour_of_day`, Values = `fraud_rate_pct`. Title:
  "Fraud rate by hour (simulated)". Insight: the rate peaks at 2 to 5 AM, when
  legitimate volume is low.
- **Combo chart:** Axis = `hour_of_day`, columns = `transactions`, line =
  `fraud_rate_pct` on a secondary axis. Title: "Volume vs fraud rate".
- **Column chart:** Axis = `sim_day`, Values = `fraud_transactions`. Title:
  "Fraud per simulated day".

### Page 3: Amount and Detection

- **Column chart:** Axis = `amount_band` (sorted 1 to 5), Values =
  `fraud_rate_pct`. Insight: the 1M+ band has the highest rate.
- **Column chart:** Axis = `detection_outcome`, Values = `transactions`. Title:
  "Built-in rule vs actual fraud".
- **Card:** Rule Catch Rate %. Callout: "The built-in rule (flags transfers
  over 200K) catches only about 0.2% of fraud."

### Page 4: Behavioural Signals

- **Clustered bar chart:** Axis = `transaction_type`, legend =
  `sender_zero_balance_flag`, Values = `fraud_rate_pct`. Title: "Fraud rate by
  sender-balance-zero flag". Use `sender_zero_balance_pattern`.
- **Text box:** Explain the flag. It is 1 when the sender balance is zero before
  and after the transaction. Fraud is much more common when the flag is 0, so
  the flag is more useful as a contrast than as a warning sign on its own.

### Page 5: Data Quality and Method

- **Table:** `data_quality_report` (all rows).
- **Text box:** Summarise the steps in the README. Include the 16 zero-amount
  rows and the 11,420 balance mismatches.

## 5. Visual design rules

- Theme: use a dark navy header bar with a single accent colour (for example
  #E4572E for fraud). Keep the rest of the report neutral.
- Every page gets a title, a one-line subtitle, and a source note.
- Use the same number format everywhere: fraud rate with 2 decimal places,
  counts with thousands separators.
- Sort categories by value, not alphabetically, unless the axis is ordered
  (hour, amount band).
- Remove gridlines and legends where the chart has one series.

## 6. Publishing

1. File > Save As `PaySim_Fraud_Risk_Dashboard.pbix` in `docs/`.
2. Upload to Power BI Service (optional) and publish to a workspace.
3. Export a PDF or PNG of each page to `docs/screenshots/` and add them to the
   README.

## 7. Checklist before sharing

- [ ] All measures return values (no blank cards).
- [ ] The rule-catch and fraud-rate numbers match the Google Sheets dashboard.
- [ ] Each page has a source note.
- [ ] The report opens without errors after a refresh.
