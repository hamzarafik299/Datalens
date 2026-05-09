from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi_cache.decorator import cache
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.core.database import get_db
from app.schemas.analytics import CategoryAnalyticsResponse, TrendAnalyticsResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/categories", response_model=CategoryAnalyticsResponse)
@cache(expire=120)
async def category_analytics(
    _: Annotated[object, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> CategoryAnalyticsResponse:
    data = await AnalyticsService(session).category_analytics()
    return CategoryAnalyticsResponse(**data)


@router.get("/trends", response_model=TrendAnalyticsResponse)
@cache(expire=120)
async def trend_analytics(
    _: Annotated[object, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> TrendAnalyticsResponse:
    data = await AnalyticsService(session).trend_analytics()
    return TrendAnalyticsResponse(**data)
