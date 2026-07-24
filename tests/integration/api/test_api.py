import json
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


def test_streaming_chat_uses_sse_and_persists_reply() -> None:
    with build_client() as client:
        response = client.post("/api/v1/chat/stream", json={"message": "流式你好"})

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        events = [
            json.loads(line.removeprefix("data: "))
            for line in response.text.splitlines()
            if line.startswith("data: ")
        ]
        content = "".join(event.get("content", "") for event in events)
        assert "流式你好" in content
        assert any(event["type"] == "done" for event in events)

        start_event = next(event for event in events if event["type"] == "start")
        conversation_id = start_event["conversation_id"]
        conversation = client.get(f"/api/v1/conversations/{conversation_id}").json()
        assert len(conversation["messages"]) == 2


def test_openapi_contract_exposes_versioned_chat_endpoints() -> None:
    with build_client() as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    document = response.json()
    assert document["info"]["title"] == "AI_3D_Talker API"
    assert "/api/v1/chat" in document["paths"]
    stream_operation = document["paths"]["/api/v1/chat/stream"]["post"]
    assert "text/event-stream" in stream_operation["responses"]["200"]["content"]


def test_local_web_origin_is_allowed_by_cors() -> None:
    with build_client() as client:
        response = client.options(
            "/api/v1/chat/stream",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
