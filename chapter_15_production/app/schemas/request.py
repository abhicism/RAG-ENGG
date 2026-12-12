"""Pydantic request and response schemas for the RAG API."""

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    """Request payload containing the user's question."""

    question: str = Field(..., description="Question to answer from indexed documents.")


class AskResponse(BaseModel):
    """Response payload returned by POST /ask."""

    question: str
    answer: str
    retrieved_chunks: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    """Service health and vector store status payload."""

    status: str
    collection: str
    document_count: int
