import logging

import httpx

from app.core.exceptions import BusinessError
from app.modules.chatbot import mapper, repository
from app.modules.chatbot.config import settings
from app.modules.chatbot.schema import Answer

logger = logging.getLogger(__name__)


class ChatUnavailable(BusinessError):
    status_code = 503
    code = "CHAT_UNAVAILABLE"


def ask(message: str) -> Answer:
    if not settings.url or not settings.model:
        raise ChatUnavailable("Chatbot non configuré")

    payload = mapper.to_payload(message, settings.model)
    try:
        result = repository.send(payload)
        return mapper.to_answer(result)
    except (httpx.HTTPError, httpx.InvalidURL, ValueError, KeyError, IndexError, TypeError) as exc:
        logger.warning("Chatbot error: %s", type(exc).__name__)
        raise ChatUnavailable("Chatbot temporairement indisponible") from exc
