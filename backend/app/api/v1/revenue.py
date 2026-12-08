from fastapi import APIRouter, HTTPException
from app.services.revenue_service import get_revenue_forecast

router = APIRouter(prefix="/revenue", tags=["Revenue Forecasting"])


@router.get("/health")
def revenue_health():
    return {
        "status": "ready",
        "service": "Revenue Forecasting",
        "method": "Seasonal-Naive",
        "forecast_horizon_months": 6,
    }


@router.get("/forecast")
def revenue_forecast():
    try:
        return get_revenue_forecast()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Revenue forecast failed: {exc}",
        ) from exc
