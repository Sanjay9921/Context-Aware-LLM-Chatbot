# ./app/main.py

from fastapi import FastAPI

from app.api.routes import router as chat_router


app = FastAPI(
    title="Context-Aware RAG Chatbot API",
    version="1.0.0",
    description="FastAPI REST API for a history-aware chatbot using LangChain, ChatGroq, and Chroma",
)

app.include_router(chat_router, prefix="/api/v1", tags=["chat"])


@app.get("/")
def root():
    return {
        "message": "RAG Chatbot API is running",
        "docs": "/docs",
    }