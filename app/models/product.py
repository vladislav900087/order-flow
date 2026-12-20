from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UUID, String, NUMERIC, Integer, DateTime, func, CheckConstraint
import uuid
from decimal import Decimal
from app.database import Base
from datetime import datetime




class Product(Base):

    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint(
            "price >= 0 AND quantity >= 0",
            name="price_quantity_check",

        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(
        String(255),
    )
    price: Mapped[Decimal] = mapped_column(
        NUMERIC(10, 2),
        default=Decimal("0")
    )
    quantity: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    orders: Mapped[list["Order"]] = relationship(
        back_populates="product"
    )




