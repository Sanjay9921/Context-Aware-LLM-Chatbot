# ./app/modules/rag/ingestion.py

import os
from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

def process_uploads(upload_dir: Path, vector_db_dir: Path, sentence_transformer_model = "sentence-transformers/all-MiniLM-L6-v2") -> Path:
    """
    Process PDF files -> Vector Database
    """

    embeddings = HuggingFaceEmbeddings(model_name = sentence_transformer_model)
    
    all_docs = []
    for pdf_file in upload_dir.glob("*.pdf"):
        print(f"Processing file: {pdf_file}")
        pymupdf_loader = PyMuPDFLoader(str(pdf_file))
        docs = pymupdf_loader.load()
        all_docs.extend(docs)
    
    if not all_docs:
        raise ValueError(f"No PDF files are available in {upload_dir}")
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(all_docs)

    vectorstore = Chroma.from_documents(
        chunks, embeddings, persist_directory = str(vector_db_dir)
    )

    print(f"{len(chunks)} chunks -> {vector_db_dir}")

    return vector_db_dir