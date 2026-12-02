import { useState } from "react";
import UploadBox from "./UploadBox";

export default function App() {
  const [activeDoc, setActiveDoc] = useState(null);

  return (
    <main style={{ maxWidth: 720, margin: "2rem auto", fontFamily: "sans-serif" }}>
      <h1>Document QA</h1>

      {!activeDoc && <UploadBox onUploaded={setActiveDoc} />}

      {activeDoc && (
        <div>
          <p>Ready to answer questions about <strong>{activeDoc.filename}</strong>.</p>
          {/* AskBox comes in F4 */}
        </div>
      )}
    </main>
  );
}