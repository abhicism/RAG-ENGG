# Difference Between Two Main Files (`chapter_13_fastapi/main.py` and `chapter_15_production/app/main.py`)

- **Chapter 13**: Connecting RAG with FastAPI.
- **Chapter 15**: Organizing FastAPI into a production-style backend structure.

---

## High-Level Summary

Both files create a FastAPI application exposing the `POST /ask` RAG endpoint, but they represent two different stages of engineering maturity:

| Aspect | `chapter_13_fastapi/main.py` (Chapter 13) | `chapter_15_production/app/main.py` (Chapter 15) |
| --- | --- | --- |
| **Goal** | Connect the RAG pipeline to a FastAPI web API in one place | Organize FastAPI into a modular, production-style backend structure |
| **Architecture** | Monolithic single-file script (126 lines) | Layered modular package (`api/`, `core/`, `database/`, `services/`, `schemas/`) |
| **App Title** | `FastAPI(title="RAG Assistant")` | `FastAPI(title="Production RAG Assistant")` |
| **Role of `main.py`** | Holds app setup, CORS, DB client, embedding model, schema, prompt, LLM call, and route handler | Minimal entrypoint (15 lines) that only creates `app` and attaches `router` via `app.include_router(router)` |
| **Route Registration** | `@app.post("/ask")` defined directly on `app` | Defined on `APIRouter` in `app/api/routes.py` and mounted in `app/main.py` |
| **Configuration** | Hardcoded inline (`DB_PATH`, `"all-MiniLM-L6-v2"`, `n_results=3`, `model="llama3.2"`) | Centralized in `app/core/config.py` (`BASE_DIR`, `DB_PATH`, `EMBEDDING_MODEL`, `LLM_MODEL`, `TOP_K`) |
| **LLM Model** | Hardcoded `"llama3.2"` | `os.getenv("OLLAMA_MODEL", "llama3.2:1b")` via `LLM_MODEL` in `app/core/config.py` |
| **CORS Middleware** | Configured for `http://localhost:5173` | Not configured in `app/main.py` |
| **Empty Retrieval Behavior** | Returns HTTP `200` with `{"question": ..., "answer": "No relevant documents found."}` | Raises `HTTPException(status_code=404, detail="No relevant documents found")` |
| **Unexpected Error Handling** | Raises `500` with `detail=str(e)` (exposes raw exception string) | Raises `500` with generic `detail="Internal server error"` |
| **How to Run** | From repo root: `uvicorn chapter_13_fastapi.main:app --reload` | From `chapter_15_production/`: `uvicorn app.main:app --reload` |

---

## 1. Chapter 13: `chapter_13_fastapi/main.py` — Connecting RAG with FastAPI

In Chapter 13, the focus is on **getting the RAG pipeline working over HTTP** as quickly and clearly as possible. Everything lives inside a single file:

1. **App & Middleware Setup**
   - Creates `app = FastAPI(title="RAG Assistant")`.
   - Adds `CORSMiddleware` allowing requests from `http://localhost:5173` (the Vite React frontend).
2. **Direct Infrastructure Initialization**
   - Resolves `DB_PATH = BASE_DIR / "chapter_10_ingestion" / "vector_store"` and opens `chromadb.PersistentClient` + `collection = client.get_collection(name="rag_documents")`.
   - Loads `model = SentenceTransformer("all-MiniLM-L6-v2")` directly at module import time.
3. **Inline Request Schema & Route Logic**
   - Defines `QuestionRequest(BaseModel)` directly above `@app.post("/ask")`.
   - Inside `ask_question(request: QuestionRequest)`:
     - Validates that `question` is non-empty (`400` if blank).
     - Encodes `question` with `normalize_embeddings=True`.
     - Queries ChromaDB (`n_results=3`).
     - Joins chunks into `context`, builds the prompt string inline, and calls `ollama.chat(model="llama3.2", ...)` directly.

**When this works well:** Learning, quick prototypes, and verifying end-to-end RAG over HTTP in a single readable file.
**Limitations as the project grows:** Tight coupling makes unit testing individual stages, swapping models/databases, or adding new endpoints harder because everything is mixed into `main.py`.

---

## 2. Chapter 15: `chapter_15_production/app/main.py` — Production-Style Backend Structure

In Chapter 15, `app/main.py` is intentionally minimal (15 lines):

```python
from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="Production RAG Assistant")
app.include_router(router)
```

Instead of putting RAG logic inside `main.py`, responsibilities are split across focused layers under `chapter_15_production/app/`:

- **`app/api/routes.py`**: Defines the HTTP layer (`router = APIRouter()`, `QuestionRequest`, and `@router.post("/ask")`) and orchestrates retrieval + generation, returning `400` on empty input, `404` if no chunks match, and a safe `500` (`"Internal server error"`) on unexpected failures.
- **`app/core/config.py`**: Centralizes configuration (`BASE_DIR`, `DB_PATH`, `EMBEDDING_MODEL`, `LLM_MODEL` from `OLLAMA_MODEL` env var with default `"llama3.2:1b"`, and `TOP_K = 3`).
- **`app/database/chroma.py`**: Isolates the ChromaDB `PersistentClient` and `rag_documents` collection connection.
- **`app/services/embedding_service.py`**: Loads `SentenceTransformer(EMBEDDING_MODEL)` and exposes `create_embedding(text)`.
- **`app/services/retrieval_service.py`**: Exposes `retrieve_documents(question)` using `create_embedding`, `collection.query`, and `TOP_K`.
- **`app/services/generation_service.py`**: Exposes `generate_answer(question, context)` to build the grounded prompt and call `ollama.chat(model=LLM_MODEL, ...)`.
- **`app/schemas/request.py`**: Defines reusable Pydantic schemas (`QuestionRequest`, `AskResponse`, `HealthResponse`).

**Why this structure matters:**
- **Separation of concerns**: `main.py` only wires the application together; routes handle HTTP, services handle RAG logic, `database/` handles persistence, and `core/` handles settings.
- **Maintainability & scalability**: Adding new routes (`APIRouter`), swapping ChromaDB for another store, or updating prompt/model config requires editing only the relevant module without touching `main.py`.
- **Safer API behavior**: Empty search results return an explicit `404` and internal exceptions do not leak stack/error strings to clients.
