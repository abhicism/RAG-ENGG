from fastapi import FastAPI
from app.api.routes import router

# Create the FastAPI application
app = FastAPI(title="Production RAG Assistant")

# Register all API routes with the application
app.include_router(router)

#this is the main application is now clean and simple.
