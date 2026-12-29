from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_report_service
from app.services.reports import ReportService, InvalidInputException
from app.schemas.order import OrderRevenue, OrderQuantity
from app.schemas.product import TopSellingProduct

router = APIRouter(
    prefix='/reports',
    tags=['Reports']
)


@router.get('/revenue', response_model=OrderRevenue, status_code=status.HTTP_200_OK)
async def get_revenue(service: ReportService = Depends(get_report_service)):
    return await service.get_total_revenue()

@router.get('/quantity', response_model=OrderQuantity, status_code=status.HTTP_200_OK)
async def get_quantity(service: ReportService = Depends(get_report_service)):
    return await service.get_order_quantity()

@router.get('/top', response_model=list[TopSellingProduct], status_code=status.HTTP_200_OK)
async def list_top_products(limit: int = Query(default=10, le=1, ge=100), service: ReportService = Depends(get_report_service)):
    try:
        return await service.list_top_selling_products(limit=limit)
    except InvalidInputException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        )

