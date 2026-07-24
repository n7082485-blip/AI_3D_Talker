"""DeepSeek adapter isolated behind the provider-neutral LLM contract."""

from __future__ import annotations

from collections.abc import Iterator
from typing import NoReturn, cast

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    OpenAI,
    omit,
)
from openai import (
    AuthenticationError as OpenAIAuthenticationError,
)
from openai import (
    RateLimitError as OpenAIRateLimitError,
)
from openai.types.chat import ChatCompletionMessageParam

from ai_3d_talker.domain.entities import (
    ChatChunk,
    ChatRequest,
    ChatResponse,
    ProviderCapabilities,
    TokenUsage,
)
from ai_3d_talker.domain.errors import (
    AuthenticationError,
    NetworkError,
    ProviderError,
    RateLimitError,
)
from ai_3d_talker.domain.ports import LLMProvider


class DeepSeekProvider(LLMProvider):
    """Use DeepSeek's OpenAI-compatible endpoint without leaking SDK types."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: float,
        max_retries: int,
        client: OpenAI | None = None,
    ) -> None:
        self._api_key_present = bool(api_key.strip())
        self._model = model.strip()
        self._client = client or OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout_seconds,
            max_retries=max_retries,
        )

    @property
    def name(self) -> str:
        return "deepseek"

    @property
    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(streaming=True, tool_calling=True)

    def _messages(self, request: ChatRequest) -> list[ChatCompletionMessageParam]:
        return [
            cast(
                ChatCompletionMessageParam,
                {"role": message.role.value, "content": message.content},
            )
            for message in request.messages
        ]

    def _raise_translated(self, error: Exception) -> NoReturn:
        if isinstance(error, OpenAIAuthenticationError):
            raise AuthenticationError(str(error)) from error
        if isinstance(error, OpenAIRateLimitError):
            raise RateLimitError(str(error)) from error
        if isinstance(error, (APITimeoutError, APIConnectionError)):
            raise NetworkError(str(error)) from error
        if isinstance(error, APIStatusError):
            if error.status_code in {401, 403}:
                raise AuthenticationError(str(error)) from error
            if error.status_code == 429:
                raise RateLimitError(str(error)) from error
        raise ProviderError(str(error)) from error

    def complete(self, request: ChatRequest) -> ChatResponse:
        try:
            completion = self._client.chat.completions.create(
                model=request.model or self._model,
                messages=self._messages(request),
                temperature=request.temperature if request.temperature is not None else omit,
                max_tokens=request.max_tokens if request.max_tokens is not None else omit,
                stream=False,
            )
        except Exception as error:
            self._raise_translated(error)

        if not completion.choices:
            raise ProviderError("DeepSeek returned no completion choices.")
        content = completion.choices[0].message.content
        if not content or not content.strip():
            raise ProviderError("DeepSeek returned an empty response.")

        usage = completion.usage
        token_usage = (
            TokenUsage(
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
            )
            if usage is not None
            else None
        )
        return ChatResponse(
            content=content,
            request_id=request.request_id,
            provider=self.name,
            model=completion.model or request.model or self._model,
            finish_reason=completion.choices[0].finish_reason,
            usage=token_usage,
        )

    def stream(self, request: ChatRequest) -> Iterator[ChatChunk]:
        finish_reason: str | None = None
        model = request.model or self._model
        try:
            stream = self._client.chat.completions.create(
                model=model,
                messages=self._messages(request),
                temperature=request.temperature if request.temperature is not None else omit,
                max_tokens=request.max_tokens if request.max_tokens is not None else omit,
                stream=True,
            )
            for event in stream:
                if event.model:
                    model = event.model
                for choice in event.choices:
                    if choice.finish_reason is not None:
                        finish_reason = choice.finish_reason
                    content = choice.delta.content or ""
                    if content:
                        yield ChatChunk(
                            content=content,
                            request_id=request.request_id,
                            provider=self.name,
                            model=model,
                        )
        except Exception as error:
            self._raise_translated(error)

        yield ChatChunk(
            content="",
            request_id=request.request_id,
            provider=self.name,
            model=model,
            is_final=True,
            finish_reason=finish_reason,
        )

    def healthcheck(self) -> bool:
        return self._api_key_present and bool(self._model)

    def close(self) -> None:
        self._client.close()
