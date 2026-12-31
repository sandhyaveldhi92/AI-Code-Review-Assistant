
def test_register_success(client):
    response = client.post(
        "/register",
        json={
            "full_name": "New User",
            "email": "newuser@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 201
    assert response.get_json()["success"] is True


def test_register_duplicate_email(client, user):
    response = client.post(
        "/register",
        json={
            "full_name": "Duplicate User",
            "email": "test@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 409


def test_register_missing_fields(client):
    response = client.post(
        "/register",
        json={
            "email": "missing@example.com"
        }
    )

    assert response.status_code == 400


def test_register_short_password(client):
    response = client.post(
        "/register",
        json={
            "full_name": "Short Password",
            "email": "short@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 400


def test_login_success(client, user):
    response = client.post(
        "/login",
        json={
            "email": "test@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True
    assert "access_token" in response.get_json()


def test_login_wrong_password(client, user):
    response = client.post(
        "/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_login_missing_fields(client):
    response = client.post(
        "/login",
        json={
            "email": "test@example.com"
        }
    )

    assert response.status_code == 400
