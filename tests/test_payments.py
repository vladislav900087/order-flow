import httpx
from app.models.user import User
from app.models.order import Order
from app.models.product import Product
from app.services.authentication import hash_password
import uuid



async def test_pay_order_success(client, mock_payment_client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('hashed')
    )

    product = Product(
        name="Test Product",
        quantity=5,
        price=1000,
    )

    db_session.add_all([user, product])

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    order = Order(
        user_id=user.id,
        product_id=product.id,
        quantity=3,
        total_price=3000
    )

    db_session.add(order)

    await db_session.commit()
    await db_session.refresh(order)



    captured_headers = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured_headers.append(request.headers.get('Idempotency-Key'))
        return httpx.Response(201, json={"payment_id": "p-1", "order_id": str(order.id), "amount": "3000.00", "status": "succeeded"})

    mock_payment_client(handler)

    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'hashed'})

    assert login_response.status_code == 200
    token = login_response.json()['access_token']

    response = await client.post(f"/orders/{order.id}/pay", headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 200
    assert response.json()["status"] == "paid"
    assert captured_headers == [str(order.id)]
    assert order.status == 'paid'


async def test_pay_order_timeout(client, mock_payment_client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('hashed')
    )

    product = Product(
        name='Test Product',
        quantity=5,
        price=1000
    )

    db_session.add_all([user, product])

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    order = Order(
        user_id=user.id,
        product_id=product.id,
        quantity=3,
        total_price=3000
    )

    db_session.add(order)

    await db_session.commit()

    await db_session.refresh(order)

    captured_headers = []

    def handler(request: httpx.Request) -> httpx.TimeoutException:

        idempotency_key = request.headers.get('Idempotency-Key')
        timeout_error = request.headers.get('X-Simulate-Error')

        captured_headers.append(idempotency_key)
        captured_headers.append(timeout_error)

        raise httpx.TimeoutException('Payment timeout error')

    mock_payment_client(handler)

    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'hashed'})

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    response = await client.post(f'/orders/{order.id}/pay', headers={'Authorization': f'Bearer {token}', 'X-Simulate-Error': 'Timeout'})

    assert response.status_code == 504
    assert captured_headers == [str(order.id), 'Timeout']
    assert response.json() == {'detail': 'Payment timeout error'}


async def test_pay_order_provider_error(client, mock_payment_client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password(
            'hashed'
        ))

    product = Product(
        name='Test Product',
        quantity=5,
        price=1000
    )

    db_session.add_all([user, product])

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    order = Order(
        user_id=user.id,
        product_id=product.id,
        quantity=3,
        total_price=3000
    )

    db_session.add(order)

    await db_session.commit()

    await db_session.refresh(order)

    captured_headers = []

    def handler(request: httpx.Request) -> httpx.RequestError:

        captured_headers.append(request.headers.get('Idempotency-Key'))
        captured_headers.append(request.headers.get('X-Simulate-Error'))

        raise httpx.RequestError('Provider is unreachable')

    mock_payment_client(handler)


    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'hashed'})

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    response = await client.post(f'/orders/{order.id}/pay', headers={'Authorization': f'Bearer {token}', 'X-Simulate-Error': '500'})

    assert response.status_code == 500
    assert response.json() == {'detail': 'Provider is unreachable'}
    assert captured_headers == [str(order.id), '500']


async def test_pay_order_payment_declined_error(client, mock_payment_client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('hashed')
    )

    product = Product(
        name='Test Product',
        quantity=5,
        price=1000
    )

    db_session.add_all([user, product])

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    order = Order(
        user_id=user.id,
        product_id=product.id,
        quantity=3,
        total_price=3000
    )

    db_session.add(order)

    await db_session.commit()

    await db_session.refresh(order)

    captured_headers = []

    def handler(request: httpx.Request) -> httpx.HTTPStatusError:

        idempotency_key = request.headers.get('Idempotency-Key')
        payment_declined_error = request.headers.get('X-Simulate-Error')

        captured_headers.append(idempotency_key)
        captured_headers.append(payment_declined_error)

        response = httpx.Response(status_code=402, json={'detail': 'Your payment attempt has been declined. Please, try again later'})
        raise httpx.HTTPStatusError(request=request, response=response, message='Your payment attempt has been declined. Please, try again later')

    mock_payment_client(handler)

    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'hashed'})

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    response = await client.post(f'/orders/{order.id}/pay', headers={'Authorization': f'Bearer {token}', 'X-Simulate-Error': '402'})

    assert response.status_code == 402
    assert response.json() == {'detail': 'Your payment attempt has been declined. Please, try again later.'}
    assert captured_headers == [str(order.id), '402']

async def test_pay_order_not_found_error(client, mock_payment_client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('hashed')
    )

    db_session.add(user)

    await db_session.commit()

    await db_session.refresh(user)

    def handler(request: httpx.Request) -> httpx.Response:

        return httpx.Response(status_code=404, json={'detail': 'Order not found'})

    mock_payment_client(handler)


    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'hashed'}
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    response = await client.post(
        f'/orders/{uuid.uuid4()}/pay',
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == 404
    assert response.json() == {'detail': 'Order not found'}

async def test_pay_order_idempotency_logic(client, mock_payment_client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('hashed')
    )

    product = Product(
        name='Test Product',
        quantity=5,
        price=1000
    )

    db_session.add_all([user, product])

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    order = Order(
        user_id=user.id,
        product_id=product.id,
        quantity=3,
        total_price=3000

    )

    db_session.add(order)

    await db_session.commit()

    await db_session.refresh(order)

    captured_headers = []

    def handler(request: httpx.Request) -> httpx.Response:

        captured_headers.append(request.headers.get('Idempotency-Key'))

        return httpx.Response(201, json={'payment_id': 'p-1', 'order_id': str(order.id), 'amount': '3000.00', 'status': 'succeeded'})

    mock_payment_client(handler)

    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'hashed'}
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    response = await client.post(f'/orders/{order.id}/pay', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == 200
    assert response.json()['status'] == 'paid'
    assert captured_headers == [str(order.id)]

    duplicate_response = await client.post(f'/orders/{order.id}/pay', headers={'Authorization': f'Bearer {token}'})

    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {'detail': 'Your order has already been paid'}
    assert captured_headers == [str(order.id)]




