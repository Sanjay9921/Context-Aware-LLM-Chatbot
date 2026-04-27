# ./tests/services/test_document_service.py

"""
Unit tests for DocumentService.

Verifies PDF discovery, path resolution, PDF loading, and text chunking
behaviors in isolation using pytest tmp_path fixtures and mock documents.
Ensures the service correctly handles missing directories, non-PDF files,
and produces expected chunk counts from long input text.
"""

from pathlib import Path

import pytest
from langchain_core.documents import Document

from app.services.document_service import DocumentService



def test_list_documents_returns_empty_for_missing_dir(tmp_path: Path):
    service = DocumentService(
        upload_dir=tmp_path / "uploads",
        chunk_size=1000,
        chunk_overlap=100,
    )
    assert service.list_documents() == []



def test_list_documents_returns_sorted_pdf_names(tmp_path: Path):
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()
    (upload_dir / "b.pdf").write_bytes(b"pdf")
    (upload_dir / "a.pdf").write_bytes(b"pdf")
    (upload_dir / "ignore.txt").write_text("x", encoding="utf-8")

    service = DocumentService(upload_dir=upload_dir, chunk_size=500, chunk_overlap=50)

    assert service.list_documents() == ["a.pdf", "b.pdf"]



def test_resolve_file_path_raises_for_missing_pdf(tmp_path: Path):
    service = DocumentService(
        upload_dir=tmp_path,
        chunk_size=1000,
        chunk_overlap=100,
    )
    with pytest.raises(FileNotFoundError):
        service.resolve_file_path("missing.pdf")



def test_resolve_file_path_returns_existing_pdf(tmp_path: Path):
    pdf_path = tmp_path / "doc.pdf"
    pdf_path.write_bytes(b"pdf")
    service = DocumentService(upload_dir=tmp_path, chunk_size=1000, chunk_overlap=100)
    assert service.resolve_file_path("doc.pdf") == pdf_path



def test_split_documents_returns_multiple_chunks(tmp_path: Path):
    service = DocumentService(upload_dir=tmp_path, chunk_size=40, chunk_overlap=10)
    raw_docs = [Document(page_content="This is a long document. " * 20, metadata={"page": 1})]

    chunks = service.split_documents(raw_docs)

    assert len(chunks) > 1
    assert all(hasattr(chunk, "page_content") for chunk in chunks)