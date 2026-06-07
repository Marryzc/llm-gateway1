from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ProviderType(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"
    DASHSCOPE = "dashscope"
    ZHIPU = "zhipu"
    CUSTOM = "custom"


PROVIDER_DEFAULTS: dict[str, str] = {
    ProviderType.OPENAI: "https://api.openai.com/v1",
    ProviderType.ANTHROPIC: "https://api.anthropic.com",
    ProviderType.DEEPSEEK: "https://api.deepseek.com/v1",
    ProviderType.DASHSCOPE: "https://dashscope.aliyuncs.com/compatible-mode/v1",
    ProviderType.ZHIPU: "https://open.bigmodel.cn/api/paas/v4",
}


class ConnectionCreate(BaseModel):
    name: str = Field(max_length=100)
    provider: ProviderType
    base_url: str | None = None
    api_key: str | None = None
    models: list[str] = Field(min_length=1)
    extra_headers: dict[str, str] | None = None
    timeout: int = Field(default=60, ge=5, le=300)
    notes: str | None = None
    is_default: bool = False


class ConnectionUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    base_url: str | None = None
    api_key: str | None = None
    keep_api_key: bool = True
    models: list[str] | None = None
    extra_headers: dict[str, str] | None = None
    timeout: int | None = Field(default=None, ge=5, le=300)
    notes: str | None = None
    is_default: bool | None = None


class ConnectionResponse(BaseModel):
    id: str
    name: str
    provider: str
    base_url: str | None
    api_key_masked: str | None
    models: list[str]
    extra_headers: dict[str, str] | None
    timeout: int
    is_enabled: bool
    is_default: bool
    notes: str | None
    today_tokens: int = 0
    last_used_at: datetime | None = None
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class ConnectionTestResponse(BaseModel):
    success: bool
    message: str
    preview: str | None = None
