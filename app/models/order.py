from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UUID, NUMERIC, DateTime, ForeignKey, Integer, Enum as SQLEnum, func, CheckConstraint
from app.database import Base
from datetime import datetime
from decimal import Decimal
import uuid
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    DELIVERED = "delivered"


def get_enum_values(enum_cls):
    return [member.value for member in enum_cls]


class Order(Base):

    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "total_price >= 0 AND quantity > 0",
            name='total_price_quantity_check'
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("products.id")
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        default=1
    )
    total_price: Mapped[Decimal] = mapped_column(
        NUMERIC(10, 2),
        default=Decimal("0")
    )

    status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(OrderStatus,
                values_callable=get_enum_values
                ),
        default=OrderStatus.PENDING.value,

    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="orders",
    )

    product: Mapped["Product"] = relationship(
        back_populates="orders"
    )








