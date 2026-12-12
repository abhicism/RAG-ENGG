"""ChromaDB persistent client and collection access."""

from functools import lru_cache

import chromadb
from chromadb.api.models.Collection import Collection

from ..core.config import get_settings


@lru_cache
def get_chroma_client() -> chromadb.ClientAPI:
    """Create and cache the persistent ChromaDB client."""
    settings = get_settings()
    return chromadb.PersistentClient(path=str(settings.chroma_db_path))


def get_collection() -> Collection:
    """Return the configured ChromaDB collection."""
    settings = get_settings()
    client = get_chroma_client()
    return client.get_collection(name=settings.chroma_collection_name)
