from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.workflow_service import run_growthmind_workflow

router = APIRouter(prefix="/agents", tags=["Agent Workflow"])


class WorkflowRequest(BaseModel):
    customer_id: int | None = None


@router.post("/run")
def run_workflow(request: WorkflowRequest):
    try:
        return run_growthmind_workflow(request.customer_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
