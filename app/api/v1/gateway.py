import json
import uuid
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_user_from_platform_key
from app.database import get_db
from app.models.connection import Connection
from app.models.user import User
from app.schemas.chat import ChatCompletionRequest
from app.services.gateway_service import gateway_service

router = APIRouter(tags=["gateway"])


@router.post("/v1/chat/completions")
async def chat_completions(
    request_body: ChatCompletionRequest,
    current_user: User = Depends(get_user_from_platform_key),
    db: AsyncSession = Depends(get_db),
    x_connection_id: str | None = Header(None, alias="X-Connection-Id"),
):
    result = await db.execute(
        select(Connection).where(
            Connection.user_id == current_user.id,
            Connection.is_deleted.is_(False),
            Connection.is_enabled.is_(True),
        )
    )
    connections = list(result.scalars().all())

    try:
        connection, model = await gateway_service.resolve_connection(
            connections,
            request_body.model,
            x_connection_id,
            current_user.default_connection_id,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    request_body.model = model

    if request_body.stream:
        return StreamingResponse(
            _stream_response(connection, request_body),
            media_type="text/event-stream",
            headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"},
        )

    try:
        response = await gateway_service.chat(connection, request_body)
    except Exception as e:
        raise HTTPException(status_code=504, detail=f"Upstream error: {connection.name}") from e

    return JSONResponse(content=response.model_dump())


async def _stream_response(
    connection,
    request_body: ChatCompletionRequest,
) -> AsyncIterator[str]:
    async for chunk in gateway_service.chat_stream(connection, request_body):
        if chunk.is_done:
            yield "data: [DONE]\n\n"
            break
        yield f"data: {json.dumps(chunk.data)}\n\n"


@router.get("/v1/models")
async def list_models(
    current_user: User = Depends(get_user_from_platform_key),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Connection).where(
            Connection.user_id == current_user.id,
            Connection.is_deleted.is_(False),
            Connection.is_enabled.is_(True),
        )
    )
    connections = result.scalars().all()

    models = []
    for conn in connections:
        for model in conn.models or []:
            models.append(
                {
                    "id": f"{conn.id}/{model}",
                    "object": "model",
                    "owned_by": conn.provider,
                }
            )
            models.append(
                {
                    "id": model,
                    "object": "model",
                    "owned_by": conn.provider,
                }
            )

    return {"object": "list", "data": models}
