from fastapi import APIRouter
from app.api.authentication import router as authentication_router
from app.api.orders import router as order_router
from app.api.products import router as product_router


router = APIRouter()

router.include_router(authentication_router)
router.include_router(order_router)
router.include_router(product_router)

