from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.price_intelligence import PriceIntelligenceEngine
from app.analytics.seasonality import SeasonalityEngine
from app.analytics.trend_engine import TrendEngine
from app.repositories.analytics import AnalyticsRepository
from app.repositories.product import ProductRepository


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.product_repository = ProductRepository(session)
        self.analytics_repository = AnalyticsRepository(session)
        self.trend_engine = TrendEngine()
        self.price_engine = PriceIntelligenceEngine()
        self.seasonality_engine = SeasonalityEngine()

    async def recompute_snapshots(self) -> None:
        products = await self.product_repository.get_all_scored()
        history = await self.product_repository.get_recent_history(90)

        category_growth = self.trend_engine.compute_category_growth(products, history)
        color_trends_30d = self.trend_engine.compute_attribute_trends(products, "colors", 30)
        material_trends_30d = self.trend_engine.compute_attribute_trends(products, "materials", 30)
        price_ranges = self.trend_engine.compute_price_ranges(products)
        heatmap = self.price_engine.category_heatmap(products)
        affordability_clusters = self.price_engine.affordability_clusters(products)
        seasonality = self.seasonality_engine.map_trends(products)

        await self.analytics_repository.replace_snapshot(
            "dashboard_stats",
            "Dashboard Stats",
            {
                "total_products": len(products),
                "average_score": round(
                    sum(product.winning_score for product in products) / max(len(products), 1),
                    2,
                ),
                "winning_products": len([product for product in products if product.winning_score >= 70]),
                "top_products": [
                    {
                        "id": product.id,
                        "name": product.product_name_clean,
                        "score": product.winning_score,
                        "category": product.category_normalized,
                    }
                    for product in products[:10]
                ],
                "rising_categories": category_growth[:6],
                "score_distribution": self._score_distribution(products),
                "trend_alerts": self._trend_alerts(category_growth, color_trends_30d, material_trends_30d),
                "updated_at": datetime.now(UTC).isoformat(),
            },
        )
        await self.analytics_repository.replace_snapshot(
            "categories",
            "Category Analytics",
            {
                "categories": category_growth,
                "heatmap": heatmap,
                "affordability_clusters": affordability_clusters,
                "updated_at": datetime.now(UTC).isoformat(),
            },
        )
        await self.analytics_repository.replace_snapshot(
            "trends",
            "Trend Analytics",
            {
                "categories": category_growth,
                "colors": color_trends_30d,
                "materials": material_trends_30d,
                "price_ranges": price_ranges,
                "seasonality": seasonality,
                "updated_at": datetime.now(UTC).isoformat(),
            },
        )

        await self.analytics_repository.replace_trend_group("growth", "category", category_growth)
        await self.analytics_repository.replace_trend_group("dominance", "color", color_trends_30d)
        await self.analytics_repository.replace_trend_group("dominance", "material", material_trends_30d)
        await self.analytics_repository.replace_trend_group("seasonality", "season", seasonality)

        await self.session.commit()

    async def dashboard_stats(self) -> dict:
        snapshot = await self.analytics_repository.recent_analytics("dashboard_stats")
        if snapshot:
            return snapshot[0].data
        return {
            "total_products": 0,
            "average_score": 0.0,
            "winning_products": 0,
            "rising_categories": [],
            "score_distribution": [],
            "top_products": [],
            "trend_alerts": [],
            "updated_at": datetime.now(UTC).isoformat(),
        }

    async def category_analytics(self) -> dict:
        snapshot = await self.analytics_repository.recent_analytics("categories")
        if snapshot:
            return snapshot[0].data
        return {
            "categories": [],
            "heatmap": [],
            "updated_at": datetime.now(UTC).isoformat(),
        }

    async def trend_analytics(self) -> dict:
        snapshot = await self.analytics_repository.recent_analytics("trends")
        if snapshot:
            return snapshot[0].data
        return {
            "categories": [],
            "colors": [],
            "materials": [],
            "price_ranges": [],
            "seasonality": [],
            "updated_at": datetime.now(UTC).isoformat(),
        }

    def _score_distribution(self, products) -> list[dict]:
        buckets = {
            "0-39": lambda score: 0 <= score < 40,
            "40-59": lambda score: 40 <= score < 60,
            "60-79": lambda score: 60 <= score < 80,
            "80-100": lambda score: score >= 80,
        }
        return [
            {
                "label": label,
                "value": len([product for product in products if matcher(product.winning_score)]),
            }
            for label, matcher in buckets.items()
        ]

    def _trend_alerts(self, categories: list[dict], colors: list[dict], materials: list[dict]) -> list[dict]:
        alerts = []
        if categories:
            alerts.append(
                {
                    "type": "category",
                    "title": f"{categories[0]['category']} is accelerating",
                    "description": f"Growth rate {categories[0]['growth_rate']:.0%}",
                }
            )
        if colors:
            alerts.append(
                {
                    "type": "color",
                    "title": f"{colors[0]['label'].title()} is dominating",
                    "description": f"{colors[0]['share']:.0%} share over 30 days",
                }
            )
        if materials:
            alerts.append(
                {
                    "type": "material",
                    "title": f"{materials[0]['label'].title()} is rising",
                    "description": f"{materials[0]['share']:.0%} material share",
                }
            )
        return alerts
