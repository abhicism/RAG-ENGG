# Note: Run server from the project root (RAG ENG):
#   .\.venv\Scripts\Activate.ps1
#   cd chapter_15_production
#   uvicorn app.main:app --reload

from fastapi import FastAPI
from app.api.routes import router

# Create the FastAPI application
app = FastAPI(title="Production RAG Assistant")

# Register all API routes with the application
app.include_router(router)

#this is the main application is now clean and simple.
