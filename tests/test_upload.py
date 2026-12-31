
from io import BytesIO
import os


def test_upload_python_file(client, auth_headers):
    response = client.post(
        "/upload",
        headers=auth_headers,
        data={
            "file": (
                BytesIO(b"print('Hello World')"),
                "sample.py"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["success"] is True
    assert data["filename"] == "sample.py"
    assert os.path.exists(
        os.path.join(
            client.application.config["UPLOAD_FOLDER"],
            data["stored_filename"]
        )
    )


def test_upload_text_file_rejected(client, auth_headers):
    response = client.post(
        "/upload",
        headers=auth_headers,
        data={
            "file": (
                BytesIO(b"This is a text file"),
                "sample.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_upload_without_file(client, auth_headers):
    response = client.post(
        "/upload",
        headers=auth_headers,
        data={},
        content_type="multipart/form-data"
    )

    assert response.status_code == 400


def test_upload_without_authentication(client):
    response = client.post(
        "/upload",
        data={
            "file": (
                BytesIO(b"print('Hello')"),
                "sample.py"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 401
