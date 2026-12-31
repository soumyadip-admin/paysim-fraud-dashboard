// =============================================================================
// PaySim Fraud Risk Dashboard — Power Query (M) Source Scripts
// =============================================================================
// One block per CSV. In Power BI Desktop:
//   Home -> Get Data -> Blank Query -> Advanced Editor -> paste a block ->
//   replace the path -> Name (in the Query Settings pane) -> Load.
//
// Replace "C:\paysim\outputs\" with the real path to your outputs folder.
// Encoding 65001 = UTF-8. Types are inferred automatically.
// =============================================================================


// --- 1. kpi_summary ---------------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\kpi_summary.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 2. fraud_by_type ------------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\fraud_by_type.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 3. fraud_by_hour ------------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\fraud_by_hour.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 4. fraud_by_day -------------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\fraud_by_day.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 5. fraud_by_amount_band ----------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\fraud_by_amount_band.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 6. detection_outcomes -------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\detection_outcomes.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 7. sender_zero_balance_pattern ---------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\sender_zero_balance_pattern.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// --- 8. data_quality_report ----------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\paysim\outputs\data_quality_report.csv"),
        [Delimiter = ",", ColumnNames = true, Encoding = 65001]
    )
in
    Source


// =============================================================================
// ALTERNATIVE — load the whole folder at once:
//   Home -> Get Data -> Folder -> point to C:\paysim\outputs\
//   Power BI will list all 8 files. Because the schemas differ, choose
//   "Load" (not "Combine") and it creates one query per CSV automatically.
//   This is the fastest path — no M pasting needed at all.
// =============================================================================
