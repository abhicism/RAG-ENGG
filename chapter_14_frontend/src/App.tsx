import { useState } from "react";
import type { FormEvent, KeyboardEvent } from "react";
import "./App.css";

type AskResponse = {
  question: string;
  answer: string;
  retrieved_chunks?: string[];
};

const SAMPLE_QUESTIONS = [
  "What is dependency injection in FastAPI?",
  "What is FastAPI?",
  "How does Pydantic validate data in FastAPI?",
  "How do you run FastAPI with Uvicorn?",
];

function App() {
  const [question, setQuestion] = useState("");
  const [askedQuestion, setAskedQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [chunks, setChunks] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  async function submitQuestion(rawQuestion: string) {
    const trimmed = rawQuestion.trim();
    if (!trimmed || loading) return;

    setLoading(true);
    setError("");
    setAnswer("");
    setChunks([]);
    setCopied(false);
    setAskedQuestion(trimmed);

    try {
      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: trimmed }),
      });

      if (!response.ok) {
        let message = "Failed to get an answer";
        try {
          const errBody = (await response.json()) as { detail?: string };
          if (errBody.detail) {
            message = errBody.detail;
          }
        } catch {
          // Keep default error message when response body is not JSON
        }
        throw new Error(message);
      }

      const data: AskResponse = await response.json();
      setAnswer(data.answer);
      setChunks(data.retrieved_chunks ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  function handleFormSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submitQuestion(question);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void submitQuestion(question);
    }
  }

  function handleSampleClick(sample: string) {
    setQuestion(sample);
    void submitQuestion(sample);
  }

  function handleClear() {
    setQuestion("");
    setAskedQuestion("");
    setAnswer("");
    setChunks([]);
    setError("");
    setCopied(false);
  }

  async function handleCopyAnswer() {
    if (!answer) return;
    await navigator.clipboard.writeText(answer);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  }

  return (
    <main className="app-shell">
      <header className="app-header">
        <span className="badge">ChromaDB + Ollama RAG</span>
        <h1>RAG Assistant</h1>
        <p className="subtitle">
          Ask questions grounded in your ingested FastAPI PDF knowledge base.
        </p>
      </header>

      <section className="ask-card" aria-label="Ask a question">
        <form className="ask-form" onSubmit={handleFormSubmit}>
          <label className="field-label" htmlFor="question-input">
            Your Question
          </label>
          <textarea
            id="question-input"
            className="question-input"
            rows={3}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about FastAPI (e.g., What is dependency injection in FastAPI?)..."
            disabled={loading}
          />

          <div className="ask-actions">
            <span className="shortcut-hint">
              Press <kbd>Enter</kbd> to ask, <kbd>Shift</kbd> + <kbd>Enter</kbd>{" "}
              for a new line
            </span>

            <div className="action-buttons">
              {(question || answer || error) && (
                <button
                  type="button"
                  className="secondary-button"
                  onClick={handleClear}
                  disabled={loading}
                >
                  Clear
                </button>
              )}
              <button
                type="submit"
                className="ask-button"
                disabled={loading || !question.trim()}
              >
                {loading ? "Thinking..." : "Ask"}
              </button>
            </div>
          </div>
        </form>

        <div className="suggestions">
          <span className="suggestions-label">Try a sample question:</span>
          <div className="chip-list">
            {SAMPLE_QUESTIONS.map((sample) => (
              <button
                key={sample}
                type="button"
                className="chip"
                onClick={() => handleSampleClick(sample)}
                disabled={loading}
              >
                {sample}
              </button>
            ))}
          </div>
        </div>
      </section>

      {error && (
        <div className="error-banner" role="alert">
          <strong>Request failed:</strong> {error}
        </div>
      )}

      <section className="answer-card" aria-label="AI Answer">
        <div className="answer-card-header">
          <div className="answer-title-group">
            <span
              className={`status-dot ${
                loading ? "loading" : answer ? "ready" : ""
              }`}
              aria-hidden="true"
            />
            <h2>AI Answer</h2>
          </div>
          {answer && (
            <button
              type="button"
              className="copy-button"
              onClick={() => void handleCopyAnswer()}
            >
              {copied ? "Copied!" : "Copy answer"}
            </button>
          )}
        </div>

        {loading ? (
          <div className="answer-loading" aria-live="polite">
            <p className="loading-label">
              Retrieving matching chunks and generating an answer...
            </p>
            <div className="skeleton-line" />
            <div className="skeleton-line" />
            <div className="skeleton-line short" />
          </div>
        ) : answer ? (
          <>
            {askedQuestion && (
              <div className="answer-question-echo">
                <strong>Question:</strong> {askedQuestion}
              </div>
            )}
            <p className="answer-body">{answer}</p>
            {chunks.length > 0 && (
              <details className="chunks-details">
                <summary>
                  View retrieved context ({chunks.length}{" "}
                  {chunks.length === 1 ? "chunk" : "chunks"})
                </summary>
                <div className="chunks-list">
                  {chunks.map((chunk, index) => (
                    <pre key={index} className="chunk-item">
                      {chunk}
                    </pre>
                  ))}
                </div>
              </details>
            )}
          </>
        ) : (
          <div className="answer-placeholder">
            <p className="placeholder-title">No answer yet</p>
            <p className="placeholder-subtitle">
              Enter a question above and press <strong>Enter</strong> or click{" "}
              <strong>Ask</strong>—or select one of the sample questions—to see
              a grounded response from your documents.
            </p>
          </div>
        )}
      </section>
    </main>
  );
}

export default App;
