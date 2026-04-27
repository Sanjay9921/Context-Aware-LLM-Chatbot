# ./app/core/embeddings.py

from langchain_huggingface import HuggingFaceEmbeddings

from app.config import HF_MODEL_EMBEDDING


def get_embedding_model() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=HF_MODEL_EMBEDDING
    )