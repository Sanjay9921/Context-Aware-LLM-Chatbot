# ./app/api/routes.py

from fastapi import APIRouter, HTTPException

from app.core.history import clear_session_history
from app.schemas import (
    ChatRequest,
    ChatResponse,
    ClearSessionResponse,
    HealthResponse,
)
from app.services.chat_service import ask_question, get_chat_chain


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="ok",
        message="FastAPI RAG chatbot service is running",
    )


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = ask_question(
            session_id=request.session_id,
            message=request.message,
        )

        context_docs = result.get("context", [])
        serialized_context = [
            {
                "page_content": doc.page_content,
                "metadata": doc.metadata,
            }
            for doc in context_docs
        ]

        return ChatResponse(
            session_id=request.session_id,
            answer=result.get("answer", ""),
            context=serialized_context,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.delete("/chat/{session_id}", response_model=ClearSessionResponse)
def clear_chat_session(session_id: str):
    cleared = clear_session_history(session_id)

    if not cleared:
        return ClearSessionResponse(
            session_id=session_id,
            message="Session did not exist, nothing to clear",
        )

    return ClearSessionResponse(
        session_id=session_id,
        message="Session history cleared successfully",
    )


@router.post("/rebuild-index", response_model=HealthResponse)
def rebuild_index():
    try:
        get_chat_chain.cache_clear()
        get_chat_chain()
        return HealthResponse(
            status="ok",
            message="Vector index initialized successfully",
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc