from collections import Counter, defaultdict

import numpy as np
from sklearn.preprocessing import MinMaxScaler

from app.pipelines.types import CanonicalProduct
from app.scoring.types import HistoricalMetrics, ScoredProduct


def safe_minmax(values: list[float]) -> np.ndarray:
    if not values:
        return np.array([])
    if len(set(values)) == 1:
        return np.ones(len(values))
    scaler = MinMaxScaler()
    return scaler.fit_transform(np.array(values).reshape(-1, 1)).reshape(-1)


class WinningScoreEngine:
    POPULARITY_WEIGHT = 0.30
    SOCIAL_WEIGHT = 0.25
    TREND_WEIGHT = 0.20
    PRICE_WEIGHT = 0.15
    UNICITY_WEIGHT = 0.10

    def score_products(
        self,
        products: list[CanonicalProduct],
        historical_metrics: dict[str, HistoricalMetrics],
    ) -> list[ScoredProduct]:
        if not products:
            return []

        prices = [float(item.price_mad) for item in products]
        price_norm = safe_minmax(prices)
        review_norm = safe_minmax([np.log1p(item.reviews_count) for item in products])
        orders_norm = safe_minmax([np.log1p(item.orders_count) for item in products])
        likes_norm = safe_minmax([np.log1p(item.likes) for item in products])
        comments_norm = safe_minmax([np.log1p(item.comments) for item in products])
        shares_norm = safe_minmax([np.log1p(item.shares) for item in products])
        views_norm = safe_minmax([np.log1p(item.tiktok_views) for item in products])

        category_medians = self._category_medians(products)
        category_counts = Counter(item.category_normalized for item in products)
        rare_tag_scores = self._rare_tag_scores(products)

        growth_30 = []
        growth_90 = []
        acceleration = []
        for item in products:
            historical = historical_metrics.get(item.cluster_key, HistoricalMetrics())
            current_engagement = self._engagement_value(item)
            g30 = self._pct_change(current_engagement, historical.engagement_30d_avg or current_engagement)
            g90 = self._pct_change(current_engagement, historical.engagement_90d_avg or current_engagement)
            growth_30.append(g30)
            growth_90.append(g90)
            acceleration.append(g30 - g90)

        growth_30_norm = safe_minmax(growth_30)
        growth_90_norm = safe_minmax(growth_90)
        acceleration_norm = safe_minmax(acceleration)

        scored_products: list[ScoredProduct] = []
        for index, product in enumerate(products):
            historical = historical_metrics.get(product.cluster_key, HistoricalMetrics())

            popularity_score = (
                ((product.rating_avg / 5.0) * 0.35)
                + (review_norm[index] * 0.30)
                + (orders_norm[index] * 0.35)
            ) * 100

            social_score = (
                (likes_norm[index] * 0.25)
                + (comments_norm[index] * 0.20)
                + (shares_norm[index] * 0.25)
                + (views_norm[index] * 0.30)
            ) * 100

            trend_score = (
                (growth_30_norm[index] * 0.45)
                + (growth_90_norm[index] * 0.30)
                + (acceleration_norm[index] * 0.25)
            ) * 100

            median_price = category_medians[product.category_normalized]
            affordability_index = max(0.0, 1.0 - abs(product.price_mad - median_price) / max(median_price, 1.0))
            estimated_cost = self._estimate_production_cost(product)
            margin_index = max(0.0, min(1.0, (product.price_mad - estimated_cost) / max(product.price_mad, 1.0)))
            price_score = ((affordability_index * 0.60) + (margin_index * 0.40)) * 100

            competition_index = min(1.0, category_counts[product.category_normalized] / max(len(products), 1))
            density_adjustment = min(1.0, historical.category_density or competition_index)
            competition_index = max(competition_index, density_adjustment)
            originality_index = rare_tag_scores[product.cluster_key]
            unicity_score = (((1.0 - competition_index) * 0.55) + (originality_index * 0.45)) * 100

            winning_score = (
                popularity_score * self.POPULARITY_WEIGHT
                + social_score * self.SOCIAL_WEIGHT
                + trend_score * self.TREND_WEIGHT
                + price_score * self.PRICE_WEIGHT
                + unicity_score * self.UNICITY_WEIGHT
            )

            explanation = {
                "weights": {
                    "popularity": self.POPULARITY_WEIGHT,
                    "social": self.SOCIAL_WEIGHT,
                    "trend": self.TREND_WEIGHT,
                    "price": self.PRICE_WEIGHT,
                    "unicity": self.UNICITY_WEIGHT,
                },
                "signals": {
                    "rating_avg": product.rating_avg,
                    "reviews_count": product.reviews_count,
                    "orders_count": product.orders_count,
                    "likes": product.likes,
                    "comments": product.comments,
                    "shares": product.shares,
                    "tiktok_views": product.tiktok_views,
                    "estimated_production_cost": round(estimated_cost, 2),
                    "category_median_price": round(median_price, 2),
                    "previous_score": historical.previous_score,
                },
                "normalized": {
                    "review_norm": round(float(review_norm[index]), 4),
                    "orders_norm": round(float(orders_norm[index]), 4),
                    "likes_norm": round(float(likes_norm[index]), 4),
                    "comments_norm": round(float(comments_norm[index]), 4),
                    "shares_norm": round(float(shares_norm[index]), 4),
                    "views_norm": round(float(views_norm[index]), 4),
                    "price_norm": round(float(price_norm[index]), 4),
                    "growth_30_norm": round(float(growth_30_norm[index]), 4),
                    "growth_90_norm": round(float(growth_90_norm[index]), 4),
                    "acceleration_norm": round(float(acceleration_norm[index]), 4),
                },
            }

            scored_products.append(
                ScoredProduct(
                    canonical=product,
                    winning_score=round(float(winning_score), 2),
                    score_popularity=round(float(popularity_score), 2),
                    score_social=round(float(social_score), 2),
                    score_trend=round(float(trend_score), 2),
                    score_price=round(float(price_score), 2),
                    score_unicity=round(float(unicity_score), 2),
                    affordability_index=round(float(affordability_index), 4),
                    competition_index=round(float(competition_index), 4),
                    originality_index=round(float(originality_index), 4),
                    trend_7d=round(float(growth_30[index] * 0.40 + acceleration[index] * 0.60), 4),
                    trend_30d=round(float(growth_30[index]), 4),
                    trend_90d=round(float(growth_90[index]), 4),
                    explanation=explanation,
                )
            )

        return scored_products

    def _engagement_value(self, product: CanonicalProduct) -> float:
        return (
            product.likes
            + (product.comments * 1.5)
            + (product.shares * 2.5)
            + (product.tiktok_views / 100.0)
            + (product.orders_count * 1.2)
        )

    def _pct_change(self, current: float, baseline: float) -> float:
        if baseline <= 0:
            return 0.0 if current <= 0 else 1.0
        return (current - baseline) / baseline

    def _category_medians(self, products: list[CanonicalProduct]) -> dict[str, float]:
        grouped: dict[str, list[float]] = defaultdict(list)
        for product in products:
            grouped[product.category_normalized].append(float(product.price_mad))
        return {key: float(np.median(values)) for key, values in grouped.items()}

    def _estimate_production_cost(self, product: CanonicalProduct) -> float:
        category_cost_factor = {
            "Abaya": 0.42,
            "Hijab": 0.30,
            "Jilbab": 0.45,
            "Long Dress": 0.48,
            "Kimono": 0.40,
            "Modest Sportswear": 0.52,
            "Coordinated Outfits": 0.56,
        }
        factor = category_cost_factor.get(product.category_normalized, 0.45)
        material_premium = 0.06 if {"satin", "linen", "silk"} & set(product.tags.get("materials", [])) else 0.0
        return float(product.price_mad) * (factor + material_premium)

    def _rare_tag_scores(self, products: list[CanonicalProduct]) -> dict[str, float]:
        tag_counter = Counter()
        for product in products:
            for key in ("colors", "materials", "styles", "keywords"):
                tag_counter.update(product.tags.get(key, []))

        scores: dict[str, float] = {}
        for product in products:
            tags = []
            for key in ("colors", "materials", "styles", "keywords"):
                tags.extend(product.tags.get(key, []))
            if not tags:
                scores[product.cluster_key] = 0.25
                continue
            inverse = [1 / tag_counter[tag] for tag in tags if tag_counter[tag] > 0]
            scores[product.cluster_key] = min(1.0, float(np.mean(inverse) * len(tags)))
        return scores

