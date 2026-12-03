import { useState } from "react";
import { askQuestion } from "./api";

export default function AskBox({ documentId, onAnswer }) {
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");

  async function handleAsk(e) {
    e.preventDefault();
    if (!question.trim()) return;
    setAsking(true);
    setError("");
    try {
      const result = await askQuestion(documentId, question.trim());
      onAnswer(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setAsking(false);
    }
  }

  return (
    <form onSubmit={handleAsk}>
      <div className="row">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about this PDF"
          disabled={asking}
        />
        <button type="submit" disabled={asking || !question.trim()}>
          {asking ? (
            <>
              <span className="spinner" style={{ borderTopColor: "white", borderColor: "rgba(255,255,255,0.4)" }} />
              Searching...
            </>
          ) : (
            "Ask"
          )}
        </button>
      </div>
      {asking && <p className="muted">Searching the document and writing an answer...</p>}
      {error && <p className="error">{error}</p>}
    </form>
  );
}