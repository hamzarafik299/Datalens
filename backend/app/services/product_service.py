from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.product import ProductRepository


class ProductService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = ProductRepository(session)

    async def list_top_products(
        self,
        *,
        limit: int,
        offset: int,
        min_score: float,
        category: str | None,
        source: str | None,
    ):
        return await self.repository.list_top_products(
            limit=limit,
            offset=offset,
            min_score=min_score,
            category=category,
            source=source,
        )

    async def get_detail(self, product_id: int):
        return await self.repository.get_product(product_id)

    async def compare(self, product_ids: list[int]):
        return await self.repository.get_products_by_ids(product_ids)

