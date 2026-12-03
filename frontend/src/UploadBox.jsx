import { useState } from "react";
import { uploadDocument } from "./api";

export default function UploadBox({ onUploaded }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");

  async function handleUpload() {
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      const doc = await uploadDocument(file);
      onUploaded(doc);
    } catch (e) {
      setError(e.message);
    } finally {
      setUploading(false);
    }
  }

  if (uploading) {
    return (
      <div className="card">
        <p>
          <span className="spinner" />
          Processing your PDF...
        </p>
        <p className="muted">This can take a minute for larger files.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="row">
        <input
          type="file"
          accept="application/pdf"
          onChange={(e) => setFile(e.target.files[0] ?? null)}
        />
        <button onClick={handleUpload} disabled={!file}>
          Upload
        </button>
      </div>
      {error && <p className="error">{error}</p>}
    </div>
  );
}