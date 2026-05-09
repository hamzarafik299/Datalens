from collections import defaultdict

import numpy as np
from sklearn.cluster import KMeans

from app.models.product import ProductScored


class PriceIntelligenceEngine:
    def category_heatmap(self, products: list[ProductScored]) -> list[dict]:
        bands = [(0, 149), (150, 299), (300, 499), (500, 9999)]
        matrix: list[dict] = []

        for category in sorted({product.category_normalized for product in products}):
            scoped = [product for product in products if product.category_normalized == category]
            for minimum, maximum in bands:
                bucket = [
                    product for product in scoped if minimum <= float(product.price_mad) <= maximum
                ]
                matrix.append(
                    {
                        "category": category,
                        "price_band": f"{minimum}-{maximum if maximum < 9999 else '+'}",
                        "avg_score": round(
                            sum(product.winning_score for product in bucket) / len(bucket),
                            2,
                        )
                        if bucket
                        else 0.0,
                        "count": len(bucket),
                    }
                )
        return matrix

    def affordability_clusters(self, products: list[ProductScored]) -> list[dict]:
        if len(products) < 3:
            return []
        features = np.array([[float(item.price_mad), item.winning_score] for item in products])
        model = KMeans(n_clusters=min(3, len(products)), random_state=42, n_init="auto")
        labels = model.fit_predict(features)
        grouped: dict[int, list[ProductScored]] = defaultdict(list)
        for label, product in zip(labels, products, strict=True):
            grouped[int(label)].append(product)

        output = []
        for label, members in grouped.items():
            output.append(
                {
                    "cluster": label,
                    "avg_price": round(sum(float(item.price_mad) for item in members) / len(members), 2),
                    "avg_score": round(sum(item.winning_score for item in members) / len(members), 2),
                    "count": len(members),
                }
            )
        return output

