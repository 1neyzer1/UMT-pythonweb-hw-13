from fastapi.testclient import TestClient

def test_signup(client: TestClient):
    response = client.post(
        "/api/auth/signup",
        json={"username": "testuser", "email": "client@test.com", "password": "password"},
    )
    assert response.status_code == 201
    assert response.json()["email"] == "client@test.com"

def test_login(client: TestClient):
    # First sign up the user if not exists or use the one from test_signup, but in same db it might exist.
    # Since sqlite is memory-based per session, it persists.
    response = client.post(
        "/api/auth/login",
        data={"username": "client@test.com", "password": "password"},
    )
    # the user is not confirmed inside the database yet, so it should be false
    assert response.status_code == 401
    assert response.json()["detail"] == "Email not confirmed"
