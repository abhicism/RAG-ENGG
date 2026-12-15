#it is responsible for defining the API endpoints (URLs) of your RAG application.
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.retrieval_service import retrieve_documents
from app.services.generation_service import generate_answer

# Create a modular FastAPI router for RAG API endpoints
router = APIRouter()


# Define and validate the expected JSON request body for POST /ask
class QuestionRequest(BaseModel):
    question: str


# Expose POST /ask to handle RAG question-answering requests
@router.post("/ask")
def ask_question(request: QuestionRequest):

    # Remove leading/trailing whitespace and reject blank questions
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        # 1. Retrieve the top matching document chunks from ChromaDB
        chunks = retrieve_documents(question)

        # Return 404 if no matching chunks were found in the vector store
        if not chunks:
            raise HTTPException(
                status_code=404,
                detail="No relevant documents found"
            )

        # 2. Merge retrieved chunks into a single context string for the prompt
        context = "\n\n".join(chunks)

        # 3. Generate a grounded answer from Ollama using the context and question
        answer = generate_answer(question, context)

        # 4. Return the question, generated answer, and source chunks as JSON
        return {
            "question": question,
            "answer": answer,
            "retrieved_chunks": chunks
        }

    # Re-raise expected HTTP errors (e.g., 404) without turning them into 500s
    except HTTPException:
        raise

    # Catch unexpected failures (DB/LLM errors) and return a generic 500 error
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )