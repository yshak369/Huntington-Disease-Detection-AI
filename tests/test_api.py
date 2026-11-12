import io
import os

import pytest

from app import app

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "Audio_files", "Yes", "1.mp3")


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def post_audio(client, data: bytes, filename: str):
    return client.post(
        "/predict",
        data={"audio": (io.BytesIO(data), filename)},
        content_type="multipart/form-data",
    )


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_missing_file_returns_400(client):
    assert client.post("/predict").status_code == 400


def test_unsupported_extension_returns_415(client):
    assert post_audio(client, b"data", "malware.exe").status_code == 415


def test_path_traversal_filename_is_harmless(client):
    # The client-supplied name must never be used as a path; a corrupt file is simply rejected.
    resp = post_audio(client, b"not really audio", "../../etc/passwd.mp3")
    assert resp.status_code == 422


def test_oversized_upload_returns_413(client):
    original = app.config["MAX_CONTENT_LENGTH"]
    app.config["MAX_CONTENT_LENGTH"] = 100
    try:
        assert post_audio(client, b"x" * 5000, "big.mp3").status_code == 413
    finally:
        app.config["MAX_CONTENT_LENGTH"] = original


@pytest.mark.skipif(not os.path.exists(SAMPLE), reason="sample audio not available")
def test_valid_prediction_response_shape(client):
    with open(SAMPLE, "rb") as fh:
        resp = post_audio(client, fh.read(), "1.mp3")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["prediction"] in {"Yes", "No"}
    assert 0.0 <= body["confidence"] <= 1.0
    assert abs(sum(body["probabilities"].values()) - 1.0) < 0.01
    assert "disclaimer" in body
