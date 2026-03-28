import os
from typing import Any

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def model_chain(task: str) -> list[str]:
    if task == "pattern":
        return ["openai/gpt-5.4", "openai/gpt-5.4-mini"]
    if task == "context":
        return ["openai/gpt-5.4-mini", "openai/gpt-5.4-nano"]
    return ["openai/gpt-5.3-chat", "openai/gpt-5.4-mini"]


def call_json(task: str, messages: list[dict[str, str]], schema: dict[str, Any]) -> dict[str, Any]:
    api_key = os.environ["OPENROUTER_API_KEY"]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    for model in model_chain(task):
        body = {
            "model": model,
            "messages": messages,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "decision_schema", "strict": True, "schema": schema},
            },
        }
        try:
            with httpx.Client(timeout=15) as client:
                res = client.post(OPENROUTER_URL, json=body, headers=headers)
                res.raise_for_status()
                return {"model": model, "raw": res.json()}
        except httpx.HTTPError:
            continue
    raise RuntimeError("all_models_failed")
