from datetime import UTC, datetime

from app.pipelines.types import CanonicalProduct
from app.scoring.engine import WinningScoreEngine


def build_product(name: str, score_seed: int, category: str = "Abaya") -> CanonicalProduct:
    return CanonicalProduct(
        cluster_key=f"cluster-{name}",
        source_primary="modanisa",
        source_product_ids=[score_seed],
        source_urls={"modanisa": f"https://example.com/{name}"},
        image_url="https://example.com/image.jpg",
        product_url=f"https://example.com/{name}",
        product_name_clean=name,
        category_normalized=category,
        price_mad=250 + score_seed,
        rating_avg=4.0 + (score_seed / 100),
        reviews_count=100 + score_seed,
        orders_count=60 + score_seed,
        likes=350 + score_seed,
        comments=50 + score_seed,
        shares=25 + score_seed,
        tiktok_views=5000 + (score_seed * 100),
        tags={
            "colors": ["beige"],
            "materials": ["linen"],
            "styles": ["minimal"],
            "keywords": ["ramadan", "flowy"],
            "seasons": ["ramadan"],
        },
        computed_at=datetime.now(UTC),
        last_seen_at=datetime.now(UTC),
    )


def test_winning_score_engine_returns_bounded_scores():
    engine = WinningScoreEngine()
    products = [
        build_product("linen abaya", 10),
        build_product("premium hijab set", 20, category="Hijab"),
        build_product("sport jilbab", 30, category="Jilbab"),
    ]

    scored = engine.score_products(products, historical_metrics={})

    assert len(scored) == 3
    for item in scored:
        assert 0 <= item.winning_score <= 100
        assert 0 <= item.score_popularity <= 100
        assert 0 <= item.score_social <= 100


def test_winning_score_engine_ranks_stronger_signal_higher():
    engine = WinningScoreEngine()
    low = build_product("entry abaya", 1)
    high = build_product("viral abaya", 120)

    scored = engine.score_products([low, high], historical_metrics={})
    scores = {item.canonical.product_name_clean: item.winning_score for item in scored}

    assert scores["viral abaya"] > scores["entry abaya"]
