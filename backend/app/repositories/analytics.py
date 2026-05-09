from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import AnalyticsSnapshot, JobLog, TrendSnapshot


class AnalyticsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def replace_snapshot(self, snapshot_type: str, title: str, data: dict) -> AnalyticsSnapshot:
        snapshot = AnalyticsSnapshot(snapshot_type=snapshot_type, title=title, data=data)
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot

    async def replace_trend_group(self, metric_type: str, subject_type: str, items: list[dict]) -> None:
        await self.session.execute(
            delete(TrendSnapshot).where(
                TrendSnapshot.metric_type == metric_type,
                TrendSnapshot.subject_type == subject_type,
            )
        )
        for item in items:
            self.session.add(
                TrendSnapshot(
                    metric_type=metric_type,
                    subject_type=subject_type,
                    subject_value=item.get("label") or item.get("category") or item.get("season") or "unknown",
                    window=item.get("window", "30d"),
                    growth_rate=float(item.get("growth_rate", item.get("share", 0.0))),
                    momentum_score=float(item.get("value", item.get("avg_score", 0.0))),
                    data=item,
                )
            )

    async def recent_analytics(self, snapshot_type: str, limit: int = 1) -> list[AnalyticsSnapshot]:
        result = await self.session.execute(
            select(AnalyticsSnapshot)
            .where(AnalyticsSnapshot.snapshot_type == snapshot_type)
            .order_by(desc(AnalyticsSnapshot.computed_at))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def recent_trends(self, subject_type: str) -> list[TrendSnapshot]:
        result = await self.session.execute(
            select(TrendSnapshot)
            .where(TrendSnapshot.subject_type == subject_type)
            .order_by(desc(TrendSnapshot.computed_at))
        )
        return list(result.scalars().all())

    async def log_job(self, job_name: str, status: str, message: str | None, details: dict) -> JobLog:
        log = JobLog(job_name=job_name, status=status, message=message, details=details)
        self.session.add(log)
        await self.session.flush()
        return log

