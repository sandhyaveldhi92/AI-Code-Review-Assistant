
import pytest


def test_review_missing_python_file(client, auth_headers):
    response = client.post(
        "/review/report/missing_file.py",
        headers=auth_headers
    )

    assert response.status_code == 404
    assert response.get_json()["success"] is False


def test_review_without_authentication(client):
    response = client.post(
        "/review/report/sample.py"
    )

    assert response.status_code == 401


def test_review_history_empty(client, auth_headers):
    response = client.get(
        "/review/history",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["total_reviews"] == 0
    assert data["history"] == []


def test_review_history_without_authentication(client):
    response = client.get("/review/history")

    assert response.status_code == 401


@pytest.mark.parametrize(
    "endpoint",
    [
        "/review/report/view/missing.json",
        "/review/report/download/missing.json",
        "/review/report/page/missing.json",
    ]
)
def test_report_not_found(client, auth_headers, endpoint):
    response = client.get(
        endpoint,
        headers=auth_headers
    )

    assert response.status_code == 404
