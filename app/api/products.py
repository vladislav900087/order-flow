from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_product_service
from app.services.products import ProductService, InvalidInputException
from app.schemas.product import ProductListResult


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.get("", response_model=ProductListResult, status_code=status.HTTP_200_OK)
async def list_products(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    service: ProductService = Depends(get_product_service)
):
    try:
        result = await service.list_products(page=page, limit=limit)
        return result
    except InvalidInputException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc
