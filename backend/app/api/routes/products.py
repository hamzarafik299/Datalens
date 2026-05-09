from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi_cache.decorator import cache
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.schemas.common import PaginationMeta
from app.schemas.product import ProductCompareRequest, ProductCompareResponse, ProductDetail, ProductListResponse, ProductSummary
from app.services.product_service import ProductService

router = APIRouter()
router_top = APIRouter()


@router_top.get("/top-products", response_model=ProductListResponse)
@cache(expire=60)
@limiter.limit(f"{settings.rate_limit_per_minute}/minute")
async def top_products(
    request: Request,
    _: Annotated[object, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    min_score: float = Query(default=70.0, ge=0, le=100),
    category: str | None = Query(default=None),
    source: str | None = Query(default=None),
) -> ProductListResponse:
    items, total = await ProductService(session).list_top_products(
        limit=limit,
        offset=offset,
        min_score=min_score,
        category=category,
        source=source,
    )
    return ProductListResponse(
        meta=PaginationMeta(total=total, limit=limit, offset=offset),
        items=[ProductSummary.model_validate(item) for item in items],
    )


@router.get("/{product_id}", response_model=ProductDetail)
@cache(expire=60)
async def product_detail(
    product_id: int,
    _: Annotated[object, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> ProductDetail:
    product = await ProductService(session).get_detail(product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductDetail.model_validate(product)


@router.post("/compare", response_model=ProductCompareResponse)
@cache(expire=30)
async def compare_products(
    payload: ProductCompareRequest,
    _: Annotated[object, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
) -> ProductCompareResponse:
    if len(payload.product_ids) < 2 or len(payload.product_ids) > 5:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide between 2 and 5 products")
    products = await ProductService(session).compare(payload.product_ids)
    return ProductCompareResponse(items=[ProductDetail.model_validate(item) for item in products])
