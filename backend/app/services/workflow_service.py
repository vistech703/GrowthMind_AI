from typing import Any, TypedDict
from datetime import datetime, timezone
from time import perf_counter

from langgraph.graph import StateGraph, START, END

from app.services.dashboard_service import get_dashboard_summary
from app.services.revenue_service import get_revenue_forecast
from app.services.marketing_service import get_marketing_analytics
from app.services.purchase_service import purchase_service
from app.services.churn_service import churn_service
from app.services.activity_tracker import record_agent_event
from app.services.feature_builder import (
    build_purchase_features,
    build_churn_features,
)


class GrowthMindState(TypedDict, total=False):
    customer_id: int
    customer_features: dict[str, Any]
    dashboard: dict
    customer_insights: dict
    revenue: dict
    marketing: dict
    purchase: dict
    churn: dict
    completed_agents: list[str]


def execute_agent(name: str, operation):
    started = perf_counter()

    try:
        result = operation()

        record_agent_event(
            agent=name,
            operation="workflow_execution",
            status="success",
            duration_ms=(perf_counter() - started) * 1000,
            message=f"{name} completed successfully",
        )

        return result

    except Exception as exc:
        record_agent_event(
            agent=name,
            operation="workflow_execution",
            status="failed",
            duration_ms=(perf_counter() - started) * 1000,
            message=str(exc),
        )
        raise


def data_analyst_node(state):
    result = execute_agent(
        "Data Analyst Agent",
        get_dashboard_summary,
    )

    return {
        "dashboard": result,
        "completed_agents": state.get("completed_agents", [])
        + ["Data Analyst Agent"],
    }


def customer_intelligence_node(state):
    dashboard = state.get("dashboard", {})
    insights = dashboard.get("kpis", {})

    execute_agent(
        "Customer Intelligence Agent",
        lambda: insights,
    )

    return {
        "customer_insights": insights,
        "completed_agents": state.get("completed_agents", [])
        + ["Customer Intelligence Agent"],
    }


def revenue_node(state):
    result = execute_agent(
        "Revenue Forecasting Agent",
        get_revenue_forecast,
    )

    return {
        "revenue": result,
        "completed_agents": state.get("completed_agents", [])
        + ["Revenue Forecasting Agent"],
    }


def marketing_node(state):
    result = execute_agent(
        "Marketing Intelligence Agent",
        get_marketing_analytics,
    )

    return {
        "marketing": result,
        "completed_agents": state.get("completed_agents", [])
        + ["Marketing Intelligence Agent"],
    }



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


def build_workflow():
    graph = StateGraph(GrowthMindState)

    graph.add_node("data_analyst", data_analyst_node)
    graph.add_node("customer_intelligence", customer_intelligence_node)
    graph.add_node("revenue", revenue_node)
    graph.add_node("marketing", marketing_node)
    graph.add_node("purchase", purchase_node)
    graph.add_node("churn", churn_node)

    graph.add_edge(START, "data_analyst")
    graph.add_edge("data_analyst", "customer_intelligence")
    graph.add_edge("customer_intelligence", "revenue")
    graph.add_edge("revenue", "marketing")
    graph.add_edge("marketing", "purchase")
    graph.add_edge("purchase", "churn")
    graph.add_edge("churn", END)

    return graph.compile()


growthmind_workflow = build_workflow()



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
