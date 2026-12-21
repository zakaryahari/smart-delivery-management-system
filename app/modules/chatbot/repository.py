import httpx

from app.modules.chatbot.config import settings


def send(payload: dict) -> dict:
    headers = {}
    key = settings.api_key.get_secret_value()
    if key:
        headers["Authorization"] = f"Bearer {key}"

    response = httpx.post(settings.url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()
