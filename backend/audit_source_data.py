from pathlib import Path
import pandas as pd

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")

sources = {
    "customers": ROOT / "cleaned_data" / "customers_cleaned.csv",
    "sessions": ROOT / "cleaned_data" / "sessions_cleaned.csv",
    "transactions": ROOT / "cleaned_data" / "transactions_cleaned.csv",
    "geo_data": ROOT / "cleaned_data" / "geo_data_cleaned.csv",
    "marketing_campaigns": ROOT / "cleaned_data" / "marketing_campaigns_cleaned.csv",
}

# Fallback to raw data files if cleaned filenames differ.
for name, path in list(sources.items()):
    if not path.exists():
        alternatives = [
            ROOT / "cleaned_data" / f"{name}_clean.csv",
            ROOT / f"{name}.csv",
        ]
        sources[name] = next(
            (candidate for candidate in alternatives if candidate.exists()),
            path,
        )

feature_files = [
    ROOT / "feature_data" / "train_features.csv",
    ROOT / "feature_data" / "test_features.csv",
    ROOT / "cleaned_data" / "customer_360.csv",
]

print("=" * 72)
print("SOURCE DATA AND CUSTOMER COVERAGE AUDIT")
print("=" * 72)

for name, path in sources.items():
    print(f"\n{'-' * 72}\nSOURCE: {name}\nPATH: {path}")

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(path, nrows=5)
    print("Sample rows:", len(df))
    print("Columns:", list(df.columns))

    for col in df.columns:
        if any(word in col.lower() for word in [
            "customer_id", "timestamp", "date", "order_value",
            "session_duration", "pages_viewed", "cart_additions",
            "bounce", "discount", "high_value", "campaign",
            "region", "income", "urban", "internet"
        ]):
            print(f"  {col}: {df[col].head(3).tolist()}")

for path in feature_files:
    print(f"\n{'-' * 72}\nFEATURE TABLE: {path.name}")

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    # Read customer_id only to minimize memory use.
    ids = pd.read_csv(path, usecols=["customer_id"])["customer_id"]
    print("Rows:", len(ids))
    print("Unique customer IDs:", ids.nunique())
    print("Duplicate customer IDs:", int(ids.duplicated().sum()))
    print("Null customer IDs:", int(ids.isna().sum()))
    print("First 5 IDs:", ids.head().tolist())

print("\nAUDIT COMPLETE. No files modified.")
