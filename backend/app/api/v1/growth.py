
from functools import lru_cache

import pandas as pd
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from app.services.growth_feedback_service import build_customer_experience_analysis

from app.services.customer_segmentation_service import build_customer_segments
from app.services.growth_analytics_service import refresh_growth_data
from app.services.growth_simulator_service import run_growth_simulation
from app.services.growth_recommendation_service import (
    build_growth_recommendations,
)
from app.services.growth_report_service import build_growth_report

router = APIRouter(prefix="/growth", tags=["Growth Analytics"])


@lru_cache(maxsize=1)
def get_cached_segments():
    """Calculate segmentation once per backend process."""
    return build_customer_segments()


@lru_cache(maxsize=1)
def get_cached_recommendations():
    """Cache business recommendations once per backend process."""
    return build_growth_recommendations()


@router.get("/segments")
def get_customer_segments():
    try:
        result = get_cached_segments()
        summary = result["summary"].astype(object)
        summary = summary.where(pd.notna(summary), None)

        return {
            "success": True,
            "reference_date": result["reference_date"].isoformat(),
            "total_customers": int(result["customers"].shape[0]),
            "total_segments": int(summary.shape[0]),
            "segments": summary.to_dict(orient="records"),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate customer segments: {str(exc)}",
        ) from exc


@router.post("/segments/refresh")
def refresh_customer_segments():
    try:
        refresh_growth_data()
        get_cached_segments.cache_clear()
        get_cached_recommendations.cache_clear()

        result = get_cached_segments()

        return {
            "success": True,
            "message": "Customer segmentation refreshed successfully",
            "total_customers": int(result["customers"].shape[0]),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to refresh customer segments: {str(exc)}",
        ) from exc


@router.get("/recommendations")
def get_growth_recommendations():
    try:
        return get_cached_recommendations()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate business recommendations: {str(exc)}",
        ) from exc


@router.post("/recommendations/refresh")
def refresh_growth_recommendations():
    try:
        refresh_growth_data()
        get_cached_segments.cache_clear()
        get_cached_recommendations.cache_clear()

        result = get_cached_recommendations()

        return {
            "success": True,
            "message": "Business recommendations refreshed successfully",
            "total_recommendations": result["total_recommendations"],
            "total_customers_analyzed": result["total_customers_analyzed"],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to refresh business recommendations: {str(exc)}",
        ) from exc


class GrowthSimulationRequest(BaseModel):
    customer_growth_pct: float = Field(default=10, ge=-100, le=500)
    retention_improvement_pct: float = Field(default=5, ge=-100, le=500)
    aov_increase_pct: float = Field(default=10, ge=-100, le=500)


@router.post("/simulate")
def simulate_business_growth(request: GrowthSimulationRequest):
    try:
        return run_growth_simulation(
            customer_growth_pct=request.customer_growth_pct,
            retention_improvement_pct=request.retention_improvement_pct,
            aov_increase_pct=request.aov_increase_pct,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to run growth simulation: {str(exc)}",
        ) from exc


@router.get("/customer-experience")
def get_customer_experience_analysis():
    try:
        return build_customer_experience_analysis()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate customer experience analysis: {str(exc)}",
        ) from exc


@router.get("/report")
def download_growth_report():
    try:
        pdf_bytes = build_growth_report()

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="GrowthMind_Business_Report.pdf"'
            },
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate business report: {str(exc)}",
        ) from exc
