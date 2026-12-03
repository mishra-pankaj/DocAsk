const API_URL = import.meta.env.VITE_API_URL;

async function handleResponse(res) {
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

export async function getDocuments() {
  return handleResponse(await fetch(`${API_URL}/documents`));
}

export async function uploadDocument(file) {
  const form = new FormData();
  form.append("file", file);
  return handleResponse(
    await fetch(`${API_URL}/documents`, { method: "POST", body: form })
  );
}

export async function askQuestion(documentId, question) {
  return handleResponse(
    await fetch(`${API_URL}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ document_id: documentId, question }),
    })
  );
}