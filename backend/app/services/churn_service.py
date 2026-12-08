from pathlib import Path
import json
import joblib
import pandas as pd
import xgboost as xgb

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = PROJECT_ROOT / "artifacts" / "models"
PREPROCESSOR_PATH = MODEL_DIR / "churn_proxy_preprocessor.joblib"
MODEL_PATH = MODEL_DIR / "churn_proxy_xgboost.json"
METADATA_PATH = MODEL_DIR / "churn_proxy_metadata.json"


class ChurnPredictionService:
    def __init__(self):
        for path in (PREPROCESSOR_PATH, MODEL_PATH, METADATA_PATH):
            if not path.exists():
                raise FileNotFoundError(f"Missing churn artifact: {path}")

        self.preprocessor = joblib.load(PREPROCESSOR_PATH)
        self.model = xgb.XGBClassifier()
        self.model.load_model(str(MODEL_PATH))

        with METADATA_PATH.open("r", encoding="utf-8") as file:
            self.metadata = json.load(file)

        self.feature_names = list(self.preprocessor.feature_names_in_)
        self.threshold = float(self.metadata.get("threshold", 0.6))

        expected = self.model.get_booster().num_features()
        if expected != int(self.metadata["processed_feature_count"]):
            raise ValueError(
                f"Churn model feature mismatch: expected metadata "
                f"{self.metadata['processed_feature_count']}, model has {expected}"
            )

    def predict(self, customer_features: dict) -> dict:
        missing = [
            name for name in self.feature_names
            if name not in customer_features
        ]
        if missing:
            raise ValueError(
                f"Missing {len(missing)} required features: {missing}"
            )

        row = pd.DataFrame(
            [customer_features],
            columns=self.feature_names
        )
        transformed = self.preprocessor.transform(row)
        probability = float(self.model.predict_proba(transformed)[0][1])

        return {
            "churn_probability": round(probability, 4),
            "churn_risk": int(probability >= self.threshold),
            "threshold": self.threshold,
            "model": self.metadata["model_type"],
            "raw_features": len(self.feature_names),
            "processed_features": int(transformed.shape[1]),
            "target": self.metadata["target"],
            "target_caveat": self.metadata["proxy_target_caveat"],
            "snapshot_date": self.metadata["snapshot_date"],
        }


churn_service = ChurnPredictionService()
