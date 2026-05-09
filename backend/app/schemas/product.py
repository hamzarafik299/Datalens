from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.schemas.common import PaginationMeta


class ProductSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_primary: str
    image_url: str | None
    product_url: str | None
    product_name_clean: str
    category_normalized: str
    price_mad: float
    winning_score: float
    score_popularity: float
    score_social: float
    score_trend: float
    score_price: float
    score_unicity: float
    trend_7d: float
    trend_30d: float
    trend_90d: float
    tags: dict[str, Any]
    computed_at: datetime


class ProductListResponse(BaseModel):
    meta: PaginationMeta
    items: list[ProductSummary]


class ProductDetail(ProductSummary):
    source_product_ids: list[int]
    source_urls: dict[str, str]
    rating_avg: float
    reviews_count: int
    orders_count: int
    likes: int
    comments: int
    shares: int
    tiktok_views: int
    affordability_index: float
    competition_index: float
    originality_index: float
    score_explanation: dict[str, Any]
    last_seen_at: datetime


class ProductCompareRequest(BaseModel):
    product_ids: list[int]


class ProductCompareResponse(BaseModel):
    items: list[ProductDetail]

