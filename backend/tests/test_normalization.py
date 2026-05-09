from datetime import UTC, datetime

from app.pipelines.normalization import NormalizationPipeline, convert_price_to_mad, normalize_category


class RawStub:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


def test_category_normalization_supports_arabic_and_aliases():
    assert normalize_category("عباية") == "Abaya"
    assert normalize_category("abaya dress") == "Abaya"
    assert normalize_category("voile") == "Hijab"


def test_price_conversion_to_mad_works_for_foreign_currencies():
    assert round(convert_price_to_mad(10, None, "EUR"), 2) == 109.0
    assert convert_price_to_mad(None, 149, "MAD") == 149.0


def test_normalization_pipeline_filters_invalid_rows():
    pipeline = NormalizationPipeline()
    raw = [
        RawStub(
            id=1,
            source="modanisa",
            product_name="Linen Abaya",
            product_description="Elegant beige linen abaya for Ramadan",
            category="abaya dress",
            price_original=10,
            price_mad=None,
            currency="EUR",
            rating=4.8,
            reviews_count=50,
            orders_count=20,
            likes=0,
            comments=0,
            shares=0,
            tiktok_views=0,
            image_url="https://example.com/img.jpg",
            product_url="https://example.com/product",
            scraped_at=datetime.now(UTC),
        ),
        RawStub(
            id=2,
            source="shein",
            product_name="",
            product_description="",
            category="abaya",
            price_original=0,
            price_mad=0,
            currency="MAD",
            rating=7.0,
            reviews_count=0,
            orders_count=0,
            likes=0,
            comments=0,
            shares=0,
            tiktok_views=0,
            image_url="https://example.com/img.jpg",
            product_url="notaurl",
            scraped_at=datetime.now(UTC),
        ),
    ]

    records, invalid_count = pipeline.run(raw)

    assert len(records) == 1
    assert invalid_count == 1
    assert records[0].category_normalized == "Abaya"
    assert records[0].price_mad == 109.0

