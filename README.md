# Context-Aware-RAG-Chatbot

## About

A Flask REST API for a context-aware RAG (Retrieval-Augmented Generation) chatbot. Upload PDFs → build a vector index → ask questions via Postman (or any HTTP client).

### Tech Stack

* LLM: Groq (llama-3.1-8b-instant) for fast, free-tier development.
* Langchain
* Flask
* REST-API
* Postman
* Pytest

### Summary

* This project demonstrates the core RAG workflow:
    1. Upload PDF(s)
    2. Parse + chunk text
    3. Create embeddings + store in vector DB
    4. Retrieve relevant chunks for each question
    5. Generate a grounded answer using Groq

## Project Steps (Windows)

1. Run the following commands to setup the project on your local system (windows).
```bash

pip cache purge # Clean install (optional)
python -m venv venv # Create venv
venv/Scripts/activate #  Activate venv
python -m pip install --upgrade pip # Upgrade pip (Optional)
pip install -r requirements.txt # Install dependencies

```

2. Create .env

* reate a file called .env in the project root:

```text

API_KEY=gsk_your_groq_key_here
PDF_UPLOAD_DIR=data/uploads
VECTOR_DB_DIR=groq_rag_db
FLASK_ENV=development

```

3. Run the API

* Server should start at: ``http://127.0.0.1:8000``

```bash

python run.py

```

## Test with Postman

### 1. Health Check

* Request
    * Method: GET
    * URL: http://127.0.0.1:8000/api/rag/health

```bash

# Method: GET
http://127.0.0.1:8000/api/rag/health

```

```bash

# Expected Response
{
  "db_path": "C:\\...\\groq_rag_db",
  "rag_ready": false,
  "status": "healthy"
}

```

2. Request

* Method: POST
    * URL: http://127.0.0.1:8000/api/rag/upload

```bash

# Method: POST
URL: http://127.0.0.1:8000/api/rag/upload

```

* Headers (Auto-Set)
    * Postman auto-adds Content-Type: multipart/form-data → leave empty.

* Body
    * Go to Body → form-data
    * Add a row:
        * Key: file
        * Type: File (use the dropdown on the right)
        * Value: select your .pdf
* Important
    * Do not use raw JSON for uploads.
    * Do not manually set Content-Type; Postman sets multipart/form-data automatically.

```bash

# Expected Response
{
"message": "Uploaded document.pdf",
"path": "document.pdf"
}

```

* Uploaded PDFs are saved to: ``./data/uploads/``

### 3. Query the RAG chatbot

* Request
    * Method: POST
    * URL: http://127.0.0.1:8000/api/rag/query

```bash

# Method: POST
URL: http://127.0.0.1:8000/api/rag/query

```

* Headers
    * Content-Type: application/json

* Body → raw → JSON

```bash

{
  "question": "What is the main topic of the uploaded document?"
}

```

```bash

# Expected response
json
{
  "question": "What is the main topic of the uploaded document?",
  "answer": "..."
} 

```

## Test with PyTest

```bash

pytest tests/ -v

```

## Folder Structure

```.md

context_aware_rag_chatbot/
├── .env
├── .gitignore
├── project.toml
├── requirements.txt
│
├── README.md
├── run.py
│
├── data/
│   └── uploads/          # ← PDFs here!
│       └── document.pdf
├── groq_rag_db/          # ← Auto-created
│
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   ├── config/
│   │   └── settings.py
│   ├── routes/
│   │   ├── __init__.py
│   │   └── rag_routes.py
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── ingestion.py
│   │   │   └── pipeline.py
│   │   └── llm/
│   │       ├── __init__.py
│   │       └── groq_client.py
│   └── schemas/
│       ├── __init__.py
│       └── rag_request.py
│
└── tests/
    ├── __init__.py
    ├── sys_diagnostics.py
    ├── conftest.py
    ├── test_rag_pipeline.py
    └── test_rag_routes.py

```

## Notes

* Default Groq model used in code: llama-3.1-8b-instant.
* If you change .env paths, restart the Flask server.
* For best results: upload 1–3 PDFs first, then query.