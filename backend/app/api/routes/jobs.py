from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_admin
from app.core.config import settings
from app.core.database import get_db
from app.schemas.jobs import ETLRunResponse
from app.schemas.common import MessageResponse
from app.services.analytics_service import AnalyticsService
from app.services.etl_service import ETLService

router = APIRouter()


@router.post("/run-etl", response_model=ETLRunResponse)
async def trigger_etl(
    session: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(require_admin)],
) -> ETLRunResponse:
    result = await ETLService(session, settings.etl_batch_size).run(job_name="manual_admin_etl")
    return ETLRunResponse(
        id=result["run_id"],
        job_name=result["job_name"],
        status=result["status"],
        processed_count=result["processed_count"],
        inserted_count=result["inserted_count"],
        updated_count=result["updated_count"],
        invalid_count=result["invalid_count"],
        started_at=result["started_at"],
        ended_at=result["ended_at"],
    )


@router.post("/recompute-analytics", response_model=MessageResponse)
async def recompute_analytics(
    session: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(require_admin)],
) -> MessageResponse:
    await AnalyticsService(session).recompute_snapshots()
    return MessageResponse(message="Analytics snapshots recomputed")
