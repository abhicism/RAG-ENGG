"""SentenceTransformer embedding service."""

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from ..core.config import get_settings


@lru_cache
def get_embedding_model() -> SentenceTransformer:
    """Load and cache the configured SentenceTransformer model."""
    settings = get_settings()
    return SentenceTransformer(settings.embedding_model_name)


def embed_query(text: str) -> list[float]:
    """Encode a query string into a normalized dense embedding vector."""
    model = get_embedding_model()
    return model.encode(text, normalize_embeddings=True).tolist()
