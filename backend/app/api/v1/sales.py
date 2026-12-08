from fastapi import APIRouter, HTTPException

from app.services.dashboard_service import get_dashboard_summary

router = APIRouter(prefix="/sales", tags=["Sales Analytics"])


@router.get("/analytics")
def sales_analytics():
    try:
        summary = get_dashboard_summary()
        return {
            "status": "success",
            "generated_at": summary["generated_at"],
            "kpis": summary["kpis"],
            "monthly_revenue": summary["monthly_revenue"],
            "customer_tiers": summary["customer_tiers"],
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load sales analytics: {exc}",
        ) from exc
