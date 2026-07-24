"""FastAPI application factory with dependency-injected AgentFacade."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from ai_3d_talker import __version__
from ai_3d_talker.application import AgentFacade
from ai_3d_talker.bootstrap import build_agent
from ai_3d_talker.domain.errors import AI3DTalkerError
from ai_3d_talker.infrastructure.config import AppSettings, load_settings
from ai_3d_talker.presentation.api.schemas import (
    ChatInput,
    ChatOutput,
    ConversationSummaryView,
    ConversationView,
    CreateConversationInput,
    DeleteResponse,
    ErrorResponse,
    HealthResponse,
)


def create_app(agent: AgentFacade | None = None, settings: AppSettings | None = None) -> FastAPI:
    """Create an isolated API app suitable for production and tests."""
    active_settings = settings or (load_settings() if agent is None else AppSettings())
    active_agent = agent or build_agent(active_settings)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        active_agent.close()

    app = FastAPI(
        title="AI_3D_Talker API",
        version=__version__,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.resolved_cors_origins,
        # Local-network origins are useful for phone testing. Production deployments
        # should set an explicit HTTPS origin through AI3D_CORS_ORIGINS.
        allow_origin_regex=(
            r"^http://(localhost|127\.0\.0\.1|10(?:\.\d{1,3}){3}|"
            r"192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})"
            r"(?::\d+)?$"
            if active_settings.environment == "development"
            else None
        ),
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(AI3DTalkerError)
    async def handle_expected_error(_: Request, error: AI3DTalkerError) -> JSONResponse:
        http_status = (
            status.HTTP_404_NOT_FOUND
            if error.code == "AI3D_CONVERSATION_NOT_FOUND"
            else status.HTTP_400_BAD_REQUEST
        )
        payload = ErrorResponse(code=error.code, message=error.user_message)
        return JSONResponse(status_code=http_status, content=payload.model_dump())

    @app.get("/api/v1/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            provider=active_agent.provider_name,
            provider_ready=active_agent.provider_ready,
            version=__version__,
        )

    @app.post(
        "/api/v1/conversations",
        response_model=ConversationView,
        status_code=status.HTTP_201_CREATED,
    )
    def create_conversation(body: CreateConversationInput) -> ConversationView:
        return ConversationView.from_domain(active_agent.create_conversation(body.title))

    @app.get("/api/v1/conversations", response_model=list[ConversationSummaryView])
    def list_conversations() -> list[ConversationSummaryView]:
        return [
            ConversationSummaryView.from_application(item)
            for item in active_agent.list_conversations()
        ]

    @app.get("/api/v1/conversations/{conversation_id}", response_model=ConversationView)
    def get_conversation(conversation_id: str) -> ConversationView:
        return ConversationView.from_domain(active_agent.get_conversation(conversation_id))

    @app.delete("/api/v1/conversations/{conversation_id}", response_model=DeleteResponse)
    def delete_conversation(conversation_id: str) -> DeleteResponse:
        return DeleteResponse(deleted=active_agent.delete_conversation(conversation_id))

    @app.post("/api/v1/chat", response_model=ChatOutput)
    def chat(body: ChatInput) -> ChatOutput:
        reply = active_agent.chat(body.message, body.conversation_id)
        return ChatOutput.from_application(reply)

    @app.post(
        "/api/v1/chat/stream",
        response_class=StreamingResponse,
        responses={
            status.HTTP_200_OK: {
                "description": (
                    "Server-sent events containing start, chunk, done, or error records."
                ),
                "content": {"text/event-stream": {"schema": {"type": "string"}}},
            }
        },
    )
    def stream_chat(body: ChatInput) -> StreamingResponse:
        conversation_id = body.conversation_id
        if conversation_id is None:
            conversation_id = active_agent.create_conversation().id

        def encode_event(payload: dict[str, object]) -> str:
            return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

        def generate_events() -> Iterator[str]:
            yield encode_event({"type": "start", "conversation_id": conversation_id})
            try:
                for chunk in active_agent.stream_chat(body.message, conversation_id):
                    if chunk.content:
                        yield encode_event(
                            {
                                "type": "chunk",
                                "conversation_id": conversation_id,
                                "content": chunk.content,
                            }
                        )
                yield encode_event({"type": "done", "conversation_id": conversation_id})
            except AI3DTalkerError as error:
                yield encode_event(
                    {
                        "type": "error",
                        "conversation_id": conversation_id,
                        "code": error.code,
                        "message": error.user_message,
                    }
                )

        return StreamingResponse(
            generate_events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return app
