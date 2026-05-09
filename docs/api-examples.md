# API Examples

## Login

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "admin@datalens.local",
  "password": "ChangeMe123!"
}
```

## Top products

```http
GET /api/v1/top-products?limit=20&min_score=70&category=Abaya
Authorization: Bearer <token>
```

## Compare products

```http
POST /api/v1/products/compare
Authorization: Bearer <token>
Content-Type: application/json

{
  "product_ids": [12, 18, 34]
}
```

## Dashboard stats response shape

```json
{
  "total_products": 812,
  "average_score": 68.4,
  "winning_products": 239,
  "rising_categories": [
    {
      "category": "Abaya",
      "product_count": 142,
      "average_score": 75.2,
      "growth_rate": 0.19
    }
  ],
  "score_distribution": [
    {
      "label": "80-100",
      "value": 118
    }
  ],
  "top_products": [],
  "trend_alerts": [],
  "updated_at": "2026-05-09T09:12:48.120000+00:00"
}
```

