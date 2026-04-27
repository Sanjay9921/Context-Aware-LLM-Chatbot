# ./app/core/prompts.py

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def get_contextualize_question_prompt() -> ChatPromptTemplate:
    contextualize_q_system_prompt = """
Given a chat history and the latest user question,
which might reference context in the chat history,
formulate a standalone question that can be understood
without the chat history.

Do NOT answer the question.
Just reformulate it if needed, otherwise return it as is.
""".strip()

    return ChatPromptTemplate.from_messages(
        [
            ("system", contextualize_q_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )


def get_qa_prompt() -> ChatPromptTemplate:
    qa_system_prompt = """
You are an assistant for question-answering tasks.
Use the following retrieved context to answer the question.
If the answer is not in the context, say:
"I don't know based on the document."
Keep the answer concise and limited to three sentences.

Context:
{context}
""".strip()

    return ChatPromptTemplate.from_messages(
        [
            ("system", qa_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )