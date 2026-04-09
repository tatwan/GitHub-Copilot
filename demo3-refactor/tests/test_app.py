from fastapi.testclient import TestClient
from app import app   # ← Agent will need to fix this import after refactor

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_login_success():
    response = client.post("/auth/login", json={
        "username": "tarek",
        "password": "secret123"
    })
    assert response.status_code == 200
    assert response.json()["role"] == "admin"

def test_login_wrong_password():
    response = client.post("/auth/login", json={
        "username": "tarek",
        "password": "wrongpass"
    })
    assert response.status_code == 401

def test_get_user_authorized():
    response = client.get("/users/1", headers={
        "Authorization": "Bearer admin-token-tarek"
    })
    assert response.status_code == 200
    assert response.json()["username"] == "tarek"

def test_get_user_unauthorized():
    response = client.get("/users/1")
    assert response.status_code == 401

def test_create_user():
    response = client.post("/users", json={
        "username": "bob",
        "email": "bob@example.com",
        "password": "bobpass"
    })
    assert response.status_code == 200
    assert "user_id" in response.json()

def test_deactivate_user():
    response = client.delete("/users/2", headers={
        "Authorization": "Bearer admin-token-tarek"
    })
    assert response.status_code == 200
    assert response.json()["user_id"] == 2