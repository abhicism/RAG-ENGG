"""Vector similarity retrieval service backed by ChromaDB."""

from ..core.config import get_settings
from ..database.chroma import get_collection
from .embedding_service import embed_query


def retrieve_chunks(question: str, top_k: int | None = None) -> list[str]:
    """Embed the question and retrieve the top matching document chunks."""
    settings = get_settings()
    limit = top_k if top_k is not None else settings.top_k
    query_embedding = embed_query(question)

    collection = get_collection()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=limit,
    )
    documents = results.get("documents") or []
    return documents[0] if documents else []
