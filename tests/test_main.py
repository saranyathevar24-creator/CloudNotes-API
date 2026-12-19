
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main


# Create a separate SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


@pytest.fixture()
def client():
    main.Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[main.get_db] = override_get_db

    with TestClient(main.app) as test_client:
        yield test_client

    main.app.dependency_overrides.clear()
    main.Base.metadata.drop_all(bind=engine)


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_note(client):
    response = client.post(
        "/notes",
        json={
            "title": "Test Note",
            "content": "Testing database",
        },
    )

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_all_notes(client):
    client.post(
        "/notes",
        json={"title": "Test", "content": "Content"},
    )

    response = client.get("/notes")

    assert response.status_code == 200
    assert "1" in response.json()


def test_get_single_note(client):
    client.post(
        "/notes",
        json={"title": "Test", "content": "Content"},
    )

    response = client.get("/notes/1")

    assert response.status_code == 200
    assert response.json()["title"] == "Test"


def test_get_missing_note(client):
    response = client.get("/notes/999")

    assert response.status_code == 404


def test_delete_note(client):
    client.post(
        "/notes",
        json={"title": "Test", "content": "Content"},
    )

    response = client.delete("/notes/1")

    assert response.status_code == 200
    assert response.json()["message"] == "Note deleted successfully"

    missing_response = client.get("/notes/1")
    assert missing_response.status_code == 404
