# ./app/config.py

from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)

DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
VECTOR_DB_DIR = DATA_DIR / "groq_rag_db"

RAG_FILE_NAME = "Kunjibettu_Resume.pdf"
RAG_FILE_PATH = UPLOAD_DIR / RAG_FILE_NAME

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL_TEXT = "llama-3.3-70b-versatile"

HF_MODEL_EMBEDDING = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
CHUNK_SEPARATORS = ["\n", ",", ".", " ", ""]
RETRIEVER_K = 2