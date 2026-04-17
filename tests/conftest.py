import pytest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def mock_redis(monkeypatch):
    mock_r = AsyncMock()
    mock_r.get.return_value = None
    mock_r.setex.return_value = None
    
    # Patch FastAPILimiter to avoid connection errors during lifespan
    monkeypatch.setattr("app.main.FastAPILimiter.init", AsyncMock())
    # Patch redis in main lifespan and auth service
    monkeypatch.setattr("redis.asyncio.Redis", AsyncMock(return_value=mock_r))
    # Patch main engine to avoid hitting real Postgres during lifespan
    monkeypatch.setattr("app.main.engine", engine)

@pytest.fixture
def client(mock_redis):
    with TestClient(app) as c:
        yield c

@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
