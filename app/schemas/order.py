from pydantic import BaseModel, ConfigDict, Field
import uuid
from decimal import Decimal
from datetime import datetime
from app.models.order import OrderStatus


class OrderRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    total_price: Decimal
    status: OrderStatus
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class OrderCreate(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)

class OrderRevenue(BaseModel):
    revenue: Decimal

    model_config = ConfigDict(from_attributes=True)

class OrderQuantity(BaseModel):
    quantity: int

    model_config = ConfigDict(from_attributes=True)
