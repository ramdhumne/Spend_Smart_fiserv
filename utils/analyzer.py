"""
Expense Analyzer Module for Spend Smart
Categorizes expenses, computes statistics, and detects spending patterns.
"""
import pandas as pd
import numpy as np


def compute_summary(df):
    """Return high-level KPI dict."""
    total = df["Amount"].sum()
    avg_daily = df.groupby(df["Date"].dt.date)["Amount"].sum().mean()
    top_category = df.groupby("Category")["Amount"].sum().idxmax()
    top_merchant = df.groupby("Merchant")["Amount"].sum().idxmax()
    num_transactions = len(df)
    date_range = (df["Date"].max() - df["Date"].min()).days + 1

    return {
        "total_spend": round(total, 2),
        "avg_daily_spend": round(avg_daily, 2),
        "top_category": top_category,
        "top_merchant": top_merchant,
        "num_transactions": num_transactions,
        "date_range_days": date_range,
    }


def category_breakdown(df):
    """Return category-wise spending DataFrame with amount and percentage."""
    grouped = df.groupby("Category")["Amount"].agg(["sum", "count"]).reset_index()
    grouped.columns = ["Category", "Total Spend", "Transactions"]
    grouped["Percentage"] = round(grouped["Total Spend"] / grouped["Total Spend"].sum() * 100, 1)
    grouped = grouped.sort_values("Total Spend", ascending=False).reset_index(drop=True)
    return grouped


def merchant_breakdown(df):
    """Return merchant-wise spending DataFrame."""
    grouped = df.groupby("Merchant")["Amount"].agg(["sum", "count"]).reset_index()
    grouped.columns = ["Merchant", "Total Spend", "Transactions"]
    grouped = grouped.sort_values("Total Spend", ascending=False).reset_index(drop=True)
    return grouped


def daily_spending(df):
    """Return daily spending series."""
    daily = df.groupby(df["Date"].dt.date)["Amount"].sum().reset_index()
    daily.columns = ["Date", "Amount"]
    daily = daily.sort_values("Date")
    return daily


def detect_patterns(df):
    """
    Detect spending patterns and anomalies.
    Returns a list of pattern dicts with type, description, data.
    """
    patterns = []
    total_spend = df["Amount"].sum()
    cat_totals = df.groupby("Category")["Amount"].sum()

    # --- Overspending categories (>30% of total) ---
    for cat, amount in cat_totals.items():
        pct = amount / total_spend * 100
        if pct > 30:
            patterns.append({
                "type": "overspending",
                "category": cat,
                "amount": round(amount, 2),
                "percentage": round(pct, 1),
                "description": f"{cat} accounts for {pct:.1f}% of your total spending (₹{amount:,.0f})",
            })

    # --- Frequent merchant transactions (>8 in the period) ---
    merchant_counts = df.groupby("Merchant")["Amount"].agg(["count", "sum"])
    for merchant, row in merchant_counts.iterrows():
        if row["count"] >= 8:
            patterns.append({
                "type": "frequent_merchant",
                "merchant": merchant,
                "count": int(row["count"]),
                "total": round(row["sum"], 2),
                "description": f"You ordered from {merchant} {int(row['count'])} times, spending ₹{row['sum']:,.0f} total",
            })

    # --- Weekend spending spikes ---
    df_copy = df.copy()
    df_copy["is_weekend"] = df_copy["Date"].dt.dayofweek >= 5
    weekend_spend = df_copy[df_copy["is_weekend"]]["Amount"].sum()
    weekday_spend = df_copy[~df_copy["is_weekend"]]["Amount"].sum()
    weekend_days = df_copy[df_copy["is_weekend"]]["Date"].dt.date.nunique() or 1
    weekday_days = df_copy[~df_copy["is_weekend"]]["Date"].dt.date.nunique() or 1
    avg_weekend = weekend_spend / weekend_days
    avg_weekday = weekday_spend / weekday_days

    if avg_weekend > avg_weekday * 1.3:
        spike_pct = round((avg_weekend / avg_weekday - 1) * 100, 0)
        patterns.append({
            "type": "weekend_spike",
            "avg_weekend": round(avg_weekend, 2),
            "avg_weekday": round(avg_weekday, 2),
            "spike_pct": spike_pct,
            "description": f"Weekend spending is {spike_pct:.0f}% higher than weekdays (₹{avg_weekend:,.0f}/day vs ₹{avg_weekday:,.0f}/day)",
        })

    # --- Outlier transactions (> mean + 2*std) ---
    mean_amt = df["Amount"].mean()
    std_amt = df["Amount"].std()
    threshold = mean_amt + 2 * std_amt
    outliers = df[df["Amount"] > threshold]
    if len(outliers) > 0:
        for _, row in outliers.iterrows():
            patterns.append({
                "type": "outlier",
                "merchant": row["Merchant"],
                "amount": round(row["Amount"], 2),
                "date": row["Date"].strftime("%Y-%m-%d"),
                "category": row["Category"],
                "description": f"Unusually high transaction: ₹{row['Amount']:,.0f} at {row['Merchant']} on {row['Date'].strftime('%b %d')}",
            })

    # --- Subscription detection ---
    sub_keywords = ["netflix", "spotify", "hotstar", "prime", "subscription", "membership", "jio", "airtel"]
    sub_mask = df["Merchant"].str.lower().apply(lambda m: any(k in m for k in sub_keywords))
    sub_df = df[sub_mask]
    if len(sub_df) > 0:
        sub_total = sub_df["Amount"].sum()
        sub_list = sub_df["Merchant"].unique().tolist()
        patterns.append({
            "type": "subscriptions",
            "total": round(sub_total, 2),
            "services": sub_list,
            "count": len(sub_list),
            "description": f"Detected {len(sub_list)} subscription(s) totaling ₹{sub_total:,.0f}/month: {', '.join(sub_list)}",
        })

    return patterns
