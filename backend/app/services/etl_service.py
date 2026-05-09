from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.pipelines.deduplication import DeduplicationPipeline
from app.pipelines.enrichment import NLPEnrichmentPipeline
from app.pipelines.ingestion import RawProductIngestion
from app.pipelines.normalization import NormalizationPipeline
from app.repositories.analytics import AnalyticsRepository
from app.repositories.product import ETLRunRepository, ProductRepository
from app.scoring.engine import WinningScoreEngine
from app.services.analytics_service import AnalyticsService


class ETLService:
    def __init__(self, session: AsyncSession, batch_size: int) -> None:
        self.session = session
        self.batch_size = batch_size
        self.ingestion = RawProductIngestion(session)
        self.normalization = NormalizationPipeline()
        self.enrichment = NLPEnrichmentPipeline()
        self.deduplication = DeduplicationPipeline()
        self.scoring_engine = WinningScoreEngine()
        self.product_repository = ProductRepository(session)
        self.etl_repository = ETLRunRepository(session)
        self.analytics_repository = AnalyticsRepository(session)

    async def run(self, job_name: str = "daily_etl") -> dict:
        run = await self.etl_repository.create(job_name)
        await self.session.commit()

        try:
            watermark = await self.etl_repository.get_last_successful_watermark()
            raw_products = await self.ingestion.load_incremental(watermark, self.batch_size)
            normalized_records, invalid_count = self.normalization.run(raw_products)
            enriched_records = self.enrichment.enrich(normalized_records)
            canonical_products = self.deduplication.run(enriched_records)

            historical_metrics = await self.product_repository.get_historical_metrics()
            scored_products = self.scoring_engine.score_products(canonical_products, historical_metrics)
            inserted_count, updated_count = await self.product_repository.upsert_scored_products(scored_products)

            await self.etl_repository.finalize(
                run,
                status="completed",
                processed_count=len(raw_products),
                inserted_count=inserted_count,
                updated_count=updated_count,
                invalid_count=invalid_count,
                metadata_json={
                    "clusters": len(canonical_products),
                    "watermark": watermark.isoformat() if watermark else None,
                },
            )
            await self.analytics_repository.log_job(
                job_name=job_name,
                status="completed",
                message="ETL and scoring completed successfully",
                details={"clusters": len(canonical_products)},
            )
            await self.session.commit()

            analytics_service = AnalyticsService(self.session)
            await analytics_service.recompute_snapshots()

            return {
                "run_id": run.id,
                "job_name": run.job_name,
                "status": "completed",
                "processed_count": len(raw_products),
                "inserted_count": inserted_count,
                "updated_count": updated_count,
                "invalid_count": invalid_count,
                "clusters": len(canonical_products),
                "started_at": run.started_at,
                "ended_at": run.ended_at,
            }
        except Exception as exc:
            await self.etl_repository.finalize(
                run,
                status="failed",
                processed_count=0,
                inserted_count=0,
                updated_count=0,
                invalid_count=0,
                metadata_json={"error": str(exc)},
            )
            await self.analytics_repository.log_job(
                job_name=job_name,
                status="failed",
                message=str(exc),
                details={},
            )
            await self.session.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"ETL failed: {exc}",
            ) from exc
