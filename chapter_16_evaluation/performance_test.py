import time  # Used to measure how long the document retrieval process takes.

# Import the function responsible for retrieving relevant document chunks.
from chapter_15_production.app.services.retrieval_service import (
    retrieve_documents
)

# Define the question that we want to search for in our knowledge base.
question = "What is dependency injection in FastAPI?"

# Record the starting time before retrieval begins.
start = time.perf_counter()

# Retrieve the most relevant document chunks related to the question.
chunks = retrieve_documents(question)

# Record the ending time after retrieval is completed.
end = time.perf_counter()

# Print the total number of document chunks retrieved.
print("Retrieved chunks:", len(chunks))

# Calculate and print the total retrieval time in seconds (rounded to 4 decimal places).
print("Retrieval time:", round(end - start, 4), "seconds")