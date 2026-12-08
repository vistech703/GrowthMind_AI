from fastapi import FastAPI, HTTPException
from app.api.v1.marketing import router as marketing_router
from app.api.v1.agent_activity import router as agent_activity_router
from app.api.v1.workflow import router as workflow_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.purchase import router as purchase_router
from app.api.v1.churn import router as churn_router
from app.api.v1.revenue import router as revenue_router
from app.api.v1.customers import router as customers_router
from app.api.v1.chat import router as chat_router
from app.api.v1.sales import router as sales_router
from app.api.v1.clv import router as clv_router
from app.api.v1.growth import router as growth_router
from app.services.dashboard_service import (
    get_dashboard_summary,
    refresh_dashboard_summary,
)

app = FastAPI(
    title="GrowthMind AI API",
    description="Agentic AI-powered E-Commerce Growth Intelligence Platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from time import perf_counter
from app.services.activity_tracker import record_event


@app.middleware("http")
async def track_api_activity(request, call_next):
    path = request.url.path
    method = request.method
    started = perf_counter()

    # Avoid logging health checks and the activity endpoint itself.
    should_track = (
        path.startswith("/api/v1/")
        and not path.endswith("/health")
        and path != "/api/v1/health"
        and path != "/api/v1/agents/activity"
        and method != "OPTIONS"
    )

    try:
        response = await call_next(request)
        if should_track:
            code = response.status_code
            record_event(
                operation=path,
                method=method,
                status="success" if code < 400 else "failed",
                status_code=code,
                duration_ms=(perf_counter() - started) * 1000,
                message=f"{method} {path} returned HTTP {code}",
            )
        return response
    except Exception:
        if should_track:
            record_event(
                operation=path,
                method=method,
                status="failed",
                status_code=500,
                duration_ms=(perf_counter() - started) * 1000,
                message=f"{method} {path} raised an unhandled exception",
            )
        raise

app.include_router(purchase_router, prefix="/api/v1")
app.include_router(churn_router, prefix="/api/v1")
app.include_router(revenue_router, prefix="/api/v1")
app.include_router(customers_router, prefix="/api/v1")
app.include_router(sales_router, prefix="/api/v1")
app.include_router(marketing_router, prefix="/api/v1")
app.include_router(agent_activity_router, prefix="/api/v1")
app.include_router(workflow_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.include_router(clv_router, prefix="/api/v1")
app.include_router(growth_router, prefix="/api/v1")
@app.get("/")
def home():
    return {
        "project": "GrowthMind AI",
        "status": "success",
        "message": "Backend is running",
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "GrowthMind AI Backend",
        "version": "1.0.0",
    }


@app.get("/api/v1/dashboard/summary")
def dashboard_summary(refresh: bool = False):
    try:
        if refresh:
            return refresh_dashboard_summary()
        return get_dashboard_summary()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Dashboard data could not be loaded.",
        ) from exc





