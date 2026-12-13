from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL

# Load embedding model
model = SentenceTransformer(EMBEDDING_MODEL)


def create_embedding(text: str):
    return model.encode(
        text,
        normalize_embeddings=True
    ).tolist()