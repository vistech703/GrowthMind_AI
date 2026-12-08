from typing import Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict
from app.services.churn_service import churn_service
from app.services.feature_builder import build_churn_features

router = APIRouter(prefix="/churn", tags=["Churn Intelligence"])


class ChurnPredictionRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    customer_features: dict[str, Any]


@router.get("/health")
def churn_health():
    return {
        "status": "ready",
        "service": "Churn Intelligence",
        "raw_features_required": len(churn_service.feature_names),
        "processed_features": churn_service.model.get_booster().num_features(),
    }


@router.post("/predict")
def predict_churn(request: ChurnPredictionRequest):
    try:
        return {
            "status": "success",
            "result": churn_service.predict(request.customer_features),
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Churn prediction failed. Check backend logs.",
        ) from exc


@router.post("/customers/{customer_id}/predict")
def predict_customer_churn(customer_id: int):
    try:
        features = build_churn_features(customer_id)
        result = churn_service.predict(features)
        return {
            "status": "success",
            "customer_id": customer_id,
            "result": result,
        }
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Customer churn prediction failed. Check backend logs.",
        ) from exc
