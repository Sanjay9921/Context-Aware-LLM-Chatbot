# ./tests/test_rag_pipeline.py

import pytest
from pathlib import Path

from app.modules.rag.pipeline import get_rag_chain

@pytest.fixture
def temp_config():
    return {"VECTOR_DB_DIR": Path("tests/tmp_db"), "API_KEY": "dummy"}

def test_pipeline_creation(temp_config):
    chain = get_rag_chain(
        Path(temp_config["VECTOR_DB_DIR"]), 
        temp_config["API_KEY"]
    )
    assert callable(chain.invoke)
