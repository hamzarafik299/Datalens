from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi_cache.decorator import cache
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.core.database import get_db
from app.schemas.analytics import DashboardStatsResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/stats", response_model=DashboardStatsResponse)
@cache(expire=60)
async def dashboard_stats(
    _: Annotated[object, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> DashboardStatsResponse:
    data = await AnalyticsService(session).dashboard_stats()
    return DashboardStatsResponse(**data)
