"""测试配置"""
import pytest
from typing import AsyncGenerator, Generator
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.core.config import Settings, get_settings
from app.db.session import get_db


# 测试数据库 URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"


# 创建测试引擎
engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """测试配置"""
    return Settings(
        DATABASE_URL=TEST_DATABASE_URL,
        SECRET_KEY="test-secret-key-for-testing-only-at-least-32-chars",
        DEBUG=True,
        ENVIRONMENT="test"
    )


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """测试数据库会话"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        yield session
        await session.rollback()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
def client(db_session: AsyncSession) -> Generator[TestClient, None, None]:
    """测试客户端"""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data() -> dict:
    """测试用户数据"""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123"
    }


@pytest.fixture
def test_todo_data() -> dict:
    """测试 Todo 数据"""
    return {
        "title": "Test Todo",
        "description": "This is a test todo",
        "status": "pending",
        "priority": "medium"
    }
