from pydantic import BaseModel
import uuid
from decimal import Decimal


class PaymentCreate(BaseModel):
    order_id: uuid.UUID
    amount: Decimal




class InvoiceRead(BaseModel):
    order_id: uuid.UUID
    status: str


