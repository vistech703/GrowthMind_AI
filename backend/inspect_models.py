
import json
from pathlib import Path

import joblib
import xgboost as xgb

MODEL_DIR = Path(__file__).resolve().parent.parent / "artifacts" / "models"

print("=" * 65)
print("GROWTHMIND AI — MODEL INSPECTION")
print("=" * 65)
print("Model directory:", MODEL_DIR)
print("\n--- METADATA FILES ---")

for filename in [
    "purchase_prediction_metadata.json",
    "churn_proxy_metadata.json",
    "revenue_forecasting_metadata.json",
]:
    path = MODEL_DIR / filename
    print(f"\n### {filename}")

    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            print(json.dumps(json.load(f), indent=2))
    else:
        print("FILE NOT FOUND")

print("\n--- PREPROCESSORS ---")

for filename in [
    "purchase_prediction_preprocessor.joblib",
    "churn_proxy_preprocessor.joblib",
]:
    path = MODEL_DIR / filename
    print(f"\n### {filename}")

    try:
        obj = joblib.load(path)
        print("Type:", type(obj).__name__)
        print("Features expected:", getattr(obj, "n_features_in_", "not exposed"))

        names = getattr(obj, "feature_names_in_", None)
        if names is not None:
            print("Feature names:", list(names))

        if hasattr(obj, "get_params"):
            print("Parameters:", obj.get_params(deep=False))
    except Exception as exc:
        print("LOAD ERROR:", repr(exc))

print("\n--- XGBOOST MODELS ---")

for filename in [
    "purchase_prediction_xgboost.json",
    "churn_proxy_xgboost.json",
]:
    path = MODEL_DIR / filename
    print(f"\n### {filename}")

    try:
        model = xgb.Booster()
        model.load_model(str(path))
        print("Loaded successfully")
        print("Number of features:", model.num_features())
        print("Feature names:", model.feature_names)
        print("Model attributes:", model.attributes())
    except Exception as exc:
        print("LOAD ERROR:", repr(exc))

print("\n--- REVENUE BUNDLE ---")

try:
    bundle = joblib.load(MODEL_DIR / "revenue_forecasting_bundle.joblib")
    print("Type:", type(bundle).__name__)

    if isinstance(bundle, dict):
        print("Bundle keys:", list(bundle.keys()))
        for key, value in bundle.items():
            print(f"{key}: {type(value).__name__}")
    else:
        print("Attributes:", [
            name for name in dir(bundle)
            if not name.startswith("_")
        ][:50])
except Exception as exc:
    print("LOAD ERROR:", repr(exc))

print("\nInspection complete.")
