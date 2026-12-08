from pathlib import Path
from datetime import datetime
import re
import shutil

workflow_path = Path("app/services/workflow_service.py")
api_path = Path("app/api/v1/workflow.py")

# Backup existing files
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
shutil.copy2(workflow_path, f"{workflow_path}.backup_{stamp}")
shutil.copy2(api_path, f"{api_path}.backup_{stamp}")

code = workflow_path.read_text(encoding="utf-8")

# Add feature builder imports
if "from app.services.feature_builder import" not in code:
    code = code.replace(
        "from app.services.activity_tracker import record_agent_event",
        "from app.services.activity_tracker import record_agent_event\n"
        "from app.services.feature_builder import (\n"
        "    build_purchase_features,\n"
        "    build_churn_features,\n"
        ")"
    )

# Add customer_id to workflow state
code = code.replace(
    "class GrowthMindState(TypedDict, total=False):\n",
    "class GrowthMindState(TypedDict, total=False):\n"
    "    customer_id: int\n"
)

# Replace purchase node
purchase_node = '''
def purchase_node(state):
    customer_id = state.get("customer_id")

    if customer_id is None:
        return {
            "purchase": {
                "status": "skipped",
                "reason": "Customer ID was not provided.",
            }
        }

    result = execute_agent(
        "Purchase Prediction Agent",
        lambda: purchase_service.predict(
            build_purchase_features(customer_id)
        ),
    )

    return {
        "purchase": result,
        "completed_agents": state.get("completed_agents", [])
        + ["Purchase Prediction Agent"],
    }

'''

code, count1 = re.subn(
    r"def purchase_node\(state\):.*?(?=\ndef churn_node\(state\):)",
    purchase_node,
    code,
    flags=re.S,
)

# Replace churn node
churn_node = '''
def churn_node(state):
    customer_id = state.get("customer_id")

    if customer_id is None:
        return {
            "churn": {
                "status": "skipped",
                "reason": "Customer ID was not provided.",
            }
        }

    result = execute_agent(
        "Churn Analysis Agent",
        lambda: churn_service.predict(
            build_churn_features(customer_id)
        ),
    )

    return {
        "churn": result,
        "completed_agents": state.get("completed_agents", [])
        + ["Churn Analysis Agent"],
    }

'''

code, count2 = re.subn(
    r"def churn_node\(state\):.*?(?=\ndef build_workflow\(\):)",
    churn_node,
    code,
    flags=re.S,
)

# Replace workflow runner
runner = '''
def run_growthmind_workflow(customer_id=None):
    initial_state = {
        "customer_id": customer_id,
        "completed_agents": [],
    }

    started = perf_counter()
    result = growthmind_workflow.invoke(initial_state)

    skipped = (
        result.get("purchase", {}).get("status") == "skipped"
        or result.get("churn", {}).get("status") == "skipped"
    )

    return {
        "status": "completed_with_skips" if skipped else "success",
        "workflow": "GrowthMind AI Multi-Agent Workflow",
        "workflow_configured": True,
        "customer_id": customer_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "duration_ms": round((perf_counter() - started) * 1000, 2),
        "completed_agents": result.get("completed_agents", []),
        "dashboard": result.get("dashboard"),
        "customer_insights": result.get("customer_insights"),
        "revenue": result.get("revenue"),
        "marketing": result.get("marketing"),
        "purchase": result.get("purchase"),
        "churn": result.get("churn"),
    }
'''

code, count3 = re.subn(
    r"def run_growthmind_workflow\(customer_features=None\):.*\Z",
    runner,
    code,
    flags=re.S,
)

if (count1, count2, count3) != (1, 1, 1):
    raise RuntimeError(
        f"Patch aborted: replacements={count1, count2, count3}. "
        "Original workflow file was not overwritten."
    )

workflow_path.write_text(code, encoding="utf-8")

# Replace workflow API
api_code = '''from fastapi import APIRouter, HTTPException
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
'''

api_path.write_text(api_code, encoding="utf-8")

print("SUCCESS: Workflow code updated.")
print("Backup files created with timestamp:", stamp)
