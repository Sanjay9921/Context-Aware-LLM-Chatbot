# ./tests/test_health.py

"""
Smoke test for the health endpoint.

Verifies that the /health route returns HTTP 200, valid JSON, and contains
a "status" field. This test confirms the app can boot and serve basic routes
even when RAG services are uninitialized or unavailable.
"""

def test_health_endpoint_returns_success(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, dict)
    assert "status" in body