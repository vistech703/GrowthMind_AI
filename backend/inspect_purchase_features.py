from pathlib import Path
import json
import joblib

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_ROOT / "artifacts" / "models"

preprocessor_path = MODEL_DIR / "purchase_prediction_preprocessor.joblib"
metadata_path = MODEL_DIR / "purchase_prediction_metadata.json"

print("=" * 70)
print("GROWTHMIND AI - PURCHASE MODEL FEATURE INSPECTION")
print("=" * 70)
print("Project root:", PROJECT_ROOT)
print("Model directory:", MODEL_DIR)

if not preprocessor_path.exists():
    raise FileNotFoundError(f"Preprocessor not found: {preprocessor_path}")

preprocessor = joblib.load(preprocessor_path)

print("\nPreprocessor type:", type(preprocessor).__name__)

if hasattr(preprocessor, "feature_names_in_"):
    feature_names = list(preprocessor.feature_names_in_)
    print("\nRaw input feature count:", len(feature_names))
    print("\nRAW FEATURE NAMES:")
    for i, name in enumerate(feature_names, start=1):
        print(f"{i:02d}. {name}")
else:
    print("\nfeature_names_in_ is unavailable.")
    feature_names = []
    if hasattr(preprocessor, "transformers_"):
        print("\nTransformer input columns:")
        for name, transformer, columns in preprocessor.transformers_:
            if name == "remainder":
                continue
            print(f"\n{name}:")
            print(columns)

if metadata_path.exists():
    with metadata_path.open("r", encoding="utf-8") as f:
        metadata = json.load(f)
    print("\nMODEL METADATA:")
    print(json.dumps(metadata, indent=2))

print("\n" + "=" * 70)
print("INSPECTION COMPLETED")
print("=" * 70)
