# PaySim Fraud Risk Dashboard — Power BI Auto-Pilot Build Guide

This guide takes you from **zero to a finished, published dashboard** by pasting
three blocks and clicking through a short checklist. You do **not** need to write
DAX or M yourself — everything is pre-written in this folder.

## What you need
- [Power BI Desktop](https://www.microsoft.com/download/details.aspx?id=5359) installed (Windows or Mac).
- The 8 CSV files from the repo's `outputs/` folder, copied to a local path, e.g. `C:\paysim\outputs\`.

## The three paste blocks (in `this folder`)
| File | What it is | When you use it |
|------|------------|-----------------|
| `queries.m` | Power Query (M) — connects Power BI to each CSV | Step 2 |
| `measures.dax` | All DAX calculations (KPIs, rates, cumulative) | Step 3 |
| This file | Click-by-click runbook | now |

---

## Step 1 — Open a blank report
1. Launch **Power BI Desktop**.
2. On the start screen, choose **Get Data** → **Blank** (or just open a blank file).
3. Save the file somewhere as `PaySim_Fraud_Dashboard.pbix`.

## Step 2 — Load the 8 CSVs (fastest path: folder import)
**Option A — folder import (recommended, ~30 seconds):**
1. **Home** → **Get Data** → **From File** → **From Folder**.
2. Point it at your `C:\paysim\outputs\` folder.
3. Power BI lists all 8 CSVs. Click **Load** (not "Combine"). It creates one
   query per CSV automatically. Done — skip to Step 3.

**Option B — blank query + Advanced Editor (if you prefer explicit control):**
1. **Home** → **Get Data** → **Blank Query**.
2. In **Query Settings**, rename the query to `kpi_summary`.
3. **Home** → **Advanced Editor** → paste the `kpi_summary` block from
   `queries.m` → replace the path with your real path → **Done**.
4. Repeat for each of the other 7 blocks (rename each query to match its CSV
   name: `fraud_by_type`, `fraud_by_hour`, `fraud_by_day`, `fraud_by_amount_band`,
   `detection_outcomes`, `sender_zero_balance_pattern`, `data_quality_report`).

## Step 3 — Paste all DAX measures
1. Go to the **Data** view (bottom-left).
2. In the **Fields** pane, right-click any table → **New Measure**.
3. Open `measures.dax`, copy the **entire** file, and paste it into the formula
   bar. Power BI accepts multiple measures in one paste and creates them all.
4. Press **Enter**. You now have all ~25 measures.

## Step 4 — Build the 5 pages
Copy this layout page by page. All visuals use the measures from Step 3.

### Page 1 — **Dashboard** (the exec summary)
| Visual | Field | Notes |
|--------|-------|-------|
| 4 KPI cards | `Total Transactions`, `Fraud Rate %`, `Fraud Caught by Rule`, `Rule Detection Rate %` | Set format: rates as %, counts as whole numbers |
| Stacked column chart | X = `transaction_type` (from `fraud_by_type`), Y = `Type Fraud Transactions` | Split by type |
| Line chart | X = `sim_day` (from `fraud_by_day`), Y = `Cumulative Fraud` | Shows fraud building over 31 days |
| Table | `fraud_by_type` columns + `Type Fraud Rate %` | Apply conditional format: highlight `Type Fraud Rate %` red when above `Fraud Rate %` |

### Page 2 — **Fraud by Type & Amount Band**
- Bar chart: `transaction_type` vs `Type Fraud Rate %` (sorted descending).
- Bar chart: `amount_band` (from `fraud_by_amount_band`) vs `Band Fraud Rate %`.
- Table: full `fraud_by_type` and `fraud_by_amount_band`.

### Page 3 — **Temporal (Hour & Day)**
- Line/column combo: `hour_of_day` vs `Hour Fraud Rate %` (line) and
  `Hour Transactions` (columns, secondary axis) — shows the 2–4 AM spike.
- Line chart: `sim_day` vs `Day Fraud Transactions` (daily fluctuation).
- Line chart: `sim_day` vs `Cumulative Fraud` (steady climb to 8,213).

### Page 4 — **Detection & Sender Pattern**
- Column chart: `detection_outcome` vs `transactions` (Caught vs Missed).
- Stacked column: `transaction_type` vs `Sender Fraud Transactions`, split by
  `sender_zero_balance_flag`.
- Table: `sender_zero_balance_pattern` and `detection_outcomes`.
- Callout: `Detection Caught`, `Detection Missed`, `False Alarms`.

### Page 5 — **Data Quality**
- Table: full `data_quality_report` (all 6 checks with values).
- A card or text box summarizing: 0 nulls, 0 duplicates, 16 zero-amount rows
  (all fraud CASH_OUT, kept+flagged), 11,420 balance mismatches (kept+flagged).

## Step 5 — Format & polish (2 minutes)
- **Page 1**: set the report theme, pick a clean font.
- Right-click each rate measure → **Show as** → **Percentage** where relevant
  (the CSV already stores values like `0.1291` = 0.1291%; format as percentage
  with 2–4 decimals).
- Turn off gridlines (**View** → **Gridlines** off) for a clean look.

## Step 6 — Publish
1. **File** → **Save** (saves the `.pbix`).
2. **File** → **Publish** → choose your **Power BI service** workspace.
3. Once published, you can pin the Page 1 "Dashboard" as a **filter-less
   featured** view so viewers land on the summary.

---

## Quick troubleshooting
- **"Table not found"** in a measure: Power BI may have renamed the query. In the
  **Data** view, confirm each query name matches the table name in `measures.dax`
  (e.g. `fraud_by_type`). Rename in **Query Settings** if needed.
- **Rates showing as huge numbers**: the CSV stores `0.1291` meaning 0.1291%.
  Format the visual as **Percentage** (decimal places = 4) — do *not* multiply.
- **Wrong folder path**: reopen the query, edit source, point to the real
  `outputs\` path.
- **Slow refresh**: these are tiny CSVs; refresh is instant. No data model
  optimization needed.

## Expected result
A 5-page dashboard that reproduces the verified Google Sheets analysis:
6,362,620 transactions, 8,213 fraud (0.1291%), TRANSFER the worst type (0.7688%),
fraud peaking 2–4 AM, the 1M+ amount band most at risk, and only 16/8,213
transactions caught by the rule (0.19% detection rate).
