from fastapi import APIRouter, HTTPException

from app.services.marketing_service import get_marketing_analytics

router = APIRouter(prefix="/marketing", tags=["Marketing Intelligence"])


@router.get("/analytics")
def marketing_analytics():
    try:
        return get_marketing_analytics()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Marketing analytics could not be loaded.",
        ) from exc
