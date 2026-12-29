from pydantic import BaseModel, ConfigDict
import uuid
from decimal import Decimal
from datetime import datetime


class ProductRead(BaseModel):
    id: uuid.UUID
    name: str
    price: Decimal
    quantity: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductListResult(BaseModel):
    items: list[ProductRead]
    total: int
    limit: int
    offset: int

    model_config = ConfigDict(from_attributes=True)

class TopSellingProduct(BaseModel):
    id: uuid.UUID
    name: str
    units_sold: int
    revenue: Decimal

    model_config = ConfigDict(from_attributes=True)


