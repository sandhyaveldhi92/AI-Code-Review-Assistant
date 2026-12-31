
import pytest

from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash


@pytest.fixture
def app(tmp_path):
    app = create_app()

    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite://",
        JWT_SECRET_KEY="test-jwt-secret-key-for-pytest-only-32",
        SECRET_KEY="test-secret-key",
        UPLOAD_FOLDER=str(tmp_path / "uploads"),
        REPORT_FOLDER=str(tmp_path / "reports"),
    )

    (tmp_path / "uploads").mkdir(exist_ok=True)
    (tmp_path / "reports").mkdir(exist_ok=True)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user(app):
    with app.app_context():
        test_user = User(
            full_name="Test User",
            email="test@example.com",
            password=generate_password_hash("Password123")
        )

        db.session.add(test_user)
        db.session.commit()

        return test_user.id


@pytest.fixture
def auth_headers(client, user):
    response = client.post(
        "/login",
        json={
            "email": "test@example.com",
            "password": "Password123"
        }
    )

    token = response.get_json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }
