
import pytest
from fastapi.testclient import TestClient

import app.main as main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def reset_notes():
    """Reset temporary storage before every test."""
    main.notes.clear()
    main.next_id = 1


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to CloudNotes API",
        "status": "running"
    }


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_note():
    response = client.post(
        "/notes",
        json={
            "title": "Test Note",
            "content": "Testing CloudNotes API"
        }
    )

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["note"]["title"] == "Test Note"


def test_get_all_notes():
    client.post(
        "/notes",
        json={
            "title": "First Note",
            "content": "Hello CloudNotes"
        }
    )

    response = client.get("/notes")

    assert response.status_code == 200
    assert "1" in response.json()


def test_get_single_note():
    client.post(
        "/notes",
        json={
            "title": "My Note",
            "content": "Testing retrieval"
        }
    )

    response = client.get("/notes/1")

    assert response.status_code == 200
    assert response.json()["title"] == "My Note"


def test_get_missing_note():
    response = client.get("/notes/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Note not found"


def test_delete_note():
    client.post(
        "/notes",
        json={
            "title": "Delete Me",
            "content": "Testing deletion"
        }
    )

    response = client.delete("/notes/1")

    assert response.status_code == 200
    assert response.json()["message"] == "Note deleted successfully"

    # Confirm the note no longer exists
    get_response = client.get("/notes/1")
    assert get_response.status_code == 404
