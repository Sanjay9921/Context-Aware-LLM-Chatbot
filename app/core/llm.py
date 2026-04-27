# ./app/core/llm.py

from langchain_groq import ChatGroq

from app.config import GROQ_API_KEY, GROQ_MODEL_TEXT


def get_llm() -> ChatGroq:
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set. Add it to your environment or .env file.")

    return ChatGroq(
        model=GROQ_MODEL_TEXT,
        api_key=GROQ_API_KEY,
        temperature=0,
    )