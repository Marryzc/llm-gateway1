from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.connection import Connection
from app.models.usage_log import UsageLog
from app.schemas.connection import (
    PROVIDER_DEFAULTS,
    ConnectionCreate,
    ConnectionResponse,
    ConnectionUpdate,
    ProviderType,
)
from app.services.crypto_service import crypto_service


class ConnectionService:
    async def list_connections(
        self,
        db: AsyncSession,
        user_id: str,
        provider: str | None = None,
        is_enabled: bool | None = None,
    ) -> list[ConnectionResponse]:
        query = select(Connection).where(
            Connection.user_id == user_id,
            Connection.is_deleted.is_(False),
        )
        if provider:
            query = query.where(Connection.provider == provider)
        if is_enabled is not None:
            query = query.where(Connection.is_enabled == is_enabled)

        result = await db.execute(query.order_by(Connection.created_at.desc()))
        connections = result.scalars().all()
        return [await self._to_response(db, conn) for conn in connections]

    async def get_connection(
        self, db: AsyncSession, user_id: str, connection_id: str
    ) -> Connection | None:
        result = await db.execute(
            select(Connection).where(
                Connection.id == connection_id,
                Connection.user_id == user_id,
                Connection.is_deleted.is_(False),
            )
        )
        return result.scalar_one_or_none()

    async def create_connection(
        self, db: AsyncSession, user_id: str, data: ConnectionCreate
    ) -> Connection:
        count = await self._count_user_connections(db, user_id)
        if count >= settings.max_connections_per_user:
            raise ValueError(f"Maximum {settings.max_connections_per_user} connections allowed")

        base_url = data.base_url or PROVIDER_DEFAULTS.get(data.provider)
        api_key_enc = crypto_service.encrypt(data.api_key) if data.api_key else None

        connection = Connection(
            user_id=user_id,
            name=data.name,
            provider=data.provider.value,
            base_url=base_url,
            api_key_enc=api_key_enc,
            models=data.models,
            extra_headers=data.extra_headers,
            timeout=data.timeout,
            notes=data.notes,
            is_default=data.is_default,
        )
        db.add(connection)
        await db.flush()
        return connection

    async def update_connection(
        self,
        db: AsyncSession,
        connection: Connection,
        data: ConnectionUpdate,
    ) -> Connection:
        if data.name is not None:
            connection.name = data.name
        if data.base_url is not None:
            connection.base_url = data.base_url
        if data.models is not None:
            connection.models = data.models
        if data.extra_headers is not None:
            connection.extra_headers = data.extra_headers
        if data.timeout is not None:
            connection.timeout = data.timeout
        if data.notes is not None:
            connection.notes = data.notes
        if data.is_default is not None:
            connection.is_default = data.is_default
        if data.api_key is not None:
            connection.api_key_enc = crypto_service.encrypt(data.api_key)
        elif not data.keep_api_key:
            connection.api_key_enc = None

        connection.updated_at = datetime.now(UTC)
        await db.flush()
        return connection

    async def delete_connection(self, db: AsyncSession, connection: Connection) -> None:
        connection.is_deleted = True
        connection.is_enabled = False
        connection.updated_at = datetime.now(UTC)
        await db.flush()

    async def toggle_connection(self, db: AsyncSession, connection: Connection) -> Connection:
        connection.is_enabled = not connection.is_enabled
        connection.updated_at = datetime.now(UTC)
        await db.flush()
        return connection

    def decrypt_api_key(self, connection: Connection) -> str | None:
        if not connection.api_key_enc:
            return None
        return crypto_service.decrypt(connection.api_key_enc)

    async def _count_user_connections(self, db: AsyncSession, user_id: str) -> int:
        result = await db.execute(
            select(func.count())
            .select_from(Connection)
            .where(Connection.user_id == user_id, Connection.is_deleted.is_(False))
        )
        return result.scalar_one()

    async def _to_response(self, db: AsyncSession, connection: Connection) -> ConnectionResponse:
        today_start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        token_result = await db.execute(
            select(func.coalesce(func.sum(UsageLog.total_tokens), 0)).where(
                UsageLog.connection_id == connection.id,
                UsageLog.created_at >= today_start,
            )
        )
        today_tokens = token_result.scalar_one()

        last_used_result = await db.execute(
            select(func.max(UsageLog.created_at)).where(
                UsageLog.connection_id == connection.id,
            )
        )
        last_used_at = last_used_result.scalar_one()

        masked = None
        if connection.api_key_enc:
            try:
                masked = crypto_service.mask_api_key(crypto_service.decrypt(connection.api_key_enc))
            except Exception:
                masked = "****"

        return ConnectionResponse(
            id=connection.id,
            name=connection.name,
            provider=connection.provider,
            base_url=connection.base_url,
            api_key_masked=masked,
            models=connection.models or [],
            extra_headers=connection.extra_headers,
            timeout=connection.timeout,
            is_enabled=connection.is_enabled,
            is_default=connection.is_default,
            notes=connection.notes,
            today_tokens=today_tokens,
            last_used_at=last_used_at,
            created_at=connection.created_at,
            updated_at=connection.updated_at,
        )


connection_service = ConnectionService()
