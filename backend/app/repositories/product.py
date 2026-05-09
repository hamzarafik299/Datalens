from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import delete, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import AnalyticsSnapshot, TrendSnapshot
from app.models.enums import JobStatus
from app.models.product import ETLRun, ProductDuplicateMatch, ProductScoreHistory, ProductScored
from app.pipelines.types import CanonicalProduct
from app.scoring.types import HistoricalMetrics, ScoredProduct


class ProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_top_products(
        self,
        *,
        limit: int,
        offset: int,
        min_score: float,
        category: str | None = None,
        source: str | None = None,
    ) -> tuple[list[ProductScored], int]:
        query = select(ProductScored).where(ProductScored.winning_score >= min_score)
        count_query = select(func.count(ProductScored.id)).where(ProductScored.winning_score >= min_score)

        if category:
            query = query.where(ProductScored.category_normalized == category)
            count_query = count_query.where(ProductScored.category_normalized == category)
        if source:
            query = query.where(ProductScored.source_primary == source)
            count_query = count_query.where(ProductScored.source_primary == source)

        query = query.order_by(desc(ProductScored.winning_score)).offset(offset).limit(limit)

        rows = await self.session.execute(query)
        total = await self.session.scalar(count_query)
        return list(rows.scalars().all()), int(total or 0)

    async def get_product(self, product_id: int) -> ProductScored | None:
        result = await self.session.execute(select(ProductScored).where(ProductScored.id == product_id))
        return result.scalar_one_or_none()

    async def get_products_by_ids(self, product_ids: list[int]) -> list[ProductScored]:
        if not product_ids:
            return []
        result = await self.session.execute(select(ProductScored).where(ProductScored.id.in_(product_ids)))
        return list(result.scalars().all())

    async def get_all_scored(self) -> list[ProductScored]:
        result = await self.session.execute(select(ProductScored).order_by(desc(ProductScored.winning_score)))
        return list(result.scalars().all())

    async def get_recent_history(self, days: int = 90) -> list[ProductScoreHistory]:
        cutoff = date.today() - timedelta(days=days)
        result = await self.session.execute(
            select(ProductScoreHistory).where(ProductScoreHistory.snapshot_date >= cutoff)
        )
        return list(result.scalars().all())

    async def get_historical_metrics(self) -> dict[str, HistoricalMetrics]:
        recent_history = await self.get_recent_history(90)
        grouped_scores: dict[str, list[ProductScoreHistory]] = defaultdict(list)
        cluster_lookup = {}

        products = await self.get_all_scored()
        for product in products:
            cluster_lookup[product.id] = product.cluster_key

        for entry in recent_history:
            cluster_key = cluster_lookup.get(entry.product_id)
            if cluster_key:
                grouped_scores[cluster_key].append(entry)

        metrics: dict[str, HistoricalMetrics] = {}
        for cluster_key, entries in grouped_scores.items():
            scores = [item.winning_score for item in entries]
            social_proxies = [
                item.score_social + item.score_popularity + item.score_trend for item in entries
            ]
            recent_30 = social_proxies[-30:] if len(social_proxies) >= 30 else social_proxies
            recent_90 = social_proxies[-90:] if len(social_proxies) >= 90 else social_proxies

            metrics[cluster_key] = HistoricalMetrics(
                previous_score=float(scores[-1]) if scores else 0.0,
                engagement_30d_avg=float(sum(recent_30) / len(recent_30)) if recent_30 else 0.0,
                engagement_90d_avg=float(sum(recent_90) / len(recent_90)) if recent_90 else 0.0,
                category_density=float(len(entries) / max(len(recent_history), 1)),
            )
        return metrics

    async def upsert_scored_products(self, scored_products: list[ScoredProduct]) -> tuple[int, int]:
        cluster_keys = [item.canonical.cluster_key for item in scored_products]
        existing_rows = await self.session.execute(
            select(ProductScored).where(ProductScored.cluster_key.in_(cluster_keys))
        )
        existing_map = {row.cluster_key: row for row in existing_rows.scalars().all()}

        inserted_count = 0
        updated_count = 0
        touched_products: list[ProductScored] = []

        for scored in scored_products:
            canonical = scored.canonical
            entity = existing_map.get(canonical.cluster_key)
            payload = {
                "source_primary": canonical.source_primary,
                "source_product_ids": canonical.source_product_ids,
                "source_urls": canonical.source_urls,
                "image_url": canonical.image_url,
                "product_url": canonical.product_url,
                "product_name_clean": canonical.product_name_clean,
                "category_normalized": canonical.category_normalized,
                "price_mad": Decimal(str(canonical.price_mad)),
                "rating_avg": canonical.rating_avg,
                "reviews_count": canonical.reviews_count,
                "orders_count": canonical.orders_count,
                "likes": canonical.likes,
                "comments": canonical.comments,
                "shares": canonical.shares,
                "tiktok_views": canonical.tiktok_views,
                "winning_score": scored.winning_score,
                "score_popularity": scored.score_popularity,
                "score_social": scored.score_social,
                "score_trend": scored.score_trend,
                "score_price": scored.score_price,
                "score_unicity": scored.score_unicity,
                "affordability_index": scored.affordability_index,
                "competition_index": scored.competition_index,
                "originality_index": scored.originality_index,
                "trend_7d": scored.trend_7d,
                "trend_30d": scored.trend_30d,
                "trend_90d": scored.trend_90d,
                "tags": canonical.tags,
                "score_explanation": scored.explanation,
                "is_active": True,
                "computed_at": canonical.computed_at,
                "last_seen_at": canonical.last_seen_at,
            }

            if entity is None:
                entity = ProductScored(cluster_key=canonical.cluster_key, **payload)
                self.session.add(entity)
                inserted_count += 1
            else:
                for key, value in payload.items():
                    setattr(entity, key, value)
                updated_count += 1

            touched_products.append(entity)

        await self.session.flush()
        await self._replace_duplicate_matches(scored_products)
        await self._refresh_score_history(touched_products)
        return inserted_count, updated_count

    async def _replace_duplicate_matches(self, scored_products: list[ScoredProduct]) -> None:
        cluster_keys = [item.canonical.cluster_key for item in scored_products]
        if not cluster_keys:
            return

        await self.session.execute(
            delete(ProductDuplicateMatch).where(ProductDuplicateMatch.cluster_key.in_(cluster_keys))
        )
        for scored in scored_products:
            for match in scored.canonical.duplicate_matches:
                self.session.add(
                    ProductDuplicateMatch(
                        cluster_key=match.cluster_key,
                        raw_product_id=match.raw_product_id,
                        similarity_score=match.similarity_score,
                        image_similarity_score=match.image_similarity_score,
                    )
                )

    async def _refresh_score_history(self, products: list[ProductScored]) -> None:
        product_ids = [product.id for product in products if product.id is not None]
        if not product_ids:
            return

        today = date.today()
        await self.session.execute(
            delete(ProductScoreHistory).where(
                ProductScoreHistory.product_id.in_(product_ids),
                ProductScoreHistory.snapshot_date == today,
            )
        )

        for product in products:
            self.session.add(
                ProductScoreHistory(
                    product_id=product.id,
                    snapshot_date=today,
                    winning_score=product.winning_score,
                    score_popularity=product.score_popularity,
                    score_social=product.score_social,
                    score_trend=product.score_trend,
                    score_price=product.score_price,
                    score_unicity=product.score_unicity,
                    trend_30d=product.trend_30d,
                    category_normalized=product.category_normalized,
                    price_mad=Decimal(str(product.price_mad)),
                    tags=product.tags,
                )
            )

    async def dashboard_snapshots(self) -> tuple[list[TrendSnapshot], list[AnalyticsSnapshot]]:
        trends = await self.session.execute(
            select(TrendSnapshot).order_by(desc(TrendSnapshot.computed_at)).limit(24)
        )
        analytics = await self.session.execute(
            select(AnalyticsSnapshot).order_by(desc(AnalyticsSnapshot.computed_at)).limit(24)
        )
        return list(trends.scalars().all()), list(analytics.scalars().all())


class ETLRunRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_last_successful_watermark(self) -> datetime | None:
        result = await self.session.execute(
            select(ETLRun).where(ETLRun.status == JobStatus.completed).order_by(desc(ETLRun.ended_at)).limit(1)
        )
        latest = result.scalar_one_or_none()
        return latest.ended_at if latest else None

    async def create(self, job_name: str) -> ETLRun:
        run = ETLRun(job_name=job_name, status=JobStatus.running)
        self.session.add(run)
        await self.session.flush()
        return run

    async def finalize(
        self,
        run: ETLRun,
        *,
        status: str,
        processed_count: int,
        inserted_count: int,
        updated_count: int,
        invalid_count: int,
        metadata_json: dict,
    ) -> ETLRun:
        run.status = JobStatus(status)
        run.processed_count = processed_count
        run.inserted_count = inserted_count
        run.updated_count = updated_count
        run.invalid_count = invalid_count
        run.metadata_json = metadata_json
        run.ended_at = datetime.now(UTC)
        await self.session.flush()
        await self.session.refresh(run)
        return run
