import os
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# ChromaDB location
DB_PATH = BASE_DIR.parent / "chapter_10_ingestion" / "vector_store"

# Model configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

# Retrieval configuration
TOP_K = 3