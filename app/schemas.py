# ./app/schemas.py

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="Unique chat session id")
    message: str = Field(..., min_length=1, description="User query")


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    context: Optional[List[Dict[str, Any]]] = None


class HealthResponse(BaseModel):
    status: str
    message: str


class ClearSessionResponse(BaseModel):
    session_id: str
    message: str