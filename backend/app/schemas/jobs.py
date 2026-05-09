from datetime import datetime

from pydantic import BaseModel


class ETLRunResponse(BaseModel):
    id: int
    job_name: str
    status: str
    processed_count: int
    inserted_count: int
    updated_count: int
    invalid_count: int
    started_at: datetime | None
    ended_at: datetime | None
