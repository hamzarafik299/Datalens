from datetime import UTC, datetime

from app.models.product import ProductScored


class SeasonalityEngine:
    def map_trends(self, products: list[ProductScored]) -> list[dict]:
        month = datetime.now(UTC).month
        seasonal_context = {
            "summer": month in {6, 7, 8},
            "winter": month in {11, 12, 1, 2},
            "back_to_school": month in {8, 9},
        }

        results = []
        for season in ("ramadan", "eid", "summer", "winter", "back_to_school"):
            matching = []
            for product in products:
                season_tags = {value.replace(" ", "_") for value in product.tags.get("seasons", [])}
                if season in season_tags or seasonal_context.get(season, False):
                    matching.append(product)

            if not matching:
                continue
            results.append(
                {
                    "season": season,
                    "avg_score": round(sum(item.winning_score for item in matching) / len(matching), 2),
                    "top_category": max(
                        {item.category_normalized for item in matching},
                        key=lambda category: sum(1 for product in matching if product.category_normalized == category),
                    ),
                    "count": len(matching),
                }
            )
        return results

