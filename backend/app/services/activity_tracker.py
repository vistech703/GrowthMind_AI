import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

PROJECT_ROOT = Path(__file__).resolve().parents[3]
EVENTS_PATH = PROJECT_ROOT / "artifacts" / "activity_events.jsonl"
_LOCK = threading.Lock()


def record_event(
    *,
    operation: str,
    method: str,
    status: str,
    status_code: int,
    duration_ms: float,
    message: str = "",
) -> dict:
    event = {
        "id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": "API Activity",
        "operation": operation,
        "method": method,
        "status": status,
        "status_code": status_code,
        "duration_ms": round(duration_ms, 2),
        "message": message or f"{method} {operation} returned HTTP {status_code}",
    }

    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with _LOCK:
        with EVENTS_PATH.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")

    return event


def get_events(limit: int = 100) -> list[dict]:
    if not EVENTS_PATH.exists():
        return []

    with _LOCK:
        with EVENTS_PATH.open("r", encoding="utf-8") as file:
            lines = file.readlines()

    events = []
    for line in lines[-max(1, min(limit, 500)):]:
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    return list(reversed(events))

def record_agent_event(
    *,
    agent: str,
    operation: str,
    status: str,
    duration_ms: float,
    message: str = "",
) -> dict:
    event = {
        "id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "operation": operation,
        "method": "WORKFLOW",
        "status": status,
        "status_code": 200 if status == "success" else 500,
        "duration_ms": round(duration_ms, 2),
        "message": message,
    }

    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with _LOCK:
        with EVENTS_PATH.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")

    return event

def record_agent_event(
    *,
    agent: str,
    operation: str,
    status: str,
    duration_ms: float,
    message: str = "",
) -> dict:
    event = {
        "id": str(uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "operation": operation,
        "method": "WORKFLOW",
        "status": status,
        "status_code": 200 if status == "success" else 500,
        "duration_ms": round(duration_ms, 2),
        "message": message,
    }

    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with _LOCK:
        with EVENTS_PATH.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")

    return event
