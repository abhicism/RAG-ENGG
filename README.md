# RAG Engineering

Small, runnable examples covering the building blocks of retrieval augmented generation (RAG).

## Project layout

| Folder | Contents |
| --- | --- |
| `text_processing/` | Basic word based text chunking |
| `chunking/` | Recursive character splitting with LangChain |
| `embeddings/` | Sentence embeddings, similarity example, and notes |
| `prompting/` | Prompt construction example |
| `tokenization/` | Token counting example |
| `vector_database/` | ChromaDB persistence example |
| `chapter_08_document_loading/` | Extract text from the sample PDF |
| `llm_integration/` | Local Ollama LLM chat example |
| `chapter_10_ingestion/` | PDF to chunks to persistent ChromaDB ingestion |
| `chapter_11_retrieval/` | Query ChromaDB with embedded questions |
| `chapter_12_generation/` | End-to-end RAG retrieval and answer generation with Ollama |
| `chapter_13_fastapi/` | FastAPI web service exposing the `POST /ask` RAG endpoint |

## Setup

Use Python 3.10 or newer. From the project root, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The embedding examples download the `all-MiniLM-L6-v2` model the first time they run. The LLM and RAG generation examples use a local Ollama server with `llama3.2:1b` (pull it with `ollama pull llama3.2:1b`; you can optionally set `OLLAMA_MODEL` or `OLLAMA_HOST` in the environment or in `llm_integration/.env`).

## Run examples

Paths to input documents and generated vector stores are resolved relative to each script, so the current working directory does not affect them.

```powershell
python chapter_08_document_loading/load_pdf.py
python chapter_10_ingestion/ingestion.py
python chapter_11_retrieval/retrieval.py
python chapter_12_generation/generation.py
python embeddings/embedding.py
python embeddings/similarity_demo.py
python llm_integration/main.py
python vector_database/vector_db.py
uvicorn chapter_13_fastapi.main:app --reload
```
