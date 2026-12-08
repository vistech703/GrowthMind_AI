
from pathlib import Path

import joblib
import xgboost as xgb

MODEL_DIR = (
    Path(__file__).resolve().parent.parent
    / "artifacts"
    / "models"
)


def test_classifier(model_name, preprocessor_name):
    print(f"\n--- {model_name} ---")

    preprocessor = joblib.load(MODEL_DIR / preprocessor_name)

    model = xgb.XGBClassifier()
    model.load_model(str(MODEL_DIR / model_name))

    print("Preprocessor loaded:", type(preprocessor).__name__)
    print("Raw input features:", preprocessor.n_features_in_)
    print("Processed features:", model.get_booster().num_features())

    assert preprocessor.n_features_in_ > 0
    assert model.get_booster().num_features() > 0

    print("Basic loading test: PASS")


test_classifier(
    "purchase_prediction_xgboost.json",
    "purchase_prediction_preprocessor.joblib",
)

test_classifier(
    "churn_proxy_xgboost.json",
    "churn_proxy_preprocessor.joblib",
)
