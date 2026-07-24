"""FastAPI application factory with dependency-injected AgentFacade."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from ai_3d_talker import __version__
from ai_3d_talker.application import AgentFacade
from ai_3d_talker.bootstrap import build_agent
from ai_3d_talker.domain.errors import AI3DTalkerError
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


def create_app(agent: AgentFacade | None = None) -> FastAPI:
    """Create an isolated API app suitable for production and tests."""
    active_agent = agent or build_agent()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        active_agent.close()

    app = FastAPI(
        title="AI_3D_Talker API",
        version=__version__,
        lifespan=lifespan,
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

    return app
