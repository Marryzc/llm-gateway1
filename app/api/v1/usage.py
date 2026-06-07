import asyncio
import json

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db, get_redis
from app.models.user import User
from app.schemas.usage import (
    HourlyChartPoint,
    UsageLogListResponse,
    UsageSummaryResponse,
)
from app.services.usage_service import usage_service

router = APIRouter(prefix="/usage", tags=["usage"])


@router.get("/summary", response_model=UsageSummaryResponse)
async def get_usage_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    return await usage_service.get_summary(db, redis, current_user.id)


@router.get("/logs", response_model=UsageLogListResponse)
async def get_usage_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # TODO: implement paginated usage log query with filters
    return UsageLogListResponse(items=[], total=0, page=page, page_size=page_size)


@router.get("/chart/hourly", response_model=list[HourlyChartPoint])
async def get_hourly_chart(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # TODO: implement hourly chart aggregation
    return []


@router.get("/stream")
async def usage_stream(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    async def event_generator():
        channel = f"usage:events:{current_user.id}"
        pubsub = redis.pubsub()
        await pubsub.subscribe(channel)

        snapshot = await usage_service.build_stream_snapshot(db, redis, current_user.id)
        yield f"event: usage_update\ndata: {snapshot.model_dump_json()}\n\n"

        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=30.0)
                if message and message["type"] == "message":
                    snapshot = await usage_service.build_stream_snapshot(db, redis, current_user.id)
                    yield f"event: usage_update\ndata: {snapshot.model_dump_json()}\n\n"
                else:
                    yield ": heartbeat\n\n"
                await asyncio.sleep(0.1)
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.aclose()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"},
    )
