import pytest
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio import AsyncSession
from collections.abc import AsyncGenerator
from settings import settings
from app.database import Base
from httpx import AsyncClient, ASGITransport, MockTransport
from app.main import app
from app.database import get_db
from app.clients.payments import PaymentClient
from app.api.dependencies import get_payment_client






@pytest.fixture
async def db_engine():

    assert "app_tests" in settings.test_database_url

    engine = create_async_engine(settings.test_database_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()

@pytest.fixture(scope="function")
async def db_session(db_engine) -> AsyncGenerator[AsyncSession]:
    async with AsyncSession(bind=db_engine, expire_on_commit=False) as session:
        yield session

@pytest.fixture(scope="function")
async def client(db_session):
    async def override_get_db():
        yield db_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        try:
            app.dependency_overrides[get_db] = override_get_db
            yield client
        finally:
            app.dependency_overrides.clear()

@pytest.fixture
def mock_payment_client():
    def _setup(handler):
        transport = MockTransport(handler)
        client = AsyncClient(transport=transport)
        payment_client = PaymentClient(client=client)
        app.dependency_overrides[get_payment_client] = lambda: payment_client
        return client

    yield _setup
    app.dependency_overrides.pop(get_payment_client, None)












