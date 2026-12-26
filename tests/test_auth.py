from app.models.user import User
from app.services.authentication import hash_password

async def test_login(client, db_session):

    user = User(
        email="test_user@example.com",
        hashed_password=hash_password('password123')
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'password123'})

    assert response.status_code == 200

    assert isinstance(response.json()['access_token'], str)
    assert response.json()['token_type'] == 'bearer'

async def test_get_current_user(client, db_session):

    user = User(
        email='test_user@example.com',
        hashed_password=hash_password('password123')
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    login_response = await client.post('/auth/login', data={'username': 'test_user@example.com', 'password': 'password123'})

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    get_response = await client.get('/auth/me', headers={'Authorization': f'Bearer {token}'})

    assert get_response.status_code == 200
    assert get_response.json()['id'] == str(user.id)
    assert get_response.json()['email'] == user.email
