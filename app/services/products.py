from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.product import Product
from app.services.orders import InvalidInputException
from typing import TypedDict, Any

class ProductListResult(TypedDict):
    items: list[Product]
    total: int
    limit: int
    offset: int

class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_products(self, page: int = 1, limit: int = 10) -> ProductListResult:

        if page <= 0:
            raise InvalidInputException('Page number must be greater than 0')

        if limit < 1 or limit > 100:
            raise InvalidInputException('Page limit must be between 1 and 100')

        offset = (page - 1) * limit

        count_stmt = select(func.count()).select_from(Product)
        data_stmt = (select(Product)
                     .order_by(Product.created_at.desc(), Product.id.desc())
                     .offset(offset)
                     .limit(limit))


        total = await self.db.scalar(count_stmt) or 0
        products = await self.db.scalars(data_stmt)

        products = list(products.all())

        return {
            'items': products,
            'total': total,
            'limit': limit,
            'offset': offset
        }






