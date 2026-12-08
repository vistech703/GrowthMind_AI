from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
FEATURES = ROOT / "feature_data"
CLEAN = ROOT / "cleaned_data"

train = pd.read_csv(FEATURES / "train_features.csv")
sessions = pd.read_csv(CLEAN / "sessions_cleaned.csv")
transactions = pd.read_csv(CLEAN / "transactions_cleaned.csv")

sample = train.head(500).copy()
ids = sample["customer_id"].tolist()
s = sessions[sessions["customer_id"].isin(ids)].copy()

# Independently calculate possible page aggregations.
s["pages_num"] = pd.to_numeric(s["pages_viewed"], errors="coerce")
g = s.groupby("customer_id").agg(
    raw_session_count=("session_id", "count"),
    raw_pages_sum=("pages_num", lambda x: x.sum(min_count=1)),
    raw_pages_mean=("pages_num", "mean"),
    pages_non_null=("pages_num", "count"),
    pages_null=("pages_num", lambda x: x.isna().sum()),
)

sample = sample.set_index("customer_id")
comparison = sample.join(g, how="left")

for c in ["raw_session_count", "raw_pages_sum", "pages_non_null",
          "pages_null"]:
    comparison[c] = comparison[c].fillna(0)

comparison["raw_pages_sum"] = comparison["raw_pages_sum"].fillna(0)
comparison["raw_pages_mean"] = comparison["raw_pages_mean"].fillna(0)

comparison["total_pages_diff"] = (
    comparison["total_pages_viewed"] - comparison["raw_pages_sum"]
).abs()

comparison["avg_pages_diff"] = (
    comparison["avg_pages_viewed"] - comparison["raw_pages_mean"]
).abs()

print("=" * 72)
print("PAGE FEATURE MISMATCH DIAGNOSTIC")
print("=" * 72)
print("Sample size:", len(comparison))
print("Rows with raw page nulls:", int((comparison["pages_null"] > 0).sum()))
print("Rows with total-page mismatch:",
      int((comparison["total_pages_diff"] > 1e-5).sum()))
print("Rows with average-page mismatch:",
      int((comparison["avg_pages_diff"] > 1e-5).sum()))

bad = comparison[
    (comparison["total_pages_diff"] > 1e-5) |
    (comparison["avg_pages_diff"] > 1e-5)
]

cols = [
    "total_sessions", "raw_session_count",
    "total_pages_viewed", "raw_pages_sum",
    "avg_pages_viewed", "raw_pages_mean",
    "pages_non_null", "pages_null",
    "total_pages_diff", "avg_pages_diff",
]
print("\nFirst 15 mismatched customers:")
print(bad[cols].head(15).to_string())

print("\nTRAIN FEATURE COLUMNS RELATED TO HIGH-VALUE:")
print([c for c in train.columns if "high_value" in c.lower()])

print("\nTRANSACTION HIGH-VALUE VALUES:")
print(transactions["high_value_flag"].value_counts(dropna=False).head(10))

print("\nTRANSACTION HIGH-VALUE RATE FOR SAMPLE:")
t = transactions[transactions["customer_id"].isin(ids)].copy()
t["high_value_num"] = pd.to_numeric(t["high_value_flag"], errors="coerce")
rate = t.groupby("customer_id")["high_value_num"].mean()
sample_ids = sample.index
print(rate.reindex(sample_ids).head(15).to_string())

print("\nDiagnostic complete. No files modified.")
