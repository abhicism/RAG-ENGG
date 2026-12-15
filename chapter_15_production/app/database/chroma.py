import chromadb

from app.core.config import DB_PATH

# Connect to persistent ChromaDB
client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# Access existing collection
collection = client.get_collection(
    name="rag_documents"
)