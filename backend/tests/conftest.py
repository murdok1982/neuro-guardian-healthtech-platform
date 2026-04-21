import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base, get_db

SQLALCHEMY_TEST_URL = "sqlite:///./test_neuroguardian.db"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True, scope="session")
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def registered_patient(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "patient@test.com",
        "full_name": "Paciente Test",
        "password": "Test1234!",
        "is_caregiver": False,
    })
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def registered_caregiver(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "caregiver@test.com",
        "full_name": "Cuidador Test",
        "password": "Care1234!",
        "is_caregiver": True,
    })
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def patient_headers(registered_patient):
    return {"Authorization": f"Bearer {registered_patient['access_token']}"}


@pytest.fixture
def caregiver_headers(registered_caregiver):
    return {"Authorization": f"Bearer {registered_caregiver['access_token']}"}
