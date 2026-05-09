from datetime import UTC, date, datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, Float, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import JobStatus


class ProductRaw(Base):
    __tablename__ = "products_raw"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    source: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    product_name: Mapped[str] = mapped_column(String(500), nullable=False)
    product_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    price_original: Mapped[float | None] = mapped_column(Float, nullable=True)
    price_mad: Mapped[float | None] = mapped_column(Float, nullable=True, index=True)
    currency: Mapped[str | None] = mapped_column(String(20), nullable=True)
    rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    reviews_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    orders_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    likes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    comments: Mapped[int | None] = mapped_column(Integer, nullable=True)
    shares: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tiktok_views: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    product_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class ProductScored(Base):
    __tablename__ = "products_scored"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cluster_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    source_primary: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    source_product_ids: Mapped[list[int]] = mapped_column(JSON, nullable=False, default=list)
    source_urls: Mapped[dict[str, str]] = mapped_column(JSON, nullable=False, default=dict)
    image_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    product_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    product_name_clean: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    category_normalized: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    price_mad: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, index=True)
    rating_avg: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    reviews_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    orders_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    likes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    comments: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    shares: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    tiktok_views: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    winning_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    score_popularity: Mapped[float] = mapped_column(Float, nullable=False)
    score_social: Mapped[float] = mapped_column(Float, nullable=False)
    score_trend: Mapped[float] = mapped_column(Float, nullable=False)
    score_price: Mapped[float] = mapped_column(Float, nullable=False)
    score_unicity: Mapped[float] = mapped_column(Float, nullable=False)
    affordability_index: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    competition_index: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    originality_index: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    trend_7d: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    trend_30d: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    trend_90d: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    tags: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    score_explanation: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)

    history: Mapped[list["ProductScoreHistory"]] = relationship(back_populates="product", cascade="all, delete-orphan")


class ProductDuplicateMatch(Base):
    __tablename__ = "product_duplicate_matches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cluster_key: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    raw_product_id: Mapped[int] = mapped_column(ForeignKey("products_raw.id", ondelete="CASCADE"), nullable=False)
    similarity_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    image_similarity_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)


class ProductScoreHistory(Base):
    __tablename__ = "product_score_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products_scored.id", ondelete="CASCADE"), nullable=False, index=True)
    snapshot_date: Mapped[date] = mapped_column(Date, default=lambda: datetime.now(UTC).date(), nullable=False, index=True)
    winning_score: Mapped[float] = mapped_column(Float, nullable=False)
    score_popularity: Mapped[float] = mapped_column(Float, nullable=False)
    score_social: Mapped[float] = mapped_column(Float, nullable=False)
    score_trend: Mapped[float] = mapped_column(Float, nullable=False)
    score_price: Mapped[float] = mapped_column(Float, nullable=False)
    score_unicity: Mapped[float] = mapped_column(Float, nullable=False)
    trend_30d: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    category_normalized: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    price_mad: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    tags: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)

    product: Mapped[ProductScored] = relationship(back_populates="history")


class ETLRun(Base):
    __tablename__ = "etl_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    status: Mapped[JobStatus] = mapped_column(default=JobStatus.pending, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    processed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    inserted_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    invalid_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

