from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field


class MonitorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    url: HttpUrl
    interval_seconds: int = Field(default=60, ge=10, le=3600)


class MonitorUpdate(BaseModel):
    """Usado en PUT (reemplazo total de configuración)."""
    name: str = Field(min_length=2, max_length=100)
    url: HttpUrl
    interval_seconds: int = Field(ge=10, le=3600)
    is_active: bool = True


class MonitorPatch(BaseModel):
    """Usado en PATCH (actualización parcial: todos opcionales)."""
    name: str | None = Field(default=None, min_length=2, max_length=100)
    url: HttpUrl | None = None
    interval_seconds: int | None = Field(default=None, ge=10, le=3600)
    is_active: bool | None = None


class MonitorResponse(BaseModel):
    id: int
    name: str
    url: str
    interval_seconds: int
    is_active: bool
    owner_id: int
    created_at: datetime

    model_config = {"from_attributes": True}