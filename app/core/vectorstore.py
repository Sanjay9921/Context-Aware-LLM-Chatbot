# ./app/core/vectorstore.py

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from app.config import (
    CHUNK_OVERLAP,
    CHUNK_SEPARATORS,
    CHUNK_SIZE,
    RAG_FILE_PATH,
    VECTOR_DB_DIR,
)
from app.core.embeddings import get_embedding_model


def load_documents(file_path: Path = RAG_FILE_PATH):
    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    loader = PyPDFLoader(str(file_path))
    return loader.load()


def split_documents(documents):
    text_splitter = RecursiveCharacterTextSplitter(
        separators=CHUNK_SEPARATORS,
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return text_splitter.split_documents(documents)


def build_vectorstore(file_path: Path = RAG_FILE_PATH) -> Chroma:
    documents = load_documents(file_path=file_path)
    chunks = split_documents(documents)
    embedding_model = get_embedding_model()

    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    return Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=str(VECTOR_DB_DIR),
    )


def load_vectorstore() -> Chroma:
    embedding_model = get_embedding_model()
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    return Chroma(
        persist_directory=str(VECTOR_DB_DIR),
        embedding_function=embedding_model,
    )


def get_or_create_vectorstore() -> Chroma:
    if VECTOR_DB_DIR.exists() and any(VECTOR_DB_DIR.iterdir()):
        return load_vectorstore()
    return build_vectorstore()