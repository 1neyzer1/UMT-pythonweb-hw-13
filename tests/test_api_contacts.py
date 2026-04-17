from fastapi.testclient import TestClient

def get_token(client: TestClient, db_session) -> str:
    # helper to create and confirm user, then login
    from app.models.user import User
    from app.services.auth import get_password_hash
    
    # Check if user exists
    user = db_session.query(User).filter(User.email == "contact@test.com").first()
    if not user:
        user = User(
            username="contactuser",
            email="contact@test.com",
            hashed_password=get_password_hash("password"),
            confirmed=True
        )
        db_session.add(user)
        db_session.commit()
    
    res = client.post("/api/auth/login", data={"username": "contact@test.com", "password": "password"})
    return res.json()["access_token"]

def test_create_contact(client: TestClient, db_session):
    token = get_token(client, db_session)
    response = client.post(
        "/api/contacts",
        json={"first_name": "Alan", "last_name": "Turing", "email": "alan@test.com", "phone": "123456", "birthday": "1912-06-23"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    assert response.json()["first_name"] == "Alan"

def test_get_contacts(client: TestClient, db_session):
    token = get_token(client, db_session)
    response = client.get("/api/contacts", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)
