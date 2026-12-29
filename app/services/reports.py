from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, RowMapping
from app.models.order import Order, OrderStatus
from app.models.product import Product
from app.services.orders import InvalidInputException
from decimal import Decimal


class ReportService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_total_revenue(self) -> dict[str, Decimal]:

        statement = select(func.coalesce(func.sum(Order.total_price), 0)).where(Order.status == OrderStatus.PAID)

        revenue = await self.db.scalar(statement) or Decimal('0')

        return {
            'revenue': revenue
        }

    async def get_order_quantity(self) -> dict[str, int]:

        statement = select(func.count(Order.id)).where(Order.status == OrderStatus.PAID)

        quantity = await self.db.scalar(statement) or 0

        return {"quantity": quantity}

    async def list_top_selling_products(self, limit: int = 10) -> list[RowMapping]:

        if limit < 1 or limit > 100:
            raise InvalidInputException('Limit should be between 1 and 100')

        statement = (select(Product.name, Product.id,
                           func.coalesce(func.sum(Order.quantity), 0).label('units_sold'),
                           func.coalesce(func.sum(Order.total_price), 0).label('revenue')
                            )
                     .join(Order, Product.id == Order.product_id)
                     .where(Order.status == OrderStatus.PAID)
                     .group_by(Product.name, Product.id).order_by(desc("units_sold"), desc("revenue"), Product.id.asc())
                     .limit(limit)
                     )

        result = await self.db.execute(statement)

        products = result.mappings().all()

        return list(products)



