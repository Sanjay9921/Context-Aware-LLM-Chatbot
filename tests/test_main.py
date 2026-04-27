# ./tests/test_main.py

"""
Application-level smoke tests for the FastAPI app instance.

Verifies that the app metadata is configured and that the generated OpenAPI
schema is available at /openapi.json. These tests confirm the application
boots correctly and exposes documentation metadata and registered routes.
"""

from fastapi.testclient import TestClient

from app.main import app


def test_app_metadata_present():
    assert app.title
    assert app.version


def test_openapi_schema_loads():
    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "paths" in data