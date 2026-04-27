# ./tests/services/test_vectorstore_service.py

"""
Unit tests for VectorStoreService.

Verifies that the vector store service correctly resets persistence directories
when rebuilding indexes and constructs similarity retrievers with the expected
search parameters. Uses mocks to avoid downloading embedding models or creating
real Chroma databases during tests.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

from app.services.vectorstore_service import VectorStoreService



def test_build_vector_store_resets_persist_directory(tmp_path: Path):
    persist_directory = tmp_path / "chroma"
    persist_directory.mkdir()
    stale_file = persist_directory / "stale.txt"
    stale_file.write_text("old", encoding="utf-8")

    service = VectorStoreService(
        embedding_model_name="sentence-transformers/all-MiniLM-L6-v2",
        persist_directory=persist_directory,
    )

    with patch("app.services.vectorstore_service.Chroma") as mock_chroma:
        mock_chroma.from_documents.return_value = MagicMock()
        service.build_vector_store(chunks=[], embedding_model=MagicMock(), reset=True)

    assert persist_directory.exists()
    assert not stale_file.exists()



def test_build_retriever_uses_similarity_and_top_k(tmp_path: Path):
    service = VectorStoreService(
        embedding_model_name="sentence-transformers/all-MiniLM-L6-v2",
        persist_directory=tmp_path / "chroma",
    )

    vector_store = MagicMock()
    vector_store.as_retriever.return_value = "retriever"

    result = service.build_retriever(vector_store, top_k=4)

    assert result == "retriever"
    vector_store.as_retriever.assert_called_once_with(
        search_type="similarity",
        search_kwargs={"k": 4},
    )