import json
import re
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:4b"


class ChatService:

    def chat(self, message: str, history: list[dict] | None = None) -> dict:

        if not message or not message.strip():
            raise ValueError("Message cannot be empty.")

        messages = [
            {
                "role": "system",
                "content": (
                    "You are GrowthMind AI, an e-commerce growth intelligence "
                    "assistant. Explain purchase prediction, customer behavior, "
                    "churn, revenue forecasting and marketing analytics. "
                    "Give concise, practical answers using simple language. "
                    "Return only the final answer. Do not include reasoning."
                ),
            }
        ]

        if history:
            for item in history[-10:]:
                role = item.get("role")
                content = item.get("content")

                if role in ("user", "assistant") and isinstance(content, str):
                    messages.append({
                        "role": role,
                        "content": content[:2000],
                    })

        messages.append({
            "role": "user",
            "content": message.strip()[:2000],
        })

        payload = {
            "model": MODEL_NAME,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 300,
            },
        }

        request = Request(
            OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = result.get("message", {}).get("content", "").strip()

            # Remove Qwen thinking/reasoning blocks
            answer = re.sub(
                r"<think>.*?</think>",
                "",
                answer,
                flags=re.DOTALL | re.IGNORECASE,
            ).strip()

            # Handle incomplete thinking blocks
            if "<think>" in answer.lower():
                answer = re.split(
                    r"<think>",
                    answer,
                    flags=re.IGNORECASE,
                )[0].strip()

            # Remove leftover thinking tags
            answer = re.sub(
                r"</?think>",
                "",
                answer,
                flags=re.IGNORECASE,
            ).strip()

            if not answer:
                raise RuntimeError("Ollama returned an empty final answer.")

            return {
                "status": "success",
                "message": answer,
                "model": MODEL_NAME,
            }

        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Ollama HTTP error: {detail}") from exc

        except URLError as exc:
            raise RuntimeError(
                "Cannot connect to Ollama. Ensure Ollama is running."
            ) from exc


chat_service = ChatService()
