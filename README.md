# PaySim Fraud Risk Dashboard

A data-analyst portfolio project: cleaning and validating the PaySim synthetic
mobile-money dataset (6,362,620 transactions), aggregating the fraud signals,
and presenting them in a Google Sheets dashboard with a Power BI build guide for
a desktop report.

- **Google Sheets dashboard:** https://docs.google.com/spreadsheets/d/1ZiFu1WkjgRlbmjdxJ0s2TC4jx606nd1ckzV97oBjsO0/edit
- **GitHub repository:** https://github.com/soumyadip-admin/paysim-fraud-dashboard
- **Portfolio:** https://soumyadip-admin.github.io/data-analyst-portfolio/

## Key results

- 6,362,620 transactions, 0 nulls, 0 exact duplicates. 16 zero-amount rows
  (all fraud `CASH_OUT`) and 11,420 balance-mismatch rows were kept and flagged.
- Fraud: **8,213 cases (0.129%)**, about **12.06 bn** of the **1.144 tn** total
  amount.
- Fraud occurs only in `TRANSFER` (4,097 cases, 0.77%) and `CASH_OUT` (4,116
  cases, 0.18%). `PAYMENT`, `DEBIT` and `CASH_IN` have zero fraud.
- The built-in rule (`isFlaggedFraud`) caught **16 of 8,213** fraud cases
  (0.19%).
- Fraud rate peaks between **2 and 5 AM** (about 10-22%) and is lowest around
  **5-7 PM** (about 0.05%). Fraud counts stay roughly flat, so the rate, not
  the count, is what changes.
- The **1M+ amount band** has the highest fraud rate: **2.07%**.
- Sender balance: `CASH_OUT` fraud rate is 0.34% when the sender balance is not
  emptied vs 0.004% when it is; `TRANSFER` is 1.64% vs 0.001%.

## Repository structure

```
.
├── data/
│   └── README.md              # where the raw data comes from and its license
├── docs/
│   ├── POWER_BI_BUILD_GUIDE.md
│   └── LINKEDIN_ABOUT.md
├── outputs/                   # aggregate CSVs used by the dashboard / Power BI
├── scripts/
│   ├── clean_data.py
│   └── build_aggregates.py
├── .gitignore
├── LICENSE
└── README.md
```

## Reproducing the analysis

The raw PaySim files are not committed (they are large and licensed CC BY-SA
4.0). Put the 13 `paysim_part*.csv` files in `data/raw/`, install the
dependencies, and run:

```bash
pip install pandas pyarrow
python scripts/clean_data.py --raw-dir data/raw --out data/clean/transactions_clean.parquet
python scripts/build_aggregates.py --input data/clean/transactions_clean.parquet --out-dir outputs
```

The `outputs/` directory in this repository is the verified aggregate set that
the Google Sheets dashboard and the Power BI guide use.

## Dashboard

Open the Google Sheets dashboard:
https://docs.google.com/spreadsheets/d/1ZiFu1WkjgRlbmjdxJ0s2TC4jx606nd1ckzV97oBjsO0/edit

Tabs: Dashboard (KPI cards, key findings, 5 charts, sparklines), KPI, By_Type,
By_Hour, By_Day, Amount_Band, Detection, Sender_Pattern, Data_Quality,
Contents, and analysis tabs 01-09.

## Power BI

See [`docs/POWER_BI_BUILD_GUIDE.md`](docs/POWER_BI_BUILD_GUIDE.md) for the
page-by-page build, DAX measures, and visual design rules. The guide uses the
small aggregate CSVs in `outputs/`.

## Data and license

- Data: PaySim synthetic mobile-money dataset (Kaggle), 6,362,620 rows.
  Licensed **CC BY-SA 4.0**.
- Code: **MIT** (see `LICENSE`). The dataset itself is not covered by the MIT
  license.

## Author

Soumyadip Sarkar - Data Analyst, Bengaluru.
