# ./app/modules/rag/pipeline.py

from pathlib import Path

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from .ingestion import process_uploads
from app.modules.llm.groq_client import get_groq_llm

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def get_rag_chain(vector_db_dir: Path, api_key:str, sentence_transformer_model = "sentence-transformers/all-MiniLM-L6-v2"):
    """
    Full RAG Pipeline
    """

    # Load or Process Vector Store DB
    if not vector_db_dir.exists():
        print("No vector DB, processing uploads...")
        upload_dir = Path("data/uploads")
        process_uploads(upload_dir, vector_db_dir, sentence_transformer_model)

    embeddings = HuggingFaceEmbeddings(model_name = sentence_transformer_model)
    vectorstore = Chroma(
        persist_directory=str(vector_db_dir),
        embedding_function = embeddings
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

    llm = get_groq_llm(api_key)

    prompt = ChatPromptTemplate.from_template(
        """
        Context: {context}
        \n\n
        Question: {question}
        \n\n
        Answer:
        """
    )

    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain    