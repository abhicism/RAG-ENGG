
import { useState } from "react";
import "./App.css";

// Defines the structure of the response received from FastAPI
type AskResponse = {
  question: string;
  answer: string;
  retrieved_chunks: string[];
};

function App() {
  // Stores the question entered by the user
  const [question, setQuestion] = useState("");

  // Stores the AI-generated answer
  const [answer, setAnswer] = useState("");

  // Tracks whether the API request is still running
  const [loading, setLoading] = useState(false);

  // Stores any error message if the API request fails
  const [error, setError] = useState("");

  // Function that sends the user's question to FastAPI
  async function handleAsk() {

    // Stop execution if the input is empty
    if (!question.trim()) return;

    // Start loading and clear previous results
    setLoading(true);
    setError("");
    setAnswer("");

    try {
      // Send a POST request to the FastAPI backend
      const response = await fetch(
        "http://127.0.0.1:8000/ask",
        {
          method: "POST",

          // Tell the backend that we are sending JSON data
          headers: {
            "Content-Type": "application/json",
          },

          // Convert the question object into a JSON string
          body: JSON.stringify({ question }),
        }
      );

      // Check whether the API request was successful
      if (!response.ok) {
        throw new Error("Failed to get an answer");
      }

      // Convert the JSON response into a JavaScript object
      const data: AskResponse = await response.json();

      // Update the answer state with the AI response
      setAnswer(data.answer);

    } catch (err) {

      // Handle API errors or unexpected exceptions
      setError(
        err instanceof Error ? err.message : "Something went wrong"
      );

    } finally {

      // Stop the loading state whether the request succeeds or fails
      setLoading(false);
    }
  }

  // Defines what appears on the browser screen
  return (
    <div>

      {/* Application heading */}
      <h1>RAG Assistant</h1>

      {/* Input field where the user enters a question */}
      <input
        value={question}

        // Update question state whenever the user types
        onChange={(e) => setQuestion(e.target.value)}

        placeholder="Ask your question..."
      />

      {/* Button that triggers the API request */}
      <button onClick={handleAsk} disabled={loading}>

        {/* Change button text while waiting for the AI response */}
        {loading ? "Thinking..." : "Ask"}

      </button>

      {/* Display an error message if something goes wrong */}
      {error && <p>{error}</p>}

      {/* Display the AI answer only when an answer exists */}
      {answer && (
        <div>

          {/* Answer section heading */}
          <h2>AI Answer</h2>

          {/* Display the answer returned by FastAPI */}
          <p>{answer}</p>

        </div>
      )}

    </div>
  );
}

// Make the App component available to other files
export default App;
