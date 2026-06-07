from datetime import datetime

from pydantic import BaseModel, Field


class PlatformKeyCreate(BaseModel):
    name: str = Field(max_length=100)


class PlatformKeyResponse(BaseModel):
    id: str
    name: str
    key_masked: str
    is_enabled: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class PlatformKeyCreatedResponse(PlatformKeyResponse):
    key: str
