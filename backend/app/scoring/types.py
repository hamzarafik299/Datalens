from dataclasses import dataclass
from typing import Any

from app.pipelines.types import CanonicalProduct


@dataclass(slots=True)
class HistoricalMetrics:
    previous_score: float = 0.0
    engagement_30d_avg: float = 0.0
    engagement_90d_avg: float = 0.0
    category_density: float = 0.0


@dataclass(slots=True)
class ScoredProduct:
    canonical: CanonicalProduct
    winning_score: float
    score_popularity: float
    score_social: float
    score_trend: float
    score_price: float
    score_unicity: float
    affordability_index: float
    competition_index: float
    originality_index: float
    trend_7d: float
    trend_30d: float
    trend_90d: float
    explanation: dict[str, Any]

