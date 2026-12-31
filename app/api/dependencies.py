from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.authentication import get_me, InvalidTokenError
from app.models.user import User
from app.services.orders import OrderService
from app.services.products import ProductService
from app.services.reports import ReportService
from app.clients.payments import PaymentClient

bearer = OAuth2PasswordBearer(
    tokenUrl='/auth/login'
)



async def get_current_user(
        token: str = Depends(bearer),
        db: AsyncSession = Depends(get_db)
) -> User:

    try:
        user = await get_me(
            token=token,
            db=db
        )

        return user

    except (InvalidTokenError, ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc)
        ) from exc


def get_order_service(
        db: AsyncSession = Depends(get_db)
) -> OrderService:
    return OrderService(db=db)

def get_product_service(
        db: AsyncSession = Depends(get_db)
) -> ProductService:
    return ProductService(db=db)

def get_report_service(
        db: AsyncSession = Depends(get_db)
) -> ReportService:
    return ReportService(db=db)

def get_payment_client(request: Request) -> PaymentClient:

    http_client = request.app.state.http

    return PaymentClient(
        client=http_client
    )
