# Data

The raw PaySim data is not committed to this repository.

## Source

- Dataset: PaySim synthetic mobile-money transactions (Kaggle)
- Licence: CC BY-SA 4.0
- Rows: 6,362,620
- Files: 13 CSV parts (`paysim_part1.csv` ... `paysim_part13.csv`)

## Expected layout

```
data/
├── raw/                 # 13 CSV parts (gitignored)
└── clean/
    └── transactions_clean.parquet   # produced by scripts/clean_data.py (gitignored)
```

## Columns

| Column | Meaning |
|---|---|
| `step` | hour offset (1-744, 31 simulated days) |
| `type` | transaction type (CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER) |
| `amount` | transaction amount |
| `nameOrig` | sender account |
| `oldbalanceOrg` | sender balance before |
| `newbalanceOrig` | sender balance after |
| `nameDest` | receiver account |
| `oldbalanceDest` | receiver balance before |
| `newbalanceDest` | receiver balance after |
| `isFraud` | 1 = fraud |
| `isFlaggedFraud` | 1 = flagged by the built-in rule |

## Getting the data

Download the PaySim dataset from Kaggle and split it into the 13 parts, or copy
the parts from the project Google Drive. Then run:

```bash
python scripts/clean_data.py --raw-dir data/raw --out data/clean/transactions_clean.parquet
```
