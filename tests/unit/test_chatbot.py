from unittest.mock import patch

import httpx
import pytest

from app.modules.chatbot import service


@pytest.mark.parametrize(
    "result",
    [
        None,
        {},
        {"choices": []},
        {"choices": [{"message": {"content": " "}}]},
        httpx.ReadTimeout("secret"),
        {"choices": [{"message": {"content": " Bonjour "}}]},
    ],
)
def test_chatbot(result, monkeypatch):
    monkeypatch.setattr(service.settings, "url", "https://example.invalid")
    monkeypatch.setattr(service.settings, "model", "test")
    with patch.object(service.repository, "send") as send:
        if isinstance(result, Exception):
            send.side_effect = result
        else:
            send.return_value = result
        if (
            isinstance(result, dict)
            and result.get("choices")
            and result["choices"][0]["message"]["content"].strip()
        ):
            assert service.ask("Bonjour").answer == "Bonjour"
        else:
            with pytest.raises(service.ChatUnavailable):
                service.ask("Bonjour")


def test_unconfigured(monkeypatch):
    monkeypatch.setattr(service.settings, "url", "")
    with pytest.raises(service.ChatUnavailable):
        service.ask("Bonjour")
