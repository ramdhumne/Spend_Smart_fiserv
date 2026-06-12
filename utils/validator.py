"""
CSV Validation Module for Spend Smart
Handles file parsing, schema validation, and data cleaning.
"""
import pandas as pd
from datetime import datetime

REQUIRED_COLUMNS = {"Date", "Merchant", "Amount", "Category"}


def validate_csv(uploaded_file):
    """
    Validates an uploaded CSV file and returns cleaned DataFrame + report.
    Returns: (df, report_dict) or (None, report_dict) on failure.
    """
    report = {
        "status": "success",
        "filename": uploaded_file.name,
        "errors": [],
        "warnings": [],
        "rows_total": 0,
        "rows_valid": 0,
        "rows_dropped": 0,
        "missing_values": 0,
    }

    # --- Parse CSV ---
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        report["status"] = "error"
        report["errors"].append(f"Failed to parse CSV: {e}")
        return None, report

    report["rows_total"] = len(df)

    # --- Check required columns ---
    df.columns = df.columns.str.strip()
    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        report["status"] = "error"
        report["errors"].append(f"Missing columns: {', '.join(missing_cols)}")
        return None, report

    # --- Trim whitespace ---
    for col in ["Merchant", "Category"]:
        df[col] = df[col].astype(str).str.strip()

    # --- Handle missing values ---
    missing_count = df[list(REQUIRED_COLUMNS)].isnull().sum().sum()
    report["missing_values"] = int(missing_count)
    if missing_count > 0:
        report["warnings"].append(f"{missing_count} missing value(s) found – rows dropped.")
    df = df.dropna(subset=list(REQUIRED_COLUMNS))

    # --- Validate dates ---
    def try_parse_date(val):
        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y"):
            try:
                return datetime.strptime(str(val).strip(), fmt)
            except ValueError:
                continue
        return None

    df["_parsed_date"] = df["Date"].apply(try_parse_date)
    bad_dates = df["_parsed_date"].isnull().sum()
    if bad_dates > 0:
        report["warnings"].append(f"{bad_dates} row(s) with invalid date format – dropped.")
    df = df[df["_parsed_date"].notnull()]
    df["Date"] = df["_parsed_date"]
    df.drop(columns=["_parsed_date"], inplace=True)

    # --- Validate amounts ---
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    bad_amounts = df["Amount"].isnull().sum()
    if bad_amounts > 0:
        report["warnings"].append(f"{bad_amounts} row(s) with non-numeric amount – dropped.")
    df = df[df["Amount"].notnull()]

    negative = (df["Amount"] < 0).sum()
    if negative > 0:
        report["warnings"].append(f"{negative} negative amount(s) converted to positive.")
        df["Amount"] = df["Amount"].abs()

    # --- Finalize ---
    df = df.reset_index(drop=True)
    report["rows_valid"] = len(df)
    report["rows_dropped"] = report["rows_total"] - report["rows_valid"]

    if len(df) == 0:
        report["status"] = "error"
        report["errors"].append("No valid transactions after cleaning.")
        return None, report

    return df, report
