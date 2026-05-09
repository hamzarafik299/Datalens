from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.scheduler.jobs import run_daily_etl, run_weekly_deep_analysis


class SchedulerService:
    def __init__(self) -> None:
        self.scheduler = AsyncIOScheduler(timezone=settings.scheduler_timezone)

    def start(self) -> None:
        self.scheduler.add_job(
            run_daily_etl,
            CronTrigger(hour=2, minute=0),
            id="daily-etl",
            replace_existing=True,
        )
        self.scheduler.add_job(
            run_weekly_deep_analysis,
            CronTrigger(day_of_week="sun", hour=3, minute=0),
            id="weekly-analysis",
            replace_existing=True,
        )
        self.scheduler.start()

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)

