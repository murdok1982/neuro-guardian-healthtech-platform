import os
from unittest.mock import AsyncMock, patch

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import sys
from unittest.mock import MagicMock, patch

sys.modules["prometheus_fastapi_instrumentator"] = MagicMock()
sys.modules["app.core.metrics"] = MagicMock()
sys.modules["app.core.tracing"] = MagicMock()

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.core.database as database_module
from app.main import app
from app.core.database import Base, get_db, SessionLocal

SQLALCHEMY_TEST_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
database_module.engine = engine
database_module.SessionLocal = TestingSessionLocal


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True, scope="function")
def ensure_schema():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)




@pytest.fixture(autouse=True)
def mock_redis():
    with patch("app.core.redis_client.get_redis") as mock:
        mock_redis_instance = AsyncMock()
        mock.return_value = mock_redis_instance
        yield mock


@pytest.fixture
def disable_rate_limit():
    import app.core.limiter as limiter_module
    limiter_module.limiter.enabled = False
    yield
    limiter_module.limiter.enabled = True


@pytest.fixture
def client():
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def registered_patient(client, disable_rate_limit):
    resp = client.post("/api/v1/auth/register", json={
        "email": "patient@test.com",
        "full_name": "Paciente Test",
        "password": "Test1234!",
        "is_caregiver": False,
    })
    assert resp.status_code == 201, f"Register patient failed: {resp.text}"
    return resp.json()


@pytest.fixture
def registered_caregiver(client, disable_rate_limit):
    resp = client.post("/api/v1/auth/register", json={
        "email": "caregiver@test.com",
        "full_name": "Cuidador Test",
        "password": "Care1234!",
        "is_caregiver": True,
    })
    assert resp.status_code == 201, f"Register caregiver failed: {resp.text}"
    return resp.json()


@pytest.fixture
def patient_headers(registered_patient):
    return {"Authorization": f"Bearer {registered_patient['access_token']}"}


@pytest.fixture
def caregiver_headers(registered_caregiver):
    return {"Authorization": f"Bearer {registered_caregiver['access_token']}"}
