from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
CLEAN = ROOT / "cleaned_data"
FEATURES = ROOT / "feature_data"

def read_csv(name, folder):
    path = folder / name
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)

print("=" * 72)
print("FEATURE FORMULA VALIDATION - RAW DATA VS EXISTING TABLE")
print("=" * 72)

train = read_csv("train_features.csv", FEATURES)
customers = read_csv("customers_cleaned.csv", CLEAN)
sessions = read_csv("sessions_cleaned.csv", CLEAN)
transactions = read_csv("transactions_cleaned.csv", CLEAN)

# Use a fixed sample for a reproducible, quicker audit.
sample_ids = train["customer_id"].head(500).tolist()
expected = train.set_index("customer_id").loc[sample_ids]

print("Sample customers:", len(sample_ids))
print("Raw session rows loaded:", len(sessions))
print("Raw transaction rows loaded:", len(transactions))

s = sessions[sessions["customer_id"].isin(sample_ids)].copy()
t = transactions[transactions["customer_id"].isin(sample_ids)].copy()

# Recompute common session aggregates from source columns.
s["bounce_num"] = pd.to_numeric(s["bounce_flag"], errors="coerce")
session_agg = s.groupby("customer_id").agg(
    calc_total_sessions=("session_id", "count"),
    calc_avg_session_duration=("session_duration", "mean"),
    calc_total_pages_viewed=("pages_viewed", "sum"),
    calc_avg_pages_viewed=("pages_viewed", "mean"),
    calc_total_cart_additions=("cart_additions", "sum"),
    calc_bounce_rate=("bounce_num", "mean"),
)

# Recompute common transaction aggregates from source columns.
t["order_value_num"] = pd.to_numeric(t["order_value"], errors="coerce")
t["items_num"] = pd.to_numeric(t["items_count"], errors="coerce")
t["discount_num"] = pd.to_numeric(t["discount_applied"], errors="coerce")
t["high_value_num"] = pd.to_numeric(t["high_value_flag"], errors="coerce")

transaction_agg = t.groupby("customer_id").agg(
    calc_total_transactions=("transaction_id", "count"),
    calc_total_spend=("order_value_num", "sum"),
    calc_avg_order_value=("order_value_num", "mean"),
    calc_max_order_value=("order_value_num", "max"),
    calc_total_items=("items_num", "sum"),
    calc_avg_items_per_order=("items_num", "mean"),
    calc_discount_rate=("discount_num", "mean"),
    calc_high_value_order_rate=("high_value_num", "mean"),
)

checks = [
    ("total_sessions", session_agg, "calc_total_sessions"),
    ("avg_session_duration", session_agg, "calc_avg_session_duration"),
    ("total_pages_viewed", session_agg, "calc_total_pages_viewed"),
    ("avg_pages_viewed", session_agg, "calc_avg_pages_viewed"),
    ("total_cart_additions", session_agg, "calc_total_cart_additions"),
    ("bounce_rate", session_agg, "calc_bounce_rate"),
    ("total_transactions", transaction_agg, "calc_total_transactions"),
    ("total_spend", transaction_agg, "calc_total_spend"),
    ("avg_order_value", transaction_agg, "calc_avg_order_value"),
    ("max_order_value", transaction_agg, "calc_max_order_value"),
    ("total_items", transaction_agg, "calc_total_items"),
    ("avg_items_per_order", transaction_agg, "calc_avg_items_per_order"),
    ("discount_rate", transaction_agg, "calc_discount_rate"),
    ("high_value_order_rate", transaction_agg, "calc_high_value_order_rate"),
]

print("\nCOMPARISON RESULTS")
print("-" * 72)

for existing_col, calculated_df, calculated_col in checks:
    if existing_col not in expected.columns:
        print(f"{existing_col}: EXISTING COLUMN MISSING")
        continue

    actual = expected[existing_col].astype(float)
    calculated = calculated_df[calculated_col].reindex(sample_ids).fillna(0).astype(float)

    difference = (actual - calculated).abs()
    exact = np.isclose(actual, calculated, rtol=1e-5, atol=1e-5)

    print(
        f"{existing_col:28} "
        f"matches={int(exact.sum()):3}/{len(sample_ids)} "
        f"max_abs_difference={difference.max():.6f}"
    )

print("\nNOTE:")
print("- Missing activity is treated as zero only for comparison.")
print("- This checks aggregate formulas on a 500-customer sample.")
print("- It does not establish the original model's full training pipeline.")
print("- No files modified.")
