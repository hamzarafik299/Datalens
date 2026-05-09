from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class NormalizedProductRecord:
    raw_product_id: int
    source: str
    product_name_original: str
    product_name_clean: str
    category_original: str | None
    category_normalized: str
    price_mad: float
    rating: float
    reviews_count: int
    orders_count: int
    likes: int
    comments: int
    shares: int
    tiktok_views: int
    image_url: str | None
    product_url: str
    scraped_at: datetime
    description_text: str
    normalized_title_tokens: list[str] = field(default_factory=list)
    tags: dict[str, list[str]] = field(default_factory=dict)


@dataclass(slots=True)
class DuplicateMatchCandidate:
    cluster_key: str
    raw_product_id: int
    similarity_score: float
    image_similarity_score: float = 0.0


@dataclass(slots=True)
class CanonicalProduct:
    cluster_key: str
    source_primary: str
    source_product_ids: list[int]
    source_urls: dict[str, str]
    image_url: str | None
    product_url: str | None
    product_name_clean: str
    category_normalized: str
    price_mad: float
    rating_avg: float
    reviews_count: int
    orders_count: int
    likes: int
    comments: int
    shares: int
    tiktok_views: int
    tags: dict[str, list[str]]
    computed_at: datetime
    last_seen_at: datetime
    duplicate_matches: list[DuplicateMatchCandidate] = field(default_factory=list)
    score_payload: dict[str, Any] = field(default_factory=dict)

