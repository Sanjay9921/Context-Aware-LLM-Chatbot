# tests/services/test_rag_service.py

"""
Unit tests for RAGService.

Verifies that the RAG orchestration service correctly initializes and wires
together its dependencies, updates shared registry state during indexing,
and invokes the conversational chain with the expected session-aware config.
All external LangChain, vector store, and LLM components are mocked so the
tests stay fast, isolated, and deterministic.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.core.exceptions import RAGNotInitializedError
from app.services.chat_history_service import ChatHistoryService
from app.services.document_service import DocumentService
from app.services.rag_service import RAGService
from app.services.vectorstore_service import VectorStoreService
from app.state.registry import AppRegistry


def build_service(tmp_path: Path):
    registry = AppRegistry()
    document_service = MagicMock(spec=DocumentService)
    vectorstore_service = MagicMock(spec=VectorStoreService)
    chat_history_service = MagicMock(spec=ChatHistoryService)
    chat_history_service.get_session_history.return_value = []

    service = RAGService(
        registry=registry,
        document_service=document_service,
        vectorstore_service=vectorstore_service,
        chat_history_service=chat_history_service,
        groq_api_key="test-key",
        groq_model="llama-3.1-8b-instant",
        top_k=2,
    )
    return service, registry, document_service, vectorstore_service, chat_history_service


def test_ensure_ready_raises_when_chain_missing(tmp_path: Path):
    service, *_ = build_service(tmp_path)
    with pytest.raises(RAGNotInitializedError):
        service.ensure_ready()


def test_chat_invokes_chain_with_session_id(tmp_path: Path):
    service, registry, *_ = build_service(tmp_path)
    registry.conversational_rag_chain = MagicMock()
    registry.conversational_rag_chain.invoke.return_value = {"answer": "hello"}

    answer = service.chat(session_id="abc123", question="Hi")

    assert answer == "hello"
    registry.conversational_rag_chain.invoke.assert_called_once_with(
        {"input": "Hi"},
        config={"configurable": {"session_id": "abc123"}},
    )


def test_build_index_updates_registry(tmp_path: Path):
    service, registry, document_service, vectorstore_service, chat_history_service = build_service(tmp_path)

    document_service.load_pdf.return_value = [MagicMock(page_content="doc")]
    document_service.split_documents.return_value = [MagicMock(), MagicMock()]
    vectorstore_service.create_embedding_model.return_value = "embeddings"
    vectorstore_service.build_vector_store.return_value = "vector_store"
    vectorstore_service.build_retriever.return_value = "retriever"

    with patch("app.services.rag_service.ChatGroq", return_value="llm"), \
         patch("app.services.rag_service.create_history_aware_retriever", return_value="history_retriever"), \
         patch("app.services.rag_service.create_stuff_documents_chain", return_value="qa_chain"), \
         patch("app.services.rag_service.create_retrieval_chain", return_value="rag_chain"), \
         patch("app.services.rag_service.RunnableWithMessageHistory", return_value="conv_chain"):
        chunk_count = service.build_index("sample.pdf")

    assert chunk_count == 2
    assert registry.indexed_file == "sample.pdf"
    assert registry.chunks_indexed == 2
    assert registry.vector_store == "vector_store"
    assert registry.retriever == "retriever"
    assert registry.history_aware_retriever == "history_retriever"
    assert registry.question_answer_chain == "qa_chain"
    assert registry.rag_chain == "rag_chain"
    assert registry.conversational_rag_chain == "conv_chain"