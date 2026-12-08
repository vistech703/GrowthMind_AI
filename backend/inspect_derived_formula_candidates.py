from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
F = pd.read_csv(ROOT / "feature_data" / "train_features.csv").head(500).copy()
S = pd.read_csv(ROOT / "cleaned_data" / "sessions_cleaned.csv")
T = pd.read_csv(ROOT / "cleaned_data" / "transactions_cleaned.csv")
C = pd.read_csv(ROOT / "cleaned_data" / "customers_cleaned.csv")

ids = F["customer_id"].tolist()
S = S[S.customer_id.isin(ids)].copy()
T = T[T.customer_id.isin(ids)].copy()

for col in ["cart_additions", "session_duration", "pages_viewed"]:
    S[col] = pd.to_numeric(S[col], errors="coerce")
S["pages_viewed"] = S["pages_viewed"].fillna(6)

for col in ["order_value", "items_count", "high_value_flag"]:
    T[col] = pd.to_numeric(T[col], errors="coerce")

sa = S.groupby("customer_id").agg(
    sessions=("session_id", "count"),
    cart_total=("cart_additions", "sum"),
    pages_total=("pages_viewed", "sum"),
    duration_total=("session_duration", "sum"),
    cart_mean=("cart_additions", "mean"),
    pages_mean=("pages_viewed", "mean"),
    campaign_rows=("campaign_id", "count"),
    campaign_unique=("campaign_id", "nunique"),
    geo_unique=("geo_ip_region", "nunique"),
)

ta = T.groupby("customer_id").agg(
    txn_count=("transaction_id", "count"),
    order_total=("order_value", "sum"),
    items_total=("items_count", "sum"),
    high_value_count=("high_value_flag", "sum"),
)

# F already contains loyalty_score and credit_limit.
# Join only aggregate tables to avoid duplicate column names.
df = F.set_index("customer_id").join(sa).join(ta)

# Candidate definitions for investigation only.
df["cart_per_session"] = df["cart_total"] / df["sessions"].replace(0, np.nan)
df["pages_per_session_candidate"] = df["pages_total"] / df["sessions"].replace(0, np.nan)
df["value_per_transaction_candidate"] = df["order_total"] / df["txn_count"].replace(0, np.nan)
df["items_per_transaction_candidate"] = df["items_total"] / df["txn_count"].replace(0, np.nan)
df["high_value_rate_candidate"] = df["high_value_count"] / df["txn_count"].replace(0, np.nan)
df["order_credit_ratio_candidate"] = df["order_total"] / df["credit_limit"].replace(0, np.nan)
df["loyalty_total_value_candidate"] = df["loyalty_score"] * df["order_total"]
df["loyalty_average_value_candidate"] = df["loyalty_score"] * (
    df["order_total"] / df["txn_count"].replace(0, np.nan)
)

print("=" * 88)
print("CANDIDATE DERIVED FEATURES — NOT YET APPROVED AS TRAINING DEFINITIONS")
print("=" * 88)

for col in [
    "cart_per_session",
    "pages_per_session_candidate",
    "value_per_transaction_candidate",
    "items_per_transaction_candidate",
    "high_value_rate_candidate",
    "order_credit_ratio_candidate",
    "loyalty_total_value_candidate",
    "loyalty_average_value_candidate",
]:
    x = df[col].replace([np.inf, -np.inf], np.nan).dropna()
    print(f"\n{col}")
    print("Valid:", len(x), "/ 500")
    print("Min / median / max:", x.min(), x.median(), x.max())

print("\n" + "=" * 88)
print("COMPARE EXISTING AGGREGATES")
print("=" * 88)
for col in ["total_sessions", "total_cart_additions", "total_pages_viewed",
            "total_transactions", "total_spend", "total_items",
            "total_high_value_orders", "campaign_exposure", "unique_campaigns"]:
    if col in df.columns:
        print(f"{col}: exists; sample={df[col].head(5).tolist()}")

print("\nNo files modified. Candidate formulas still require original pipeline evidence.")

