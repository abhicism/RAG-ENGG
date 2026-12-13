from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL

# Load embedding model
model = SentenceTransformer(EMBEDDING_MODEL)


def create_embedding(text: str):
    """Generate a normalized embedding vector as a Python list for the given text.

    Note:
    - Uses the preloaded `EMBEDDING_MODEL` (`all-MiniLM-L6-v2`) to encode `text`
      into a dense vector capturing its semantic meaning.
    - `normalize_embeddings=True` scales the vector to unit length (L2 norm = 1)
      to match the embeddings stored during ingestion (`chapter_10_ingestion`),
      keeping query vectors on the same scale for cosine-similarity search.
    - `.tolist()` converts the returned NumPy array into a plain Python list of
      floats expected by ChromaDB's `collection.query(query_embeddings=[...])`.
    """
    # Encode the input text into a dense vector using the preloaded model
    return model.encode(
        text,
        # L2-normalize the vector to unit length so dot products match cosine similarity
        normalize_embeddings=True,
    ).tolist()  # Convert the NumPy array into a JSON/ChromaDB-compatible Python list