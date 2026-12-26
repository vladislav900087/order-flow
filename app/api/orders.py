from fastapi import APIRouter, Depends, HTTPException, status
from app.api.dependencies import get_order_service, get_current_user
from app.models.user import User
from app.services.orders import OrderService, NotFoundException, InsufficientProductsException, InvalidInputException
from app.schemas.order import OrderRead, OrderCreate
import uuid


router = APIRouter(
    prefix='/orders',
    tags=['Orders']
)

@router.post('', status_code=status.HTTP_201_CREATED, response_model=OrderRead)
async def create_order(body: OrderCreate, current_user: User = Depends(get_current_user), service: OrderService = Depends(get_order_service)):
    try:
        order = await service.create_order(user_id=current_user.id, product_id=body.product_id, quantity=body.quantity)
        return order
    except NotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        ) from exc
    except InsufficientProductsException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc
    except InvalidInputException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc


@router.get('/{order_id}', status_code=status.HTTP_200_OK, response_model=OrderRead)
async def get_order(order_id: uuid.UUID, current_user: User = Depends(get_current_user), service: OrderService = Depends(get_order_service)):
    try:
        order = await service.get_order(
            user_id=current_user.id,
            order_id=order_id
        )

        return order

    except NotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        ) from exc



