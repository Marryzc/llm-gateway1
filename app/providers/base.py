from collections.abc import AsyncIterator
from typing import Protocol

from app.models.connection import Connection
from app.schemas.chat import ChatCompletionRequest, ChatCompletionResponse, StreamChunk, TokenUsage


class BaseProvider(Protocol):
    async def chat(
        self,
        connection: Connection,
        api_key: str | None,
        request: ChatCompletionRequest,
    ) -> ChatCompletionResponse: ...

    async def chat_stream(
        self,
        connection: Connection,
        api_key: str | None,
        request: ChatCompletionRequest,
    ) -> AsyncIterator[StreamChunk]: ...

    def parse_usage(self, response: dict) -> TokenUsage | None: ...
