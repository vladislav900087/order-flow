import httpx
import uuid
from decimal import Decimal
from settings import settings


class PaymentTimeoutException(Exception):
    pass

class PaymentDeclinedException(Exception):
    pass

class ProviderUnreachableException(Exception):
    pass

class BadRequestException(Exception):
    pass


class PaymentClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client
    async def charge(self, order_id: uuid.UUID, amount: Decimal, idempotency_key: str, x_simulate_error: str | None = None):
        try:
            headers = {"Idempotency-Key": idempotency_key}
            if x_simulate_error is not None:
                headers["X-Simulate-Error"] = x_simulate_error

            result = await self.client.post(
                url=f'{settings.payment_simulator_url}/payments',
                json={'order_id': str(order_id), 'amount': str(amount)},
                headers=headers
            )

            result.raise_for_status()

            return result.json()

        except httpx.TimeoutException as exc:
            raise PaymentTimeoutException(
                "Payment timeout error"
            ) from exc

        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 402:
                raise PaymentDeclinedException(
                    "Your payment attempt has been declined. Please, try again later."
                ) from exc
            elif exc.response.status_code == 400:
                raise BadRequestException(
                    "Bad request"
                ) from exc
            else:
                raise ProviderUnreachableException('Provider is unreachable') from exc

        except httpx.RequestError as exc:
            raise ProviderUnreachableException(
                "Provider is unreachable"
            ) from exc

