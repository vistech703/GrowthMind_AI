from pathlib import Path
import pandas as pd

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")

def load(name, folder="cleaned_data"):
    path = ROOT / folder / name
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return pd.read_csv(path)

customers = load("customers_cleaned.csv")
train = load("train_features.csv", "feature_data")
test = load("test_features.csv", "feature_data")

print("=" * 72)
print("CUSTOMER ID AND DATE COVERAGE CHECK")
print("=" * 72)

customer_ids = set(customers["customer_id"].dropna())
train_ids = set(train["customer_id"].dropna())
test_ids = set(test["customer_id"].dropna())

print("Customer master IDs:", len(customer_ids))
print("Train IDs:", len(train_ids))
print("Test IDs:", len(test_ids))
print("Train IDs missing from customer master:", len(train_ids - customer_ids))
print("Test IDs missing from customer master:", len(test_ids - customer_ids))
print("Train/test overlap:", len(train_ids & test_ids))
print("Master customers absent from train and test:",
      len(customer_ids - train_ids - test_ids))

for name, df in [("customers", customers), ("train_features", train),
                 ("test_features", test)]:
    print(f"\n{name} date coverage:")
    for col in ["signup_date", "first_transaction_date",
                 "last_transaction_date"]:
        if col in df.columns:
            dates = pd.to_datetime(df[col], errors="coerce")
            print(f"  {col}: min={dates.min()}, max={dates.max()}, "
                  f"missing={dates.isna().sum()}")

print("\nExisting feature table formulas to investigate:")
for col in [
    "customer_tenure_days", "total_sessions", "avg_session_duration",
    "total_pages_viewed", "avg_pages_viewed", "total_cart_additions",
    "bounce_rate", "total_transactions", "total_spend",
    "discount_rate", "campaign_exposure", "unique_campaigns"
]:
    if col in train.columns:
        print(f"  {col}: min={train[col].min()}, "
              f"max={train[col].max()}, mean={train[col].mean()}")

print("\nRead-only check complete; no files modified.")
