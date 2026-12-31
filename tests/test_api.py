
def test_login_page(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_register_page(client):
    response = client.get("/register")
    assert response.status_code == 200


def test_history_page(client):
    response = client.get("/history")
    assert response.status_code == 200


def test_login_invalid_email_and_password(client):
    response = client.post(
        "/login",
        json={
            "email": "",
            "password": ""
        }
    )

    assert response.status_code == 400


def test_register_invalid_email(client):
    response = client.post(
        "/register",
        json={
            "full_name": "Test User",
            "email": "invalid-email",
            "password": "Password123"
        }
    )

    assert response.status_code == 400
