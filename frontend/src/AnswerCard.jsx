export default function AnswerCard({ result }) {
  const notFound = result.sources.length === 0;
  const answerText =
    result.answer?.trim() || "No answer was generated. Try rephrasing your question.";

  return (
    <div className="card">
      <p className="answer">{answerText}</p>

      {!notFound && (
        <>
          <h4 style={{ margin: "1rem 0 0.25rem" }}>Sources</h4>
          {result.sources.map((s) => (
            <div key={s.chunk_index} className="source">
              <strong>Page {s.page_number}</strong>
              <p>{s.text}</p>
            </div>
          ))}
        </>
      )}
    </div>
  );
}