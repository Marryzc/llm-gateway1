from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class UsageStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"


class UsageSource(str, Enum):
    API = "api"
    PLAYGROUND = "playground"


class UsageLogResponse(BaseModel):
    id: str
    connection_id: str
    connection_name: str | None = None
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    is_estimated: bool
    latency_ms: int | None
    status: str
    source: str
    request_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class UsageLogListResponse(BaseModel):
    items: list[UsageLogResponse]
    total: int
    page: int
    page_size: int


class ConnectionUsageSummary(BaseModel):
    connection_id: str
    name: str
    tokens: int
    percentage: float


class UsageSummaryResponse(BaseModel):
    today_total_tokens: int
    today_request_count: int
    today_error_rate: float
    by_connection: list[ConnectionUsageSummary]
    top_models: list[dict[str, int | str]]


class UsageStreamEvent(BaseModel):
    today_total_tokens: int
    today_request_count: int
    by_connection: list[ConnectionUsageSummary]
    latest_log: dict | None = None


class HourlyChartPoint(BaseModel):
    hour: str
    tokens: int
    request_count: int


class UsageLogFilter(BaseModel):
    start_date: datetime | None = None
    end_date: datetime | None = None
    connection_id: str | None = None
    model: str | None = None
    status: UsageStatus | None = None
    source: UsageSource | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
