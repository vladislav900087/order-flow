from app.models.order import Order, OrderStatus
from app.models.product import Product

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid


class NotFoundException(Exception):
    pass

class InvalidInputException(Exception):
    pass

class InsufficientProductsException(Exception):
    pass



class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_order(self, user_id: uuid.UUID, product_id: str, quantity: int) -> Order:

        if quantity <= 0:
            raise InvalidInputException('Quantity must be greater than 0')

        product_id = uuid.UUID(product_id)



        statement = select(Product).where(Product.id == product_id).with_for_update()

        product = await self.db.scalar(statement)


        if product is None:
            raise NotFoundException('Product not found')

        if product.quantity <= 0:
            raise InsufficientProductsException('This product is out of stock')

        if product.quantity < quantity:
            raise InsufficientProductsException('Your quantity exceeds the product quantity on stock')

        total_price = product.price * quantity





        order = Order(
            user_id=user_id,
            product_id=product_id,
            quantity=quantity,
            total_price=total_price,
            status=OrderStatus.PENDING
        )

        self.db.add(order)

        product.quantity -= quantity

        await self.db.commit()
        await self.db.refresh(order)


        return order


    async def get_order(self, user_id: uuid.UUID, order_id: uuid.UUID) -> Order:

        order_stmt = select(Order).where(Order.user_id == user_id).where(Order.id == order_id)

        order = await self.db.scalar(order_stmt)

        if order is None:
            raise NotFoundException('Order not found')


        return order









