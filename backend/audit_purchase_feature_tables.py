from pathlib import Path
import json
import pandas as pd
import joblib

OLD_ROOT = Path(
    r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction"
)
NEW_ROOT = Path(r"D:\GrowthMind-AI-New")
MODEL_DIR = NEW_ROOT / "artifacts" / "models"

preprocessor = joblib.load(
    MODEL_DIR / "purchase_prediction_preprocessor.joblib"
)
expected = list(preprocessor.feature_names_in_)

files = [
    OLD_ROOT / "cleaned_data" / "customer_360.csv",
    OLD_ROOT / "feature_data" / "train_features.csv",
    OLD_ROOT / "feature_data" / "test_features.csv",
]

print("=" * 72)
print("PURCHASE MODEL - FEATURE COMPATIBILITY AUDIT")
print("=" * 72)
print(f"Model expects {len(expected)} raw features")
print("\nEXPECTED MODEL FEATURES:")
for name in expected:
    print(" -", name)

for path in files:
    print("\n" + "-" * 72)
    print("FILE:", path)

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    # Read only the header first; avoid loading large datasets unnecessarily.
    header = pd.read_csv(path, nrows=0).columns.tolist()
    available = set(header)
    matched = [c for c in expected if c in available]
    missing = [c for c in expected if c not in available]
    extra = [c for c in header if c not in expected]

    print("Columns:", len(header))
    print("Expected features present:", len(matched), "/", len(expected))
    print("Missing expected features:", missing)
    print("Additional columns:", extra)

    if "customer_id" in available:
        print("customer_id column: YES")
    else:
        print("customer_id column: NO")

    if "target" in available:
        print("target column: YES")
    else:
        print("target column: NO")

    # Read only a small sample to inspect types and example values.
    sample = pd.read_csv(path, nrows=3)
    print("\nSample dtypes for matching features:")
    for col in matched:
        print(f"  {col}: {sample[col].dtype}; sample={sample[col].tolist()}")

print("\n" + "=" * 72)
print("AUDIT COMPLETE - NO FILES MODIFIED")
print("Note: matching column names alone do not prove matching formulas.")
