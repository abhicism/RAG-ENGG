"""Application configuration loaded from environment variables."""

from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / "llm_integration" / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def _parse_cors_origins(raw_value: str | None) -> list[str]:
    if not raw_value:
        return ["http://localhost:5173", "http://127.0.0.1:5173"]
    return [origin.strip() for origin in raw_value.split(",") if origin.strip()]


class Settings(BaseModel):
    """Runtime settings for the production RAG FastAPI service."""

    app_title: str = "RAG Assistant"
    app_version: str = "1.0.0"
    chroma_db_path: Path = Field(
        default_factory=lambda: Path(
            os.getenv(
                "CHROMA_DB_PATH",
                str(BASE_DIR / "chapter_10_ingestion" / "vector_store"),
            )
        )
    )
    chroma_collection_name: str = Field(
        default_factory=lambda: os.getenv("CHROMA_COLLECTION", "rag_documents")
    )
    embedding_model_name: str = Field(
        default_factory=lambda: os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    )
    ollama_model: str = Field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "llama3.2:1b")
    )
    ollama_host: str | None = Field(
        default_factory=lambda: os.getenv("OLLAMA_HOST") or None
    )
    top_k: int = Field(default_factory=lambda: int(os.getenv("TOP_K", "3")))
    cors_origins: list[str] = Field(
        default_factory=lambda: _parse_cors_origins(os.getenv("CORS_ORIGINS"))
    )


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings instance."""
    return Settings()
