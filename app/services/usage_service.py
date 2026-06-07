import asyncio
import uuid
from datetime import UTC, datetime

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.connection import Connection
from app.models.usage_log import UsageLog
from app.schemas.chat import TokenUsage
from app.schemas.usage import ConnectionUsageSummary, UsageStreamEvent, UsageSummaryResponse


class UsageService:
    async def record_usage(
        self,
        db: AsyncSession,
        redis: Redis,
        *,
        user_id: str,
        connection_id: str,
        model: str,
        usage: TokenUsage,
        latency_ms: int | None,
        status: str,
        source: str,
        request_id: str,
        error_message: str | None = None,
    ) -> UsageLog:
        log = UsageLog(
            user_id=user_id,
            connection_id=connection_id,
            model=model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            is_estimated=usage.is_estimated,
            latency_ms=latency_ms,
            status=status,
            source=source,
            request_id=request_id,
            error_message=error_message,
        )
        db.add(log)
        await db.flush()

        asyncio.create_task(self._update_redis_counters(redis, user_id, connection_id, usage.total_tokens))
        asyncio.create_task(self._publish_usage_event(redis, user_id))

        return log

    async def _update_redis_counters(
        self, redis: Redis, user_id: str, connection_id: str, tokens: int
    ) -> None:
        date_key = datetime.now(UTC).strftime("%Y-%m-%d")
        daily_key = f"usage:daily:{user_id}:{date_key}"
        total_key = f"usage:total:{user_id}:{date_key}"

        pipe = redis.pipeline()
        pipe.hincrby(daily_key, connection_id, tokens)
        pipe.incrby(total_key, tokens)
        pipe.expire(daily_key, 48 * 3600)
        pipe.expire(total_key, 48 * 3600)
        await pipe.execute()

    async def _publish_usage_event(self, redis: Redis, user_id: str) -> None:
        await redis.publish(f"usage:events:{user_id}", "update")

    async def get_summary(self, db: AsyncSession, redis: Redis, user_id: str) -> UsageSummaryResponse:
        # TODO: implement full summary aggregation
        return UsageSummaryResponse(
            today_total_tokens=0,
            today_request_count=0,
            today_error_rate=0.0,
            by_connection=[],
            top_models=[],
        )

    async def build_stream_snapshot(
        self, db: AsyncSession, redis: Redis, user_id: str
    ) -> UsageStreamEvent:
        summary = await self.get_summary(db, redis, user_id)
        return UsageStreamEvent(
            today_total_tokens=summary.today_total_tokens,
            today_request_count=summary.today_request_count,
            by_connection=summary.by_connection,
            latest_log=None,
        )


usage_service = UsageService()
