from app.database.chroma import collection
from app.services.embedding_service import create_embedding
from app.core.config import TOP_K


def retrieve_documents(question: str):

    # Convert question into vector
    embedding = create_embedding(question)

    # Search similar documents
    results = collection.query(
        query_embeddings=[embedding],
        n_results=TOP_K
    )

    return results["documents"][0]