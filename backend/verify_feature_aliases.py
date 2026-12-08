from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
features = pd.read_csv(ROOT / "feature_data" / "train_features.csv").head(500).copy()
sessions = pd.read_csv(ROOT / "cleaned_data" / "sessions_cleaned.csv")
transactions = pd.read_csv(ROOT / "cleaned_data" / "transactions_cleaned.csv")

ids = features["customer_id"].tolist()
s = sessions[sessions["customer_id"].isin(ids)].copy()
t = transactions[transactions["customer_id"].isin(ids)].copy()

for col in ["session_duration", "pages_viewed", "cart_additions"]:
    s[col] = pd.to_numeric(s[col], errors="coerce")
for col in ["order_value", "items_count", "high_value_flag", "discount_applied"]:
    t[col] = pd.to_numeric(t[col], errors="coerce")

# Match the confirmed pages imputation rule.
s["pages_viewed"] = s["pages_viewed"].fillna(6)

sg = s.groupby("customer_id").agg(
    raw_sessions=("session_id", "count"),
    raw_avg_duration=("session_duration", "mean"),
    raw_total_duration=("session_duration", "sum"),
    raw_avg_pages=("pages_viewed", "mean"),
    raw_total_pages=("pages_viewed", "sum"),
    raw_avg_cart=("cart_additions", "mean"),
    raw_total_cart=("cart_additions", "sum"),
    raw_campaign_sessions=("campaign_id", "count"),
    raw_unique_campaigns=("campaign_id", "nunique"),
)

tg = t.groupby("customer_id").agg(
    raw_transactions=("transaction_id", "count"),
    raw_total_value=("order_value", "sum"),
    raw_avg_value=("order_value", "mean"),
    raw_total_items=("items_count", "sum"),
    raw_avg_items=("items_count", "mean"),
    raw_high_value_count=("high_value_flag", "sum"),
    raw_high_value_rate=("high_value_flag", "mean"),
    raw_discount_rate=("discount_applied", "mean"),
)

df = features.set_index("customer_id").join(sg).join(tg)

checks = [
    ("session_count", "total_sessions", "raw_sessions"),
    ("average_session_duration", "avg_session_duration", "raw_avg_duration"),
    ("average_pages_viewed", "avg_pages_viewed", "raw_avg_pages"),
    ("total_pages_viewed", "total_pages_viewed", "raw_total_pages"),
    ("average_cart_additions", "avg_cart_additions", "raw_avg_cart"),
    ("total_cart_additions", "total_cart_additions", "raw_total_cart"),
    ("transaction_count", "total_transactions", "raw_transactions"),
    ("total_order_value", "total_spend", "raw_total_value"),
    ("average_order_value", "avg_order_value", "raw_avg_value"),
    ("total_items", "total_items", "raw_total_items"),
    ("average_items", "avg_items_per_order", "raw_avg_items"),
    ("high_value_count", "total_high_value_orders", "raw_high_value_count"),
    ("unique_campaigns_seen", "unique_campaigns", "raw_unique_campaigns"),
]

print("=" * 88)
print("ALIAS VERIFICATION AGAINST RAW DATA — SAMPLE OF 500 CUSTOMERS")
print("=" * 88)

for label, existing_col, raw_col in checks:
    if existing_col not in df.columns:
        print(f"{label:30s} | COLUMN MISSING: {existing_col}")
        continue

    a = pd.to_numeric(df[existing_col], errors="coerce")
    b = pd.to_numeric(df[raw_col], errors="coerce")
    valid = a.notna() & b.notna()

    if valid.sum() == 0:
        print(f"{label:30s} | NO COMPARABLE ROWS")
        continue

    matches = np.isclose(a[valid], b[valid], atol=1e-5)
    print(f"{label:30s} | {matches.sum()}/{valid.sum()} match")

print("\nAdditional raw-data coverage:")
print("Sample customers:", len(features))
print("Customers with sessions:", int(df["raw_sessions"].notna().sum()))
print("Customers with transactions:", int(df["raw_transactions"].notna().sum()))
print("\nNo files modified.")
