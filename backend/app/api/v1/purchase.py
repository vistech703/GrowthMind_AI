from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict
from typing import Any

from app.services.purchase_service import purchase_service

router = APIRouter(
    prefix="/purchase",
    tags=["Purchase Prediction"],
)


class PurchasePredictionRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    customer_features: dict[str, Any]


@router.get("/health")
def purchase_health():
    return {
        "status": "ready",
        "service": "Purchase Prediction",
        "model": "XGBoost",
        "raw_features_required": len(
            purchase_service.feature_names
        ),
        "processed_features": 155,
    }


@router.get("/defaults")
def purchase_defaults():
    try:
        return {
            "status": "success",
            "source": "fitted_preprocessor_training_statistics",
            "defaults": purchase_service.get_default_features(),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not load purchase model defaults.",
        ) from exc



@router.post("/predict")
def predict_purchase(request: PurchasePredictionRequest):
    try:
        result = purchase_service.predict(
            request.customer_features
        )
        return {
            "status": "success",
            "result": result,
        }
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Prediction failed. Check backend logs.",
        ) from exc
