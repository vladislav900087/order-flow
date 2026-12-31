from fastapi import FastAPI, Header, HTTPException, status
from app.schemas.payment import PaymentCreate
import uuid
import asyncio
from typing import Any

simulator = FastAPI(
    title="Payment simulator",
    version="1.0.0",
    description="Simulates an external payment API"
)

payments: dict[str, dict] = {}

@simulator.get('/health')
def get_health():
    return {'status': 'ok'}

@simulator.post('/payments', status_code=status.HTTP_201_CREATED)
async def simulate_payment(body: PaymentCreate, idempotency_key: str = Header(..., alias="Idempotency-Key"), x_simulate_error: str | None = Header(default=None, alias="X-Simulate-Error")):

    if x_simulate_error is not None:
        if x_simulate_error.lower() == "timeout":
            await asyncio.sleep(10)
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Timeout error")
        elif x_simulate_error == "500":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Provider error"
            )
        elif x_simulate_error == "402":
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="Payment declined"
            )



    if idempotency_key in payments:
        return payments[idempotency_key]

    payment_id = uuid.uuid4()
    payload = {"payment_id": str(payment_id), "order_id": str(body.order_id), "amount": body.amount, "status": "succeeded"}
    payments[idempotency_key] = payload

    return payments[idempotency_key]


@simulator.get('/payments', status_code=status.HTTP_200_OK)
def list_payments() -> dict[str, Any]:
    return {
        "items": list(payments.values()),
        "count": len(payments)

    }







