from typing import cast

from fastapi.testclient import TestClient

from ai_3d_talker.application import AgentFacade, ConversationService
from ai_3d_talker.infrastructure.llm import MockLLMProvider
from ai_3d_talker.infrastructure.persistence import InMemoryConversationRepository
from ai_3d_talker.presentation.api import create_app


def build_client() -> TestClient:
    agent = AgentFacade(MockLLMProvider(), ConversationService(InMemoryConversationRepository()))
    return TestClient(create_app(agent))


def test_health_and_chat_flow() -> None:
    with build_client() as client:
        health = client.get("/api/v1/health")
        chat = client.post("/api/v1/chat", json={"message": "API 你好"})

        assert health.status_code == 200
        assert health.json()["provider"] == "mock"
        assert chat.status_code == 200
        payload = cast(dict[str, object], chat.json())
        assert payload["provider"] == "mock"
        assert "API 你好" in str(payload["content"])

        conversation_id = str(payload["conversation_id"])
        conversation = client.get(f"/api/v1/conversations/{conversation_id}")
        assert conversation.status_code == 200
        assert len(conversation.json()["messages"]) == 2


def test_missing_conversation_returns_stable_error() -> None:
    with build_client() as client:
        response = client.get("/api/v1/conversations/missing")

    assert response.status_code == 404
    assert response.json()["code"] == "AI3D_CONVERSATION_NOT_FOUND"
