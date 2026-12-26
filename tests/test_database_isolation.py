from app.models.user import User
from sqlalchemy import select


async def test_create_user(db_session):

    user = User(
        email="test_user@example.com",
        hashed_password='hashed'
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    assert user is not None


async def test_get_user_returns_none(db_session):

    statement = select(User).where(User.email == 'test_user@example.com')

    user = await db_session.scalar(statement)

    assert user is None