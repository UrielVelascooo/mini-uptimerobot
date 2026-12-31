from datetime import datetime
from pydantic import BaseModel


class PingLogResponse(BaseModel):
    id: int
    monitor_id: int
    status_code: int | None = None
    response_time_ms: int | None = None
    is_up: bool
    error_message: str | None = None
    checked_at: datetime

    model_config = {"from_attributes": True}