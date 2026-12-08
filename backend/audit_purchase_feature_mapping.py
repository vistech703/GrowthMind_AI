from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(r"D:\full stack ai dev\global-e-commerce-customer-purchase-prediction")
NEW_ROOT = Path(r"D:\GrowthMind-AI-New")

preprocessor_path = NEW_ROOT / "artifacts" / "models" / "purchase_prediction_preprocessor.joblib"
features_path = ROOT / "feature_data" / "train_features.csv"

preprocessor = joblib.load(preprocessor_path)
expected = list(preprocessor.feature_names_in_)
available = list(pd.read_csv(features_path, nrows=0).columns)

aliases = {
    "session_count": ["total_sessions"],
    "average_session_duration": ["avg_session_duration"],
    "total_session_duration": [],
    "average_pages_viewed": ["avg_pages_viewed"],
    "average_cart_additions": ["avg_cart_additions"],
    "transaction_count": ["total_transactions"],
    "total_order_value": ["total_spend"],
    "average_order_value": ["avg_order_value"],
    "average_items": ["avg_items_per_order"],
    "high_value_transaction_rate": ["total_high_value_orders"],
    "unique_campaigns_seen": ["unique_campaigns"],
    "signup_year": ["signup_year"],
    "signup_month": ["signup_month"],
    "signup_dayofweek": ["signup_dayofweek"],
    "customer_tenure_days": ["customer_tenure_days"],
    "total_pages_viewed": ["total_pages_viewed"],
    "total_cart_additions": ["total_cart_additions"],
    "bounce_rate": ["bounce_rate"],
    "discount_rate": ["discount_rate"],
}

print("=" * 90)
print("GROWTHMIND AI — PURCHASE MODEL FEATURE COMPATIBILITY AUDIT")
print("=" * 90)
print("Expected model inputs:", len(expected))
print("Existing train feature columns:", len(available))

rows = []
for feature in expected:
    if feature in available:
        status = "EXACT MATCH"
        source = feature
    else:
        candidates = [c for c in aliases.get(feature, []) if c in available]
        if candidates:
            status = "POSSIBLE ALIAS - VERIFY FORMULA"
            source = ", ".join(candidates)
        else:
            status = "NEEDS DERIVATION / SOURCE CHECK"
            source = "-"
    rows.append({
        "model_feature": feature,
        "status": status,
        "candidate_source": source
    })

report = pd.DataFrame(rows)
print("\n" + report.to_string(index=False))

print("\n" + "=" * 90)
print("STATUS COUNTS")
print(report["status"].value_counts().to_string())

print("\nAudit only. No dataset, model, or preprocessor was modified.")
