from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.chat_service import chat_service


router = APIRouter(prefix="/chat", tags=["AI Growth Chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[dict] = Field(default_factory=list)


@router.get("/health")
def chat_health():
    return {
        "status": "ready",
        "service": "AI Growth Chat",
        "provider": "Ollama",
        "model": "qwen3:4b",
    }


@router.post("/")
def send_message(request: ChatRequest):
    try:
        return chat_service.chat(
            message=request.message,
            history=request.history,
        )

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
