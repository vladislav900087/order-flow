from app.models.user import User
from app.models.product import Product
from app.models.order import Order, OrderStatus
from app.services.authentication import hash_password
import uuid




async def test_get_health(client):

    response = await client.get('/health')

    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}

async def test_create_order(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    product = Product(
        name='Test Product',
        price=1000,
        quantity=5,
    )

    db_session.add(user)
    db_session.add(product)

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'password123'})

    assert login_response.status_code == 200
    token = login_response.json()['access_token']

    create_response = await client.post('/orders', json={'product_id': str(product.id), 'quantity': 3}, headers={'Authorization': f'Bearer {token}'})

    assert create_response.status_code == 201

    assert create_response.json()['total_price'] == '3000.00'
    assert create_response.json()['product_id'] == str(product.id)

    assert product.quantity == 2

async def test_cannot_create_order_with_zero_quantity(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    product = Product(
        name='Test Product',
        price=1000,
        quantity=5
    )

    db_session.add(user)
    db_session.add(product)

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'password123'})

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    create_response = await client.post(
        '/orders',
        json={'product_id': str(product.id), 'quantity': 0},
        headers={'Authorization': f'Bearer {token}'}
    )

    assert create_response.status_code == 422

async def test_cannot_create_order_if_product_is_out_of_stock(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    product = Product(
        name='Test Product',
        price=1000,
        quantity=0
    )

    db_session.add(user)
    db_session.add(product)

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'password123'}
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    create_response = await client.post(
        '/orders',
        json={'product_id': str(product.id), 'quantity': 2},
        headers={'Authorization': f'Bearer {token}'}

    )

    assert create_response.status_code == 409
    assert create_response.json() == {'detail': 'This product is out of stock'}

async def test_cannot_create_order_if_quantity_exceeds_products_quantity(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    product = Product(
        name='Test Product',
        price=1000,
        quantity=2
    )

    db_session.add(user)
    db_session.add(product)

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'password123'}
    )

    assert login_response.status_code == 200
    token = login_response.json()['access_token']

    create_response = await client.post(
        '/orders',
        json={'product_id': str(product.id), 'quantity': 5},
        headers={'Authorization': f'Bearer {token}'}
    )

    assert create_response.status_code == 409
    assert create_response.json() == {'detail': 'Your quantity exceeds the product quantity on stock'}


async def test_cannot_create_order_for_missing_product(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    db_session.add(user)

    await db_session.commit()
    await db_session.refresh(user)

    uid = uuid.uuid4()

    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'password123'}
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    create_response = await client.post(
        '/orders',
        json={'product_id': str(uid), 'quantity': 2},
        headers={'Authorization': f'Bearer {token}'}
    )

    assert create_response.status_code == 404
    assert create_response.json() == {'detail': 'Product not found'}

async def test_get_order(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    product = Product(
        name='Test Product',
        price=1000,
        quantity=5
    )

    db_session.add(user)
    db_session.add(product)

    await db_session.commit()

    await db_session.refresh(user)
    await db_session.refresh(product)

    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'password123'}
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    create_response = await client.post(
        '/orders',
        json={'product_id': str(product.id), 'quantity': 2},
        headers={'Authorization': f'Bearer {token}'}
    )

    assert create_response.status_code == 201

    order_id = uuid.UUID(create_response.json()['id'])



    get_response = await client.get(f'/orders/{order_id}', headers={'Authorization': f'Bearer {token}'})

    assert get_response.status_code == 200

    assert uuid.UUID(get_response.json()['id']) == order_id


async def test_get_missing_order(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    db_session.add(user)

    await db_session.commit()

    await db_session.refresh(user)


    login_response = await client.post(
        '/auth/login',
        data={'username': 'test_user@example.com', 'password': 'password123'}
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']
    uid = uuid.uuid4()

    get_response = await client.get(f'/orders/{uid}', headers={'Authorization': f'Bearer {token}'})

    assert get_response.status_code == 404

    assert get_response.json() == {'detail': 'Order not found'}

async def test_unauthorized_api_request(client):

    create_response = await client.post('/orders')

    assert create_response.status_code == 401

    uid = uuid.uuid4()

    get_response = await client.get(f'/orders/{uid}')

    assert get_response.status_code == 401

async def test_list_products(client, db_session):

    for i in range(1, 21):
        product = Product(
            name=f'Test Product #{i}',
            price=1000 * i,
            quantity=5 + i
        )

        db_session.add(product)

    await db_session.commit()

    response = await client.get('/products', params={'page': 1, 'limit': 10})

    assert response.status_code == 200

    assert len(response.json()['items']) == 10
    assert response.json()['limit'] == 10
    assert response.json()['total'] == 20
    assert response.json()['offset'] == 0

async def test_get_total_revenue(client, db_session):


    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    product_one = Product(
        name='Test Product #1',
        price=1000,
        quantity=5
    )

    product_two = Product(
        name='Test Product #2',
        price=2000,
        quantity=10
    )

    db_session.add_all([product_one, product_two])

    await db_session.commit()

    await db_session.refresh(product_one)
    await db_session.refresh(product_two)

    order_one = Order(
        product_id=product_one.id,
        user_id=user.id,
        quantity=3,
        total_price=3000,
        status=OrderStatus.PAID
    )

    order_two = Order(
        product_id=product_two.id,
        user_id=user.id,
        quantity=5,
        total_price=10000,
        status=OrderStatus.PAID
    )

    db_session.add_all([order_one, order_two])
    await db_session.commit()

    await db_session.refresh(order_one)
    await db_session.refresh(order_two)

    response = await client.get('/reports/revenue')

    assert response.status_code == 200

    assert response.json()['revenue'] == '13000.00'


async def test_get_order_quantity(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    db_session.add(user)

    await db_session.commit()
    await db_session.refresh(user)

    product = Product(
        name='Test Product',
        price=1000,
        quantity=20
    )

    db_session.add(product)

    await db_session.commit()
    await db_session.refresh(product)

    for i in range(1, 11):

        order = Order(
            user_id=user.id,
            product_id=product.id,
            quantity=i,
            status=OrderStatus.PAID
        )

        db_session.add(order)

    await db_session.commit()

    response = await client.get('/reports/quantity')

    assert response.status_code == 200
    assert response.json()['quantity'] == 10


async def test_list_top_selling_products(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    product_one = Product(
        name='Test Product #1',
        price=10000,
        quantity=5
    )

    product_two = Product(
        name='Test Product #2',
        price=1000,
        quantity=3
    )

    db_session.add_all([product_one, product_two])
    await db_session.commit()

    await db_session.refresh(product_one)
    await db_session.refresh(product_two)

    order_one = Order(
        product_id=product_one.id,
        user_id=user.id,
        quantity=4,
        total_price=40000,
        status=OrderStatus.PAID
    )

    order_two = Order(
        product_id=product_two.id,
        user_id=user.id,
        quantity=3,
        total_price=3000,
        status=OrderStatus.PAID
    )

    db_session.add_all([order_one, order_two])

    await db_session.commit()

    await db_session.refresh(order_one)
    await db_session.refresh(order_two)

    response = await client.get('/reports/top')

    assert response.status_code == 200

    assert response.json()[0]['name'] == 'Test Product #1'
    assert response.json()[0]['units_sold'] == 4
    assert response.json()[0]['revenue'] == '40000.00'
    assert len(response.json()) == 2













