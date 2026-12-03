import { useState } from "react";
import UploadBox from "./UploadBox";
import AskBox from "./AskBox";
import AnswerCard from "./AnswerCard";
import "./index.css";

export default function App() {
  const [activeDoc, setActiveDoc] = useState(null);
  const [answer, setAnswer] = useState(null);

  function reset() {
    setActiveDoc(null);
    setAnswer(null);
  }

  return (
    <div className="container">
      <h1>Document QA</h1>

      {!activeDoc && <UploadBox onUploaded={setActiveDoc} />}

      {activeDoc && (
        <div className="card">
          <p>
            Ready to answer questions about <strong>{activeDoc.filename}</strong>.
          </p>
          <AskBox documentId={activeDoc.document_id} onAnswer={setAnswer} />
          {answer && <AnswerCard result={answer} />}
          <button onClick={reset} style={{ marginTop: "1rem", background: "#616e7c" }}>
            Upload another PDF
          </button>
        </div>
      )}
    </div>
  );
}