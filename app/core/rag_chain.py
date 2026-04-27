# ./app/core/rag_chain.py

from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.runnables.history import RunnableWithMessageHistory

from app.config import RETRIEVER_K
from app.core.history import get_session_history
from app.core.llm import get_llm
from app.core.prompts import get_contextualize_question_prompt, get_qa_prompt
from app.core.vectorstore import get_or_create_vectorstore


def build_conversational_rag_chain():
    llm = get_llm()
    vector_store = get_or_create_vectorstore()

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVER_K},
    )

    contextualize_q_prompt = get_contextualize_question_prompt()
    qa_prompt = get_qa_prompt()

    history_aware_retriever = create_history_aware_retriever(
        llm,
        retriever,
        contextualize_q_prompt,
    )

    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

    rag_chain = create_retrieval_chain(
        history_aware_retriever,
        question_answer_chain,
    )

    conversational_rag_chain = RunnableWithMessageHistory(
        rag_chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="answer",
    )

    return conversational_rag_chain