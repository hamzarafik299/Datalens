from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TrendPoint(BaseModel):
    label: str
    value: float
    growth_rate: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class DashboardStatsResponse(BaseModel):
    total_products: int
    average_score: float
    winning_products: int
    rising_categories: list[dict[str, Any]]
    score_distribution: list[TrendPoint]
    top_products: list[dict[str, Any]]
    trend_alerts: list[dict[str, Any]]
    updated_at: datetime


class CategoryAnalyticsResponse(BaseModel):
    categories: list[dict[str, Any]]
    heatmap: list[dict[str, Any]]
    updated_at: datetime


class TrendAnalyticsResponse(BaseModel):
    categories: list[dict[str, Any]]
    colors: list[dict[str, Any]]
    materials: list[dict[str, Any]]
    price_ranges: list[dict[str, Any]]
    seasonality: list[dict[str, Any]]
    updated_at: datetime
