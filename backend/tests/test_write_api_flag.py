import pytest

import routes.cat_routes as cat_routes

WRITE_ROUTES = [
    "/api/cat/upload",
    "/api/cat/gating/rules",
    "/api/cat/healthcare-sites",
]


class UnexpectedSession:
    def __init__(self):
        raise AssertionError("write route opened a database session")


@pytest.fixture()
def client():
    from app import app

    return app.test_client()


@pytest.mark.parametrize("path", WRITE_ROUTES)
def test_write_routes_are_disabled_by_default(client, monkeypatch, path):
    monkeypatch.delenv("TENET_ENABLE_WRITE_API", raising=False)
    monkeypatch.setattr(cat_routes, "SessionLocal", UnexpectedSession)

    response = client.post(path, json={})

    assert response.status_code == 403
    assert response.get_json() == {"error": "Write API is disabled"}


@pytest.mark.parametrize("path, expected_error", [
    ("/api/cat/upload", "No file provided"),
    ("/api/cat/healthcare-sites", "name, latitude, and longitude are required"),
])
def test_write_routes_run_when_enabled(client, monkeypatch, path, expected_error):
    monkeypatch.setenv("TENET_ENABLE_WRITE_API", "1")

    response = client.post(path, json={})

    assert response.status_code == 400
    assert response.get_json() == {"error": expected_error}


def test_other_values_keep_write_routes_disabled(client, monkeypatch):
    monkeypatch.setenv("TENET_ENABLE_WRITE_API", "true")

    response = client.post("/api/cat/healthcare-sites", json={})

    assert response.status_code == 403
