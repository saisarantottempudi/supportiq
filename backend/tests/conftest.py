import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.user import User, UserRole

TEST_DB_URL = "postgresql+asyncpg://supportiq:supportiq_dev@localhost:5432/supportiq_test"

# NullPool: no connection reuse across event loops — each request gets a fresh
# OS-level connection, which prevents "attached to a different loop" errors.
test_engine = create_async_engine(TEST_DB_URL, poolclass=NullPool)
TestSession = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def _override_get_db():
    async with TestSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@pytest_asyncio.fixture
async def client():
    app.dependency_overrides[get_db] = _override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def agent_user():
    # Unique email per test avoids UniqueViolation when tests share the same DB.
    unique_email = f"agent_{uuid.uuid4().hex[:8]}@example.com"
    async with TestSession() as session:
        user = User(
            email=unique_email,
            full_name="Test Agent",
            hashed_password=hash_password("TestPass@1"),
            role=UserRole.agent,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


@pytest.fixture
def agent_token(agent_user):
    return create_access_token(str(agent_user.id))
