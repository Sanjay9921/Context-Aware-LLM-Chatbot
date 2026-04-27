# ./tests/conftest.py

"""
Shared pytest fixtures and test helpers for the FastAPI RAG backend.

Provides TestClient, registry state reset, dummy services for dependency
overrides, and sample PDF access. The autouse registry reset ensures
service tests start from clean state. DummyRAGService supports testing
the full RAG route contract without external LLM or vector store calls.
"""

from pathlib import Path
import shutil

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.state.registry import registry


class DummySessionHistory:
    def __init__(self):
        self.messages = []

    def add_message(self, message):
        self.messages.append(message)

    def clear(self):
        self.messages.clear()


class DummyChatHistoryService:
    def __init__(self):
        self.store = {}

    def get_session_history(self, session_id: str):
        if session_id not in self.store:
            self.store[session_id] = DummySessionHistory()
        return self.store[session_id]

    def clear_session(self, session_id: str):
        self.store.pop(session_id, None)

    def clear_all(self):
        self.store.clear()


class DummyConversationalChain:
    def __init__(self, answer: str = "Mock answer from RAG"):
        self.answer = answer
        self.calls = []

    def invoke(self, payload, config=None):
        self.calls.append({"payload": payload, "config": config})
        return {"answer": self.answer}


class DummyRAGService:
    def __init__(self):
        self.indexed = False
        self.indexed_file = None
        self.session_answers = {}
        self.chat_calls = []

    def build_index(self, file_name: str) -> int:
        self.indexed = True
        self.indexed_file = file_name
        return 3

    def ensure_ready(self):
        if not self.indexed:
            raise RuntimeError(
                "RAG chain is not initialized. Call /api/v1/rag/reindex first."
            )

    def chat(self, session_id: str, question: str) -> str:
        self.ensure_ready()
        self.chat_calls.append({"session_id": session_id, "question": question})
        return self.session_answers.get(session_id, "Mock answer from RAG")


@pytest.fixture(autouse=True)
def reset_registry_state():
    registry.llm = None
    registry.embedding_model = None
    registry.vector_store = None
    registry.retriever = None
    registry.history_aware_retriever = None
    registry.question_answer_chain = None
    registry.rag_chain = None
    registry.conversational_rag_chain = None
    registry.indexed_file = None
    registry.chunks_indexed = 0
    registry.session_store.clear()
    yield
    registry.llm = None
    registry.embedding_model = None
    registry.vector_store = None
    registry.retriever = None
    registry.history_aware_retriever = None
    registry.question_answer_chain = None
    registry.rag_chain = None
    registry.conversational_rag_chain = None
    registry.indexed_file = None
    registry.chunks_indexed = 0
    registry.session_store.clear()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_pdf_path(tmp_path: Path) -> Path:
    source_pdf = Path("tests/fixtures/sample.pdf")
    if not source_pdf.exists():
        raise FileNotFoundError(
            "Expected sample PDF at tests/fixtures/sample.pdf"
        )

    target_pdf = tmp_path / "sample.pdf"
    shutil.copy2(source_pdf, target_pdf)
    return target_pdf


@pytest.fixture
def dummy_rag_service():
    return DummyRAGService()