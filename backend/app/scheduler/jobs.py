from app.core.config import settings
from app.core.database import SessionLocal
from app.services.analytics_service import AnalyticsService
from app.services.etl_service import ETLService


async def run_daily_etl() -> None:
    async with SessionLocal() as session:
        await ETLService(session, settings.etl_batch_size).run(job_name="scheduled_daily_etl")


async def run_weekly_deep_analysis() -> None:
    async with SessionLocal() as session:
        await AnalyticsService(session).recompute_snapshots()

