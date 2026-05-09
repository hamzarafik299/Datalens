import re
from typing import Iterable
from urllib.parse import urlparse

import polars as pl
from slugify import slugify

from app.pipelines.types import NormalizedProductRecord

CATEGORY_MAP = {
    "abaya": "Abaya",
    "abaya dress": "Abaya",
    "عباية": "Abaya",
    "kimono": "Kimono",
    "caftan kimono": "Kimono",
    "hijab": "Hijab",
    "voile": "Hijab",
    "khimar": "Hijab",
    "jilbab": "Jilbab",
    "long dress": "Long Dress",
    "robe longue": "Long Dress",
    "modest sportswear": "Modest Sportswear",
    "sports hijab": "Modest Sportswear",
    "coordinated outfits": "Coordinated Outfits",
    "ensemble": "Coordinated Outfits",
}

CURRENCY_TO_MAD = {
    "MAD": 1.0,
    "EUR": 10.9,
    "USD": 10.1,
    "TRY": 0.31,
    "GBP": 12.7,
    "AED": 2.75,
}

STOP_WORDS = {
    "for",
    "and",
    "with",
    "the",
    "set",
    "new",
    "woman",
    "women",
    "modest",
    "dress",
    "robe",
    "abaya",
}


def is_valid_url(url: str | None) -> bool:
    if not url:
        return False
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def normalize_category(value: str | None) -> str:
    if not value:
        return "Uncategorized"
    normalized = re.sub(r"\s+", " ", value.strip().lower())
    return CATEGORY_MAP.get(normalized, normalized.title())


def normalize_product_name(value: str) -> tuple[str, list[str]]:
    clean = re.sub(r"[^\w\s\-\/]", " ", value.lower())
    clean = re.sub(r"\s+", " ", clean).strip()
    tokens = [token for token in clean.split(" ") if token and token not in STOP_WORDS]
    return clean.title(), tokens


def convert_price_to_mad(price_original: float | None, price_mad: float | None, currency: str | None) -> float | None:
    if price_mad is not None and price_mad > 0:
        return float(price_mad)
    if price_original is None or price_original <= 0 or not currency:
        return None
    rate = CURRENCY_TO_MAD.get(currency.upper())
    if not rate:
        return None
    return float(price_original * rate)


class NormalizationPipeline:
    def run(self, raw_products: Iterable) -> tuple[list[NormalizedProductRecord], int]:
        rows = [
            {
                "id": item.id,
                "source": item.source,
                "product_name": item.product_name,
                "product_description": item.product_description or "",
                "category": item.category or "",
                "price_original": item.price_original,
                "price_mad": item.price_mad,
                "currency": item.currency or "MAD",
                "rating": item.rating or 0.0,
                "reviews_count": item.reviews_count or 0,
                "orders_count": item.orders_count or 0,
                "likes": item.likes or 0,
                "comments": item.comments or 0,
                "shares": item.shares or 0,
                "tiktok_views": item.tiktok_views or 0,
                "image_url": item.image_url,
                "product_url": item.product_url or "",
                "scraped_at": item.scraped_at,
            }
            for item in raw_products
        ]
        if not rows:
            return [], 0

        df = pl.DataFrame(rows)
        df = df.with_columns(
            [
                pl.col("product_name").fill_null("").str.strip_chars().alias("product_name"),
                pl.col("category").fill_null("").str.strip_chars().alias("category"),
            ]
        )

        price_values = [
            convert_price_to_mad(row["price_original"], row["price_mad"], row["currency"])
            for row in rows
        ]
        df = df.with_columns(pl.Series(name="price_mad_final", values=price_values))

        valid_mask = (
            (pl.col("product_name").str.len_chars() > 0)
            & pl.col("price_mad_final").is_not_null()
            & (pl.col("price_mad_final") > 0)
            & (pl.col("rating") <= 5)
        )
        filtered = df.filter(valid_mask)

        normalized_records: list[NormalizedProductRecord] = []
        for row in filtered.to_dicts():
            if not is_valid_url(row["product_url"]):
                continue

            clean_name, tokens = normalize_product_name(row["product_name"])
            normalized_records.append(
                NormalizedProductRecord(
                    raw_product_id=int(row["id"]),
                    source=str(row["source"]),
                    product_name_original=str(row["product_name"]),
                    product_name_clean=clean_name,
                    category_original=row["category"] or None,
                    category_normalized=normalize_category(row["category"]),
                    price_mad=float(row["price_mad_final"]),
                    rating=float(row["rating"]),
                    reviews_count=int(row["reviews_count"]),
                    orders_count=int(row["orders_count"]),
                    likes=int(row["likes"]),
                    comments=int(row["comments"]),
                    shares=int(row["shares"]),
                    tiktok_views=int(row["tiktok_views"]),
                    image_url=row["image_url"] if is_valid_url(row["image_url"]) else None,
                    product_url=str(row["product_url"]),
                    scraped_at=row["scraped_at"],
                    description_text=str(row["product_description"]),
                    normalized_title_tokens=tokens,
                )
            )

        invalid_count = len(rows) - len(normalized_records)
        return normalized_records, invalid_count


def build_cluster_key(category: str, product_name: str, price_mad: float) -> str:
    bucket = int(round(price_mad / 50.0) * 50)
    return f"{slugify(category)}-{slugify(product_name)[:80]}-{bucket}"

