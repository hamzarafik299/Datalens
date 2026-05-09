from collections import Counter, defaultdict
from datetime import UTC, date, datetime, timedelta

from app.models.product import ProductScoreHistory, ProductScored


class TrendEngine:
    def compute_category_growth(
        self,
        products: list[ProductScored],
        history: list[ProductScoreHistory],
    ) -> list[dict]:
        current_counts = Counter(product.category_normalized for product in products)
        history_by_category = defaultdict(list)

        thirty_day_cutoff = date.today() - timedelta(days=30)
        for item in history:
            if item.snapshot_date >= thirty_day_cutoff:
                history_by_category[item.category_normalized].append(float(item.winning_score))

        growth = []
        for category, count in current_counts.items():
            baseline = history_by_category.get(category, [])
            baseline_score = sum(baseline) / len(baseline) if baseline else 0.0
            current_avg = sum(product.winning_score for product in products if product.category_normalized == category) / max(count, 1)
            growth.append(
                {
                    "category": category,
                    "product_count": count,
                    "average_score": round(current_avg, 2),
                    "growth_rate": round(self._pct_change(current_avg, baseline_score), 4),
                }
            )
        return sorted(growth, key=lambda item: item["growth_rate"], reverse=True)

    def compute_attribute_trends(
        self,
        products: list[ProductScored],
        attribute: str,
        window_days: int,
    ) -> list[dict]:
        cutoff = datetime.now(UTC) - timedelta(days=window_days)
        counter = Counter()
        for product in products:
            if product.computed_at < cutoff:
                continue
            for value in product.tags.get(attribute, []):
                counter[value] += 1

        total = sum(counter.values()) or 1
        return [
            {
                "label": key,
                "value": count,
                "share": round(count / total, 4),
                "window": f"{window_days}d",
            }
            for key, count in counter.most_common(12)
        ]

    def compute_price_ranges(self, products: list[ProductScored]) -> list[dict]:
        ranges = {
            "0-149": lambda price: 0 <= price < 150,
            "150-299": lambda price: 150 <= price < 300,
            "300-499": lambda price: 300 <= price < 500,
            "500+": lambda price: price >= 500,
        }
        output = []
        for label, matcher in ranges.items():
            selected = [product for product in products if matcher(float(product.price_mad))]
            if not selected:
                continue
            output.append(
                {
                    "label": label,
                    "avg_score": round(sum(item.winning_score for item in selected) / len(selected), 2),
                    "count": len(selected),
                }
            )
        return output

    def _pct_change(self, current: float, baseline: float) -> float:
        if baseline <= 0:
            return 0.0 if current <= 0 else 1.0
        return (current - baseline) / baseline

