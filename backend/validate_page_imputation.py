from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
train = pd.read_csv(ROOT / "feature_data" / "train_features.csv").head(500).copy()
sessions = pd.read_csv(ROOT / "cleaned_data" / "sessions_cleaned.csv")
transactions = pd.read_csv(ROOT / "cleaned_data" / "transactions_cleaned.csv")

ids = train["customer_id"].tolist()
s = sessions[sessions["customer_id"].isin(ids)].copy()
t = transactions[transactions["customer_id"].isin(ids)].copy()

# Test whether missing pages were imputed with 6 before aggregation.
s["pages_num"] = pd.to_numeric(s["pages_viewed"], errors="coerce")
s["pages_fill6"] = s["pages_num"].fillna(6)

page_agg = s.groupby("customer_id").agg(
    pages_sum_fill6=("pages_fill6", "sum"),
    pages_mean_fill6=("pages_fill6", "mean"),
    sessions_count=("session_id", "count"),
)

check = train.set_index("customer_id").join(page_agg)
print("=" * 72)
print("PAGE IMPUTATION VALIDATION")
print("=" * 72)

sum_match = np.isclose(
    check["total_pages_viewed"], check["pages_sum_fill6"], atol=1e-5
)
mean_match = np.isclose(
    check["avg_pages_viewed"], check["pages_mean_fill6"], atol=1e-5
)
print(f"total_pages_viewed matches after fillna(6): {sum_match.sum()}/500")
print(f"avg_pages_viewed matches after fillna(6): {mean_match.sum()}/500")

# Check whether high-value rate = high-value order count / transaction count.
t["high_value_num"] = pd.to_numeric(t["high_value_flag"], errors="coerce")
raw_counts = t.groupby("customer_id").agg(
    raw_transaction_count=("transaction_id", "count"),
    raw_high_value_count=("high_value_num", "sum"),
    raw_high_value_rate=("high_value_num", "mean"),
)

check2 = train.set_index("customer_id").join(raw_counts)
check2["derived_rate"] = (
    check2["total_high_value_orders"] /
    check2["total_transactions"].replace(0, np.nan)
)
valid = check2["raw_transaction_count"].fillna(0) > 0
rate_match = np.isclose(
    check2.loc[valid, "derived_rate"],
    check2.loc[valid, "raw_high_value_rate"],
    atol=1e-5,
    equal_nan=True,
)

print("\n" + "=" * 72)
print("HIGH-VALUE RATE VALIDATION")
print("=" * 72)
print(f"Customers with transactions: {int(valid.sum())}")
print(f"Derived rate matches raw transaction rate: {rate_match.sum()}/{int(valid.sum())}")

print("\nFirst mismatches, if any:")
bad = check.loc[~(sum_match & mean_match),
                ["total_pages_viewed", "pages_sum_fill6",
                 "avg_pages_viewed", "pages_mean_fill6"]]
print(bad.head(10).to_string() if len(bad) else "None")

print("\nValidation only; no files modified.")
