from datetime import datetime, timezone

from fastapi import APIRouter
from app.services.activity_tracker import get_events

router = APIRouter(prefix="/agents", tags=["Agent Activity"])

WORKFLOW_AGENTS = [
    "Data Analyst Agent",
    "Customer Intelligence Agent",
    "Revenue Forecasting Agent",
    "Marketing Intelligence Agent",
    "Purchase Prediction Agent",
    "Churn Analysis Agent",
]


@router.get("/activity")
def agent_activity():
    events = get_events(limit=100)

    agent_summary = {}

    for event in events:
        name = event.get("agent", "Unknown Agent")

        if name == "API Activity":
            continue

        if name not in agent_summary:
            agent_summary[name] = {
                "name": name,
                "status": event.get("status", "unknown"),
                "last_seen": event.get("timestamp"),
                "last_duration_ms": event.get("duration_ms"),
                "execution_count": 1,
            }
        else:
            agent_summary[name]["execution_count"] += 1

    agents = []

    for name in WORKFLOW_AGENTS:
        agents.append(
            agent_summary.get(
                name,
                {
                    "name": name,
                    "status": "not_run",
                    "last_seen": None,
                    "last_duration_ms": None,
                    "execution_count": 0,
                },
            )
        )

    workflow_events = [
        event for event in events
        if event.get("method") == "WORKFLOW"
    ]

    return {
        "status": "success",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workflow_configured": True,
        "execution_tracking_enabled": True,
        "message": (
            "LangGraph workflow is registered. "
            "Run the workflow to generate agent execution events."
        ),
        "agents": agents,
        "events": workflow_events,
        "event_count": len(workflow_events),
        "event_store": "artifacts/activity_events.jsonl",
    }
