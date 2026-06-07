import pytest

from app.services.gateway_service import GatewayService
from app.models.connection import Connection


@pytest.fixture
def gateway():
    return GatewayService()


def _make_connection(conn_id: str, models: list[str], enabled: bool = True) -> Connection:
    conn = Connection(
        id=conn_id,
        user_id="user-1",
        name="Test",
        provider="openai",
        base_url="https://api.openai.com/v1",
        models=models,
        is_enabled=enabled,
    )
    return conn


@pytest.mark.asyncio
async def test_resolve_by_header(gateway):
    connections = [_make_connection("conn_a", ["gpt-4o"]), _make_connection("conn_b", ["deepseek-chat"])]
    conn, model = await gateway.resolve_connection(connections, "gpt-4o", "conn_b", None)
    assert conn.id == "conn_b"
    assert model == "gpt-4o"


@pytest.mark.asyncio
async def test_resolve_by_model_prefix(gateway):
    connections = [_make_connection("conn_a", ["gpt-4o"])]
    conn, model = await gateway.resolve_connection(connections, "conn_a/gpt-4o", None, None)
    assert conn.id == "conn_a"
    assert model == "gpt-4o"


@pytest.mark.asyncio
async def test_resolve_by_model_name(gateway):
    connections = [_make_connection("conn_a", ["gpt-4o"])]
    conn, model = await gateway.resolve_connection(connections, "gpt-4o", None, None)
    assert conn.id == "conn_a"
    assert model == "gpt-4o"


@pytest.mark.asyncio
async def test_resolve_not_found(gateway):
    connections = [_make_connection("conn_a", ["gpt-4o"], enabled=False)]
    with pytest.raises(ValueError, match="No available connection"):
        await gateway.resolve_connection(connections, "unknown-model", None, None)
