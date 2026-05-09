from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import ProductRaw


class RawProductIngestion:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def load_incremental(self, watermark: datetime | None, batch_size: int) -> list[ProductRaw]:
        query = (
            select(ProductRaw)
            .where(ProductRaw.is_active.is_(True))
            .order_by(ProductRaw.scraped_at.asc())
            .limit(batch_size)
        )
        if watermark is not None:
            query = query.where(ProductRaw.scraped_at > watermark)

        result = await self.session.execute(query)
        return list(result.scalars().all())

