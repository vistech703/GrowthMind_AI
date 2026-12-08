from pathlib import Path
import json
import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODEL_DIR = ROOT / "artifacts" / "models"

PREPROCESSOR = MODEL_DIR / "purchase_prediction_preprocessor.joblib"
METADATA = MODEL_DIR / "purchase_prediction_metadata.json"

SOURCES = {
    "customers.csv": [
        "customer_id", "age", "country_code", "region", "signup_date",
        "loyalty_score", "email_open_rate", "discount_usage_rate",
        "avg_review_score", "customer_tier", "credit_limit"
    ],
    "sessions.csv": [
        "customer_id", "session_timestamp", "session_duration",
        "pages_viewed", "cart_additions", "bounce_flag",
        "campaign_id", "geo_ip_region"
    ],
    "transactions.csv": [
        "customer_id", "transaction_timestamp", "order_value",
        "items_count", "discount_applied", "high_value_flag"
    ],
    "geo_data.csv": [
        "geo_ip_region", "average_income", "urban_ratio",
        "internet_penetration"
    ],
    "marketing_campaigns.csv": [
        "campaign_id", "campaign_type"
    ],
}

print("=" * 72)
print("GROWTHMIND AI - PURCHASE FEATURE COVERAGE AUDIT")
print("=" * 72)

if not PREPROCESSOR.exists():
    raise FileNotFoundError(f"Preprocessor missing: {PREPROCESSOR}")

preprocessor = joblib.load(PREPROCESSOR)

if hasattr(preprocessor, "feature_names_in_"):
    features = list(preprocessor.feature_names_in_)
else:
    features = []

print(f"\nModel raw features: {len(features)}")

source_columns = {}
for filename, required in SOURCES.items():
    path = DATA / filename
    print(f"\n{'-' * 65}\nFILE: {filename}")

    if not path.exists():
        print("STATUS: MISSING")
        continue

    # Read only a small sample; this script does not load all 2M sessions.
    sample = pd.read_csv(path, nrows=1000, low_memory=False)
    source_columns[filename] = set(sample.columns)

    print("Sample rows:", len(sample))
    print("Available columns:", list(sample.columns))

    missing = [c for c in required if c not in sample.columns]
    print("Expected source columns missing:", missing or "None")

    for col in required:
        if col in sample.columns:
            values = sample[col].dropna().astype(str).head(3).tolist()
            print(f"  {col}: dtype={sample[col].dtype}, examples={values}")

print(f"\n{'=' * 72}")
print("MODEL PREPROCESSOR INPUT GROUPS")
print("=" * 72)

for name, transformer, columns in getattr(preprocessor, "transformers_", []):
    if name == "remainder" or columns is None:
        continue
    try:
        cols = list(columns)
    except TypeError:
        continue
    print(f"\n{name} ({len(cols)} columns):")
    print(", ".join(map(str, cols)))

print(f"\n{'=' * 72}")
print("42-FEATURE SOURCE MAPPING CHECK")
print("=" * 72)

mapping = {
    "customer profile": [
        "age", "country_code", "region", "loyalty_score",
        "email_open_rate", "discount_usage_rate", "avg_review_score",
        "customer_tier", "credit_limit", "signup_year", "signup_month",
        "signup_dayofweek", "customer_tenure_days", "customer_tenure_band"
    ],
    "session aggregates": [
        "session_count", "average_session_duration",
        "total_session_duration", "average_pages_viewed",
        "total_pages_viewed", "average_cart_additions",
        "total_cart_additions", "bounce_rate", "cart_addition_rate",
        "pages_per_session", "session_geo_region_count"
    ],
    "transaction aggregates": [
        "transaction_count", "total_order_value", "average_order_value",
        "total_items", "average_items", "discount_rate",
        "high_value_transaction_rate", "value_per_transaction",
        "items_per_transaction"
    ],
    "geography and campaigns": [
        "average_income", "average_urban_ratio",
        "average_internet_penetration", "unique_campaigns_seen",
        "campaign_session_count", "unique_campaign_types_seen"
    ],
    "derived interactions": [
        "loyalty_value_interaction", "order_value_credit_limit_ratio"
    ],
}

for group, names in mapping.items():
    print(f"\n{group}: {len(names)} features")
    print(", ".join(names))

mapped = [name for names in mapping.values() for name in names]
print("\nMapping feature count:", len(mapped))
print("Unique mapped features:", len(set(mapped)))
print("Features absent from mapping:", sorted(set(features) - set(mapped)))
print("Names not present in model:", sorted(set(mapped) - set(features)))

if METADATA.exists():
    print("\nModel threshold and metadata:")
    print(json.dumps(json.loads(METADATA.read_text(encoding="utf-8")),
                     indent=2))

print("\nAUDIT COMPLETE - no model predictions were generated.")
