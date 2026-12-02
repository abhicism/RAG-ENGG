
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# 1. Connect to the existing vector database
BASE_DIR = Path(__file__).parent.parent

DB_PATH = BASE_DIR / "chapter_10_ingestion" / "vector_store"

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# 2. Access the existing collection
collection = client.get_collection(
    name="rag_documents"
)

# 3. Load the same embedding model used during ingestion
model = SentenceTransformer("all-MiniLM-L6-v2")

# 4. Get user question
question = "What is dependency injection in FastAPI?"

# 5. Convert question into an embedding
query_embedding = model.encode(
    question,
    normalize_embeddings=True
).tolist()

# 6. Search for relevant chunks
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3
)

# 7. Display retrieved results
for i, document in enumerate(results["documents"][0]):

    print(f"\nResult {i + 1}:")
    print(document)

    print("Metadata:", results["metadatas"][0][i])
    print("Distance:", results["distances"][0][i])
