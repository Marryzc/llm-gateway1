import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models.connection import Connection
from app.models.user import User
from app.schemas.chat import ChatCompletionRequest
from app.services.connection_service import connection_service
from app.services.gateway_service import gateway_service

router = APIRouter(prefix="/playground", tags=["playground"])


@router.post("/chat")
async def playground_chat(
    request_body: ChatCompletionRequest,
    connection_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    connection = await connection_service.get_connection(db, current_user.id, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    if not connection.is_enabled:
        raise HTTPException(status_code=400, detail="Connection is disabled")

    if request_body.stream:
        return StreamingResponse(
            _playground_stream(connection, request_body),
            media_type="text/event-stream",
            headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"},
        )

    try:
        response = await gateway_service.chat(connection, request_body)
    except Exception as e:
        raise HTTPException(status_code=504, detail=f"Upstream error: {connection.name}") from e

    # TODO: record usage with source=playground
    return JSONResponse(content=response.model_dump())


async def _playground_stream(
    connection: Connection,
    request_body: ChatCompletionRequest,
) -> AsyncIterator[str]:
    async for chunk in gateway_service.chat_stream(connection, request_body):
        if chunk.is_done:
            yield "data: [DONE]\n\n"
            break
        payload = chunk.model_dump()
        yield f"data: {json.dumps(payload)}\n\n"
