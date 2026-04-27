# ./tests/api/test_rag_routes.py

"""
Route tests for the RAG API.

These tests verify that the RAG endpoints work correctly with a dependency-
overridden service, without calling external LLM or vector database services.
"""

from app.dependencies import get_rag_service
from app.main import app


class OverrideRAGService:
    def __init__(self):
        self.ready = False
        self.indexed_file = None

    def build_index(self, file_name: str) -> int:
        self.ready = True
        self.indexed_file = file_name
        return 5

    def chat(self, session_id: str, question: str) -> str:
        if not self.ready:
            raise RuntimeError(
                "RAG chain is not initialized. Call /api/v1/rag/reindex first."
            )
        return f"answer:{session_id}:{question}"


def test_rag_reindex_route(client):
    service = OverrideRAGService()
    app.dependency_overrides[get_rag_service] = lambda: service

    try:
        response = client.post(
            "/api/v1/rag/reindex",
            json={"file_name": "sample.pdf"},
        )

        assert response.status_code in (200, 201)
        data = response.json()
        assert isinstance(data, dict)
    finally:
        app.dependency_overrides.clear()


def test_rag_chat_route_after_index(client):
    service = OverrideRAGService()
    service.build_index("sample.pdf")
    app.dependency_overrides[get_rag_service] = lambda: service

    try:
        response = client.post(
            "/api/v1/rag/chat",
            json={
                "session_id": "s1",
                "question": "What is this document about?",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert "answer" in data
        assert "s1" in data["answer"]
    finally:
        app.dependency_overrides.clear()