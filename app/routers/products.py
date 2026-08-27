from enum import Enum

from fastapi import APIRouter, HTTPException, Query, status

from app.models import Product, ProductPage
from app.repository import get_product, list_products

router = APIRouter(prefix="/products", tags=["products"])


class SortField(str, Enum):
    NAME = "name"
    CATEGORY = "category"
    PRICE = "price"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


@router.get("", response_model=ProductPage)
def read_products(
    q: str | None = Query(default=None),
    max_price: float | None = Query(default=None, gt=0),
    sort: SortField | None = Query(default=None),
    order: SortOrder = Query(default=SortOrder.ASC),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=20),
) -> ProductPage:
    products = list_products()

    if q is not None:
        needle = q.lower()
        products = [
            product
            for product in products
            if needle in product.name.lower() or needle in product.category.lower()
        ]

    if max_price is not None:
        products = [product for product in products if product.price <= max_price]

    total = len(products)

    if sort is not None:
        products = sorted(
            products,
            key=lambda product: getattr(product, sort.value),
            reverse=order is SortOrder.DESC,
        )

    start = (page - 1) * page_size
    end = start + page_size
    items = products[start:end]

    return ProductPage(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{product_id}", response_model=Product)
def read_product(product_id: int) -> Product:
    product = get_product(product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product
