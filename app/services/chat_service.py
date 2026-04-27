# ./app/services/chat_service.py

from functools import lru_cache

from app.core.rag_chain import build_conversational_rag_chain

@lru_cache(maxsize=1)
def get_chat_chain():
    return build_conversational_rag_chain()


def ask_question(session_id: str, message: str) -> dict:
    chain = get_chat_chain()

    response = chain.invoke(
        {"input": message},
        config={"configurable": {"session_id": session_id}},
    )

    return response