"""FastAPI route definitions for health checks and RAG Q&A."""

import logging

from fastapi import APIRouter, HTTPException

from ..core.config import get_settings
from ..database.chroma import get_collection
from ..schemas.request import AskResponse, HealthResponse, QuestionRequest
from ..services.generation_service import generate_answer
from ..services.retrieval_service import retrieve_chunks


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Verify ChromaDB collection connectivity and report document count."""
    settings = get_settings()
    collection = get_collection()
    return HealthResponse(
        status="ok",
        collection=settings.chroma_collection_name,
        document_count=collection.count(),
    )


@router.post("/ask", response_model=AskResponse)
def ask_question(request: QuestionRequest) -> AskResponse:
    """Retrieve matching chunks from ChromaDB and answer via Ollama."""
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        chunks = retrieve_chunks(question)
        if not chunks:
            return AskResponse(
                question=question,
                answer="No relevant documents found.",
                retrieved_chunks=[],
            )

        answer = generate_answer(question=question, chunks=chunks)
        return AskResponse(
            question=question,
            answer=answer,
            retrieved_chunks=chunks,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error processing /ask request")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
