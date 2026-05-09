from collections import defaultdict
from datetime import UTC, datetime

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.pipelines.normalization import build_cluster_key
from app.pipelines.types import CanonicalProduct, DuplicateMatchCandidate, NormalizedProductRecord


class DeduplicationPipeline:
    def run(self, records: list[NormalizedProductRecord]) -> list[CanonicalProduct]:
        if not records:
            return []

        grouped: dict[str, list[NormalizedProductRecord]] = defaultdict(list)
        for record in records:
            grouped[record.category_normalized].append(record)

        canonical_products: list[CanonicalProduct] = []
        for category, items in grouped.items():
            canonical_products.extend(self._deduplicate_category(category, items))
        return canonical_products

    def _deduplicate_category(
        self,
        category: str,
        items: list[NormalizedProductRecord],
    ) -> list[CanonicalProduct]:
        titles = [" ".join(item.normalized_title_tokens) or item.product_name_clean for item in items]
        similarity_matrix = self._similarity_matrix(titles)
        parents = list(range(len(items)))

        def find(index: int) -> int:
            while parents[index] != index:
                parents[index] = parents[parents[index]]
                index = parents[index]
            return index

        def union(left: int, right: int) -> None:
            root_left = find(left)
            root_right = find(right)
            if root_left != root_right:
                parents[root_right] = root_left

        for left in range(len(items)):
            for right in range(left + 1, len(items)):
                price_gap = abs(items[left].price_mad - items[right].price_mad) / max(items[left].price_mad, 1.0)
                if similarity_matrix[left, right] >= 0.78 and price_gap <= 0.20:
                    union(left, right)

        clustered: dict[int, list[tuple[NormalizedProductRecord, float]]] = defaultdict(list)
        for index, record in enumerate(items):
            root = find(index)
            local_similarity = float(similarity_matrix[index].mean()) if len(items) > 1 else 1.0
            clustered[root].append((record, local_similarity))

        canonical_products: list[CanonicalProduct] = []
        for cluster_items in clustered.values():
            ranked = sorted(
                cluster_items,
                key=lambda entry: (
                    entry[0].orders_count + entry[0].reviews_count + entry[0].likes,
                    entry[0].scraped_at,
                ),
                reverse=True,
            )
            representative = ranked[0][0]
            combined_tags = self._merge_tags([record.tags for record, _ in cluster_items])
            cluster_key = build_cluster_key(category, representative.product_name_clean, representative.price_mad)

            match_payload = [
                DuplicateMatchCandidate(
                    cluster_key=cluster_key,
                    raw_product_id=record.raw_product_id,
                    similarity_score=round(score, 4),
                    image_similarity_score=0.0,
                )
                for record, score in cluster_items
            ]

            canonical_products.append(
                CanonicalProduct(
                    cluster_key=cluster_key,
                    source_primary=representative.source,
                    source_product_ids=[record.raw_product_id for record, _ in cluster_items],
                    source_urls={record.source: record.product_url for record, _ in cluster_items},
                    image_url=representative.image_url,
                    product_url=representative.product_url,
                    product_name_clean=representative.product_name_clean,
                    category_normalized=category,
                    price_mad=round(sum(record.price_mad for record, _ in cluster_items) / len(cluster_items), 2),
                    rating_avg=round(sum(record.rating for record, _ in cluster_items) / len(cluster_items), 2),
                    reviews_count=sum(record.reviews_count for record, _ in cluster_items),
                    orders_count=sum(record.orders_count for record, _ in cluster_items),
                    likes=sum(record.likes for record, _ in cluster_items),
                    comments=sum(record.comments for record, _ in cluster_items),
                    shares=sum(record.shares for record, _ in cluster_items),
                    tiktok_views=sum(record.tiktok_views for record, _ in cluster_items),
                    tags=combined_tags,
                    computed_at=datetime.now(UTC),
                    last_seen_at=max(record.scraped_at for record, _ in cluster_items),
                    duplicate_matches=match_payload,
                )
            )

        return canonical_products

    def _similarity_matrix(self, titles: list[str]) -> np.ndarray:
        if len(titles) == 1:
            return np.array([[1.0]])
        vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        matrix = vectorizer.fit_transform(titles)
        return cosine_similarity(matrix)

    def _merge_tags(self, tag_sets: list[dict[str, list[str]]]) -> dict[str, list[str]]:
        merged: dict[str, list[str]] = defaultdict(list)
        for tags in tag_sets:
            for key, values in tags.items():
                merged[key].extend(values)
        return {key: sorted(dict.fromkeys(values)) for key, values in merged.items()}

