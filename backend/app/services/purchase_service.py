from pathlib import Path
import json

import joblib
import pandas as pd
import xgboost as xgb


# Project root: D:\GrowthMind-AI-New
PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = PROJECT_ROOT / "artifacts" / "models"

PREPROCESSOR_PATH = (
    MODEL_DIR / "purchase_prediction_preprocessor.joblib"
)
MODEL_PATH = MODEL_DIR / "purchase_prediction_xgboost.json"
METADATA_PATH = MODEL_DIR / "purchase_prediction_metadata.json"


class PurchasePredictionService:
    def __init__(self):
        for path in (
            PREPROCESSOR_PATH,
            MODEL_PATH,
            METADATA_PATH,
        ):
            if not path.exists():
                raise FileNotFoundError(
                    f"Required model file not found: {path}"
                )

        self.preprocessor = joblib.load(PREPROCESSOR_PATH)

        self.model = xgb.XGBClassifier()
        self.model.load_model(str(MODEL_PATH))

        with METADATA_PATH.open("r", encoding="utf-8") as file:
            self.metadata = json.load(file)

        self.threshold = float(
            self.metadata["classification_threshold"]
        )

        self.feature_names = list(
            self.preprocessor.feature_names_in_
        )

        expected_features = self.model.get_booster().num_features()
        if expected_features != 155:
            raise ValueError(
                f"Expected 155 processed features, got "
                f"{expected_features}"
            )

        
    def get_default_features(self) -> dict:
        """Return training-derived defaults for all raw model features."""
        defaults = {}

        for name, transformer, columns in self.preprocessor.transformers_:
            if name == "remainder":
                continue

            columns = list(columns)

            # Numeric transformer is a SimpleImputer.
            if hasattr(transformer, "statistics_"):
                imputer = transformer

            # Categorical transformer is a Pipeline containing an imputer.
            elif hasattr(transformer, "named_steps"):
                imputer = transformer.named_steps["imputer"]

            else:
                raise ValueError(
                    f"Cannot locate fitted imputer for transformer: {name}"
                )

            for feature, value in zip(columns, imputer.statistics_):
                if pd.isna(value):
                    raise ValueError(
                        f"No trained default available for feature: {feature}"
                    )

                # Convert NumPy scalar values into standard Python values.
                defaults[feature] = (
                    value.item() if hasattr(value, "item") else value
                )

        missing = [
            feature for feature in self.feature_names
            if feature not in defaults
        ]

        if missing:
            raise ValueError(
                f"Defaults missing for model features: {missing}"
            )

        return {
            feature: defaults[feature]
            for feature in self.feature_names
        }


    def predict(self, customer_features: dict) -> dict:
        missing = [
            name for name in self.feature_names
            if name not in customer_features
        ]

        if missing:
            raise ValueError(
                f"Missing required features: {missing}"
            )

        row = pd.DataFrame(
            [customer_features],
            columns=self.feature_names,
        )

        transformed = self.preprocessor.transform(row)

        probability = float(
            self.model.predict_proba(transformed)[0][1]
        )

        return {
            "purchase_probability": round(probability, 4),
            "purchase_prediction": int(
                probability >= self.threshold
            ),
            "classification_threshold": self.threshold,
            "model": "XGBoost",
            "raw_features": len(self.feature_names),
            "processed_features": int(transformed.shape[1]),
        }


purchase_service = PurchasePredictionService()
