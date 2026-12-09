# Standalone LLM chat test: sends a single prompt directly to local Ollama (no RAG, ChromaDB, or API).
"""Send a simple prompt to a local Ollama model and print the reply."""

import os
from pathlib import Path

import ollama
from dotenv import load_dotenv


# 1. Load optional settings from the .env file in this folder
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)

# 2. Choose the Ollama model (defaults to "llama3.2:1b" if OLLAMA_MODEL is not set)
model_name = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

# 3. Define the user prompt to send to the local LLM
prompt = "Explain Python in simple language."

# 4. Call the local Ollama server using the chat endpoint
response = ollama.chat(
    model=model_name,
    messages=[
        {
            "role": "user",       # Message sender role
            "content": prompt,    # Text sent to the model
        }
    ],
)

# 5. Extract and print the assistant's reply text
print(response["message"]["content"])
