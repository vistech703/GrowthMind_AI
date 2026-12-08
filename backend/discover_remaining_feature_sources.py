from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
CLEAN = ROOT / "cleaned_data"
FEATURES = ROOT / "feature_data"

customers = pd.read_csv(CLEAN / "customers_cleaned.csv")
sessions = pd.read_csv(CLEAN / "sessions_cleaned.csv")
transactions = pd.read_csv(CLEAN / "transactions_cleaned.csv")
geo = pd.read_csv(CLEAN / "geo_data_cleaned.csv")
campaigns = pd.read_csv(CLEAN / "marketing_campaigns_cleaned.csv")
train = pd.read_csv(FEATURES / "train_features.csv")

print("=" * 88)
print("STEP 9 — SOURCE COLUMN AND FORMULA DISCOVERY")
print("=" * 88)

for name, df in [
    ("CUSTOMERS", customers),
    ("SESSIONS", sessions),
    ("TRANSACTIONS", transactions),
    ("GEO DATA", geo),
    ("CAMPAIGNS", campaigns),
]:
    print(f"\n{name}: {df.shape}")
    print("Columns:", df.columns.tolist())

print("\n" + "=" * 88)
print("CUSTOMER TENURE BAND — OBSERVED TENURE VALUES")
print("=" * 88)
print(train["customer_tenure_days"].describe().to_string())
print("\nSignup date sample:")
print(train[["signup_date", "customer_tenure_days"]].head(8).to_string(index=False))

print("\n" + "=" * 88)
print("SESSION CAMPAIGN / GEO COVERAGE")
print("=" * 88)
for col in ["campaign_id", "geo_ip_region", "cart_additions", "pages_viewed"]:
    if col in sessions.columns:
        print(f"\n{col} — nulls: {sessions[col].isna().sum()}")
        print(sessions[col].value_counts(dropna=False).head(8).to_string())

print("\n" + "=" * 88)
print("GEO DATA SAMPLE")
print("=" * 88)
print(geo.head(10).to_string(index=False))

print("\n" + "=" * 88)
print("CAMPAIGN DATA SAMPLE")
print("=" * 88)
print(campaigns.head(10).to_string(index=False))

print("\n" + "=" * 88)
print("TRANSACTION FEATURE CANDIDATE CHECK")
print("=" * 88)
print("Transactions per customer summary:")
print(transactions.groupby("customer_id")["transaction_id"].count().describe().to_string())
print("\nItems count summary:")
print(pd.to_numeric(transactions["items_count"], errors="coerce").describe().to_string())
print("\nOrder value summary:")
print(pd.to_numeric(transactions["order_value"], errors="coerce").describe().to_string())

print("\n" + "=" * 88)
print("EXISTING TRAIN FEATURE CAMPAIGN COLUMNS")
print("=" * 88)
print([c for c in train.columns if any(
    term in c.lower() for term in ["campaign", "region", "income", "urban", "internet"]
)])

print("\nDiscovery only. No files modified.")
