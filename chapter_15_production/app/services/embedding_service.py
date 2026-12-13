from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL

# Load embedding model
model = SentenceTransformer(EMBEDDING_MODEL)


def create_embedding(text: str):
    """Generate a normalized embedding vector as a Python list for the given text."""
    # Encode the input text into a dense vector using the preloaded model
    return model.encode(
        text,
        # L2-normalize the vector to unit length so dot products match cosine similarity
        normalize_embeddings=True,
    ).tolist()  # Convert the NumPy array into a JSON/ChromaDB-compatible Python list