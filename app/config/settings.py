# ./app/config/settings.py

import os
from pathlib import Path
from dotenv import load_dotenv

# File Handling
CURRENT_DIR = Path(__file__) # ./settings/config.py 
ROOT_DIR = CURRENT_DIR.parent.parent.parent # ./
ENV_PATH = ROOT_DIR / ".env"

# Load Environment Variables
load_dotenv(ENV_PATH)

# Classes

## 1. Base Config Class (Parent)

class BaseConfig:
    # LLM ACCESS TOKEN
    API_KEY = os.getenv("API_KEY") 

    # Paths relative to ROOT
    PDF_UPLOAD_DIR = ROOT_DIR / os.getenv("PDF_UPLOAD_DIR", "data/uploads")
    VECTOR_DB_DIR = ROOT_DIR / os.getenv("VECTOR_DB_DIR", "groq_rag_db")

    # Ensure dirs exist
    PDF_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    # Flags
    DEBUG, TESTING = False, False

## 2. Environment: DEV

class DevelopmentConfig(BaseConfig):
    
    # Reset the Debug flag to True
    DEBUG = True

## 3. Environment: TEST

class TestingConfig(BaseConfig):
    
    # Reset the testing flag to True
    TESTING = True

    # Paths relative to ROOT
    PDF_UPLOAD_DIR = ROOT_DIR / "tests/data/uploads"
    VECTOR_DB_DIR = ROOT_DIR / "tests/groq_rag_db"

## 4. Environment: PROD

class ProductionConfig(BaseConfig):

    # Reset the Debug flag to False
    DEBUG = False

# 5. Pipeline

config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig
}