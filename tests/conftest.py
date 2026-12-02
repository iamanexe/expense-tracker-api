import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def authenticated(client):
    client.post("/api/v1/auth/register", json={"name": "Test User", "email": "test@example.com", "password": "correct-horse-battery"})
    response = client.post("/api/v1/auth/login", data={"username": "test@example.com", "password": "correct-horse-battery"})
    client.headers.update({"Authorization": f"Bearer {response.json()['access_token']}"})
    return client

