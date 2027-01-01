from fastapi import APIRouter, Depends, HTTPException, status, Header
from app.api.dependencies import get_order_service, get_current_user, get_payment_client
from app.models.user import User
from app.services.orders import OrderService, NotFoundException, InsufficientProductsException, InvalidInputException, OrderAlreadyPaidException
from app.schemas.order import OrderRead, OrderCreate

from app.clients.payments import PaymentClient, PaymentTimeoutException, PaymentDeclinedException, ProviderUnreachableException, BadRequestException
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

@router.post('/{order_id}/pay', status_code=status.HTTP_200_OK)
async def pay_for_order(
        order_id: uuid.UUID,
        client: PaymentClient = Depends(get_payment_client),
        service: OrderService = Depends(get_order_service),
        current_user: User = Depends(get_current_user),
        x_simulate_error: str | None = Header(default=None, alias="X-Simulate-Error")

):
    try:
        order = await service.get_order(
            order_id=order_id,
            user_id=current_user.id,
        )

        service.check_order_status(order=order)


        if x_simulate_error is not None:
            await client.charge(
            order_id=order_id,
            amount=order.total_price,
            idempotency_key=str(order_id),
            x_simulate_error=x_simulate_error
         )
        else:
            result = await client.charge(
                order_id=order_id,
                amount=order.total_price,
                idempotency_key=str(order_id),
            )

            return await service.change_to_paid(
                result=result,
                order=order
            )

    except NotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc)
        ) from exc

    except PaymentTimeoutException as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=str(exc)
        )
    except PaymentDeclinedException as exc:

        raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=str(exc)
            ) from exc

    except BadRequestException as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    except ProviderUnreachableException as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc)
        )

    except OrderAlreadyPaidException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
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





