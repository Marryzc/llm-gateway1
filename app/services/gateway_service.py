import time
import uuid
from collections.abc import AsyncIterator

from app.models.connection import Connection
from app.providers.anthropic import AnthropicProvider
from app.providers.base import BaseProvider
from app.providers.openai_compatible import OpenAICompatibleProvider
from app.schemas.chat import ChatCompletionRequest, ChatCompletionResponse, StreamChunk, TokenUsage
from app.services.connection_service import connection_service
from app.services.token_estimator import token_estimator
from app.services.usage_service import usage_service


class GatewayService:
    def __init__(self) -> None:
        self._openai_provider = OpenAICompatibleProvider()
        self._anthropic_provider = AnthropicProvider()

    def get_provider(self, connection: Connection) -> BaseProvider:
        if connection.provider == "anthropic":
            return self._anthropic_provider
        return self._openai_provider

    async def resolve_connection(
        self,
        connections: list[Connection],
        model: str,
        connection_id_header: str | None,
        default_connection_id: str | None,
    ) -> tuple[Connection, str]:
        """Resolve target connection and actual model name from routing rules."""
        if connection_id_header:
            for conn in connections:
                if conn.id == connection_id_header and conn.is_enabled:
                    return conn, model

        if "/" in model:
            prefix, actual_model = model.split("/", 1)
            for conn in connections:
                if conn.id == prefix and conn.is_enabled:
                    return conn, actual_model

        if default_connection_id:
            for conn in connections:
                if conn.id == default_connection_id and conn.is_enabled:
                    return conn, model

        for conn in connections:
            if conn.is_enabled and model in (conn.models or []):
                return conn, model

        raise ValueError(f"No available connection for model: {model}")

    async def chat(
        self,
        connection: Connection,
        request: ChatCompletionRequest,
    ) -> ChatCompletionResponse:
        provider = self.get_provider(connection)
        api_key = connection_service.decrypt_api_key(connection)
        start = time.monotonic()

        response = await provider.chat(
            connection=connection,
            api_key=api_key,
            request=request,
        )

        if not response.usage or response.usage.total_tokens == 0:
            completion_text = ""
            if response.choices:
                completion_text = response.choices[0].get("message", {}).get("content", "")
            response.usage = token_estimator.estimate_usage(
                request.messages, completion_text, request.model
            )

        return response

    async def chat_stream(
        self,
        connection: Connection,
        request: ChatCompletionRequest,
    ) -> AsyncIterator[StreamChunk]:
        provider = self.get_provider(connection)
        api_key = connection_service.decrypt_api_key(connection)

        async for chunk in provider.chat_stream(
            connection=connection,
            api_key=api_key,
            request=request,
        ):
            yield chunk


gateway_service = GatewayService()
