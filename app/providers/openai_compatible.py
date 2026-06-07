import json
import time
import uuid
from collections.abc import AsyncIterator

import httpx

from app.models.connection import Connection
from app.schemas.chat import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    StreamChunk,
    TokenUsage,
)


class OpenAICompatibleProvider:
    async def chat(
        self,
        connection: Connection,
        api_key: str | None,
        request: ChatCompletionRequest,
    ) -> ChatCompletionResponse:
        headers = self._build_headers(api_key, connection)
        payload = request.model_dump(exclude_none=True)
        payload["stream"] = False

        async with httpx.AsyncClient(timeout=connection.timeout) as client:
            response = await client.post(
                f"{connection.base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        usage = self.parse_usage(data) or TokenUsage()
        return ChatCompletionResponse(
            id=data.get("id", str(uuid.uuid4())),
            created=data.get("created", int(time.time())),
            model=data.get("model", request.model),
            choices=data.get("choices", []),
            usage=usage,
        )

    async def chat_stream(
        self,
        connection: Connection,
        api_key: str | None,
        request: ChatCompletionRequest,
    ) -> AsyncIterator[StreamChunk]:
        headers = self._build_headers(api_key, connection)
        payload = request.model_dump(exclude_none=True)
        payload["stream"] = True
        payload["stream_options"] = {"include_usage": True}

        async with httpx.AsyncClient(timeout=connection.timeout) as client:
            async with client.stream(
                "POST",
                f"{connection.base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:].strip()
                    if data_str == "[DONE]":
                        yield StreamChunk(data={}, is_done=True)
                        break
                    data = json.loads(data_str)
                    usage = self.parse_usage(data)
                    yield StreamChunk(data=data, usage=usage, is_done=False)

    def parse_usage(self, response: dict) -> TokenUsage | None:
        usage = response.get("usage")
        if not usage:
            return None
        return TokenUsage(
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            is_estimated=False,
        )

    def _build_headers(self, api_key: str | None, connection: Connection) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        if connection.extra_headers:
            headers.update(connection.extra_headers)
        return headers
