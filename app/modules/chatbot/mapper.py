from app.modules.chatbot.schema import Answer


def to_payload(message: str, model: str) -> dict:
    instructions = (
        "You are SmartLogi support. Answer delivery questions in the user's language. "
        "For tracking, direct users to the tracking page with their tracking number. "
        "You have no live parcel data. Never invent statuses, prices or dates. "
        "Never request passwords or payment details."
    )
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": message},
        ],
        "max_tokens": 180,
        "temperature": 0.2,
    }


def to_answer(data: dict) -> Answer:
    text = data["choices"][0]["message"]["content"]
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Empty response")
    return Answer(answer=text.strip())
