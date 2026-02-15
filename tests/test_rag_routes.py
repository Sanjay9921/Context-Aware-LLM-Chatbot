# ./tests/test_rag_routes.py

import io
import pytest
from pathlib import Path

def test_health_route(client):
    resp = client.get("/api/rag/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "healthy"
    assert "db_path" in data

def test_upload_route(client):
    # Create a tiny fake PDF in memory
    fake_pdf = io.BytesIO(b"%PDF-1.4\n%EOF\n")
    fake_pdf.name = "test.pdf"

    resp = client.post(
        "/api/rag/upload",
        data={"file": (fake_pdf, "test.pdf")},
        content_type="multipart/form-data",
    )

    assert resp.status_code == 200
    data = resp.get_json()
    assert "message" in data
    assert "Uploaded test.pdf" in data["message"]

    # File should now exist in upload dir
    upload_dir = client.application.config["PDF_UPLOAD_DIR"]
    path = Path(upload_dir) / "test.pdf"
    assert path.exists()

def test_query_route_without_question(client):
    resp = client.post(
        "/api/rag/query",
        json={},  # no 'question'
    )
    assert resp.status_code == 400
    data = resp.get_json()
    assert data["error"] == "Missing 'question' field"

def test_query_route_with_question(client, monkeypatch):
    from app.routes import rag_routes

    class FakeChain:
        def invoke(self, q):
            return f"Echo: {q}"

    # Patch the function that the route calls
    monkeypatch.setattr(rag_routes, "init_rag_chain", lambda: FakeChain())

    resp = client.post("/api/rag/query", json={"question": "Test question"})
    assert resp.status_code == 200

    data = resp.get_json()
    assert data["question"] == "Test question"
    assert data["answer"].startswith("Echo:")