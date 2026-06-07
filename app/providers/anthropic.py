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


class AnthropicProvider:
    async def chat(
        self,
        connection: Connection,
        api_key: str | None,
        request: ChatCompletionRequest,
    ) -> ChatCompletionResponse:
        headers = self._build_headers(api_key, connection)
        payload = self._to_anthropic_payload(request)

        async with httpx.AsyncClient(timeout=connection.timeout) as client:
            response = await client.post(
                f"{connection.base_url.rstrip('/')}/v1/messages",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        usage = self.parse_usage(data) or TokenUsage()
        content = ""
        if data.get("content"):
            content = data["content"][0].get("text", "")

        return ChatCompletionResponse(
            id=data.get("id", str(uuid.uuid4())),
            created=int(time.time()),
            model=data.get("model", request.model),
            choices=[
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                    "finish_reason": data.get("stop_reason", "stop"),
                }
            ],
            usage=usage,
        )

    async def chat_stream(
        self,
        connection: Connection,
        api_key: str | None,
        request: ChatCompletionRequest,
    ) -> AsyncIterator[StreamChunk]:
        headers = self._build_headers(api_key, connection)
        payload = self._to_anthropic_payload(request)
        payload["stream"] = True

        async with httpx.AsyncClient(timeout=connection.timeout) as client:
            async with client.stream(
                "POST",
                f"{connection.base_url.rstrip('/')}/v1/messages",
                headers=headers,
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = json.loads(line[6:])
                    event_type = data.get("type")
                    if event_type == "message_stop":
                        yield StreamChunk(data={}, is_done=True)
                        break
                    usage = self.parse_usage(data) if event_type == "message_delta" else None
                    openai_chunk = self._to_openai_stream_chunk(data, request.model)
                    if openai_chunk:
                        yield StreamChunk(data=openai_chunk, usage=usage, is_done=False)

    def parse_usage(self, response: dict) -> TokenUsage | None:
        usage = response.get("usage")
        if not usage:
            return None
        input_tokens = usage.get("input_tokens", usage.get("prompt_tokens", 0))
        output_tokens = usage.get("output_tokens", usage.get("completion_tokens", 0))
        return TokenUsage(
            prompt_tokens=input_tokens,
            completion_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            is_estimated=False,
        )

    def _build_headers(self, api_key: str | None, connection: Connection) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
        }
        if api_key:
            headers["x-api-key"] = api_key
        if connection.extra_headers:
            headers.update(connection.extra_headers)
        return headers

    def _to_anthropic_payload(self, request: ChatCompletionRequest) -> dict:
        system_messages = [m.content for m in request.messages if m.role == "system"]
        messages = [
            {"role": m.role, "content": m.content}
            for m in request.messages
            if m.role in ("user", "assistant")
        ]
        payload: dict = {
            "model": request.model,
            "messages": messages,
            "max_tokens": request.max_tokens or 4096,
        }
        if system_messages:
            payload["system"] = "\n".join(str(s) for s in system_messages)
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.top_p is not None:
            payload["top_p"] = request.top_p
        if request.stop:
            payload["stop_sequences"] = (
                [request.stop] if isinstance(request.stop, str) else request.stop
            )
        return payload

    def _to_openai_stream_chunk(self, data: dict, model: str) -> dict | None:
        event_type = data.get("type")
        if event_type == "content_block_delta":
            text = data.get("delta", {}).get("text", "")
            return {
                "id": str(uuid.uuid4()),
                "object": "chat.completion.chunk",
                "model": model,
                "choices": [{"index": 0, "delta": {"content": text}, "finish_reason": None}],
            }
        return None
