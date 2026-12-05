"""End-to-end RAG generation: retrieve context from ChromaDB and answer with Ollama."""

import os
from pathlib import Path

import chromadb
import ollama
from sentence_transformers import SentenceTransformer


# 1. Connect to the persistent ChromaDB created in chapter_10_ingestion
BASE_DIR = Path(__file__).resolve().parent.parent  # Go up from chapter_12_generation/ to project root
DB_PATH = BASE_DIR / "chapter_10_ingestion" / "vector_store"

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# Open the existing collection where PDF chunks were stored
collection = client.get_collection(
    name="rag_documents"
)


# 2. Load the same embedding model used during ingestion so vectors match
model = SentenceTransformer("all-MiniLM-L6-v2")


# 3. Define the user question
question = "What is dependency injection in FastAPI?"


# 4. Convert the question into a normalized vector (list of floats for ChromaDB)
query_embedding = model.encode(
    question,
    normalize_embeddings=True
).tolist()


# 5. Search ChromaDB for the top 3 most similar document chunks
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3
)

# results["documents"] is a list of lists (one list per query); index [0] gets our query's chunks
documents = results.get("documents") or []
retrieved_chunks = documents[0] if documents else []

if not retrieved_chunks:
    raise ValueError("No relevant documents found.")


# 6. Join the retrieved chunks into one context block separated by blank lines
context = "\n\n".join(retrieved_chunks)


# 7. Build a grounded prompt so the LLM answers only from the retrieved context
prompt = f"""
Answer the question using only the provided context.

If the answer is not available in the context,
say that you do not have enough information.

Context:
{context}

Question:
{question}

Answer:
"""


# 8. Send the prompt to the local Ollama model (defaults to installed llama3.2:1b)
ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
response = ollama.chat(
    model=ollama_model,
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)


# 9. Extract and print the generated answer
print("\nRAG Answer:")
print(response["message"]["content"])
