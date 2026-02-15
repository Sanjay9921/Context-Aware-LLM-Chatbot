# ./tests/conftest.py

import pytest
from pathlib import Path
import os
import sys


# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app

@pytest.fixture(scope="session", autouse=True)
def test_env_setup():
    # Ensure test paths exist
    base_dir = Path(__file__).parent.parent
    (base_dir / "tests" / "data" / "uploads").mkdir(parents=True, exist_ok=True)
    (base_dir / "tests" / "tmp_db").mkdir(parents=True, exist_ok=True)

    # Minimal env for tests
    os.environ.setdefault("FLASK_ENV", "testing")
    os.environ.setdefault("API_KEY", "dummy-test-key")
    os.environ.setdefault("PDF_UPLOAD_DIR", "tests/data/uploads")
    os.environ.setdefault("VECTOR_DB_DIR", "tests/tmp_db")

    yield

@pytest.fixture
def client():
    app = create_app("testing")
    app.config.update({"TESTING": True})
    with app.test_client() as client:
        yield client
