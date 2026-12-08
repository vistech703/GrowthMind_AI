from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
CLEAN = ROOT / "cleaned_data"
FEATURES = ROOT / "feature_data"

f = pd.read_csv(FEATURES / "train_features.csv").head(500).copy()
s = pd.read_csv(CLEAN / "sessions_cleaned.csv")
t = pd.read_csv(CLEAN / "transactions_cleaned.csv")
g = pd.read_csv(CLEAN / "geo_data_cleaned.csv")
c = pd.read_csv(CLEAN / "marketing_campaigns_cleaned.csv")

ids = f["customer_id"].tolist()
s = s[s["customer_id"].isin(ids)].copy()
t = t[t["customer_id"].isin(ids)].copy()

for col in ["session_duration", "pages_viewed", "cart_additions"]:
    s[col] = pd.to_numeric(s[col], errors="coerce")
for col in ["order_value", "items_count", "high_value_flag", "discount_applied"]:
    t[col] = pd.to_numeric(t[col], errors="coerce")

s["pages_viewed"] = s["pages_viewed"].fillna(6)

# Geography and campaign joins
sg = s.merge(g, on="geo_ip_region", how="left", validate="many_to_one")
sc = s.merge(
    c[["campaign_id", "campaign_type"]],
    on="campaign_id", how="left", validate="many_to_one"
)

print("=" * 84)
print("JOIN COVERAGE")
print("=" * 84)
print("Session rows:", len(s))
print("Session rows with geography match:", int(sg["average_income"].notna().sum()))
print("Session rows with campaign match:", int(sc["campaign_type"].notna().sum()))
print("Unique campaign IDs in sessions:", s["campaign_id"].nunique())
print("Campaign table IDs:", c["campaign_id"].nunique())

# Aggregate raw session-derived candidates.
session_agg = sg.groupby("customer_id").agg(
    candidate_total_session_duration=("session_duration", "sum"),
    candidate_cart_addition_rate=("cart_additions", "sum"),
    candidate_pages_per_session=("pages_viewed", "mean"),
    candidate_session_geo_region_count=("geo_ip_region", "nunique"),
    candidate_average_income=("average_income", "mean"),
    candidate_average_urban_ratio=("urban_ratio", "mean"),
    candidate_average_internet_penetration=("internet_penetration", "mean"),
    candidate_campaign_session_count=("campaign_id", "count"),
)

# Distinct campaign types observed in each customer's sessions.
campaign_types = sc.groupby("customer_id").agg(
    candidate_unique_campaign_types_seen=("campaign_type", "nunique")
)

transaction_agg = t.groupby("customer_id").agg(
    candidate_transaction_count=("transaction_id", "count"),
    candidate_total_order_value=("order_value", "sum"),
    candidate_average_order_value=("order_value", "mean"),
    candidate_total_items=("items_count", "sum"),
)

base = f.set_index("customer_id").join(session_agg).join(campaign_types).join(transaction_agg)

# Candidate formulas only: these names are not proof of original training formulas.
base["candidate_cart_addition_rate"] = (
    base["candidate_cart_addition_rate"] /
    base["candidate_total_session_duration"].where(
        base["candidate_total_session_duration"] != 0
    )
)

base["candidate_value_per_transaction"] = (
    base["candidate_total_order_value"] /
    base["candidate_transaction_count"].replace(0, np.nan)
)
base["candidate_items_per_transaction"] = (
    base["candidate_total_items"] /
    base["candidate_transaction_count"].replace(0, np.nan)
)

print("\n" + "=" * 84)
print("CANDIDATE FEATURE COVERAGE AND SAMPLE VALUES")
print("=" * 84)
candidate_cols = [
    "candidate_total_session_duration",
    "candidate_cart_addition_rate",
    "candidate_pages_per_session",
    "candidate_session_geo_region_count",
    "candidate_average_income",
    "candidate_average_urban_ratio",
    "candidate_average_internet_penetration",
    "candidate_campaign_session_count",
    "candidate_unique_campaign_types_seen",
    "candidate_value_per_transaction",
    "candidate_items_per_transaction",
]
for col in candidate_cols:
    print(f"\n{col}:")
    print("Non-null:", int(base[col].notna().sum()), "/ 500")
    print("Sample:", base[col].dropna().head(5).round(4).tolist())

print("\n" + "=" * 84)
print("TENURE AND CREDIT LIMIT INPUT CHECK")
print("=" * 84)
print("Tenure values:")
print(f["customer_tenure_days"].describe().to_string())
print("\nCredit limit samples:")
print(f["credit_limit"].head(10).to_list())
print("\nCustomer tiers:")
print(f["customer_tier"].value_counts(dropna=False).to_string())

print("\nCandidate audit only. No files modified.")
print("Reminder: cart-addition rate and ratio definitions still need confirmation.")
