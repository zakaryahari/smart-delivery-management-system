import httpx
import pytest

from app.modules.chatbot import repository
from app.modules.chatbot.config import settings

URL = "/api/v1/chatbot"
QUESTION = {"message": "How can I track a parcel?"}


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setattr(
        settings, "url", "https://example.invalid/v1/chat/completions"
    )
    monkeypatch.setattr(settings, "model", "test-model")


def test_reply(client, configured, monkeypatch):
    def fake_post(url, json, headers, timeout):
        assert json["messages"][-1]["content"] == QUESTION["message"]
        assert json["model"] == "test-model"
        data = {
            "choices": [{"message": {"content": "Use your tracking number."}}]
        }
        return httpx.Response(
            200, json=data, request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(repository.httpx, "post", fake_post)
    assert client.post(URL, json=QUESTION).json() == {
        "answer": "Use your tracking number."
    }


def test_empty_message(client):
    assert client.post(URL, json={"message": "   "}).status_code == 422


def test_missing_config(client, monkeypatch):
    monkeypatch.setattr(settings, "url", "")
    assert client.post(URL, json=QUESTION).status_code == 503


def test_timeout(client, configured, monkeypatch):
    def fail(payload):
        raise httpx.ReadTimeout("private details")

    monkeypatch.setattr(repository, "send", fail)
    response = client.post(URL, json=QUESTION)
    assert response.status_code == 503
    assert "private details" not in response.text


def test_bad_reply(client, configured, monkeypatch):
    monkeypatch.setattr(repository, "send", lambda payload: {"choices": []})
    assert client.post(URL, json=QUESTION).status_code == 503
